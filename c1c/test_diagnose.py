"""Synthetic C1C tests. No archive, data vendor or local vault access."""
from collections import Counter
from datetime import date, timedelta
from io import BytesIO
import unittest

from c1b.custody import BoundaryError, HEADER, START
from c1b.observe import NORMAL, Obs
from c1c.diagnose import EPOCH, date_prefixes, market_obstructions, verify_cycle, windows


class DateTests(unittest.TestCase):
    def test_prefix_only(self):
        rows = [HEADER, b"2016-01-04 09:15:00+05:30,ignored",
                b"2016-01-04 09:20:00+05:30,ignored"]
        self.assertEqual(date_prefixes(BytesIO(b"\n".join(rows))), {date(2016, 1, 4)})
        rows.append(b"2015-02-01 09:15:00+05:30,ignored")
        with self.assertRaises(BoundaryError):
            date_prefixes(BytesIO(b"\n".join(rows)))

    def test_half_open_stride(self):
        # A hypothetical boundary bug, independent of the exchange calendar.
        start = date(2015, 4, 12)
        end = start + timedelta(days=100)
        self.assertEqual(end, date(2015, 7, 21))
        self.assertEqual((end - EPOCH).days + 1, 202)
        first = set(range(100))
        self.assertEqual(set(range(200)) - (first | set(range(101, 201))), {100})
        self.assertEqual(first | set(range(100, 200)), set(range(200)))

    def test_both_false_positives_and_outlier(self):
        days = [date(2015, 7, 21), date(2015, 10, 30), date(2016, 1, 1)]
        evidence = verify_cycle(days, {days[0]}, Counter())
        self.assertEqual(evidence["observed_on_cycle"], ["2015-07-21"])
        self.assertEqual(evidence["off_cycle_missing"], ["2016-01-01"])
        self.assertEqual(evidence["missing_on_cycle"], 1)


class WindowTests(unittest.TestCase):
    def setUp(self):
        # Consecutive synthetic steps, independent of holiday and weekend conventions.
        self.days = [START + timedelta(days=i) for i in range(440)]
        self.ends = dict.fromkeys(self.days, (NORMAL & -NORMAL, 1 << (NORMAL.bit_length() - 1)))
        self.clean = Obs(NORMAL, NORMAL, NORMAL)

    def simulate(self, absent=(), special=(), partial=()):
        observed = {d: self.clean for i, d in enumerate(self.days) if i not in absent}
        for i in partial:
            observed[self.days[i]] = Obs(NORMAL, NORMAL, NORMAL & (NORMAL - 1))
        ordinary = set(self.days) - {self.days[i] for i in special}
        return {i: (count, ready, joint) for i, count, ready, joint in
                windows(self.days, ordinary, self.ends, observed)}

    def test_single_gap_reentry_and_rolloff(self):
        result = self.simulate([200])
        self.assertEqual(result[184], (59, False, False))
        self.assertEqual(result[185], (60, True, True))
        self.assertEqual(result[200], (59, False, False))
        self.assertEqual(result[201], (58, False, False))
        self.assertEqual(result[202], (58, True, True))
        self.assertEqual(result[259], (58, True, True))
        self.assertEqual(result[260], (59, True, True))
        self.assertEqual(result[261], (60, True, True))

    def test_three_gaps_and_special_session(self):
        result = self.simulate([200, 210, 220], special=[200])
        self.assertNotIn(200, result)
        self.assertEqual(result[201], (58, False, False))
        self.assertEqual(result[222], (54, True, True))
        self.assertEqual(self.simulate([200, 210, 220, 230])[232], (52, True, True))

    def test_valid_close_without_open(self):
        self.assertEqual(self.simulate(partial=[200])[200], (60, True, False))

    def test_prior_pair_floor_and_causality(self):
        losses = list(range(127, 151, 3))
        self.assertTrue(self.simulate(losses)[196][1])  # 126 less 16
        self.assertFalse(self.simulate(losses + [151])[196][1])
        early = self.simulate([200])
        late = self.simulate([200, 240])
        self.assertEqual([v for i, v in early.items() if i < 240],
                         [v for i, v in late.items() if i < 240])

    def test_long_gap_resets_history(self):
        result = self.simulate(range(200, 220))
        self.assertEqual(result[220], (0, False, False))
        self.assertFalse(result[404][1])
        self.assertEqual(result[405], (60, True, True))

    def test_obstruction_overlap(self):
        dates = self.days
        self.assertEqual(market_obstructions(dates, range(len(dates)), {dates[200]}),
                         (2, {60: 61, 58: 2, 54: 2}))
        self.assertEqual(market_obstructions(dates, range(len(dates)), set(dates[200:202])),
                         (3, {60: 62, 58: 60, 54: 3}))


if __name__ == "__main__":
    unittest.main()
