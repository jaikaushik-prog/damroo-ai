"""Consume Claude's independent A3C expectations unchanged."""
from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from .features import CrossSection, Market, cross_section, simple_history
from .hmm import (episodes, filter_step, forecast, hmm_blocks, stress_index,
                  variances_ok)
from .policy import ABSTAIN, ADMIT, BLOCK, FALLBACK, MISSING, SHORT, decide


FIXTURES = Path(__file__).resolve().parents[1] / "review_tests" / "a3a_fixtures.json"
CASES = {item["id"]: item for item in
         json.loads(FIXTURES.read_text(encoding="utf-8"))["cases"]}


def case(key):
    return CASES[key]["inputs"], CASES[key]["expected"]


def pair(values):
    return tuple(map(F, values))


class Acceptance(unittest.TestCase):
    def test_f5_01_to_05_filter_and_state_order(self):
        for i in range(1, 6):
            with self.subTest(case=i):
                data, expected = case(f"F5-{i:02}")
                t = data["T"]
                j = data.get("states", ["calm", "stress"]).index("stress")
                if i == 2:
                    p = pair(data["p"])
                elif i == 5:
                    for offset, basis in enumerate([(1, 0), (0, 1)]):
                        dist = basis
                        for _ in range(data["h"]):
                            dist = filter_step(dist, t)
                        self.assertEqual(dist, pair(expected["T3"][offset]))
                    p = data["p_prev"]
                    for _ in range(data["h"] - 1):
                        p = filter_step(p, t)
                    p = filter_step(p, t, data["b_after_gap"])
                    self.assertNotEqual(p, pair(CASES["F5-05"]["wrong"]["treat_as_adjacent_p"]))
                else:
                    p = filter_step(data["p_prev"], t, data["b"])
                    if i == 4:
                        self.assertEqual(p, filter_step(data["p_prev"], t))
                if "p" in expected:
                    self.assertEqual(p, pair(expected["p"]))
                if "q" in expected:
                    q = forecast(p[j], t[1-j][j], t[j][j])
                    self.assertEqual(q, F(expected["q"]))
                    if "decision" in expected:
                        self.assertEqual(hmm_blocks(q), expected["decision"] == "block")

    def test_f5_06_exact_decimal_boundaries(self):
        data, expected = case("F5-06")

        def check(p, column, target):
            for convert in (str, float):
                q = forecast(convert(p), *map(convert, column))
                self.assertEqual(q, F(target["q"]))
                self.assertEqual(hmm_blocks(q), target["decision"] == "block")

        for name in ("case_1", "case_2"):
            row = data[name]
            check(row["p"][1], row["T_stress_column"], expected[name])
        for name, p in data["stress_p_cases"].items():
            check(p, data["stress_column"], expected["stress_p_cases"][name])

    def test_f5_07_variances(self):
        data, expected = case("F5-07")
        for name, values in data["fits"].items():
            self.assertEqual(variances_ok(values), expected[name] == "pass_variance_check")

    def test_f5_08_separation(self):
        data, expected = case("F5-08")
        for gap in data["separations"]:
            self.assertEqual(stress_index([0, gap]) == 1, expected[gap] == "pass")
            self.assertEqual(stress_index([gap, 0]) == 0, expected[gap] == "pass")

    def test_f5_09_episodes(self):
        data, expected = case("F5-09")
        for name, target in expected.items():
            values = [{"S": "0.501", "C": "0.50", "-": None}[x] for x in data[name]]
            count = episodes(values)
            self.assertEqual(count, target["spells"], name)
            self.assertEqual(count >= 3, target["passes"], name)

    def test_f5_10_11_simple_and_fallback(self):
        for key, n in [("F5-10", 126), ("F5-11", 100)]:
            data, expected = case(key)
            prior = [F(i, 100000) for i in range(n)] + [None] * (126 - n)
            history = simple_history(prior)
            self.assertEqual(history.threshold, F(expected["RV80"]))
            for name, (rv, breadth) in data["cases"].items():
                market = Market(F(rv), CrossSection(100, 100, F(breadth), 0), True)
                result = decide(market, history)
                want = BLOCK if expected[name] == "block" else ADMIT
                self.assertEqual(result.simple.decision, want)
                self.assertEqual(result.f5.decision, want)
                self.assertEqual(result.f5.fallback, FALLBACK)
            short = simple_history(prior[:99] + [None] * 27)
            result = decide(market, short)
            for gate in (result.simple, result.f5):
                self.assertEqual((gate.decision, gate.missing_reason), (ABSTAIN, SHORT))
            self.assertEqual(result.ungated.decision, ADMIT)
            missing = decide(Market(None, market.sample, True), history)
            for gate in (missing.simple, missing.f5, missing.ungated):
                self.assertEqual((gate.decision, gate.missing_reason), (ABSTAIN, MISSING))

    def test_j_03_isolated_gap(self):
        _, expected = case("J-03")
        closes = [1] * 65 + [None] + [1] * 62
        members = {i: closes for i in range(60)}
        pairs = [bool(a and b) for a, b in zip(closes, closes[1:])]

        def restored(n):
            return next(k for k in range(62) if pairs[64+k] and sum(pairs[5+k:65+k]) >= n)

        strict, relaxed = restored(60), restored(58)
        breadth = next(k for k in range(62)
                       if cross_section(members, at=65+k).breadth is not None)
        self.assertEqual((f"d+{strict}", f"d+{relaxed}", f"d+{breadth}"),
                         (expected["strict_60"], expected["relaxed_58"],
                          expected["breadth_50_closes"]))
        self.assertEqual(strict - max(relaxed, breadth), expected["dates_gained_if_breadth_gates"])
