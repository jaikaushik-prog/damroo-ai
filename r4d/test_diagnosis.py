"""Invented data only. Neither production files nor a development archive is opened."""
from collections import Counter
import unittest

from r3b.factors import FIRST
from r4c.ledger import Checked
from tests.test_c3c import GOOD, T, bars, series
from .attribution import action_counts, breakdown, concentration, gross_net
from .selection import cohort, measure, pooled
from .trace import Trace


def tape(roll, future=101):
    s = series(100., 2.)
    s.atr[T+5] = roll
    for k in range(1, 12):
        bars(s, T+k, 100 if k <= 5 else (101 if k == 6 else future))
    return s


def replay(s):
    frames = {T: GOOD, T+5: GOOD}
    picks = {i: {"WG": (0,)} for i in frames}
    control = Checked("WG", "ATR", "09:20", 20, 0).run([s], frames, picks)
    traced = Trace((T+4, T+6, T+11)).run([s], frames, picks)
    return traced.finish(control.result())


class Ledger(unittest.TestCase):
    def test_trim_transfer_conserves_value_without_extra_charges(self):
        t = replay(tape(4.))
        m = t["flow"]
        transfer = [r for r in m if r[3].startswith("carry")]
        self.assertEqual([r[3] for r in transfer], ["carry_out", "carry_in"])
        self.assertEqual([r[1] for r in transfer], [T, T+5])
        self.assertAlmostEqual(sum(r[4] for r in transfer), 0)
        self.assertEqual(sum(r[5] for r in transfer), 0)
        self.assertEqual([r[1] for r in m if r[3] == "trim"], [T])
        net, gross, fees, *_ = gross_net(m, t["marks"], FIRST-1, T+11)
        self.assertAlmostEqual(gross[T+5, 0], 0)
        self.assertAlmostEqual(net[T+5, 0], -fees[T+5, 0])

    def test_top_up_transfer_and_cut(self):
        s = tape(1., 102)
        s.atr[T] = 4.
        t = replay(s)
        self.assertEqual([r[1] for r in t["flow"] if r[3] == "buy"], [T, T+5])
        def value(i, j):
            return sum(gross_net(t["flow"], t["marks"], i, j)[0].values())
        self.assertAlmostEqual(value(FIRST-1, T+11), value(FIRST-1, T+6)+value(T+6, T+11))

    def test_missing_roll_defers_old_exit(self):
        s = tape(1.)
        del s.bars[T+6]
        t = replay(s)
        self.assertEqual(t["entered"], [T])
        self.assertEqual([r[3] for r in t["flow"]], ["buy", "scheduled"])
        self.assertEqual(t["flow"][-1][:2], [T+7, T])

    def test_future_mutation_preserves_old_marks(self):
        a, b = replay(tape(4., 103)), replay(tape(4., 97))
        self.assertNotEqual(a["flow"], b["flow"])
        self.assertEqual(a["marks"][str(T+6)], b["marks"][str(T+6)])
        early = lambda t: [r for r in t["flow"] if r[0] <= T+6]
        self.assertEqual(early(a), early(b))

    def test_missing_trade_cannot_create_an_entry(self):
        s = tape(2.)
        del s.bars[T+1]
        t = replay(s)
        self.assertEqual(t["entered"], [T+5])
        self.assertFalse(action_counts(t, T-1, T+6, {T}))


class Support(unittest.TestCase):
    def test_paired_and_unmatched_differences(self):
        ans = pooled([1, 4, None], [None, 3, 9])
        self.assertEqual(ans[:3], [2, 2, 1])
        self.assertEqual(ans[-4:], ["-3.50", "1.00", "-1.50", "-3.00"])

    def test_missing_four_arm_observation(self):
        r = {"58": {"admit": True, "09:20": dict(WG=[1]*3, F=[0]*3, B=[1]*3, M=None)}}
        self.assertIsNone(measure(r, "58", "Net lift"))
        r["58"]["09:20"]["M"] = [1]*3
        self.assertEqual(measure(r, "58", "Net lift"), 1)

    def test_previously_eligible_changes(self):
        f = dict(i=T, gate="ADMIT", stocks=[[i, 60] for i in range(60)] + [[60, 58]])
        f["policies"] = {q: dict(mask=list(range(n)), short=list(range(n//3)) + [n-1])
                         for q, n in (("60", 60), ("58", 61))}
        plans = {"60": {T: {"WG": (0, 1, 2)}}, "58": {T: {"WG": (0, 3, 60)}}}
        r = cohort(f, plans)
        self.assertEqual((r["switched"], r["new"]), (2, 1))
        self.assertEqual(r["counts"], Counter({60: 2, 58: 1}))
        self.assertEqual(breakdown(plans, (T, 0)), "Shared on switches")
        self.assertEqual(breakdown(plans, (T, 60)), "Distinct on switches")

    def test_loss_pool_nets_repeated_security_first(self):
        changes = {(1, 1): -6., (2, 1): 4., (2, 2): -3., (2, 3): 1.}
        self.assertEqual(concentration(changes, 1), [3, 2, "-4.000", "5.000", "60.00", "-1.000", "NA", "NA"])
        self.assertEqual(concentration(changes, 0)[1], 1)

    def test_counterfactual_not_inferred_when_no_losses(self):
        self.assertEqual(concentration({(1, 2): 1.}, 0)[-4:], ["NA"]*4)
