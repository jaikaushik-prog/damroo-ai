"""Synthetic fixtures only. No call to the development loader or trace reader."""
from fractions import Fraction
from types import SimpleNamespace
import unittest

from c1b.custody import BoundaryError
from c1b.observe import FIRST
from fortitude.c3c.choices import admitted
from fortitude.c3c.report import CALENDAR, ENDPOINTS
from r2.clock import DAYS
from tests.test_c3c import bars, series, GOOD, T
from .formation import order, expected, check_paths
from .ledger import Checked, GRID
from .report import blocks, distribution, endpoints, influence, split
from .selection import ARMS, changes, endpoint


class Ranking(unittest.TestCase):
    def test_weight_change_and_stable_key(self):
        scores = {i: (0, i, i, -i, -i) for i in reversed(range(13))}
        self.assertEqual(order(scores, scores, (1, 1, 1, 1)), tuple(range(10)))
        self.assertEqual(order(scores, scores, (2, 2, 1, 1)), tuple(range(12, 2, -1)))

    def test_local_average_rank_equivalence(self):
        scores = {j: (0, j % 4, -j % 3, 1, j % 7) for j in range(41)}
        short = list(range(5, 33, 2))
        def exact(j):
            result = Fraction()
            for k, w in enumerate((2, 2, 1, 1), 1):
                vals = [scores[i][k] for i in short]
                rank = sum((v < scores[j][k]) for v in vals)
                ties = vals.count(scores[j][k])-1
                result += Fraction(w*(2*rank+ties), 12*(len(short)-1))
            return -result, j
        self.assertEqual(order(scores, short, (2, 2, 1, 1)), tuple(sorted(short, key=exact)[:10]))
        self.assertEqual(order(scores, [1], (2, 2, 1, 1)), (1,))
        self.assertEqual(order(scores, [], (2, 2, 1, 1)), ())

    def test_gate_and_grid(self):
        self.assertEqual(len(set(GRID)), 12)
        for gate in ("ADMIT", "MISSING_CURRENT_MARKET", "DISCRETIONARY_BLOCK", "INSUFFICIENT_HISTORY"):
            self.assertEqual(admitted("WG", gate), admitted("F", gate))


class Coverage(unittest.TestCase):
    def test_late_exit_and_no_backfill(self):
        flag = 1 << FIRST
        masks = {DAYS[T+k]: SimpleNamespace(positive=flag) for k in (1, 4, 6, 8, 9)}
        plan = expected(masks, {T})
        self.assertEqual(set(plan), {T+1, T+4, T+6, T+8})
        s = series()
        del s.atr[T+5]
        for i in plan:
            bars(s, i, 100)
        self.assertEqual(check_paths(s, {T}, plan), 3)
        del s.bars[T+8]
        with self.assertRaises(BoundaryError):
            check_paths(s, {T}, plan)

    def test_no_imagined_trade(self):
        s = series()
        bars(s, T+1, 100, 103)
        self.assertIsNone(endpoint([s], T, (0,), FIRST))
        bars(s, T+6, 110, 120)
        raw, limited, net, stress = endpoint([s], T, (0,), FIRST)
        self.assertAlmostEqual(raw, 100)
        self.assertEqual(raw, limited)
        self.assertAlmostEqual(net, 1000*(1.1*.998/1.002-1))
        self.assertLess(stress, net)
        self.assertEqual(endpoint([s], T, (0,), FIRST+1)[1:], [0, 0, 0])
        s.resets.add(T+2)
        self.assertIsNone(endpoint([s], T, (0,), FIRST))

    def test_shared_missing_label(self):
        picks = dict(WG=(1, 2), F=(2, 1), B=(1, 3), M=(1, 4))
        row = changes(picks, {1: None, 2: 30, 3: -20, 4: None})
        self.assertEqual(row["changed"]["F"][-1], 0)
        self.assertEqual(row["changed"]["B"][-1], 5)
        self.assertIsNone(row["changed"]["M"][-1])
        self.assertFalse(row["same"])

    def test_all_four_or_missing(self):
        v = {a: [k] for k, a in enumerate(ARMS)}
        good = dict(admit=True, t=v)
        bad = dict(admit=True, t=dict(v, M=None))
        self.assertEqual(endpoints([good, {}, bad], "t", "F", 0), [-1, None, None])


class Orders(unittest.TestCase):
    @staticmethod
    def replay(atr, late=100):
        s = series(100., 1.)
        s.atr[T+5] = atr
        for k in range(1, 13):
            bars(s, T+k, late if k == 6 else 100.)
        plans = {i: {"WG": (0,)} for i in (T, T+5)}
        b = Checked("WG", "ATR", "09:20", 20, 0)
        return b.run([s], {T: GOOD, T+5: GOOD}, plans)

    def test_a3e1_double_count_fails_closed(self):
        with self.assertRaises(BoundaryError):
            self.replay(61.)

    def test_real_trim_has_one_outcome(self):
        b = self.replay(4.)
        self.assertEqual((b.c["trim"], b.c["buys"], b.result()["orders"]), (1, 1, 2))

    def test_missing_roll_not_bought(self):
        b = self.replay(4., None)
        self.assertEqual((b.c["missing_entry"], b.c["buys"], b.result()["orders"]), (1, 1, 2))

    def test_future_changes_leave_prefix(self):
        a, b = self.replay(4.), self.replay(4., 95)
        self.assertNotEqual(a.history, b.history)
        end = CALENDAR.index(DAYS[T+6])
        self.assertEqual(a.history[:end], b.history[:end])


class ReplayContract(unittest.TestCase):
    def test_verifier_gets_reusable_frame_records(self):
        from unittest.mock import patch
        from . import replay
        frames = {i: {"i": i} for i in range(267)}
        archive = SimpleNamespace(meta={}, read=lambda _: [])
        def audit(panel, records):
            self.assertEqual([r["i"] for r in records], list(frames))
            self.assertEqual(list(records), list(frames.values()))
            return dict(checked_stock_rows=73413, outages=18)
        with patch.multiple(replay, Archive=lambda: archive, progress=lambda _: None,
                            freeze=lambda: (frames, {}, [], []), load=lambda *_: ([], 0),
                            verify_order=audit, books=lambda *_: ({}, []),
                            choices=lambda *_: {}, save=lambda *_: None):
            replay.run()

    def test_partial_or_corrupted_baseline_rejected(self):
        from .ledger import verify
        args = [60, "09:20", 20, 0]
        base = dict(books=[[*args, "ATR", "F", 94]],
                    columns=["q", "clock", "fee", "slip", "method", "arm", "end_nav"],
                    monthly=[[-.06]], primary_nav={"0": [94]})
        data = dict(m={"end_nav": 94}, months=[-.06], nav=[94])
        verify(base, args, "F", data)
        for edits in (dict(m={"end_nav": 99}), dict(months=[None]), dict(nav=[95])):
            with self.assertRaises(BoundaryError):
                verify(base, args, "F", dict(data, **edits))


class Statistics(unittest.TestCase):
    def test_grid_preserves_holes(self):
        sample = blocks(266)
        self.assertEqual((len(sample), len(sample[0])), (2000, 266))
        self.assertTrue(all(y == x+1 for r in sample for x, y in zip(r[::4], r[1::4])))
        r = distribution([None, 4]*133)
        self.assertEqual((r[0], r[1], r[5]), (133, "4.00", "[4.00, 4.00]"))
        self.assertEqual(distribution([None]*266)[0], 0)

    def test_missing_trigger_mark_and_month(self):
        x = [100.]*len(CALENDAR)
        y = x.copy()
        k = list(ENDPOINTS.values())[1]
        x[k], x[-1] = 98, 105
        a = dict(nav=x, m=dict(halt=str(CALENDAR[k])))
        b = dict(nav=y, m=dict(halt=None))
        self.assertEqual(split(a, b), ["WG", "-2.00", "7.00"])
        self.assertEqual(influence(a, b)[0], 65)
        y[k] = None
        self.assertEqual(split(a, b), ["WG", "NA", "NA"])
        self.assertEqual(influence(a, b), [63] + ["NA"]*5)
