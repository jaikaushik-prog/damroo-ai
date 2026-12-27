"""Exercise the synthetic reference and the three unchanged R2 counterexamples."""
from decimal import Decimal as D
import json
import math
from pathlib import Path
import unittest

from examples.c3a.boundaries import compare
from fortitude.factors.events import (
    STARTS, ShockClock, cutoff, defence, event_score, excursion, first_shock, log_levels,
    recovery,
)
from fortitude.factors.formation import burst, residual, risk
from fortitude.factors.returns import Tape

FILE = Path(__file__).resolve().parents[1] / "review_tests" / "a3a_fixtures.json"
CASES = {c["id"]: (c["inputs"], c["expected"])
         for c in json.loads(FILE.read_text(encoding="utf-8"))["cases"]}


def scan(current, threshold):
    return first_shock([current] + [0] * 22, [threshold] * 23, [current] + [0] * 74)


def time_at(k):
    h, m = divmod(9 * 60 + 15 + 5 * k, 60)
    return f"{h:02}:{m:02}"


class Shocks(unittest.TestCase):
    def test_F3_01_eligible_starts(self):
        x, expected = CASES["F3-01"]
        self.assertEqual(len(STARTS), expected["count"])
        self.assertEqual((time_at(STARTS[0]), time_at(STARTS[-1])), (x["first"], x["last"]))
        self.assertNotIn("15:00", map(time_at, STARTS))
        self.assertEqual(time_at(STARTS[-1] + 9), expected["last_follow_up_ends"])

    def test_F3_02_03_04_05_linear_Q05_and_equalities(self):
        for name, n, base, inc in [
            ("F3-02", 126, "-0.0040", "0.0001"),
            ("F3-03", 100, "-0.0030", "0.0001"),
            ("F3-04", 126, "-0.0010", "0.00001"),
        ]:
            expected = CASES[name][1]
            if n == 100:
                expected = expected["n100"]
            values = [D(base) + k * D(inc) for k in reversed(range(n))]
            history = [None] * (126 - n) + values
            q = cutoff(history)
            if "index" in expected:
                self.assertEqual(q.index, D(expected["index"]))
            self.assertEqual(q.q05, D(expected["Q05"]))
            self.assertEqual(q.threshold, D(expected["threshold"]))
            if n == 100:
                self.assertIsNone(cutoff(history[:-1] + [None]).threshold)
                self.assertIsNone(cutoff(values).threshold)
            else:
                x, want = CASES["F3-05" if name == "F3-02" else "F3-04"]
                actual = [scan(m, q.threshold).status for m in x["shocks"]]
                self.assertEqual(actual, ["completed" if y == "event" else y for y in want["events"]])

    def test_clock_strict_prior_slot_and_missing_expiry(self):
        clock = ShockClock()
        for i in range(126):
            path = ["-0.003"] + [0] * 74
            path[3] = None if i >= 100 else "-0.01"
            self.assertEqual(clock.advance(path)[0].status, "warmup")
        path = ["-0.004"] + [0] * 74
        path[3] = None
        event, _, cuts = clock.advance(path)
        self.assertEqual(event.slot, 0)
        self.assertEqual(cuts[0].threshold, D("-0.003"))
        self.assertEqual(cuts[1].threshold, D("-0.01"))
        self.assertIsNone(clock.advance(path)[2][1].threshold)

    def test_F3_06_07_08_first_only_amended_AS3(self):
        x, expected = CASES["F3-06"]
        moves = [x["slot_returns"].get(str(j), x["other_slots"]) for j in range(23)]
        thresholds = [x["thresholds_all_slots"]] * 23
        path = [0] * 75
        for j, value in enumerate(moves):
            path[3 * j] = value
        first = first_shock(moves, thresholds, path)
        self.assertEqual((first.slot, time_at(first.a)), (expected["event_slot"], expected["event_start"]))
        x, expected = CASES["F3-07"]
        for label, item in x["variants"].items():
            ms, qs = moves[:], thresholds[:]
            ms[1], qs[1] = item["move"], item["threshold"]
            output = first_shock(ms, qs, path)
            result = f"event_slot_{output.slot}" if output.status == "completed" else output.status
            self.assertEqual(result, expected[label])
        path[first.b + 1] = None
        lost = first_shock(moves, thresholds, path)
        self.assertEqual(lost.status, CASES["F3-08"][1]["market_follow_up_missing"])
        self.assertEqual(lost.slot, 3)
        stock = [0] * 75
        self.assertEqual(defence(first, stock, 0.02).value, 0)
        stock[first.b + 3] = None
        self.assertIsNone(defence(first, stock, 0.02).value)

    def test_F3_09_11_checkpoints_and_traded_zero(self):
        x, expected = CASES["F3-09"]
        market = list(map(float, x["market_shock_bars"] + x["market_follow_up"]))
        shock = scan(sum(market[:3]), "-0.002")
        for key in ("P", "Q"):
            stock = list(map(float, x[key]["shock"] + x[key]["follow_up"]))
            u = [residual(r, m, float(x["beta"])) for r, m in zip(stock, market)]
            result = defence(shock, u, float(x["s_prior"]))
            self.assertAlmostEqual(result.first, float(expected["A"]))
            self.assertAlmostEqual(result.second, float(expected["B"][key]))
            self.assertAlmostEqual(result.value, float(expected["h"][key]))
            self.assertAlmostEqual(result.immediate_only, float(expected["immediate_only"][key]))
        equal = [residual(m, m, 1) for m in market]
        self.assertEqual(defence(shock, equal, 0.02).value, float(CASES["F3-11"][1]["h"]))
        for scale in (None, 0, math.inf, math.nan):
            self.assertIsNone(defence(shock, equal, scale).value)

    def test_F3_10_12_stale_or_incomplete_path(self):
        event = scan("-0.01", "-0.002")
        for gaps in [range(9), [6], range(30, 34)]:
            grid = Tape(100, 100, (100,) * 75, tuple(int(i not in gaps) for i in range(75))).grid()
            result = defence(event, grid.moves, 0.02, grid.usable)
            self.assertIsNone(result.value)
            self.assertEqual(result.reason, "missing_aligned_path" if len(gaps) == 1
                             else "stock_day_screen")

    def test_F3_13_14_prior_risk_and_event_median(self):
        _, expected = CASES["F3-13"]
        past = [burst("d", [0.02] + [0] * 74)] * 60
        s = risk(past).scale
        self.assertEqual(s, float(expected["s_prior"]))
        self.assertNotEqual(s, risk(past[1:] + [burst("e", [0.1] + [0] * 74)]).scale)
        h = defence(scan("-0.01", "-0.002"), [0.007] + [0] * 8, s)
        self.assertAlmostEqual(h.value, float(expected["h_P"]))
        x, expected = CASES["F3-14"]
        values = [None] * 114 + list(map(float, x["scores"]))
        self.assertEqual(event_score(values, 12)["value"], float(expected["F3_12_events"]))
        self.assertIsNone(event_score(values[:-1] + [None], 12)["value"])
        self.assertIsNone(event_score(values[1:], 12)["value"])

    def test_F3_16_beta_error(self):
        x, expected = CASES["F3-16"]
        u = residual(float(x["M_A"]), float(x["M_A"]), 1 + float(x["delta"]))
        h = defence(scan(x["M_A"], "-0.002"), [u] + [0] * 8, float(x["s_prior"]))
        self.assertAlmostEqual(h.value, float(expected["h"]))
        penalties = [defence(scan("-0.01", "-0.002"), [0] * 3 + [float(b)] + [0] * 5, 1).value
                     for b in x["symmetric_B"]]
        self.assertEqual(sum(penalties) / 2, float(expected["mean_min0B"]))


class Excursions(unittest.TestCase):
    def test_F4_01_05_06_13_anchor_and_status(self):
        for key in ("F4-01", "F4-05", "F4-06", "F4-13"):
            x, expected = CASES[key]
            levels = x["log_levels"][:]
            if "rest_of_day" in x:
                levels.extend([levels[-1]] * (76 - len(levels)))
            event = excursion(levels)
            for attribute in ("status", "a", "b", "c"):
                if attribute in expected:
                    self.assertEqual(getattr(event, attribute), expected[attribute])
            if event.status != "completed":
                self.assertIsNone(recovery(event, [0] * 75).value)

    def test_F4_02_03_trigger_and_recovery_equality(self):
        x, expected = CASES["F4-02"]
        self.assertEqual(excursion(x["triggers"]).b, expected["triggers"]["b"])
        self.assertEqual(excursion(x["misses"]).status, expected["misses"])
        x, expected = CASES["F4-03"]
        self.assertEqual(excursion(x["completes"]).c, expected["completes"]["c"])
        self.assertEqual(excursion(x["short"]).status, expected["short"])

    def test_F4_04_overshoot_and_legs(self):
        x, expected = CASES["F4-04"]
        levels = list(map(D, x["log_levels"]))
        event = excursion(levels)
        market = [float(b - a) for a, b in zip(levels, levels[1:])]
        self.assertEqual(sum(market[event.a:event.c]), float(expected["market_sum_a_to_c"]))
        stock = [0, -0.01, float(x["stock_log_change_a_to_c"]) + 0.01]
        u = [residual(r, m, float(x["beta"])) for r, m in zip(stock, market)]
        result = recovery(event, u)
        self.assertAlmostEqual(result.value, float(expected["L"]))
        self.assertAlmostEqual(result.first, -0.006)
        self.assertAlmostEqual(result.second, 0.019)

    def test_F4_07_missing_before_or_after_trigger(self):
        x, expected = CASES["F4-07"]
        for variant, levels in x.items():
            event = excursion(levels)
            self.assertEqual(event.status, expected[variant])
            self.assertIsNone(recovery(event, [0] * 75).value)
        self.assertEqual(excursion(log_levels(["-0.004", None, "0.01"])).status,
                         "completion_unknown")

    def test_F4_08_10_common_times_stock_specific_reference(self):
        x, expected = CASES["F4-10"]
        event = excursion(CASES["F4-01"][0]["log_levels"])
        self.assertEqual((event.a, event.b, event.c), tuple(expected[k] for k in "abc"))
        change = residual(float(x["stock_log_change_a_to_c"]), float(x["loo_market_sum_a_to_c"]),
                          float(x["beta"]))
        u = [0] * 8
        u[event.a] = change
        self.assertAlmostEqual(recovery(event, u).value, float(expected["L"]))
        u[CASES["F4-08"][0]["stock_missing_bar"] - 1] = None
        self.assertIsNone(recovery(event, u).value)
        self.assertEqual(event.status, CASES["F4-08"][1]["market_status"])

    def test_F4_09_11_session_reset_and_round_trip(self):
        x, expected = CASES["F4-09"]
        levels = [math.log(float(p) / 100) for p in x["day1_prices"]]
        for value, label in zip(levels[1:], ("trigger_log", "close_log")):
            self.assertAlmostEqual(value, float(expected[label]), delta=float(expected["tol"]))
        self.assertEqual(excursion(levels).status, expected["day1_status"])
        self.assertEqual(excursion([math.log(float(x["day2_open"]) / 100)]).status, "no_decline")
        x, expected = CASES["F4-11"]
        market = [math.log(float(p) / 100) for p in x["market"]]
        event = excursion(market)
        for symbol in ("A", "B"):
            stock = [0, math.log(99.3 / 100), math.log(float(x[symbol + "_end"]) / 100)]
            u = [residual(stock[i] - stock[i - 1], market[i] - market[i - 1], float(x["beta"]))
                 for i in (1, 2)]
            self.assertAlmostEqual(recovery(event, u).value, float(expected["L_" + symbol]),
                                   delta=float(expected["tol"]))

    def test_F4_12_eight_observed_trips_and_expiry(self):
        x, expected = CASES["F4-12"]
        values = list(map(float, x["L"])) + [None] * 118
        score = event_score(values, 8)
        self.assertEqual(score["value"], float(expected["F4_8_trips"]))
        self.assertEqual(score["age"], 118)
        self.assertIsNone(event_score(values[1:] + [None], 8)["value"])

    def test_F3_17_F4_14_15_decimal_reference_vs_original_float(self):
        report = compare()["cases"]
        x, expected = CASES["F3-17"]
        q = cutoff(["-0.0057"] * 7 + ["-0.0055"] + [0] * 118)
        self.assertEqual((q.index, q.q05, q.threshold),
                         tuple(D(expected[k]) for k in ("index", "Q05", "threshold")))
        self.assertEqual(scan(x["shock"], q.threshold).status == "completed", expected["event"])
        self.assertEqual(report["F3-17"]["r2"], "no_shock")
        for key, original in (("F4-14", "incomplete"), ("F4-15", "no_decline")):
            x, expected = CASES[key]
            levels = log_levels(x["moves"])
            self.assertEqual(levels, list(map(D, x["log_levels"])))
            event = excursion(levels)
            for attribute, value in expected.items():
                self.assertEqual(getattr(event, attribute), value)
            self.assertEqual(report[key]["r2"], original)
            self.assertEqual(report[key]["reference"], expected["status"])
        for pair in report.values():
            self.assertNotEqual(D(pair["decimal"]), D(pair["r2_float"]))
