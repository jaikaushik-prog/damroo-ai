"""A4B: revised drawdown recovery policy. A pure state machine, with no market access.

Experimental. Nothing in production imports this file. It supersedes a4a_recovery.py,
which is kept unchanged as the record of A4A. Decisions RP1-RP12 are listed in
A4B-recovery.md. Stops, fees, limits, gates, funding and fills stay in the ledger.

Call order on each live step, after that step's executions:
    close(step, nav or None, holdings, unresolved)
    if a signal is due and the original rules leave eligible orders:
        kept = admit(step, nav, orders, held)
All money is exact (Fraction). There is no tolerance at any boundary.
"""
from dataclasses import dataclass, replace
from fractions import Fraction as Fr

NORMAL = "NORMAL"                # original book, 8% trigger armed
LIQUIDATING = "LIQUIDATING"      # 8% trigger consumed, exits outstanding
COOLDOWN = "COOLDOWN"            # confirmed flat, counting complete sessions
READY = "READY"                  # wait served, the single restart is unused
TRIAL = "TRIAL"                  # restarted at half size
RECOVERED = "RECOVERED"          # preserved peak regained, normal size, 8% re-armed
STOPPING = "STOPPING"            # permanent stop, exits outstanding
HALTED = "HALTED"                # permanent stop, flat

TERMINAL = (STOPPING, HALTED)
NO_ENTRY = (LIQUIDATING, COOLDOWN) + TERMINAL
ZERO = Fr(0)


@dataclass(frozen=True)
class Policy:
    start: Fr = Fr(100)
    soft: Fr = Fr(8, 100)
    hard: Fr = Fr(10, 100)
    allowance: Fr = Fr(2, 100)       # of starting NAV, not of current NAV
    cooldown: int = 20
    size: Fr = Fr(1, 2)


@dataclass(frozen=True)
class Order:
    """A frozen instruction at normal size. `limit` is the highest slipped fill."""
    name: object
    units: Fr
    limit: Fr
    distance: Fr


@dataclass(frozen=True)
class Holding:
    units: Fr
    mark: Fr
    stop: Fr
    pending: bool = False


@dataclass(frozen=True)
class Event:
    step: int
    before: str
    after: str
    reasons: tuple


def exact(x):
    return x if isinstance(x, Fr) else Fr(x) if isinstance(x, int) else Fr(str(x))


# ---- planned loss, measured from the confirmed mark, with no price gap past a stop
def kept(fee, slip):
    """Cash from selling one unit of reference value."""
    return (1-slip)*(1-fee)


def exit_loss(h, fee, slip):
    """Carry to the resting stop, or sell at the mark if the exit is already queued."""
    price = h.mark if h.pending else min(h.mark, h.stop)
    return h.units*(h.mark-price*kept(fee, slip))


def entry_loss(units, limit, distance, fee, slip):
    """Fill at the limit, then sell at the stop. Lower fills lose no more."""
    return units*(limit*(1+fee)-(limit-distance)*kept(fee, slip))


def roll_loss(units, h, limit, distance, fee, slip):
    """Worst planned loss when `h` is netted to `units` and its stop moves to ref - distance.

    The unknown roll reference lies above the old stop, otherwise the old stop acts first.
    The loss is linear in the reference on each branch, so its end points suffice.
    """
    k, m, u, cap = kept(fee, slip), h.mark, h.units, limit/(1+slip)
    low, keep = min(h.stop, m), min(u, units)
    worst = [u*m-(u-keep)*low*k-keep*(low-distance)*k]             # trim, or a refused top-up
    if units > u and low <= cap:
        worst += [u*m+(units-u)*ref*(1+slip)*(1+fee)-units*(ref-distance)*k
                  for ref in (low, cap)]
    return max(worst)


class Recovery:
    def __init__(self, policy=Policy(), fee=0, slip=0):
        self.p, self.fee, self.slip = policy, exact(fee), exact(slip)
        self.state = NORMAL
        self.peak = self.last = policy.start
        self.step = None
        self.confirmed = False           # whether the latest close produced a NAV
        self.holdings = self.unresolved = 0
        self.trigger = self.flat = self.started = self.recovered = None
        self.stopped = self.halted = None
        self.restarts = 0
        self.reasons = ()
        self.events = []
        # Trial accounting. Frozen when the trial recovers.
        self.restart_nav = None
        self.used = self.max_used = ZERO
        self.planned_low = None          # lowest NAV if every planned stop fills without a gap
        # Realized excess, each the largest seen on a confirmed close. Never clipped.
        self.floor_overshoot = self.allowance_overshoot = self.gap_breach = ZERO
        self.stop_nav = self.final_nav = None

    # ---- limits
    @property
    def floor(self):
        return (1-self.p.hard)*self.peak

    @property
    def limit(self):
        return self.p.allowance*self.p.start

    @property
    def remaining(self):
        return max(ZERO, self.limit-self.used)

    def headroom(self, nav):
        """Planned risk must fit both limits (RP8). Nothing fits after a stop."""
        if self.state in NO_ENTRY:
            return ZERO
        return max(ZERO, min(self.remaining, exact(nav)-self.floor))

    @property
    def liquidation_loss(self):
        """Loss between the close that stopped the book and the confirmed flat close."""
        if self.final_nav is None:
            return None
        return max(ZERO, self.stop_nav-self.final_nav)

    @property
    def size(self):
        if self.state in NO_ENTRY:
            return ZERO
        return self.p.size if self.state in (READY, TRIAL) else Fr(1)

    # ---- transitions
    def move(self, state, *reasons):
        self.events.append(Event(self.step, self.state, state, reasons))
        self.state = state

    def stop(self, *reasons):
        """Permanent. No path leads out of STOPPING except to HALTED."""
        self.stopped, self.stop_nav, self.reasons = self.step, self.last, reasons
        self.move(STOPPING, *reasons)
        self.finish()

    def finish(self):
        if not self.holdings and not self.unresolved:
            self.halted, self.final_nav = self.step, self.last
            self.move(HALTED, "FLAT")

    def close(self, step, nav, holdings, unresolved=0):
        """One completed live step. `nav` is None when any holding lacks a confirmed mark."""
        if self.step is not None and step != self.step+1:
            raise ValueError("supply every live step once, including outages")
        if nav is None and not holdings:
            raise ValueError("cash alone is always confirmed")
        self.step, self.confirmed = step, nav is not None
        self.holdings, self.unresolved = holdings, unresolved
        if nav is None:                  # RP6: no charge, trigger, recovery or flat status
            return self.state
        self.last = nav = exact(nav)
        old_peak, self.peak = self.peak, max(self.peak, nav)
        # The floor of this same close, never a later and higher one.
        self.floor_overshoot = max(self.floor_overshoot, self.floor-nav)
        if self.started is not None and self.recovered is None:
            net = self.restart_nav-nav   # RP10: net loss, so gains only undo earlier loss
            self.used = max(ZERO, net)
            self.max_used = max(self.max_used, self.used)
            self.allowance_overshoot = max(self.allowance_overshoot, net-self.limit)
            self.gap_breach = max(self.gap_breach, self.planned_low-nav)

        if self.state == STOPPING:
            self.finish()
        elif self.state != HALTED:
            why = []
            if nav <= self.floor:        # RP1: permanent in every state
                why.append("HARD_DRAWDOWN")
            if self.state == TRIAL and not self.remaining:
                why.append("ALLOWANCE_EXHAUSTED")
            if self.state == RECOVERED and nav <= (1-self.p.soft)*self.peak:
                why.append("SECOND_SOFT_TRIGGER")
            if why:                      # RP7: every permanent reason outranks the rest
                self.stop(*why)
            elif self.state == TRIAL and nav >= old_peak:
                self.recovered = step
                self.move(RECOVERED, "PEAK_REGAINED")
            elif self.state == NORMAL and nav <= (1-self.p.soft)*self.peak:
                self.trigger = step
                self.move(LIQUIDATING, "SOFT_TRIGGER")

        if self.state == LIQUIDATING and not holdings and not unresolved:
            self.flat = step
            self.move(COOLDOWN, "FLAT")
        if self.state == COOLDOWN and step-self.flat >= self.p.cooldown:
            self.move(READY, "COOLDOWN_COMPLETE")
        return self.state

    def admit(self, step, nav, orders, held):
        """Scale and risk-check instructions already allowed by the original rules.

        `orders` holds eligible instructions only. A veto, a missing signal, missing data or
        no trading must arrive as no call or an empty list, never as an order. `held` maps
        every open position to a Holding. Orders stay in priority order and are kept whole
        or dropped. Returns {name: Order} at the permitted size.
        """
        if step != self.step or not self.confirmed or nav is None or exact(nav) != self.last:
            raise ValueError("admit only on the confirmed close just processed")
        if len(held) != self.holdings:
            raise ValueError("describe every open position")
        if self.state in NO_ENTRY:
            return {}
        scaled = [replace(o, units=o.units*self.size) for o in orders]
        if self.state in (NORMAL, RECOVERED):
            return {o.name: o for o in scaled}
        f, s, out = self.fee, self.slip, {}
        risk = {j: exit_loss(h, f, s) for j, h in held.items()}
        room = self.headroom(nav)
        for o in scaled:
            h = held.get(o.name)
            if h is not None and h.pending:
                continue                 # a mandatory exit supersedes netting
            loss = (entry_loss(o.units, o.limit, o.distance, f, s) if h is None else
                    roll_loss(o.units, h, o.limit, o.distance, f, s))
            total = sum(risk.values())-risk.get(o.name, 0)+loss
            if total <= room:
                out[o.name], risk[o.name] = o, loss
        if out and self.state == READY:  # RP4: consumed when the first order is frozen
            self.started, self.restart_nav = step, self.last
            self.restarts += 1
            self.move(TRIAL, "RESTART")
        elif orders and not out and self.state == TRIAL and not held and not self.unresolved:
            self.stop("TRIAL_STALLED")   # RP12
        if self.state == TRIAL:
            # Never below a limit, so any overshoot in a trial is also a gap breach.
            self.planned_low = max(self.last-sum(risk.values()), self.floor,
                                   self.restart_nav-self.limit)
        return out
