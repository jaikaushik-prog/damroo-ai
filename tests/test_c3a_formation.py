"""AS8 and P03 formation checks against Claude's independent A3C cases."""
import json
import math
from pathlib import Path
import unittest

from fortitude.factors.formation import (
    Momentum, burst, deletion_example, fit_beta, residual, risk,
)
from fortitude.factors.returns import Tape, adjacent, equal_weight

FILE = Path(__file__).resolve().parents[1] / "review_tests" / "a3a_fixtures.json"
CASES = {c["id"]: (c["inputs"], c["expected"])
         for c in json.loads(FILE.read_text(encoding="utf-8"))["cases"]}


def daily(missing=(), n=186):
    inputs, _ = CASES["F1-01"]
    pattern = list(map(float, inputs["market_pattern"]))
    book = Momentum()
    for s in range(n):
        m = pattern[s % len(pattern)]
        r = float(inputs["alpha"]) + float(inputs["beta"]) * m
        book.advance(str(s), None if s in missing or s - 1 in missing else r, m)
    return book


def sparse(values):
    return [float(values.get(str(k), 0)) for k in range(1, 76)]


class Formation(unittest.TestCase):
    def test_F1_01_09_drift_and_warmup(self):
        x, expected = CASES["F1-01"]
        n = x["n_returns"]
        book = daily(n=n)
        self.assertEqual(n - 1, expected["first_available_t_index"])
        self.assertIsNone(daily(n=n - 1).scores()["f1"])
        for point in book.window:
            self.assertAlmostEqual(point.fit.slope, float(expected["beta_hat_each_score_day"]))
            self.assertAlmostEqual(point.fit.intercept, float(x["alpha"]))
            self.assertAlmostEqual(point.adjusted, float(expected["e_each_score_day"]))
        self.assertAlmostEqual(book.scores()["f1"], float(CASES["F1-09"][1]["F1"]))
        self.assertAlmostEqual(book.scores()["momentum"], float(expected["M60"]))
        self.assertAlmostEqual(book.scores()["raw60"], float(expected["M60"]))

    def test_F1_02_market_component_only(self):
        x, expected = CASES["F1-02"]
        e = {}
        for key, item in x["stocks"].items():
            e[key] = residual(float(item["r"]), float(x["market"]), float(item["beta"]))
            self.assertAlmostEqual(e[key], float(expected["e"][key]))
        self.assertEqual(max(e, key=e.get), expected["F1_prefers"])
        self.assertEqual(max(e, key=lambda k: float(x["stocks"][k]["r"])), expected["raw_prefers"])

    def test_F1_03_frozen_slope(self):
        x, expected = CASES["F1-03"]
        book = Momentum()
        for i in range(x["history_n"]):
            m = float(x["market_pattern"][i % 4])
            book.advance(str(i), m, m)
        point = book.advance("today", float(x["current_stock"]), float(x["current_market"]))
        self.assertEqual(point.fit.slope, float(expected["beta_hat_prior"]))
        self.assertEqual(point.adjusted, float(expected["e_current"]))
        self.assertNotEqual(fit_beta(book.prior).slope, point.fit.slope)

    def test_F1_04_05_aligned_means_and_count(self):
        x, expected = CASES["F1-04"]
        market = [float(x["market_pattern"][i % 4]) for i in range(x["n"])]
        for missing in [x["stock_missing_returns"], range(0, 61, 4), range(0, 65, 4)]:
            fit = fit_beta([(None if i in missing else 0.0005 + 1.5 * m, m)
                            for i, m in enumerate(market)])
            self.assertEqual(fit.count, x["n"] - len(missing))
            if fit.count == 109:
                self.assertIsNone(fit.slope)
            else:
                self.assertAlmostEqual(fit.slope, float(expected["beta_hat"]), places=14)

    def test_changing_beta_uses_each_historical_slope(self):
        book = Momentum()
        for i in range(186):
            market = [0.01, -0.005, 0.02][i % 3]
            book.advance(str(i), market * (1 if i < 140 else 2), market)
        points = list(book.window)
        self.assertNotEqual(points[0].fit.slope, points[-1].fit.slope)
        historical = math.fsum(p.stock - p.fit.slope * p.market for p in points)
        latest = math.fsum(p.stock - points[-1].fit.slope * p.market for p in points)
        self.assertEqual(book.scores()["f1"], historical)
        self.assertNotAlmostEqual(historical, latest)

    def test_F1_06_no_variance(self):
        x, _ = CASES["F1-06"]
        book = Momentum()
        for s in range(x["n"] + 60):
            point = book.advance(str(s), 0.0034, float(x["market_constant"]))
        self.assertEqual(point.fit.reason, "zero_market_variance")
        self.assertIsNone(book.scores()["f1"])
        self.assertIsNotNone(book.scores()["raw60"])

    def test_F1_07_08_same_observed_dates_no_scaling(self):
        x, expected = CASES["F1-07"]
        day = x["missing_close"]
        book = daily({day})
        self.assertIsNone(book.scores()["f1"])
        result = book.scores(58)
        self.assertEqual(result["observed"], expected["valid_pairs"])
        self.assertEqual(result["dates"], [str(i) for i in range(126, 186)
                                           if i not in (day, day + 1)])
        self.assertAlmostEqual(result["f1"], float(CASES["F1-08"][1]["F1"]))
        self.assertAlmostEqual(result["momentum"], float(expected["rule_58"]["raw_same_dates"]))
        self.assertIsNone(result["raw60"])
        for policy in (60, 58, 54):
            self.assertIsNone(daily({x["today_missing_close"]}).scores(policy)["f1"])
        book = daily(x["two_missing_closes"])
        self.assertIsNone(book.scores(58)["f1"])
        diag = expected["two_missing"]
        self.assertEqual(book.scores(54)["observed"], diag["valid_pairs"])
        self.assertAlmostEqual(book.scores(54)["f1"], float(diag["rule_54_diagnostic"]))

    def test_J_02_03_elapsed_and_recovery(self):
        closes = [100, 101, None, 103, 104]
        valid = [adjacent(a, b) is not None for a, b in zip(closes, closes[1:])]
        self.assertEqual(valid, [True, False, False, True])
        expected = CASES["J-03"][1]
        gap = 190
        book = daily(n=gap)
        first = {}
        for k in range(62):
            m = (0.01, -0.004)[k % 2]
            book.advance(str(k + gap), None if k < 2 else m, m)
            for minimum in (60, 58):
                if book.scores(minimum)["f1"] is not None:
                    first.setdefault(minimum, k)
        self.assertEqual(f"d+{first[60]}", expected["strict_60"])
        self.assertEqual(f"d+{first[58]}", expected["relaxed_58"])
        # Treat breadth timing as an external input. Do not calculate F5.
        supplied_day = int(expected["breadth_50_closes"].split("+")[1])
        self.assertEqual(first[60] - max(supplied_day, first[58]),
                         expected["dates_gained_if_breadth_gates"])

    def test_F2_01_02_no_overnight(self):
        x, expected = CASES["F2-02"]
        day = burst("d", sparse(x["day_u"]))
        stat = risk([day] * x["days"])
        self.assertGreater(float(x["overnight_residual_gap"]), stat.positive)
        self.assertEqual(day.candidates * 2, expected["windows_two_days"])
        self.assertEqual(stat.candidates, CASES["F2-01"][1]["windows_60_days"])
        self.assertEqual(stat.intervals, 4500)
        self.assertEqual(stat.positive, float(expected["J_plus"]))
        self.assertEqual(stat.scale, float(expected["s"]))
        self.assertEqual(stat.f2, float(expected["F2"]))

    def test_F2_03_missing_boundaries_and_54_days(self):
        x, expected = CASES["F2-03"]
        for gaps, target in zip(x["missing_bar_sets"], expected["valid_windows"]):
            volumes = tuple(0 if i in gaps else 1 for i in range(1, 76))
            grid = Tape(100, 100, (100,) * 75, volumes).grid()
            result = burst("d", grid.moves, grid.usable)
            self.assertEqual(result.candidates if grid.usable else "day_ineligible", target)
        good = burst("d", sparse({"1": "0.003"}))
        partial = burst("p", [None] * 2 + [0.001] * 73)
        bad = burst("x", [None] * 75)
        self.assertIsNone(risk([bad] * 7 + [good] * 53).f2)
        self.assertIsNone(risk([good] * 59).f2)
        days = [bad] * 6 + [good] * 53 + [partial]
        self.assertEqual(risk(days).days, 54)
        self.assertIsNone(risk(days, complete_only=True).f2)
        self.assertAlmostEqual(risk(days).scale, math.sqrt((53 * 0.003**2 + 73e-6) / 54))

    def test_F2_04_order(self):
        x, expected = CASES["F2-04"]
        for stock in ("P", "Q"):
            moves = sparse({str(i): x["value"] for i in x[stock + "_bars"]})
            day = burst("d", moves)
            self.assertAlmostEqual(math.fsum(moves), float(expected["daily_sum"]))
            self.assertAlmostEqual(day.maximum, float(expected["J_plus"][stock]))
            self.assertAlmostEqual(day.squares, float(expected["sum_sq"]))

    def test_F2_05_06_positive_only_and_zero_risk(self):
        x, expected = CASES["F2-05"]
        negative = risk([burst("d", sparse(x["nonpositive_day_u"]))] * x["days"])
        self.assertEqual(negative.positive, 0)
        self.assertEqual(negative.f2, 0)
        self.assertEqual(burst("d", sparse(x["mixed_day_u"])).maximum,
                         float(expected["mixed_J_plus"]))
        zero = risk([burst("d", [0.0] * 75)] * CASES["F2-06"][0]["days"])
        self.assertEqual(zero.scale, 0)
        self.assertEqual(zero.reason, "zero_risk")
        self.assertIsNone(zero.f2)

    def test_F2_07_negative_tail_in_denominator(self):
        x, expected = CASES["F2-07"]
        values = sparse(x["case_A_day_u"])
        for name in ("A", "B"):
            if name == "B":
                values[39:51] = [-0.005] * 12
            stat = risk([burst("d", values)] * x["days"])
            self.assertEqual(stat.positive, float(expected[name]["J_plus"]))
            self.assertEqual(stat.scale, float(expected[name]["s"]))
            self.assertEqual(stat.f2, float(expected[name]["F2"]))

    def test_F2_08_deletion_requires_reconciliation(self):
        x, expected = CASES["F2-08"]
        gap = residual(float(x["stock_gap"]), float(x["market_gap"]), float(x["beta"]))
        moves = sparse({"1": x["stock_burst_window_sum"], "75": x["stock_other_bars_sum"]})
        stat = risk([burst("d", moves)] * 60)
        formation = dict(dates=["d"], f1=math.fsum(moves) + gap)
        self.assertAlmostEqual(deletion_example(formation, stat, same_basis=True),
                               float(expected["consistent_day"]["after_deleting_window"]))
        self.assertIsNone(deletion_example(formation, stat, same_basis=False))
        formation["dates"] = []
        self.assertIsNone(deletion_example(formation, stat, same_basis=True))
        paths = [[math.log1p(float(r)) for r in pair]
                 for pair in x["mismatch_basket_simple_intervals"].values()]
        daily_market = equal_weight([math.fsum(p) for p in paths])
        intraday = math.fsum(equal_weight(p) for p in zip(*paths))
        for value, field in [(daily_market, "daily_equal_weight_log"),
                             (intraday, "compounded_interval_log"),
                             (intraday - daily_market, "error_per_unit_beta")]:
            self.assertAlmostEqual(value, float(expected["reference_mismatch"][field]),
                                   delta=float(expected["tol"]))
