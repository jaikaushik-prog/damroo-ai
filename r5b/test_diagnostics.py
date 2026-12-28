"""All inputs and expected values are invented."""
from copy import deepcopy
import json
import subprocess
import sys
import unittest

from r5b import analyze
from r5b.fixture import synthetic

BASE = (60, "09:20", 20, 0)
WG, W0, B = [(*BASE, name) for name in ("WG", "W0", "B")]
RELAXED = (58, "09:20", 20, 0, "WG")


def get(out, pair="WG-W0", settings=BASE):
    return next(r for r in out["comparisons"] if r["pair"] == pair and
                (r["minimum"], r["execution"], r["fee_bp"], r["slippage_bp"]) == settings)


def run(updates):
    return analyze(synthetic(overrides=updates))


class Diagnostics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = synthetic()
        cls.out = analyze(cls.raw)

    def test_signs_all_pairs_and_units(self):
        self.assertEqual(len(self.out["comparisons"]), 120)
        for pair, slope in (("WG-W0", 4), ("WG-B", 2), ("WG-M", 1), ("W0-B", -2), ("W0-M", -3)):
            self.assertAlmostEqual(get(self.out, pair)["lift_pp"], slope*75/76)
            for q in (60, 58):
                d = get(self.out, pair, (q, *BASE[1:]))["daily"]
                self.assertEqual(d["usable"], 75)
                self.assertEqual(set(d["hac"]), {"5", "20", "40"})
        self.assertEqual(sum(x["daily"]["status"] == "unavailable"
                             for x in self.out["comparisons"]), 110)

    def test_losing_less_and_flat_are_not_profits(self):
        out = run({WG: ([99]*76, None, False), W0: ([98]*76, None, False),
                   B: ([100]*76, None, False)})
        row = get(out)
        self.assertTrue(row["positive_lift"])
        self.assertFalse(row["profitable_improvement"])
        self.assertEqual(get(out, "W0-B")["right_pct"], 0)
        self.assertFalse(out["robustness"]["W0-B"]["right_profitable"]["primary"])
        self.assertIn("constant_daily_difference", row["flags"])

    def test_robustness_matches_like_for_like(self):
        summary = self.out["robustness"]["WG-W0"]
        self.assertTrue(summary["profitable_improvement"]["primary"])
        self.assertFalse(summary["profitable_improvement"]["all_settings"])
        swaps = summary["positive_lift"]["transitions"]
        self.assertEqual(swaps["coverage"], dict(possible=12, paired=12, lost=12, gained=0))
        self.assertEqual(swaps["clock"]["lost"], 0)
        self.assertEqual(swaps["slippage_10"]["paired"], 8)
        self.assertGreater(summary["left_profitable"]["transitions"]["fees"]["lost"], 0)
        self.assertAlmostEqual(self.out["coverage"]["WG_60_minus_58"]["lift_pp"], 6*75/76)

    def test_published_halt_then_cash(self):
        path = [100]*10+[91]*66
        out = run({WG: (path, 10, False), W0: ([100]*20+[88]*56, 20, False)})
        result = get(out)
        self.assertEqual(result["halt"]["first"], "left")
        self.assertEqual(result["halt"]["through_pp"], -9)
        self.assertEqual(result["halt"]["after_pp"], 12)
        self.assertTrue(result["halt"]["lead_only_after"])
        self.assertEqual(result["daily"]["usable"], 75)
        self.assertEqual(result["daily"]["nonzero"], 2)
        self.assertEqual(result["halt"]["later_sessions"], 65)
        self.assertIn("full_block_after_halt", result["flags"])

    def test_ties_missing_trigger_and_cross_policy(self):
        path = [100]*10+[90]*66
        other = [100]*76
        other[10] = None
        out = run({WG: (path, 10, False), B: (path, 10, False),
                   W0: (other, None, False), RELAXED: ([100]*76, None, False)})
        self.assertEqual(get(out, "WG-B")["halt"]["first"], "tied")
        self.assertEqual(get(out)["halt"]["reason"], "missing_trigger_mark")
        self.assertEqual(get(out)["status"], "provisional")
        self.assertEqual(get(out)["daily"]["usable"], 73)
        self.assertEqual(get(out, "W0-B")["halt"]["first"], "right")
        self.assertEqual(out["coverage"]["WG_60_minus_58"]["halt"]["through_pp"], -10)
        self.assertEqual(out["coverage"]["WG_60_minus_58"]["halt"]["after_pp"], 0)

    def test_secondary_halt_splits(self):
        stress = (60, "09:25", 20, 0)
        path = [100]*10+[90]*66
        out = run({B: (path, 10, False), (*stress, "B"): (path, 10, False)})
        self.assertEqual(get(out, "W0-B")["halt"]["status"], "available")
        self.assertEqual(get(out, "WG-B", stress)["halt"]["status"], "available")
        self.assertEqual(get(out, "W0-B", stress)["halt"]["reason"], "no_daily_paths_or_split")
        self.assertEqual(get(out)["halt"]["status"], "not_applicable")

    def test_largest_month_uses_signed_pnl(self):
        out = run({WG: ([106]*31+[103]*28+[104]*17, None, False),
                   W0: ([100]*76, None, False), B: ([101]*31+[106]*45, None, False)})
        month = get(out)["monthly"]
        self.assertEqual((month["month"], month["signed_pp"]), ("2001-01", 6))
        self.assertEqual(month["remaining_pp"], -2)
        self.assertTrue(month["lead_erased"])
        loss = get(out, "W0-B")["monthly"]
        self.assertEqual((loss["signed_pp"], loss["remaining_pp"]), (-5, -1))

    def test_missing_month_never_spliced(self):
        path = [100]*76
        path[30] = None
        row = get(run({WG: (path, None, False)}))
        self.assertEqual(row["monthly"]["measured"], 1)
        self.assertEqual(row["monthly"]["reason"], "missing_month_end")
        self.assertEqual(row["status"], "provisional")
        self.assertIsNotNone(row["lift_pp"])

    def test_unresolved_with_an_end_mark(self):
        out = run({WG: ([105]*76, None, True)})
        row = get(out)
        for k in ("left_pct", "lift_pp", "positive_lift", "profitable_improvement"):
            self.assertIsNone(row[k])
        self.assertEqual(row["monthly"]["reason"], "unresolved_terminal")
        self.assertEqual(row["halt"]["reason"], "unresolved_terminal")
        check = out["robustness"]["WG-B"]["positive_lift"]
        self.assertEqual(check["missing"], 1)
        self.assertEqual(check["transitions"]["coverage"]["paired"], 11)

    def test_coverage_and_matched_support(self):
        q = self.out["coverage"]["60"]
        self.assertEqual(q["in_bounds_signals"], 15)
        self.assertAlmostEqual(q["panel_rate"], 14/15)
        self.assertEqual(q["matched"]["09:25"]["differences_bp"]["WG-B"]["net_20"], 3)
        empty = analyze(synthetic(5))
        self.assertIsNone(empty["coverage"]["60"]["panel_rate"])
        self.assertEqual(empty["coverage"]["60"]["matched"]["09:20"]["reason"],
                         "no_complete_endpoints")

    def test_missing_legacy_evidence_is_not_zero(self):
        raw = synthetic(18)
        self.assertEqual(analyze(raw)["calendar_audit"]["status"], "unavailable")
        raw["audit"].update(history_unobserved=None, target_unobserved=None)
        self.assertEqual(analyze(raw)["calendar_audit"]["status"], "unavailable")
        raw["audit"].update(history_unobserved=[], target_unobserved=[])
        out = analyze(raw)["calendar_audit"]
        self.assertEqual(out["status"], "synthetic")
        self.assertEqual(out["target_unobserved_count"], 0)
        del raw["audit"]["history_unobserved"]
        with self.assertRaises(ValueError):
            analyze(raw)

    def test_no_adjusted_alpha_even_with_positive_raw_bound(self):
        self.assertGreater(get(self.out)["daily"]["hac"]["20"]["ci95_bp"][0], 0)
        for name in ("adjusted_alpha", "statistical_superiority", "matched_intervals",
                     "equal_exposure", "membership_overlap"):
            self.assertEqual(self.out["unsupported"][name]["status"], "unavailable")
        self.assertEqual(self.out["unsupported"]["adjusted_alpha"]["reason"],
                         "no_daily_market_control")

    def test_tie_break_and_loss_status(self):
        out = run({WG: ([104]*31+[100]*45, None, False), W0: ([100]*76, None, False)})
        row = get(out)
        self.assertFalse(row["left_profitable"])
        self.assertFalse(row["positive_lift"])
        self.assertEqual((row["monthly"]["month"], row["monthly"]["tied"]), ("2001-01", 2))

    def test_unconfirmed_final_mark(self):
        out = run({W0: ([100]*75+[None], None, True)})
        row = get(out)
        self.assertEqual(row["status"], "unavailable")
        self.assertTrue(row["left_profitable"])
        self.assertEqual(row["daily"]["usable"], 74)
        self.assertIsNone(row["lift_pp"])
        self.assertEqual(out["robustness"]["WG-W0"]["positive_lift"]["missing"], 1)

    def test_column_and_row_permutations_do_not_change_results(self):
        doc = deepcopy(self.raw)
        for cols, rows in (("columns", "books"), ("comparison_columns", "differences"),
                           ("halt_columns", "halt_splits")):
            doc[cols].reverse()
            for row in doc[rows]:
                row.reverse()
            doc[rows].reverse()
        for field in ("monthly", "monthly_pnl", "reasons"):
            doc[field].reverse()
        doc["primary_nav"] = {str(119-int(k)): v for k, v in doc["primary_nav"].items()}
        before = deepcopy(doc)
        self.assertEqual(analyze(doc), self.out)
        self.assertEqual(doc, before)


class Rejection(unittest.TestCase):
    def test_provenance_and_scope(self):
        for field, value in (("schema", "fortitude.c4c.parity.v1"), ("block", "validation"),
                             ("block", "reserved"), ("starting_nav", 101), ("provenance", {}),
                             ("coefficients", {"WG": [1]*4})):
            with self.subTest(field=field), self.assertRaises(ValueError):
                analyze(synthetic(18) | {field: value})
        doc = synthetic()
        doc["provenance"]["source"] = "historical"
        with self.assertRaisesRegex(ValueError, "synthetic"):
            analyze(doc)

    def test_reconciliation(self):
        for error in ("calendar", "path", "duplicate_book", "split", "pnl", "net", "nan",
                      "gate", "width", "missing", "orders", "halt", "signal"):
            doc = synthetic(18)
            with self.subTest(error=error), self.assertRaises(ValueError):
                if error == "calendar":
                    doc["calendar"].reverse()
                elif error == "path":
                    doc["primary_nav"]["0"].pop()
                elif error == "duplicate_book":
                    doc["books"][1] = doc["books"][0]
                elif error == "split":
                    doc["halt_splits"][0][-1] = 7
                elif error == "pnl":
                    doc["monthly_pnl"][2][0] += 1
                elif error == "net":
                    doc["differences"][0][-1] += 1
                elif error == "nan":
                    doc["primary_nav"]["1"][0] = float("nan")
                elif error == "gate":
                    doc["audit"]["coverage"]["58"]["gates"]["ADMIT"] += 1
                elif error == "width":
                    doc["columns"].pop()
                elif error == "missing":
                    doc["books"].pop()
                elif error == "orders":
                    doc["reasons"][0]["orders"] += 1
                elif error == "halt":
                    doc["halt_splits"][1][-3] = "tied"
                elif error == "signal":
                    doc["rejected"] = []
                analyze(doc)

    def test_unreported_gaps_and_invented_trigger(self):
        for halt in (None, 5):
            path = [100]*18
            path[5] = None
            doc = synthetic(18, {W0: (path, halt, False)})
            if halt is None:
                doc["reasons"][0]["status"] = "complete"
            with self.assertRaises(ValueError):
                analyze(doc)

    def test_cli(self):
        def invoke(body):
            return subprocess.run([sys.executable, "-B", "-m", "r5b"], text=True,
                                  input=body, capture_output=True)

        doc = synthetic(18)
        result = invoke(json.dumps(doc))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), analyze(doc))
        for bad in ('{"source":"x","source":"y"}', "null", "private-marker", "{}",
                    json.dumps(doc | {"invalid": float("nan")})):
            result = invoke(bad)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertNotIn(bad, result.stderr)
