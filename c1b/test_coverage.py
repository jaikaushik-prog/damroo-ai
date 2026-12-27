"""Synthetic quality, chronology and release-barrier tests. No historical bars here."""
import unittest
from datetime import date, timedelta
from unittest.mock import patch
from collections import Counter
import tempfile
import hashlib
from pathlib import Path

from . import coverage as q, custody, observe, sessions
from .units import synthetic_conversion, matches

CLEAN = observe.Obs(*([observe.NORMAL] * 3))


def fixture(n):
    return [date(2016, 1, 1) + timedelta(days=i) for i in range(n)]


class InputTests(unittest.TestCase):
    def test_sentinel_cannot_change_cache_or_diagnostics(self):
        with tempfile.TemporaryDirectory() as root:
            results = []
            for token in [b"TRAP", b"\xff,0,999,broken"]:
                p = Path(root) / str(len(results))
                p.mkdir()
                folder = p / "vault"
                custody.make_vault(folder)
                mixed = p / "ALPHA.csv"
                mixed.write_bytes(custody.HEADER + b"\n2016-01-01 09:15:00+05:30,1,1,1,1,1\n"
                                  + b"2022-01-01 09:15:00+05:30," + token + b"\n"
                                  + b"2024-01-01 09:15:00+05:30," + token + b"\n")
                row = custody.route_file((mixed, folder))
                jobs = [(folder / "development/ALPHA.csv", 1, row["sha256"]["development"])]
                with patch.object(observe, "consent", return_value=(jobs, {})):
                    observe.build(folder)
                s, raw, days = next(observe.records(folder, jobs))
                self.assertEqual(list(days), fixture(1))
                report, _ = q.investigate({d: {s: o} for d, o in days.items()}, list(days), set(days), {})
                results.append(((folder / observe.VERSION / "ALPHA.json.gz").read_bytes(), raw, report))
            self.assertEqual(results[0], results[1])

    def test_injected_payload_fails_before_decode_even_with_matching_hash(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / "development"
            p.mkdir()
            path = p / "ALPHA.csv"
            payload = custody.HEADER + b"\n2022-01-01 09:15:00+05:30,\xff\n"
            path.write_bytes(payload)
            with patch.object(observe, "decode") as decoder, self.assertRaises(custody.BoundaryError):
                observe.extract((path, 1, hashlib.sha256(payload).hexdigest()))
            decoder.assert_not_called()

    def test_zero_bad_and_unchanged(self):
        self.assertIsNone(observe.decode(b"1,1,2,1,1"))
        self.assertIsNone(observe.decode(b"1,1,1,nan,1"))
        self.assertIsNone(observe.decode(b"1,1,1,1,-1"))
        self.assertIsNone(observe.decode(b"1,inf,1,1,1"))
        bars = {(observe.FIRST+i)*300: (1, 0 if i == 6 else 3, True) for i in range(10)}
        obs = observe.reduce_day(bars)
        self.assertEqual((obs.seen.bit_count(), obs.valid.bit_count(), obs.positive.bit_count()), (10, 10, 9))
        self.assertEqual((obs.run, obs.unchanged), (6, 7))

    def test_prelisting_before_decode_and_duplicate_invalidates_slot(self):
        stamps = [b"2015-03-10 09:15:00+05:30,not-data", b"2019-09-19 09:15:00+05:30,1,1,1,1,2",
                  b"2019-09-19 09:15:00+05:30,1,1,1,1,2"]
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / "development"
            p.mkdir()
            f = p / "360ONE.csv"
            f.write_bytes(custody.HEADER + b"\n" + b"\n".join(stamps))
            r = observe.extract((f, 3, observe.fingerprint(f)))
            self.assertEqual(r["counts"], {"rows": 3, "prelisting": 1, "duplicates": 1})
            self.assertEqual(r["days"]["2019-09-19"].positive, 0)

    def test_clean_session_and_first_bar(self):
        self.assertEqual(q.quality(CLEAN), (True, True, 75, 70, 67, 23))
        self.assertEqual(q.intervals(1), 1)
        self.assertEqual(q.intervals(2), 0)

    def test_zero_breaks_both_boundaries_and_contiguous_spans(self):
        p = observe.FULL ^ (1 << 30)
        bits = q.intervals(p)
        self.assertEqual(bits.bit_count(), 73)
        self.assertEqual((bits >> 30) & 3, 0)
        self.assertEqual(q.spans(bits, 6).bit_count(), 63)
        self.assertEqual(q.spans(bits, 9).bit_count(), 57)
        self.assertEqual(q.spans(0b1110111, 6), 0)

    def test_72_bar_rule_and_missing_endpoint(self):
        d = fixture(1)[0]
        def obs(mask):
            return CLEAN._replace(positive=mask << observe.FIRST)
        group = {"A": obs(observe.FULL ^ 7), "B": obs(observe.FULL ^ (7 << 3))}
        r, _ = q.investigate({d: group}, [d], {d}, {})
        self.assertEqual(r["positive_thresholds"]["72"]["count_only"], 2)
        self.assertEqual(r["positive_thresholds"]["72"]["with_endpoints"], 1)

    def test_extra_endpoint_and_split_clock(self):
        obs = CLEAN._replace(positive=observe.EXTRA)
        self.assertFalse(obs.slots())
        split = sessions.window_mask("09:15-10:00|11:30-12:30")
        self.assertEqual(split.bit_count(), 21)
        self.assertEqual(sessions.runs(split), ["09:15-10:00", "11:30-12:30"])
        self.assertEqual(q.spans(q.intervals(split >> observe.FIRST), 9).bit_count(), 4)

    def test_schedule_weekend_and_holiday(self):
        leads = sessions.leads()
        self.assertTrue(all(custody.START <= d <= custody.END for d in leads))
        schedule = sessions.schedule(leads)
        self.assertIn(date(2020, 2, 1), schedule)
        self.assertIn(date(2020, 11, 14), schedule)
        self.assertNotIn(date(2019, 10, 21), schedule)

    def test_54_days_and_turnover_is_prior_only(self):
        h = q.History()
        for i in range(60):
            self.assertFalse(h.advance(True, True, i >= 6, True, 70)[1])
        self.assertTrue(h.prior_pool())
        self.assertEqual(h.total, 4200)
        self.assertTrue(h.advance(False, True, False, False, 0)[1])
        self.assertFalse(h.prior_pool())
        self.assertEqual(h.total, 4130)

    def test_lookback_uses_prior_126_and_60_consecutive_inputs(self):
        h = q.History()
        for _ in range(126):
            self.assertFalse(h.advance(True, True, True, True, 70)[0])
        for _ in range(59):
            self.assertFalse(h.advance(True, True, True, True, 70)[2])
        self.assertTrue(h.advance(True, True, True, True, 70)[2])
        self.assertFalse(h.advance(False, True, False, False, 0)[2])
        self.assertFalse(h.advance(True, True, True, True, 70)[3])
        self.assertEqual(h.streak, 0)

    def test_missing_market_day_breaks_daily_adjacency(self):
        days = fixture(190)
        panel = {d: {"A": CLEAN} for d in days}
        del panel[days[-2]]
        result, _ = q.investigate(panel, days, set(days), {})
        rows = result["sequential"]["rows"]
        self.assertEqual(rows[-2]["sequential_upper"], [0] * 5)
        self.assertEqual(rows[-1]["sequential_upper"][1], 0)

    def test_closing_pair_does_not_depend_on_opening_print(self):
        days = fixture(190)
        panel = {d: {"A": CLEAN} for d in days}
        panel[days[-1]]["A"] = CLEAN._replace(positive=observe.NORMAL ^ (1 << observe.FIRST))
        result, _ = q.investigate(panel, days, set(days), {})
        last = result["sequential"]["rows"][-1]
        self.assertEqual(last["daily_closes"], 1)
        self.assertEqual(last["daily_endpoints"], 0)
        self.assertEqual(last["sequential_upper"], [1, 1, 1, 0, 0])

    def test_future_gap_only_resets_on_resumption(self):
        days = fixture(212)
        panel = {d: {"A": CLEAN} for d in days}
        baseline, _ = q.investigate(panel, days, set(days), {})
        for d in days[190:210]:
            del panel[d]
        changed, gaps = q.investigate(panel, days, set(days), {})
        first, second = [x["sequential"]["rows"] for x in (baseline, changed)]
        self.assertEqual(first[:190], second[:190])
        self.assertEqual(gaps, [("A", days[190], days[210], 20)])
        self.assertEqual(second[210]["pool_size_prior"], 0)
        self.assertEqual(second[211]["support_only"][3], 0)

    def test_leave_one_out_and_rounding(self):
        self.assertEqual(q.membership(10, 9), (True, 1, 0))
        self.assertEqual(q.membership(100, 90), (True, 10, 0))
        self.assertEqual(q.membership(100, 91), (True, 100, 91))
        self.assertEqual(q.floor90(61), 55)

    def test_late_missing_stock_does_not_remove_early_intervals(self):
        counts = Counter()
        masks = [observe.FULL] * 53 + [q.intervals(1)] * 7
        self.assertEqual(q.mask_check(60, masks, 53, True, counts), (False, False))
        self.assertEqual(counts["common_pass"], 1)

    def test_all_short_dates_keep_daily_clock(self):
        days = fixture(2)
        panel = {d: {"A": CLEAN} for d in days}
        result, _ = q.investigate(panel, days, {days[0]}, {})
        self.assertEqual(len(result["sequential"]["rows"]), 2)
        self.assertIsNone(result["sequential"]["rows"][1]["sequential_upper"])

    def test_factor_two_unit_conversion_and_mixed_basis(self):
        p, v = synthetic_conversion(120, 400, 2)
        self.assertEqual((p, v), (60, 800))
        self.assertEqual(p * v, 120 * 400)
        self.assertFalse(matches(p * 400, 120 * 400, 0.05))

    def test_double_conversion_fails_even_if_notional_is_unchanged(self):
        for a, b in ((True, True), (False, True), (True, False)):
            with self.assertRaises(ValueError):
                synthetic_conversion(60, 800, 2, price_converted=a, volume_converted=b)
