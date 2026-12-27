"""Fractional research ledger. A signal sees only today's closing state and archived picks."""
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal, localcontext

from c1b.custody import require
from c1b.observe import FIRST
from r2.clock import DAYS
from r3b.factors import FIRST as FLOOR
from .choices import admitted
from .source import TIMES, TRADE

ZERO = Decimal(0)
START = Decimal(100)
RISK = Decimal("0.005")
CAP = Decimal("0.10")


def dec(x):
    return Decimal(str(x))


@dataclass(frozen=True, slots=True)
class Order:
    target: Decimal
    limit: Decimal
    distance: Decimal
    budget: Decimal
    expiry: int


@dataclass(slots=True)
class Position:
    units: Decimal
    basis: Decimal       # pooled entry outlay, inclusive of fees
    budget: Decimal      # sum of unallocated entry risk budgets
    stop: Decimal
    mark: Decimal
    expiry: int
    pending: str = ""
    broken: bool = False
    stale: bool = False


def size(nav, close, atr, fee, method, expiry):
    limit = dec(close) * Decimal("1.02")
    distance = 2*dec(atr)
    target = CAP*nav/limit
    if method == "ATR":
        target = min(target, RISK*nav/(distance + 2*fee*limit))
    return Order(target, limit, distance, RISK*nav, expiry)


class Book:
    def __init__(self, arm, method, when, fee_bp, slip_bp):
        self.arm, self.method = arm, method
        self.passive = arm == "BH10"
        self.slot = {"09:20": FIRST, "09:25": FIRST+1}[when]
        self.fee, self.slip = Decimal(fee_bp)/10000, Decimal(slip_bp)/10000
        self.cash = self.peak = START
        self.fees = self.slippage = self.notional = self.realized = ZERO
        self.bought = self.sold = self.stop_shortfall = ZERO
        self.held, self.plan = {}, {}
        self.halt = None
        self.c = Counter()
        self.history = []

    def freeze(self, i, frame, choices, panel, nav):
        """Called after confirmation and halt check. No replacements or future quotes."""
        require(not self.plan)
        if i+6 >= len(DAYS):
            self.c["boundary"] += 1
            return
        if choices is None:
            self.c["no_panel"] += 1
            return
        if not admitted(self.arm, frame["gate"]):
            self.c[frame["gate"]] += 1
            return
        names = choices.get(self.arm, ())
        if not names:
            self.c["no_target"] += 1
            return
        if self.halt is not None or nav is None:
            self.c["halt_skip" if self.halt is not None else "stale_skip"] += 1
            return
        self.c["selected"] += len(names)
        for j in names:
            if j in self.held and self.held[j].pending:
                self.c["pending_skip"] += 1
                continue
            atr = panel[j].atr[i] if not self.passive else 0
            if atr is None:
                self.c["no_atr"] += 1
                continue
            o = size(nav, panel[j].close[i], atr, self.fee, self.method, i+6)
            if self.method == "EW" and not self.passive:
                self.c["planned_above_budget"] += int(
                    o.target*(o.distance+2*self.fee*o.limit) > o.budget)
            self.plan[j] = o
        self.c["ordered_cohorts"] += bool(self.plan)
        self.c["orders"] += len(self.plan)

    def sell(self, j, quantity, ref, reason):
        p = self.held[j]
        require(0 < quantity <= p.units and ref > 0 and not p.broken)
        gross = quantity*dec(ref)
        slip = gross*self.slip
        fee = (gross-slip)*self.fee
        amount = gross-slip-fee
        frac = quantity/p.units
        cost, budget = p.basis*frac, p.budget*frac
        pnl = amount-cost
        self.realized += pnl
        self.cash += amount
        self.sold += gross
        self.fees += fee
        self.slippage += slip
        self.notional += gross
        self.c["sells"] += 1
        self.c[reason] += 1
        self.c["wins"] += int(pnl > 0)
        self.c["loss_breaches"] += int(-pnl > budget)
        if reason == "stop":
            over = quantity*(p.stop-dec(ref)*(1-self.slip))
            self.stop_shortfall += max(ZERO, over)
            self.c["stop_overruns"] += int(over > 0)
        if quantity == p.units:
            del self.held[j]
        else:
            p.units -= quantity
            p.basis -= cost
            p.budget -= budget

    def buy(self, j, order, ref, power):
        p = self.held.get(j)
        require(ref > 0 and (p is None or not p.pending))
        qty = order.target-(p.units if p else ZERO)
        if qty <= 0:
            return power
        px = dec(ref)*(1+self.slip)
        gross = qty*dec(ref)
        slip = gross*self.slip
        fee = (gross+slip)*self.fee
        outlay = gross+slip+fee
        if px > order.limit:
            self.c["over_limit"] += 1
        elif not p and len(self.held) >= 10:
            self.c["no_slot"] += 1
        elif outlay > power:
            self.c["unfunded"] += 1
        else:
            self.cash -= outlay
            self.bought += gross
            self.fees += fee
            self.slippage += slip
            self.notional += gross
            self.c["buys"] += 1
            budget = order.budget*(qty/order.target)
            if p:
                p.units = order.target
                p.basis += outlay
                p.budget += budget
            else:
                self.held[j] = Position(qty, outlay, budget, px-order.distance,
                                        dec(ref), order.expiry)
            power -= outlay
        return power

    def monitor(self, j, i, series, slots):
        """No entries within this range. A newly observed low can only queue a sale."""
        p = self.held[j]
        if p.broken:
            return
        threshold = float(p.stop)
        row = series.bars.get(i)
        for k in slots:
            b = 2*(k-FIRST)
            if row is None or not row[b]:
                self.c["missing_held_bars"] += 1
                continue
            if p.pending:
                self.sell(j, p.units, row[b], p.pending)
                return
            if row[b+1] <= threshold and dec(row[b+1]) <= p.stop:
                p.pending = "stop"
                self.c["touches"] += 1

    def execute(self, i, panel):
        """Process pre-slot risk, existing obligations, sales, buys and later risk in order."""
        k = self.slot
        forced = set()
        regular_time = bool(TRADE[i] >> k & 1)
        for j, p in list(self.held.items()):
            if i in panel[j].resets:
                p.broken = True
            if not self.passive:
                if not TRADE[i]:
                    self.c["unresolved_clock_days_held"] += 1
                if k > FIRST and FIRST in TIMES[i]:
                    self.monitor(j, i, panel[j], (FIRST,))
                    if j not in self.held:
                        forced.add(j)
        power = self.cash
        rolled = set()
        if not self.passive:
            for j, p in list(self.held.items()):
                ref, low = panel[j].quote(i, k)
                due = i >= p.expiry
                order = self.plan.get(j)
                if p.broken or not ref:
                    self.c["missing_held_bars"] += regular_time
                    if not p.pending and (self.halt is not None or due):
                        p.pending = "halt_sale" if self.halt is not None else "scheduled"
                    if p.pending:
                        self.c["blocked_exit_days"] += 1
                    continue
                if p.pending or self.halt is not None or (due and not order):
                    reason = p.pending or ("halt_sale" if self.halt is not None else "scheduled")
                    self.sell(j, p.units, ref, reason)
                    forced.add(j)
                elif dec(low) <= p.stop:
                    p.pending = "stop"
                    self.c["touches"] += 1
                    forced.add(j)
                elif order:
                    require(due)
                    rolled.add(j)
                    if p.units > order.target:
                        self.sell(j, p.units-order.target, ref, "trim")
                    p.expiry = order.expiry
                    p.stop = dec(ref)-order.distance
                    self.c["rolls"] += 1
        filled = self.c["buys"]
        for j, order in self.plan.items():
            ref, _ = panel[j].quote(i, k)
            if j in forced or (j in self.held and self.held[j].broken):
                self.c["forced_cancel"] += 1
            elif not ref:
                self.c["missing_entry"] += 1
            else:
                require(j not in self.held or j in rolled)
                power = self.buy(j, order, ref, power)
        self.c["invested_cohorts"] += bool(rolled or self.c["buys"] > filled)
        self.plan.clear()
        if not self.passive:
            later = [slot for slot in TIMES[i] if slot > k]
            for j in list(self.held):
                self.monitor(j, i, panel[j], later)
        require(power >= 0 and self.cash >= 0 and len(self.held) <= 10)

    def close(self, i, panel):
        stale = 0
        for j, p in self.held.items():
            require(p.units > 0)
            p.stale = p.broken or not panel[j].close[i]
            if p.stale:
                stale += 1
            else:
                p.mark = dec(panel[j].close[i])
        invested = sum((p.units*p.mark for p in self.held.values()), ZERO)
        nav = self.cash + invested
        cost = sum((p.basis for p in self.held.values()), ZERO)
        # Decimal precision only affects these redundant summation checks.
        require(abs(nav-(START+self.realized+invested-cost)) < Decimal("1e-18"))
        require(abs(self.cash-(START+self.sold-self.bought-self.fees-self.slippage))
                < Decimal("1e-18"))
        require(nav > 0)
        self.c["stale_marks"] += stale
        if stale:
            self.history.append((None, None, None))
            return None
        self.peak = max(nav, self.peak)
        if not self.passive and self.halt is None and nav*100 <= self.peak*92:
            self.halt = i
            self.plan.clear()
        self.history.append((nav, float(invested/nav), float(nav/self.peak-1)))
        return nav

    def run(self, panel, frames, policies):
        with localcontext() as ctx:
            ctx.prec = 36
            for i in range(FLOOR, len(DAYS)):
                if self.held or self.plan:
                    self.execute(i, panel)
                nav = self.close(i, panel)
                if i in frames:
                    self.freeze(i, frames[i], policies.get(i), panel, nav)
        require(not self.plan)
        return self
