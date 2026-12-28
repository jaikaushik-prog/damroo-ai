"""A4A: bounded drawdown recovery. A pure state machine, with no market access.

Experimental. Nothing in production imports this file. It holds the portfolio
halt and restart decision only. Stops, fees, limits, gates, funding and fills
stay in the ledger that calls it. Readings of ambiguous points are numbered
RP1-RP12 and explained in A4A-recovery.md.

Call order on each live step, after that step's executions:
    close(step, nav or None, holdings, unresolved)
    if a signal is due and the original rules allow orders:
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
RECOVERED = "RECOVERED"          # preserved peak regained, normal size
STOPPING = "STOPPING"            # permanent stop, exits outstanding
HALTED = "HALTED"                # permanent stop, flat

SELLING = (LIQUIDATING, STOPPING)
NO_ENTRY = (LIQUIDATING, COOLDOWN, STOPPING, HALTED)
TERMINAL = (STOPPING, HALTED)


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
        self.trigger = self.flat = self.started = self.stopped = None
        self.used = Fr(0)                # every negative confirmed change since the restart
        self.lowest = policy.start       # lowest confirmed NAV
        self.restarts = 0
        self.from_trial = False
        self.reasons = ()
        self.events = []
        self.step = None

    # ---- limits
    @property
    def floor(self):
        return (1-self.p.hard)*self.peak

    @property
    def remaining(self):
        return max(Fr(0), self.p.allowance*self.p.start-self.used)

    def headroom(self, nav):
        """New planned risk may not exceed either remaining limit (RP8)."""
        return max(Fr(0), min(self.remaining, exact(nav)-self.floor))

    @property
    def overshoot(self):
        """Realized excess beyond each boundary. Never clipped, never hidden."""
        return dict(allowance=max(Fr(0), self.used-self.p.allowance*self.p.start),
                    floor=max(Fr(0), self.floor-self.lowest))

    @property
    def size(self):
        if self.state in NO_ENTRY:
            return Fr(0)
        return self.p.size if self.state in (READY, TRIAL) else Fr(1)

    # ---- transitions
    def move(self, state, *reasons):
        self.events.append(Event(self.step, self.state, state, reasons))
        self.state = state

    def close(self, step, nav, holdings, unresolved=0):
        """One completed live step. `nav` is None when any holding lacks a confirmed mark."""
        if self.step is not None and step != self.step+1:
            raise ValueError("supply every live step once, including outages")
        if nav is None and not holdings:
            raise ValueError("cash alone is always confirmed")
        self.step = step
        if nav is None:                  # RP6: no debit, trigger, recovery or flat status
            return self.state
        nav = exact(nav)
        change, self.last = nav-self.last, nav
        old_peak, self.peak = self.peak, max(self.peak, nav)
        self.lowest = min(self.lowest, nav)
        if self.state == TRIAL or (self.state == STOPPING and self.from_trial):
            self.used += max(Fr(0), -change)

        if self.state not in TERMINAL:
            why = []
            if nav <= self.floor:
                why.append("HARD_DRAWDOWN")
            if self.state == TRIAL and not self.remaining:
                why.append("ALLOWANCE_EXHAUSTED")
            if self.state == RECOVERED and nav <= (1-self.p.soft)*self.peak:
                why.append("SECOND_SOFT_TRIGGER")
            if why:                      # RP7: every permanent reason outranks a restart
                self.stopped, self.reasons = step, tuple(why)
                self.from_trial = self.state == TRIAL
                self.move(STOPPING, *why)
            elif self.state == TRIAL and nav >= old_peak:
                self.move(RECOVERED, "PEAK_REGAINED")
            elif self.state == NORMAL and nav <= (1-self.p.soft)*self.peak:
                self.trigger = step
                self.move(LIQUIDATING, "SOFT_TRIGGER")

        flat = not holdings and not unresolved
        if self.state == STOPPING and flat:
            self.move(HALTED, "FLAT")
        if self.state == LIQUIDATING and flat:
            self.flat = step
            self.move(COOLDOWN, "FLAT")
        if self.state == COOLDOWN and step-self.flat >= self.p.cooldown:
            self.move(READY, "COOLDOWN_COMPLETE")
        return self.state

    def admit(self, step, nav, orders, held):
        """Scale and risk-check instructions already allowed by the original rules.

        `held` maps names to Holding. Orders stay in priority order and are kept whole or
        dropped, as in C3C funding. Returns {name: Order} at the permitted size.
        """
        if step != self.step or nav is None or exact(nav) != self.last:
            raise ValueError("admit only on the confirmed close just processed")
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
            self.started, self.restarts = step, self.restarts+1
            self.move(TRIAL, "RESTART")
        return out
