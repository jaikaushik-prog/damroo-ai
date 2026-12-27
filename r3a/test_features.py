"""Synthetic checks for the two clocks and the shared cross-section."""
from fractions import Fraction as F
from math import log, sqrt
import unittest

from .features import (Day, cross_section, evidence_at, log_rv, realized_variance,
                       sample_dispersion, simple_history)
from .policy import ABSTAIN, ADMIT, BLOCK, MISSING, decide


def members(n=60, length=50):
    return {i: [100] * length for i in range(n)}


class Features(unittest.TestCase):
    def test_rv_grid_and_real_zero(self):
        grid = [0] * 75
        self.assertEqual(realized_variance(grid), 0)
        self.assertEqual(log_rv(0), log(1e-12))
        self.assertEqual(log_rv("1e-15"), log(1e-12))
        self.assertIsNone(log_rv(None))
        self.assertIsNone(log_rv(-1))
        grid[0], grid[-1] = "0.03", "-0.04"
        self.assertEqual(realized_variance(grid), F(1, 400))
        self.assertEqual(log_rv(realized_variance(grid)), log(0.0025))

    def test_missing_grid_not_zero(self):
        for grid in [None, [], [0]*74, [0]*76, [0]*74 + [float("nan")],
                     [0]*74 + [True], [0]*74 + ["Infinity"], [0]*34 + [None] + [0]*40]:
            self.assertIsNone(realized_variance(grid))
        self.assertIsNone(Day(False, [0]*75, True).grid_rv())

    def test_common_mask_excludes_large_move_with_interior_gap(self):
        data = members(61)
        data[0][-1] = 200
        data[1][9] = None
        data[1][-1] = 10000
        sample = cross_section(data)
        self.assertEqual(sample.used, 60)
        self.assertEqual(sample.share, F(60, 61))
        self.assertEqual(sample.breadth, F(1, 60))
        self.assertAlmostEqual(sample.dispersion, log(2) / sqrt(60))
        self.assertEqual(sample_dispersion([1, 2, 3]), 1)
        self.assertIsNone(sample_dispersion([1, None, 3]))
        self.assertIsNone(sample_dispersion([1]))

    def test_minimum_and_ties(self):
        for n, length in [(59, 50), (60, 49), (61, 0), (0, 0)]:
            sample = cross_section(members(n, length))
            self.assertIsNone(sample.dispersion)
            self.assertIsNone(sample.breadth)
        data = members()
        self.assertEqual(cross_section(data).breadth, 0)
        self.assertEqual(cross_section(data).dispersion, 0)
        data[0][0] = 0
        self.assertEqual(cross_section(data).used, 59)
        data[0].pop()
        with self.assertRaises(ValueError):
            cross_section(data)

    def test_lookback_is_fixed(self):
        prior = [99] * 200 + [None] * 27 + [1] * 99
        self.assertIsNone(simple_history(prior).threshold)
        self.assertEqual(simple_history(prior).valid, 99)
        self.assertIsNone(simple_history([1]*125).threshold)
        self.assertEqual(simple_history([1]*26 + [0]*100).threshold, 1)
        self.assertEqual(simple_history([-1, "nan"] + [0]*124).valid, 124)
        self.assertEqual(simple_history([0]*126).threshold, 0)

    def test_all_simple_history_counts(self):
        for n in range(99, 127):
            prior = list(reversed(range(n))) + [None] * (126 - n)
            # On the integer grid, linear interpolation equals its own index.
            h = simple_history([10000] + prior)
            self.assertEqual(h.valid, n)
            self.assertEqual(h.threshold, None if n < 100 else F(4 * (n - 1), 5))

    def test_current_evidence_has_priority(self):
        history = simple_history([0] * 126)
        for day, data in [(Day(True, [0]*75, False), members()),
                          (Day(True, [0]*74, True), members()),
                          (Day(True, [0]*75, True), members(59))]:
            market = day.market(data)
            self.assertIsNone(market.vector)
            gates = decide(market, history)
            self.assertFalse(gates.market_available)
            self.assertEqual(gates.ungated.missing_reason, MISSING)
            self.assertEqual(gates.simple.decision, ABSTAIN)

    def test_regular_holes_and_special_clock(self):
        flat = Day(True, [0]*75, False)  # RV history does not require daily X.
        outage = Day(True, None, False)
        special = Day(False, None, True)
        today = Day(True, [0.01]*75, True)
        days = [flat]*100 + [outage]*26 + [special, today]
        data = members(60, len(days))
        now, history = evidence_at(days, data, len(days) - 1)
        self.assertEqual((history.slots, history.valid, history.threshold), (126, 100, 0))
        self.assertEqual(decide(now, history).simple.decision, BLOCK)
        days[-2] = outage
        now, history = evidence_at(days, data, len(days) - 1)
        self.assertEqual(history.valid, 99)
        self.assertEqual(decide(now, history).simple.decision, ABSTAIN)

    def test_current_never_in_threshold_and_future_mutation(self):
        flat = Day(True, [0]*75, True)
        high = Day(True, [0.1]*75, True)
        days = [high]*25 + [flat]*101 + [high, flat]
        data = members(60, len(days))
        before = evidence_at(days, data, 126)
        self.assertEqual(before[1].threshold, 0)
        self.assertEqual(decide(*before).simple.decision, BLOCK)
        days[-1] = Day(True, None, False)
        for row in data.values():
            row[-1] = None
        self.assertEqual(evidence_at(days, data, 126), before)
        self.assertEqual(decide(*evidence_at(days, data, 126)), decide(*before))
        # A change at the decision close itself must remain visible.
        for row in list(data.values())[:24]:
            row[126] = 101
        market, history = evidence_at(days, data, 126)
        self.assertEqual(market.sample.breadth, F(2, 5))
        self.assertEqual(decide(market, history).simple.decision, ADMIT)
