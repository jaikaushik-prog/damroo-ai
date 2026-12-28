"""Calendar-bound hooks from 51b166a. All monetary operations stay in C3C."""
from decimal import localcontext

from c1b.custody import require
from c1b.observe import FIRST
from fortitude.c3c.choices import admitted
from fortitude.c3c.engine import Book, START, dec, size


class BlockBook(Book):
    """Use the assigned clock instead of C3C module globals. No global patching."""

    def __init__(self, block, arm, method, when, fee_bp, slip_bp):
        super().__init__(arm, method, when, fee_bp, slip_bp)
        self.block = block

    def freeze(self, i, frame, choices, panel, nav):
        """Called after confirmation and halt check. No replacements or future quotes."""
        require(not self.plan)
        if not self.block.owns(i):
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

    def execute(self, i, panel):
        """Process pre-slot risk, existing obligations, sales, buys and later risk in order."""
        require(self.block.lo <= i < self.block.stop)
        slots = self.block.sessions[i].trading
        k = self.slot
        forced = set()
        regular_time = k in slots
        for j, p in list(self.held.items()):
            if i in panel[j].resets:
                p.broken = True
            if not self.passive:
                if not slots:
                    self.c["unresolved_clock_days_held"] += 1
                if k > FIRST and FIRST in slots:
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
            later = [slot for slot in slots if slot > k]
            for j in list(self.held):
                self.monitor(j, i, panel[j], later)
        require(power >= 0 and self.cash >= 0 and len(self.held) <= 10)

    def run(self, panel, frames, policies):
        """One new book per block. Only a signal can precede the first cash day."""
        require(not self.history and not self.plan and not self.held)
        require(set(frames) == set(self.block.signals) and policies.keys() <= frames.keys())
        require(self.cash == self.peak == START and self.halt is None)
        with localcontext() as ctx:
            ctx.prec = 36
            previous = self.block.lo - 1
            if previous in frames:
                self.freeze(previous, frames[previous], policies.get(previous), panel, START)
            for i in range(self.block.lo, self.block.stop):
                if self.held or self.plan:
                    self.execute(i, panel)
                nav = self.close(i, panel)
                if i in frames:
                    self.freeze(i, frames[i], policies.get(i), panel, nav)
        require(not self.plan and len(self.history) == self.block.stop-self.block.lo)
        return self
