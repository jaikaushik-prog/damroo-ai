"""Constructed clocks, moves and validity masks only. No historical files."""
from io import BytesIO
from math import log, log1p
from types import SimpleNamespace
import unittest

from c1b.coverage import intervals
from c1b.custody import BoundaryError, guarded, HEADER
from c1b.observe import FULL
from .clock import DAYS, REG, SIGNALS, check_clock, start
from .engine import Row, rolling, qualifies
from .events import Event, SlotBook, excursion, overlap, shock, threshold
from .support import History, Slope, daily_reference, panel_reference, risk_witness, stock_day
from .summaries import joint, support


class MarketClockTests(unittest.TestCase):
    def test_freeze(self):
        check_clock()
        self.assertEqual(str(DAYS[min(SIGNALS)]), "2015-02-06")
        self.assertEqual(len(SIGNALS), 342)
        self.assertEqual(len(SIGNALS.intersection(REG)), 339)
        self.assertEqual(sum(i >= start(126) for i in SIGNALS.intersection(REG)), 266)

    def test_reject_sealed_sentinel_before_value_decode(self):
        fake = BytesIO(HEADER + b"\n2022-01-01 09:15:00+05:30,NEVER_PARSE\n")
        with self.assertRaises(BoundaryError):
            next(guarded(fake))

    def test_cutoff_counts_and_interpolation(self):
        self.assertIsNone(threshold([0] * 125))
        self.assertIsNone(threshold([0] * 99 + [None] * 27))
        self.assertEqual(threshold([0] * 100 + [None] * 26), -0.002)
        self.assertAlmostEqual(threshold([-0.02 + i * 0.0001 for i in range(100)]
                                         + [None]*26), -0.02 + 4.95*0.0001)

    def test_prior_slots_only(self):
        book = SlotBook()
        for _ in range(126):
            self.assertEqual(book.advance([0.0]*75).state, "warmup")
        self.assertEqual(book.advance([-0.002] + [0.0]*74), Event("complete", 0, 3, 9))
        self.assertEqual(book.counts[-1]["threshold"], 1)
        self.assertEqual(len(book.past[-1]), 126)

    def test_earlier_unknown_cutoff_floor_audit(self):
        book = SlotBook()
        for _ in range(126):
            book.advance([None] + [0.0]*74)
        self.assertEqual(book.advance([0.0]*3 + [-0.01] + [0.0]*71).start, 3)
        self.assertEqual(book.counts[1]["earlier_unknown"], 1)
        self.assertEqual(book.advance([-0.003] + [0.0]*74).state, "ambiguous_cutoff")
        self.assertEqual(book.counts[1]["earlier_unknown"], 1)

    def test_ambiguous_earlier_shock(self):
        self.assertEqual(shock([None, -0.01], [-0.002]*2, [0.0]*75).state, "ambiguous_path")
        self.assertEqual(shock([-0.003, -0.01], [None, -0.002], [0.0]*75).state,
                         "ambiguous_cutoff")
        self.assertEqual(shock([0.0, -0.01], [None, -0.002], [0.0]*75).start, 3)

    def test_no_substitution_or_truncated_followup(self):
        event = shock([-0.01, -0.02], [-0.002]*2, [0.0]*4 + [None] + [0.0]*70)
        self.assertEqual(event.state, "missing_followup")
        self.assertFalse(event.observable(FULL))
        self.assertEqual(shock([0.0]*22 + [-0.002], [-0.002]*23, [0.0]*75),
                         Event("complete", 66, 69, 75))

    def test_missing_interior_bar_and_predecessor(self):
        event = Event("complete", 3, 6, 12)
        masks = [FULL ^ (1 << (4+j % 7)) for j in range(41)] + [FULL]*59
        self.assertTrue(all(stock_day(p) for p in masks))
        self.assertEqual(sum(event.observable(intervals(p)) for p in masks), 59)
        self.assertFalse(event.observable(intervals(FULL ^ 4)))
        self.assertTrue(event.observable(intervals(FULL ^ 2)))
        self.assertFalse(stock_day(FULL ^ (1 << 74)))
        self.assertTrue(event.observable(intervals(FULL ^ (1 << 74))))

    def test_first_high_latest_tie_and_overshoot(self):
        event = excursion([0.002, 0.0, -0.0041, -0.002, 0.0063, -0.01, 0.012])
        self.assertEqual(event, Event("complete", 2, 3, 5))
        self.assertTrue(event.observable(intervals(FULL)))
        self.assertFalse(event.observable(intervals(FULL ^ 2)))

    def test_recovery_classification(self):
        self.assertEqual(excursion([-0.005, 0.003]).state, "incomplete")
        self.assertEqual(excursion([0.004]).state, "no_decline")
        self.assertEqual(excursion([None, -0.006, 0.007]).state, "gap_before_trigger")
        self.assertEqual(excursion([-0.006, None, 0.007]).state, "gap_after_trigger")
        self.assertTrue(excursion([-0.006, 0.007, None]).complete)
        self.assertEqual(excursion([-0.004]).state, "incomplete")

    def test_log_thresholds(self):
        prices = [100.50, 100.10, 100.09, 100.44, 100.45]
        moves = [log(y/x) for x, y in zip(prices, prices[1:])]
        self.assertEqual(excursion(moves), Event("complete", 0, 2, 4))

    def test_shared_intervals(self):
        a = Event("complete", 0, 3, 9)
        self.assertEqual(overlap(a, Event("complete", 8, 9, 12)), 1)
        self.assertEqual(overlap(a, Event("complete", 9, 10, 12)), 0)
        self.assertEqual(overlap(a, Event("incomplete", 2, 4)), 0)


class SupportTests(unittest.TestCase):
    def test_daily_removal_at_floor(self):
        members = set(range(100))
        common, pairs = daily_reference(members, [0.01]*90 + [None]*10 + [0.02])
        self.assertTrue(common)
        self.assertIsNone(pairs[0])
        self.assertAlmostEqual(pairs[100][0], log1p(0.01))
        self.assertIsNotNone(daily_reference(members, [0.01]*91 + [None]*9)[1][0])
        self.assertFalse(daily_reference(set(range(59)), [0.01]*59)[0])

    def test_interval_removal_and_causality(self):
        data = [SimpleNamespace(prices=[100.0]*76) for _ in range(100)]
        masks = [FULL]*90 + [FULL ^ 1]*10
        ref = panel_reference(data, set(range(100)), masks, 0)
        self.assertEqual(ref[1], FULL)
        self.assertEqual(ref[2], FULL ^ 1)
        for j in range(11):
            masks[j] ^= 1 << 74
        after = panel_reference(data, set(range(100)), masks, 0)
        self.assertEqual(ref[0][:-1], after[0][:-1])
        self.assertIsNone(after[0][-1])

    def test_paired_slope_and_expiry(self):
        slope = Slope()
        for i in range(126):
            slope.add((i / 10000, 0.003 + 2*i / 10000) if i < 110 else None)
            if i < 125:
                self.assertIsNone(slope.prior())
        self.assertAlmostEqual(slope.prior(), 2)
        slope.add(None)
        self.assertIsNone(slope.prior())

    def test_constant_reference_not_a_beta(self):
        slope = Slope()
        for _ in range(126):
            slope.add((0.01, 0.02))
        self.assertIsNone(slope.prior())

    def test_positive_risk_and_history(self):
        ref = ([0.0]*75, FULL, FULL, [0]*75, [60]*75)
        self.assertFalse(risk_witness([100.0]*76, 0, FULL, 1, True, ref))
        self.assertTrue(risk_witness([100.0]*75 + [101.0], 0, FULL, 1, False, ref))
        h = History()
        for j in range(60):
            h.advance_regular(True, True, True, j == 0)
        self.assertTrue(h.has_scale())
        h.advance_regular(True, True, True, False)
        self.assertFalse(h.has_scale())

    def test_one_missing_live_close(self):
        h = History()
        for i in range(300):
            price = i != 200
            pair = price and bool(h.streak)
            h.live(price, pair, None, None)
            if i in (200, 201):
                self.assertFalse(h.stock & 1)
            if i == 202:
                self.assertEqual(h.stock.bit_count(), 58)
            if i == 250:
                self.assertEqual(h.streak, 50)
            if i == 260:
                self.assertEqual(h.stock.bit_count(), 59)
            if i == 261:
                self.assertEqual(h.stock.bit_count(), 60)

    def test_prior_pool_and_reset(self):
        h = History()
        for i in range(60):
            h.advance_regular(i < 54, True, True, True)
        h.streak = 1
        self.assertTrue(h.member())
        for _ in range(20):
            h.begin(False)
            h.live(False, False, None, None)
        self.assertTrue(h.begin(True))
        self.assertFalse(h.member())
        self.assertFalse(h.has_scale())

    def test_rolling_expiry_and_reset(self):
        rows = [Row(i, 3) for i in range(REG[126]+1)]
        for i in REG[:12]:
            rows[i].valid3 = 3
        for i in REG[:8]:
            rows[i].valid4 = 3
        rows[REG[124]].reset = 2
        rolling(rows, 2, 126)
        self.assertEqual(rows[REG[125]].rolling[126], (1, 1))
        self.assertEqual(rows[REG[126]].rolling[126], (0, 0))
        rolling(rows, 2, 252)
        self.assertEqual(rows[REG[126]].rolling[252], (0, 0))

    def test_shared_not_marginal(self):
        a = (1 << 60) - 1
        r = Row(start(126), (1 << 100)-1)
        r.rolling[126] = (a, a << 40)
        self.assertEqual(joint(r, 126)[:3], [True, True, False])
        r.stages[58]["intra"] = a
        r.rv = r.daily = True
        self.assertEqual(support(r, 58)[4:], (True, False, True, False, False))

    def test_exact_primary_cutoff(self):
        dates = [i for i in REG if i >= start(126)][:5]
        rows = [Row(i, 0) for i in dates]
        for j, r in enumerate(rows):
            a = (1 << 60) - 1 if j < 4 else 0
            r.rolling[126] = (a, a)
        self.assertTrue(qualifies(rows, 126))
        rows[0].rolling[126] = (0, 0)
        self.assertFalse(qualifies(rows, 126))
