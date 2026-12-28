"""Shared clock and portfolio mechanics for the adapter and development parity."""
from bisect import bisect_left
from dataclasses import dataclass
from functools import cached_property

from c1b.custody import require
from fortitude.c4a.contract import Session
from fortitude.c4a.ledger import BlockBook


@dataclass(frozen=True)
class Window:
    name: str
    lo: int
    sessions: tuple[Session, ...]

    def __post_init__(self):
        require(type(self.lo) is int and 0 < self.lo < self.stop)
        require(all(a.day < b.day for a, b in zip(self.sessions, self.sessions[1:])))

    @property
    def stop(self):
        return len(self.sessions)

    @cached_property
    def signals(self):
        # R2 warm-up from the original live origin, never from the new cash date.
        reg = [i for i, clock in enumerate(self.sessions) if clock.regular]
        if len(reg) <= 60:
            return ()
        floor = bisect_left(reg, reg[60]+126) + 60 + 125
        if floor >= len(reg):
            return ()
        return tuple(i for i in range(max(self.lo-1, reg[floor]), self.stop) if i % 5 == 4)

    def owns(self, t):
        return self.lo <= t+1 and t+6 < self.stop


def development_clock():
    from fortitude.c3c.source import DAYS, EXPECTED, TRADE
    from r2.clock import check_clock
    check_clock()
    return tuple(Session(day, tuple(k for k in range(288) if mask >> k & 1), bool(trade))
                 for day, mask, trade in zip(DAYS, EXPECTED, TRADE, strict=True))


class Portfolio(BlockBook):
    def sell(self, j, quantity, ref, reason):
        if reason != "trim":
            return super().sell(j, quantity, ref, reason)
        target = self.plan[j].target
        before = self.held[j].units
        require(0 < target < before and quantity == before-target and quantity < before)
        super().sell(j, quantity, ref, reason)
        # A3E-1. The instruction specifies the remainder exactly. Subtracting
        # a rounded difference twice can otherwise create a tiny buy or rejection.
        self.held[j].units = target

    def buy(self, j, order, ref, power):
        if j in self.held and self.held[j].units == order.target:
            self.c["roll_at_target"] += 1
            return power
        return super().buy(j, order, ref, power)

    def freeze(self, i, frame, choices, panel, nav):
        selected = self.c["selected"]
        super().freeze(i, frame, choices, panel, nav)
        if self.c["selected"] > selected and not self.plan:
            self.c["no_orders"] += 1

    def reconcile(self):
        c = self.c
        require(c["orders"] + c["pending_skip"] + c["no_atr"] == c["selected"])
        require(c["orders"] == sum(c[k] for k in (
            "buys", "roll_at_target", "forced_cancel", "over_limit", "missing_entry",
            "unfunded", "no_slot")))
        require(c["trim"] <= c["roll_at_target"] <= c["rolls"])
        require(len(self.block.signals) == sum(c[k] for k in REASONS))


REASONS = ("boundary", "no_panel", "MISSING_CURRENT_MARKET", "INSUFFICIENT_HISTORY",
           "DISCRETIONARY_BLOCK", "no_target", "halt_skip", "stale_skip",
           "no_orders", "ordered_cohorts")
