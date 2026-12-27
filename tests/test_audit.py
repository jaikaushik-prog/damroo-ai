"""Synthetic C1 input only. These generated bars are never historical evidence."""

import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fortitude.audit import audit, development_files, main, report
from fortitude.bars import HEADER, IST, AuditError


def session(day=2, *, end=False, zone=IST, price=100, volume=10):
    """75 synthetic intervals. 2 January 2024 was a Tuesday."""
    origin = datetime(2024, 1, day, 9, 15, tzinfo=IST)
    rows = []
    for i in range(75):
        stamp = origin + timedelta(minutes=5 * (i + end))
        stamp = stamp.astimezone(zone) if zone else stamp.replace(tzinfo=None)
        rows.append([stamp.isoformat(), price, price, price, price, volume])
    return rows


class AuditTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def write(self, name, rows, header=HEADER):
        with (self.folder / name).open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(header)
            writer.writerows(rows)

    def test_explicit_offsets_and_end_labels_align_by_interval(self):
        self.write("Alpha_5min.csv", session())
        self.write("B&B.NS.csv", session(end=True, zone=timezone.utc))
        result = audit(self.folder)
        self.assertEqual(set(development_files(self.folder)), {"ALPHA", "B&B"})
        self.assertEqual(result["label_files"]["start"], 1)
        self.assertEqual(result["label_files"]["end"], 1)
        self.assertEqual(result["offset_rows"], {"+00:00": 75, "+05:30": 75})
        self.assertEqual(result["alignment"]["common_positive_slots"], 75)
        self.assertIsNone(result["benchmark"])
        self.assertEqual(audit(self.folder, jobs=2), result)

    def test_ambiguous_mixed_and_naive_are_not_aligned(self):
        self.write("ALPHA.csv", session()[1:])
        self.write("BETA.csv", session() + session(3, end=True))
        self.write("GAMMA.csv", session(zone=None))
        result = audit(self.folder)
        self.assertEqual(result["aligned_stocks"], 0)
        self.assertEqual(result["label_files"]["mixed"], 1)
        self.assertEqual(result["label_files"]["ambiguous"], 1)
        self.assertEqual(result["offset_rows"]["naive"], 75)
        self.assertEqual(result["raw"]["unaligned_timestamps"], 299)
        self.assertIsNone(result["calendar"]["first"])

    def test_noncontiguous_duplicates_and_zero_volume(self):
        rows = session()
        rows[1][-1] = 0
        rows += [rows[0], [rows[2][0], 50, 50, 50, 50, 42]]
        self.write("ALPHA.csv", rows)
        result = audit(self.folder)
        self.assertEqual(result["raw"]["identical_repeats"], 1)
        self.assertEqual(result["raw"]["conflicting_or_invalid_repeats"], 1)
        self.assertEqual(result["raw"]["out_of_order"], 1)
        self.assertEqual(result["grid"]["present_slots"], 75)
        self.assertEqual(result["grid"]["invalid_slots"], 1)
        self.assertEqual(result["grid"]["zero_slots"], 1)
        self.assertEqual(result["grid"]["positive_slots"], 73)

    def test_equivalent_offsets_and_off_grid_times(self):
        rows = session()
        rows.append(session(zone=timezone.utc)[0])
        rows.append(["2024-01-03T09:15:01+05:30", 50, 50, 50, 50, 8])
        rows.append(["2024-01-03T15:30:00+05:30", 50, 50, 50, 50, 8])
        self.write("ALPHA.csv", rows)
        result = audit(self.folder)
        self.assertEqual(result["raw"]["duplicate_rows"], 1)
        self.assertEqual(result["raw"]["off_grid"], 1)
        self.assertEqual(result["raw"]["opposite_endpoint"], 1)
        self.assertEqual(result["calendar"]["review_dates"], ["2024-01-03"])
        self.assertEqual(result["grid"]["present_slots"], 75)

    def test_zero_and_invalid_raw_counts_overlap_but_grid_categories_do_not(self):
        rows = session()
        rows[0][1:] = [0, 0, 0, 0, 0]
        rows[1][-1] = 0
        self.write("ALPHA.csv", rows, [column.upper() for column in HEADER])
        result = audit(self.folder)
        raw = result["raw"]
        grid = result["grid"]
        self.assertEqual((raw["nonpositive_price"], raw["zero_volume"]), (1, 2))
        self.assertEqual(grid["zero_slots"], 1)
        self.assertEqual(grid["present_slots"],
                         grid["invalid_slots"] + grid["zero_slots"] + grid["positive_slots"])

    def test_partial_absent_and_late_start_are_distinct(self):
        self.write("ALPHA.csv", session() + session(3) + session(4))
        self.write("BETA.csv", session() + session(4)[1:-1])
        self.write("GAMMA.csv", session(4))
        result = audit(self.folder)
        grid = result["grid"]
        self.assertEqual((grid["in_span"], grid["complete"], grid["partial"], grid["absent"]),
                         (7, 5, 1, 1))
        self.assertEqual(grid["missing_slots_partial"], 2)
        self.assertEqual(result["calendar"]["late_starts"], 1)
        self.assertEqual(result["alignment"]["common_positive_slots"], 73)
        self.assertEqual(grid["in_span"] * 75, grid["present_slots"] + 2 + 75)

    def test_weekend_evening_and_market_wide_short_day(self):
        evening = ["2024-01-05 18:15:00+05:30", 10, 10, 10, 10, 5]
        self.write("ALPHA.csv", session() + session(3)[:10] + [evening] + session(6))
        result = audit(self.folder)
        self.assertEqual(result["calendar"]["regular_candidates"], 1)
        self.assertEqual(result["calendar"]["review_dates"],
                         ["2024-01-03", "2024-01-05", "2024-01-06"])
        self.assertEqual(result["raw"]["off_grid"], 1)
        self.assertEqual(result["grid"]["missing_slots_partial"], 0)

    def test_interruption_when_a_symbol_reappears(self):
        trading_days = [n for n in range(2, 32) if datetime(2024, 1, n).weekday() < 5]
        self.write("ALPHA.csv", session(2) + session(31))
        self.write("BETA.csv", [row for d in trading_days for row in session(d)])
        self.write("GAMMA.csv", session(31, volume=0))
        result = audit(self.folder)
        cal = result["calendar"]
        self.assertEqual(cal["longest_internal_absence"], 20)
        self.assertEqual(cal["stocks_with_20_session_gaps"], 1)
        self.assertEqual(cal["absences_in_20_session_gaps"], 20)
        self.assertEqual(result["grid"]["full_zero"], 1)

    def test_benchmark_can_reveal_a_whole_missing_market_day(self):
        self.write("ALPHA.csv", session() + session(4))
        self.write("REF.csv", session() + session(3) + session(4))
        result = audit(self.folder, benchmark="REF")
        self.assertEqual(result["grid"]["absent"], 1)
        self.assertEqual(result["alignment"]["observed_stocks_min_median_max"], [0, 1, 1])

    def test_bad_rows_do_not_create_prices(self):
        rows = session()
        rows[0][1] = "NaN"
        rows[1][2] = "inf"
        rows[2][3] = 101
        rows[3][-1] = -1
        rows[4][1] = "x"
        rows.extend([["2024-01-01", 1, 1, 1, 1, 1], ["too", "short"]])
        self.write("ALPHA.csv", rows)
        result = audit(self.folder)
        raw = result["raw"]
        self.assertEqual((raw["bad_ohlcv"], raw["bad_timestamp"], raw["bad_width"]), (5, 1, 1))
        self.assertEqual(result["grid"]["positive_slots"], 70)

    def test_listing_cutoff_excludes_older_labels_before_inference(self):
        early = session(end=True)
        for row in early:
            row[0] = "2019-09-18" + row[0][10:]
        listed = session()
        for row in listed:
            row[0] = "2019-09-19" + row[0][10:]
        self.write("360ONE-EQ.csv", early + listed)
        result = audit(self.folder)
        self.assertEqual(result["raw"]["prelisting_timestamps"], 75)
        self.assertEqual(result["calendar"]["first"], "2019-09-19")
        self.assertEqual(result["aligned_stocks"], 1)

    def test_jumps_skip_gaps_and_do_not_change_bars(self):
        rows = session() + session(3, price=50) + session(5)
        rows[3][1:5] = [50] * 4
        rows[10][1:5] = [50] * 4
        rows[9][-1] = rows[11][-1] = 0
        self.write("ALPHA.csv", rows)
        self.write("BETA.csv", session(4))
        result = audit(self.folder)
        self.assertEqual(result["jumps"],
                         {"intraday_jumps": 2, "opening_jumps": 1, "near_ratio": 1})

    def test_optional_benchmark_uses_valid_prices_even_without_volume(self):
        self.write("ALPHA.csv", session() + session(3) + session(4))
        self.write("REF.csv", session(end=True, volume=0) + session(3, end=True)[:-1])
        result = audit(self.folder, benchmark="ref")
        self.assertEqual(result["stocks"], 1)
        self.assertEqual(result["benchmark"], {"matched_positive_slots": 149,
                                               "unmatched_positive_slots": 76,
                                               "dates_without_benchmark": 1})
        with self.assertRaises(AuditError):
            audit(self.folder, benchmark="missing")

    def test_bonus_controls_do_not_adjust_or_fill(self):
        for ticker, prior, ex, price in (("RELIANCE", "2024-10-25", "2024-10-28", 50),
                                         ("HDFCBANK", "2025-08-25", "2025-08-26", 99)):
            before, after = session(), session(price=price)
            for row in before:
                row[0] = prior + row[0][10:]
            for row in after:
                row[0] = ex + row[0][10:]
            self.write(ticker + ".csv", before + after)
        result = audit(self.folder)
        self.assertEqual(result["bonus_checks"], {"bonus_pairs_checked": 2,
                                                  "bonus_near_unchanged": 1,
                                                  "bonus_near_half": 1})
        self.assertEqual(result["jumps"]["opening_jumps"], 1)
        self.assertEqual(result["grid"]["positive_slots"], 300)

    def test_empty_directory_and_ambiguous_reference(self):
        with self.assertRaises(AuditError):
            audit(self.folder)
        self.write("ALPHA.csv", session())
        self.write("REF.csv", session()[1:4])
        with self.assertRaises(AuditError):
            audit(self.folder, benchmark="REF")

    def test_no_recursion_and_reserved_names_fail_closed(self):
        self.write("ALPHA.csv", session())
        (self.folder / "nested").mkdir()
        (self.folder / "nested" / "junk.csv").write_text("invalid")
        self.assertEqual(audit(self.folder)["stocks"], 1)
        with self.assertRaises(AuditError):
            development_files(self.folder / "held_out")
        self.write("unseen.csv", [])
        with self.assertRaises(AuditError):
            audit(self.folder)

    def test_filename_collision_is_not_merged(self):
        self.write("ALPHA.csv", session())
        self.write("ALPHA_5m.csv", session())
        with self.assertRaises(AuditError):
            audit(self.folder)

    def test_cli_and_errors_exclude_paths_tickers_and_raw_values(self):
        self.write("PRIVATE.csv", session(price=902345))
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["--dev-dir", str(self.folder), "--json"]), 0)
        text = out.getvalue() + report(json.loads(out.getvalue()))
        self.write("PRIVATE.csv", [], header=["other"])
        with redirect_stderr(io.StringIO()) as err:
            self.assertEqual(main(["--dev-dir", str(self.folder)]), 2)
        for private in (self.folder.name, "PRIVATE", "902345"):
            self.assertNotIn(private, text + err.getvalue())


if __name__ == "__main__":
    unittest.main()
