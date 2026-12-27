"""A3D Part 4: C3A -> R3A -> C2B integration checks through public functions.

The frozen C3B protocol (config/c3b.json, DECISIONS D10-D14) is checked against the decision
record and the reviewed contracts. C3A's common reference is rebuilt independently on the
synthetic example and fed to R3A. C3A snapshots go through the public C2B v1 freeze/decide
interface for the gate cases. The C3B runner itself (bb98cff, c266d2f) is tested black-box
in test_a3d_c3b_blackbox.py.

Run from the repository root:
    python -B -m unittest discover -s review_tests -p "test_a3d*.py" -v
"""
from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction as Fr
import json
from math import ceil, expm1, fsum, log, log1p
from pathlib import Path
import unittest

from examples.c3a.fixture import CALENDAR, NAMES, session
from fortitude.decisions import freeze
from fortitude.factors import Engine, Gates
from r3a.features import Day, cross_section, realized_variance, simple_history
from r3a.policy import ABSTAIN, decide

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config" / "c3b.json").read_text(encoding="utf-8"))


class FrozenConfiguration(unittest.TestCase):
    def test_release_window_and_schedule(self):
        c = CONFIG
        self.assertEqual((c["start"], c["end"], c["timezone"]), ("2015-02-02", "2021-12-31", "Asia/Kolkata"))
        self.assertLess(c["end"], "2022-01-01", "D10 keeps 2022 onward sealed")
        start = date.fromisoformat(c["start"])
        self.assertEqual(start.weekday(), 0)
        self.assertEqual(start + timedelta(days=c["phase_index"]), date.fromisoformat(c["signal_origin"]))
        self.assertEqual((c["stride"], c["phase_index"], c["entry_lag"], c["exit_lag"]), (5, 4, 1, 6))
        self.assertEqual(c["planned_signals"], 267)

    def test_factor_parameters_match_P03_AS7_AS8_D14(self):
        c = CONFIG
        self.assertEqual(c["f1_pair_minima"], [60, 58])
        self.assertEqual(c["availability_only"], 54)
        self.assertEqual((c["beta"], c["f2"], c["f3"], c["f4"]), ([126, 110], [60, 54], [126, 12], [126, 8]))
        u = c["universe"]
        self.assertEqual((u["top"], u["minimum"], u["lag_regular"], u["min_values"], u["absence_reset"],
                          u["reference_coverage_pct"], u["proxy_allowed"]), (100, 60, 60, 54, 20, 90, False))
        self.assertEqual(c["event_arithmetic"], "D11")

    def test_system_and_comparisons_match_D12_D13(self):
        c = CONFIG
        self.assertEqual(c["gate"], "R3A_SIMPLE_ONLY")
        self.assertEqual(c["weights"], [0.25] * 4)
        self.assertEqual(c["arms"], ["M", "MG", "B", "F", "U", "R", "O1", "O2", "O3", "O4", "O5"])
        self.assertEqual((c["primary"], c["secondary"]), ("F-B", "F-M"))
        self.assertEqual(sorted(map(tuple, c["runs"])), [(58, 20), (58, 40), (60, 20), (60, 40)])

    def test_execution_parameters_match_the_reviewed_C2B_contract(self):
        c = CONFIG
        self.assertEqual((c["initial_paise"], c["max_positions"], c["position_bp"], c["risk_bp"],
                          c["liquidity_bp"], c["stop_atr"], c["limit_pct"], c["drawdown_halt_bp"],
                          c["halt_mode"], c["same_open_proceeds"]),
                         (100_000_000, 10, 1000, 50, 50, 2, 102, 800, "block", False))


class ReferenceConsistency(unittest.TestCase):
    """Rebuild the final day's common reference without C3A code, then feed R3A."""

    @classmethod
    def setUpClass(cls):
        eng = Engine(CALENDAR, NAMES)
        prev, tapes = {}, []
        for i, (d, regular) in enumerate(CALENDAR):
            quotes = session(i, regular, prev)
            tapes.append(quotes)
            eng.advance(d, quotes)
        cls.engine, cls.tapes = eng, tapes
        cls.snap = eng.snapshot(Gates(True, True, True))

    @staticmethod
    def my_moves(tape):
        """75 intraday log moves: a zero-volume bar has no close; the opening needs bar 1."""
        if tape is None:
            return [None] * 75
        prices = [p if v and v > 0 else None for p, v in zip(tape.closes, tape.volume)]
        levels = [tape.opening if prices[0] is not None else None] + prices
        return [log(b / a) if a is not None and b is not None else None for a, b in zip(levels, levels[1:])]

    @staticmethod
    def my_mean(values, n):
        valid = [x for x in values if x is not None]
        return log1p(fsum(map(expm1, valid)) / len(valid)) if len(valid) >= ceil(Fr(9 * n, 10)) else None

    def test_basket_reference_slots_and_R3A_evidence(self):
        members = sorted(NAMES)  # all 62 have >= 54 of the previous 60 regular turnovers
        self.assertEqual(self.engine.prior, set(members))
        today, yesterday = self.tapes[-1], self.tapes[-2]
        daily = [log(today[s].close / yesterday[s].close) if s in today and s in yesterday else None
                 for s in members]
        self.assertEqual(self.snap["market"]["daily"], self.my_mean(daily, len(members)))
        grid = [self.my_moves(today.get(s)) for s in members]
        common = [self.my_mean([g[k] for g in grid], len(members)) for k in range(75)]
        self.assertNotIn(None, common)
        for j, slot in enumerate(self.snap["market"]["slots"]):
            want = sum(Decimal(repr(x)) for x in common[3 * j:3 * j + 3])
            self.assertEqual(slot["move"], want, j)
        # The same 75 moves and the same fixed members give R3A's current evidence.
        rv = realized_variance(common)
        self.assertEqual(rv, sum(Fr(Decimal(repr(x))) ** 2 for x in common))
        live = len(CALENDAR)
        closes = {s: [self.tapes[i][s].close if s in self.tapes[i] else None for i in range(live)] for s in members}
        sample = cross_section(closes)
        self.assertEqual((sample.members, sample.used), (62, 60))  # SIM060 gap on day 365, SIM061 absent today
        current = Day(True, common, self.snap["market"]["daily"] is not None).market(closes)
        self.assertEqual(current.gaps, ())
        self.assertEqual(current.sample.breadth, sample.breadth)


class GateHandoff(unittest.TestCase):
    """C3A snapshot -> public C2B freeze/decide. AS9 and D12 cases."""

    @classmethod
    def setUpClass(cls):
        eng = Engine(CALENDAR, NAMES)
        prev = {}
        for i, (d, regular) in enumerate(CALENDAR):
            eng.advance(d, session(i, regular, prev))
        cls.engine = eng

    def decisions(self, gates):
        snap = self.engine.snapshot(gates)
        frozen = freeze(snap["panel"]["date"], snap["panel"], snap["marks"], False)
        out = {}
        for arm in CONFIG["arms"]:
            decision, orders = frozen.decide(arm)
            out[arm] = (decision["reason"], tuple(decision["selected"]), len(orders))
        return out, frozen

    def test_F_equals_R_under_simple_only_gate(self):
        for flag in (True, False):
            out, _ = self.decisions(Gates(True, flag, flag))
            self.assertEqual(out["F"][1:], out["R"][1:], flag)
            self.assertEqual(out["F"][2] == 0, not flag)

    def test_admit_block_per_arm(self):
        out, frozen = self.decisions(Gates(True, False, True))
        blocked = {a for a, (reason, _, n) in out.items() if n == 0}
        self.assertEqual(blocked, {"MG", "B", "F", "O1", "O2", "O3", "O4"})
        self.assertEqual({out[a][0] for a in blocked}, {"F5_BLOCK"})
        admit, _ = self.decisions(Gates(True, True, True))
        for a in CONFIG["arms"]:
            self.assertEqual(out[a][1], admit[a][1], f"{a}: gates block entries, never rankings")
        out, _ = self.decisions(Gates(True, True, False))
        self.assertEqual({a for a, (_, _, n) in out.items() if n == 0}, {"R"})

    def test_missing_current_market_blocks_every_arm(self):
        out, _ = self.decisions(Gates(False, None, None))
        self.assertEqual({v for v in out.values()}, {("MARKET_UNAVAILABLE", (), 0)})

    def test_common_mask_and_policy_sensitivity(self):
        _, f60 = self.decisions(Gates(True, True, True))
        snap58 = self.engine.snapshot(Gates(True, True, True), minimum=58)
        f58 = freeze(snap58["panel"]["date"], snap58["panel"], snap58["marks"], False)
        self.assertEqual(len(f60.values), 60)
        self.assertEqual(set(f58.values) - set(f60.values), {"SIM060"})

    def test_nullable_abstention_is_not_representable_in_v1(self):
        """v1 cannot carry a per-arm ABSTAIN. C3B uses panel_v2/freeze_v2 (tested black-box)."""
        with self.assertRaises(ValueError):
            Gates(True, None, True)
        g = decide(Day(True, ["0.001"] * 75, True).market({f"S{i}": [100.0] * 50 for i in range(60)}),
                   simple_history([None] * 126))
        self.assertEqual(g.simple.decision, ABSTAIN)
        with self.assertRaises(ValueError):
            g.v1_flags()


if __name__ == "__main__":
    unittest.main()
