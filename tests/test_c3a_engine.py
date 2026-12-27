"""Past-only integration from synthetic tapes to C2B decisions, with no execution."""
from copy import deepcopy
from dataclasses import replace
import json
import math
from pathlib import Path
import unittest

from examples.c3a.fixture import CALENDAR, NAMES, session, smoke
from fortitude.factors import Engine, Gates, Tape
from fortitude.factors.engine import feasibility, joint, prior_basket
from fortitude.factors.returns import references

FILE = Path(__file__).resolve().parents[1] / "review_tests" / "a3a_fixtures.json"
CASES = {c["id"]: (c["inputs"], c["expected"])
         for c in json.loads(FILE.read_text(encoding="utf-8"))["cases"]}
OPEN = Gates(True, True, True)


class Boundaries(unittest.TestCase):
    def test_prior_60_regular_turnover_ties_and_count(self):
        values = {f"K{i:03}": [100] * 60 for i in range(102)}
        values["K001"] = [None] * 6 + [200] * 54
        values["K002"] = [None] * 7 + [500] * 53
        values["K003"] = [300] * 59
        members, medians = prior_basket(values)
        self.assertEqual(len(members), 100)
        self.assertEqual(medians["K001"], 200)
        self.assertNotIn("K002", medians)
        self.assertNotIn("K003", medians)
        values["K002"] = values["K003"] = [100] * 60
        self.assertEqual(prior_basket(values)[0], set(sorted(values)[:100]))

    def test_references_round_up_and_exclude_only_the_tested_member(self):
        keys = list(NAMES[:60])
        paths = {s: [math.log1p(0.2 if i == 0 else -0.1), 0 if i < 54 else None]
                 for i, s in enumerate(keys)}
        paths["OUT"] = [0.07, 0]
        common, loo = references(paths, set(keys))
        self.assertAlmostEqual(common[0], math.log1p((0.2 - 59 * 0.1) / 60))
        self.assertAlmostEqual(loo[keys[0]][0], math.log1p(-0.1))
        self.assertEqual(loo["OUT"], common)
        self.assertEqual(common[1], 0)             # 54/60
        self.assertIsNone(loo[keys[0]][1])         # 53/59
        self.assertEqual(loo[keys[-1]][1], 0)      # 54/59
        self.assertEqual(references(paths, keys[:-1])[0], (None, None))
        paths[keys[0]][0] = math.log1p(0.9)
        changed, without = references(paths, keys)
        self.assertNotEqual(changed[0], common[0])
        self.assertEqual(without[keys[0]], loo[keys[0]])

    def test_J_01_04_05_simultaneous_support_and_fixed_denominator(self):
        x, expected = CASES["J-01"]
        three = set(range(1, x["minimum"] + 1))
        four = set(range(41, x["basket"] + 1))
        self.assertEqual(joint(three, four), dict(f3=expected["A3"], f4=expected["A4"],
                                                 both=expected["both"], passes=expected["joint_passes"]))
        x, expected = CASES["J-04"]
        days = [i in x["eligible_dates"] for i in range(1, 21)]
        for key, mask in (("scheduled", days), ("rebalance", days[::x["rebalance_every"]])):
            result = feasibility(mask)
            self.assertEqual(result["share"], float(expected[key + "_share"]))
            self.assertEqual(result["passes"], expected[key + "_passes"])
        x, expected = CASES["J-05"]
        self.assertEqual(feasibility([i in x["successes"] for i in range(1, 11)])["share"],
                         float(expected["share"]))
        self.assertTrue(feasibility([False] + [True] * 4)["passes"])
        self.assertIsNone(feasibility([])["passes"])

    def test_special_outage_and_identity_restart(self):
        engine = Engine(CALENDAR, ["X"])
        tape = Tape(100, 100, (100,) * 75, (1,) * 75, 1000, 2)
        for i, (day, regular) in enumerate(CALENDAR[:67]):
            engine.advance(day, {"X": tape} if i < 46 or i == 66 else {})
            if i == 44:
                self.assertFalse(regular)
                self.assertEqual(engine.regular, 44)
                self.assertEqual(len(engine.histories["X"].daily.prior), 45)
                self.assertEqual(len(engine.histories["X"].bursts), 44)
                self.assertFalse(engine.snapshot(OPEN)["panel"]["stocks"][0]["eligible"])
            if i == 60:
                self.assertEqual(len(engine.histories["X"].daily.prior), 61)
                self.assertEqual(len(engine.histories["X"].bursts), 60)
        h = engine.histories["X"]
        self.assertEqual(len(h.daily.prior), 1)
        self.assertEqual(len(h.events), 1)
        self.assertIsNone(h.daily.window[0].stock)

    def test_explicit_calendar_and_external_reference(self):
        with self.assertRaises(ValueError):
            Tape(100, 100, (100,) * 74, (1,) * 74)
        with self.assertRaises(ValueError):
            Tape(100, 100, (100,) * 75, (math.nan,) * 75)
        with self.assertRaises(ValueError):
            Engine(CALENDAR[:2][::-1], ["X"])
        engine = Engine(CALENDAR, ["X"], external=True)
        day = CALENDAR[0][0]
        with self.assertRaises(ValueError):
            engine.advance(CALENDAR[1][0], {}, index_tape=Tape())
        with self.assertRaises(ValueError):
            engine.advance(day, {})
        tape = Tape(100, 100, (99, 100) + (100,) * 73)
        engine.advance(day, {}, index_tape=tape)
        self.assertEqual(engine.market["trip"]["c"], 2)
        engine.advance(CALENDAR[1][0], {}, index_tape=Tape())
        self.assertEqual(engine.market["trip"]["status"], "search_unavailable")
        engine.advance(CALENDAR[2][0], {}, index_tape=tape)
        self.assertIsNone(engine.market["daily"])
        interrupted = replace(tape, closes=(99, None, 100) + (100,) * 72)
        engine.advance(CALENDAR[3][0], {}, index_tape=interrupted)
        self.assertEqual(engine.market["trip"]["status"], "first_passage_unknown")
        self.assertIsNone(engine.histories["X"].latest["recovery"]["value"])
        interrupted = replace(tape, closes=(99, None) + (99,) * 73)
        engine.advance(CALENDAR[4][0], {}, index_tape=interrupted)
        self.assertEqual(engine.market["trip"]["status"], "completion_unknown")

    def test_early_common_clock_ignores_later_stock_quality(self):
        engine = Engine(CALENDAR, NAMES[:60])
        good = Tape(100, 100, (99, 100) + (100,) * 73, (1,) * 75, 100, 2)
        for day, _ in CALENDAR[:61]:
            engine.advance(day, dict.fromkeys(NAMES[:60], good))
        quotes = dict.fromkeys(NAMES[:60], replace(good, volume=(1,) * 71 + (0,) * 4))
        engine.advance(CALENDAR[61][0], quotes)
        self.assertEqual(engine.market["trip"]["c"], 2)
        self.assertEqual(engine.histories[NAMES[0]].latest["recovery"]["reason"], "stock_day_screen")


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        engine = Engine((*CALENDAR, ("2001-06-18", True)), NAMES)
        previous = {}
        for i, (day, regular) in enumerate(CALENDAR):
            engine.advance(day, session(i, regular, previous))
            if i == len(CALENDAR) - 2:
                cls.prior_scale = engine.snapshot(OPEN)["diagnostics"]["SIM000"]["f2"]["scale"]
        cls.engine = engine
        cls.previous = previous
        cls.strict = engine.snapshot(OPEN)

    def test_end_to_end_scores_and_missing_reasons(self):
        rows = {r["id"]: r for r in self.strict["panel"]["stocks"]}
        self.assertEqual(len(rows), 62)
        self.assertEqual(self.strict["eligible"], 60)
        self.assertTrue(all(rows[s]["prior"] for s in NAMES))
        self.assertTrue(rows["SIM060"]["eligible"])  # C2B checks missingness separately.
        self.assertEqual(rows["SIM060"]["missing"], ["momentum", "f1"])
        self.assertIsNone(rows["SIM061"]["signal_close"])
        diagnostics = self.strict["diagnostics"]
        self.assertEqual(diagnostics["SIM060"]["formation"]["observed"], 58)
        self.assertEqual(diagnostics["SIM061"]["reasons"]["f1"], "missing_current_pair")
        self.assertEqual(diagnostics["SIM000"]["today"]["prior_scale"], self.prior_scale)
        self.assertEqual(diagnostics["SIM000"]["f2"]["candidates"], 4200 - 7)
        self.assertEqual(diagnostics["SIM000"]["complete_grids"]["days"], 59)
        self.assertLess(abs(diagnostics["SIM000"]["today"]["reconciliation_error"]), 1e-13)
        self.assertEqual(rows["SIM000"]["traded_value"], "20000348.50")
        for k in ("momentum", "f1", "f2", "f3", "f4"):
            self.assertTrue(all(math.isfinite(rows[s][k]) for s in NAMES[:60]))
        self.assertEqual(self.strict["market"]["shock"]["status"], "completed")
        self.assertEqual(self.strict["market"]["trip"]["status"], "completed")
        self.assertEqual(self.strict["support"]["regular"]["dates"], 8)
        self.assertEqual(self.strict["support"]["rebalance"]["dates"], 2)
        self.assertEqual(self.strict["support"]["dates"][0]["date"], CALENDAR[372][0])
        self.assertEqual(self.engine.snapshot(OPEN, minimum=58)["eligible"], 61)
        with self.assertRaises(ValueError):
            self.engine.snapshot(OPEN, minimum=54)

    def test_c2b_freeze_supplied_gates_only(self):
        report = smoke(json.loads(json.dumps(self.strict, default=str, allow_nan=False)))
        self.assertEqual(report["mask"], 60)
        self.assertEqual({a["instructions"] for a in report["decisions"].values()}, {10})
        self.assertNotEqual(report["decisions"]["B"]["selected"], report["decisions"]["F"]["selected"])
        blocked = smoke(self.engine.snapshot(Gates(True, False, True)))["decisions"]
        self.assertEqual(blocked["F"]["reason"], "F5_BLOCK")
        self.assertEqual(blocked["B"]["instructions"], 0)
        self.assertEqual(blocked["R"]["instructions"], 10)
        absent = smoke(self.engine.snapshot(Gates(False, None, None)))["decisions"]
        self.assertEqual({a["reason"] for a in absent.values()}, {"MARKET_UNAVAILABLE"})
        with self.assertRaises(ValueError):
            Gates(True, None, True)

    def test_F3_15_future_mutation_all_scores_and_clocks(self):
        # Fork after the close. Change all prices, paths and availability tomorrow.
        baseline = json.dumps(self.strict, sort_keys=True, default=str)
        snapshots, futures = [], []
        for quotes in ({}, session(380, True, self.previous.copy())):
            engine = deepcopy(self.engine)
            snapshot = engine.snapshot(OPEN)
            engine.advance("2001-06-18", quotes)
            snapshots.append(json.dumps(snapshot, sort_keys=True, default=str))
            futures.append(engine.snapshot(OPEN))
        self.assertTrue(all(s == baseline for s in snapshots))
        self.assertNotEqual(futures[0]["market"]["shock"], futures[1]["market"]["shock"])
        self.assertNotEqual(futures[0]["panel"]["stocks"][0]["f1"],
                            futures[1]["panel"]["stocks"][0]["f1"])
        self.assertEqual(futures[0]["support"]["dates"][:-1], self.strict["support"]["dates"])
        self.assertEqual(futures[1]["support"]["dates"][:-1], self.strict["support"]["dates"])
        self.assertEqual(futures[0]["support"]["dates"][-1]["four_strict"], 0)
        self.assertGreater(futures[1]["support"]["dates"][-1]["four_strict"], 0)
