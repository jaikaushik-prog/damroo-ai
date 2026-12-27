"""A3D Part 2: independent checks of R3A (F5 evidence, simple gate, HMM eligibility, policy).

Implementation under test: r3a/ at 0d06c2c (main 0e71fac). Expected values are the
A3A/A3C F5 fixtures and hand derivations in exact fractions. No model is fitted:
every likelihood, variance and filtered probability below is supplied.

Run from the repository root:
    python -B -m unittest discover -s review_tests -p "test_a3d*.py" -v
"""
from decimal import Decimal
from fractions import Fraction as Fr
import json
from pathlib import Path
import subprocess
import sys
import unittest

from r3a.features import (CrossSection, Day, Market, cross_section, evidence_at, log_rv,
                          realized_variance, simple_history)
from r3a.hmm import (Candidate, choose_month, episodes, filter_step, forecast, hmm_blocks,
                     stress_index, variances_ok)
from r3a.policy import (ABSTAIN, ADMIT, BLOCK, FALLBACK, MISSING, SHORT, Outcome, decide,
                        simple_gate)

FIX = {c["id"]: c for c in json.loads(
    (Path(__file__).with_name("a3a_fixtures.json")).read_text(encoding="utf-8"))["cases"]}
T = [["0.9", "0.1"], ["0.2", "0.8"]]


def market(rv="0.0005", breadth="0.5", used=60, members=60, sd=0.01, daily=True):
    return Market(None if rv is None else Fr(rv),
                  CrossSection(members, used, None if breadth is None else Fr(breadth), sd), daily)


def ramp(n, step="0.00001", slots=126):
    return [str(Decimal(step) * k) for k in range(n)] + [None] * (slots - n)


def spells(code):
    return [None if ch == "-" else ("0.9" if ch == "S" else "0.1") for ch in code]


def candidate(seed, ll="-100", stress=None, **over):
    base = dict(seed=seed, converged=True, log_likelihood=ll, mean_log_rv_z=["0", "1.5"],
                variances=[["0.8", "0.02", "0.5"], ["0.8", "0.02", "0.5"]],
                transition=[["0.75", "0.25"], ["0.25", "0.75"]],
                training_stress=stress or spells("SSSCCCCCSSSCCCCCSSS" + "C" * 233))
    base.update(over)
    return Candidate(**base)


# ================================================================ features
class Evidence(unittest.TestCase):
    def test_75_complete_intervals(self):
        self.assertEqual(realized_variance(["0.001"] * 75), Fr(75, 1_000_000))
        self.assertIsNone(realized_variance(["0.001"] * 74))
        self.assertIsNone(realized_variance(["0.001"] * 74 + [None]))
        self.assertEqual(realized_variance(["0"] * 75), 0, "a complete flat grid is valid")
        self.assertEqual(log_rv(0), log_rv(Fr(1, 10**12)))

    def _closes(self, names, length=50, gap=None, rising=0):
        out = {}
        for i in range(names):
            series = [100.0] * length
            if i < rising:
                series[-1] = 101.0
            if gap is not None and i == 0:
                series[gap] = None
            out[f"S{i:02d}"] = series
        return out

    def test_59_60_constituent_boundary_and_breadth_equality(self):
        sixty = cross_section(self._closes(60, rising=24))
        self.assertEqual((sixty.used, sixty.breadth), (60, Fr(2, 5)))   # equal-to-SMA names are not above
        fiftynine = cross_section(self._closes(60, gap=-1, rising=24))
        self.assertEqual((fiftynine.members, fiftynine.used, fiftynine.breadth), (60, 59, None))

    def test_49_50_consecutive_closes(self):
        self.assertEqual(cross_section(self._closes(60, length=50, gap=0)).used, 59)   # 49 consecutive
        self.assertEqual(cross_section(self._closes(60, length=51, gap=0)).used, 60)   # 50 after the gap
        self.assertEqual(cross_section(self._closes(60, length=49)).used, 0)

    def test_J03_breadth_returns_50_closes_after_a_gap(self):
        d = 10
        for t, used in ((d + 49, 59), (d + 50, 60)):
            closes = self._closes(60, length=t + 1, gap=d)
            self.assertEqual(cross_section(closes).used, used, t)

    def test_simple_history_99_100_and_interpolation(self):
        h = simple_history(ramp(126))
        self.assertEqual((h.slots, h.valid, h.threshold), (126, 126, Fr(FIX["F5-10"]["expected"]["RV80"])))
        h = simple_history(ramp(100))
        self.assertEqual((h.valid, h.threshold), (100, Fr(FIX["F5-11"]["expected"]["RV80"])))
        self.assertIsNone(simple_history(ramp(99)).threshold)
        self.assertIsNone(simple_history(ramp(125, slots=125)).threshold, "126 scheduled slots required")

    def test_current_rv_excluded_and_special_days_skipped(self):
        names = {f"S{i:02d}": [100.0] * 140 for i in range(60)}

        def grid(j):
            return Day(True, [str(Decimal("0.0001") * (j + 1))] * 75, True)
        days = [grid(j) for j in range(140)]
        days[130] = Day(False, None, True)          # special session: not an RV slot
        days[120] = Day(True, None, True)           # regular outage: a slot without a value
        _, h0 = evidence_at(days, names, 139)
        self.assertEqual((h0.slots, h0.valid), (126, 125))  # regular days 12..129 and 131..138
        flat = Day(True, ["0"] * 75, True)
        m1, h1 = evidence_at(days[:139] + [flat], names, 139)
        self.assertEqual((h1, m1.rv), (h0, 0), "today's RV never enters its own percentile")
        self.assertNotEqual(evidence_at(days[:138] + [flat, days[139]], names, 139)[1], h0)
        big = Day(True, ["0.05"] * 75, True)  # moves the oldest (smallest) value above P80
        self.assertEqual(evidence_at(days[:11] + [big] + days[12:], names, 139)[1], h0, "day 11 is outside")
        self.assertNotEqual(evidence_at(days[:12] + [big] + days[13:], names, 139)[1], h0, "day 12 is inside")


# ================================================================ simple gate
class SimpleGate(unittest.TestCase):
    def setUp(self):
        self.h126 = simple_history(ramp(126))   # RV80 = 0.001
        self.h100 = simple_history(ramp(100))   # RV80 = 0.000792

    def test_F5_10_and_F5_11_boundaries(self):
        for h, cid in ((self.h126, "F5-10"), (self.h100, "F5-11")):
            for key, (rv, b) in FIX[cid]["inputs"]["cases"].items():
                want = FIX[cid]["expected"][key]
                got = simple_gate(market(rv, b), h).decision
                self.assertEqual(got, {"admit": ADMIT, "block": BLOCK}[want], (cid, key))

    def test_missing_market_versus_missing_history(self):
        short = simple_history(ramp(99))
        self.assertEqual(simple_gate(market("0.01", "0.1"), short), Outcome(ABSTAIN, "NONE", SHORT))
        for broken in (market(rv=None), market(breadth=None), market(used=59), market(sd=None), market(daily=False)):
            out = simple_gate(broken, self.h126)
            self.assertEqual((out.decision, out.missing_reason), (ABSTAIN, MISSING))
            g = decide(broken, self.h126)
            self.assertFalse(g.market_available)
            self.assertEqual({g.f5.decision, g.simple.decision, g.ungated.decision}, {ABSTAIN})
            self.assertEqual(g.panel_flags(), dict(market_available=False, f5=None, simple=None))


# ================================================================ HMM
class HMM(unittest.TestCase):
    def test_filtering_and_forecasts(self):
        e = FIX["F5-01"]["expected"]
        p = filter_step(FIX["F5-01"]["inputs"]["p_prev"], T, FIX["F5-01"]["inputs"]["b"])
        self.assertEqual(p, tuple(Fr(x) for x in e["p"]))
        self.assertEqual(forecast(p[1], "0.1", "0.8"), Fr(e["q"]))
        relabel = filter_step(["0.4", "0.6"], [["0.8", "0.2"], ["0.1", "0.9"]], ["2.0", "0.5"])
        self.assertEqual(forecast(relabel[0], "0.1", "0.8"), Fr(e["q"]))
        self.assertEqual(filter_step(["0.6", "0.4"], T), (Fr(31, 50), Fr(19, 50)))
        gap = filter_step(filter_step(filter_step(["0.6", "0.4"], T), T), T, ["0.5", "2.0"])
        self.assertEqual(gap, tuple(Fr(x) for x in FIX["F5-05"]["expected"]["p"]))
        self.assertEqual(forecast(gap[1], "0.1", "0.8"), Fr(FIX["F5-05"]["expected"]["q"]))
        self.assertEqual(forecast("0.75", "0.10", "0.85"), Fr("0.6625"))

    def test_exact_q_060(self):
        c = FIX["F5-06"]["inputs"]
        self.assertEqual(forecast(0.5, 0.4, 0.8), Fr(3, 5))
        self.assertEqual(forecast(0.70, 0.25, 0.75), Fr(3, 5))      # binary64 0.3*0.25+0.7*0.75 is not used
        for key, p in c["stress_p_cases"].items():
            want = FIX["F5-06"]["expected"]["stress_p_cases"][key]
            q = forecast(float(p), 0.25, 0.75)
            self.assertEqual((q, hmm_blocks(q)), (Fr(want["q"]), want["decision"] == "block"), key)

    def test_numerical_eligibility(self):
        for key, (a, b) in FIX["F5-07"]["inputs"]["fits"].items():
            self.assertEqual(variances_ok([a, b]), FIX["F5-07"]["expected"][key] == "pass_variance_check", key)
        self.assertIsNone(stress_index(["0", "0.9"]))
        self.assertEqual(stress_index(["0", "1.0"]), 1)
        self.assertEqual(stress_index(["1.0", "0"]), 0)

    def test_episode_separation_across_missing_observations(self):
        for key, code in FIX["F5-09"]["inputs"].items():
            if key == "legend":
                continue
            self.assertEqual(episodes(spells(code)), FIX["F5-09"]["expected"][key]["spells"], key)

    def test_month_selection(self):
        m = choose_month([candidate(11), candidate(23)])
        self.assertEqual((m.selected.seed, m.rejected), (11, {47: "NOT_SUPPLIED"}), "tie resolves in seed order")
        self.assertEqual(choose_month([candidate(11), candidate(23, ll="-99")]).selected.seed, 23)
        e = choose_month([candidate(11)]).selected
        self.assertEqual((e.stress_index, e.calm_to_stress, e.stress_to_stress, e.observations, e.spells),
                         (1, Fr(1, 4), Fr(3, 4), 252, 3))
        bad = {
            "NOT_CONVERGED": candidate(11, converged=False),
            "INVALID_LIKELIHOOD": candidate(11, ll="NaN"),
            "TRAINING_SUPPORT": candidate(11, stress=spells("SSSCCCCCSSSCCCCCSSS" + "C" * 232)),
            "INVALID_VARIANCE": candidate(11, variances=[["0.8", "0.00000099", "0.5"], ["0.8", "0.02", "0.5"]]),
            "INSUFFICIENT_SEPARATION": candidate(11, mean_log_rv_z=["0", "0.99"]),
            "INSUFFICIENT_EPISODES": candidate(11, stress=spells("SSSCCCCSSSCCCCCSSS" + "C" * 234)),
        }
        for reason, c in bad.items():
            self.assertEqual(choose_month([c]).rejected[11], reason)
        self.assertEqual(choose_month([candidate(11, stress=[None] * 253 + spells("SSSCCCCCSSSCCCCCSSS" + "C" * 233))]).rejected[11],
                         "TRAINING_SUPPORT", "505 steps exceed the 504-step window")
        mixed = spells("SSSCCCCCSSSCCCCCSSS" + "C" * 232 + "-C")
        m = choose_month([candidate(11), candidate(23, stress=mixed)])
        self.assertIsNone(m.selected)
        self.assertEqual(m.rejected, {11: "INCOMPARABLE_WINDOWS", 23: "INCOMPARABLE_WINDOWS", 47: "NOT_SUPPLIED"})
        for dup in ([candidate(11), candidate(11)], [candidate(12)]):
            with self.assertRaises(ValueError):
                choose_month(dup)


# ================================================================ policy
class Policy(unittest.TestCase):
    def setUp(self):
        self.month = choose_month([candidate(11)])
        self.h = simple_history(ramp(126))

    def test_supplied_probability_drives_f5_without_reselection(self):
        g = decide(market(), self.h, self.month, {11: "0.70"})
        self.assertEqual((g.f5.decision, g.f5.source, g.q), (BLOCK, "HMM", Fr(3, 5)))
        self.assertEqual((g.simple.decision, g.ungated.decision), (ADMIT, ADMIT))
        g = decide(market(), self.h, self.month, {11: "0.69"})
        self.assertEqual((g.f5.decision, g.q), (ADMIT, Fr("0.595")))
        g = decide(market(), self.h, self.month, {23: "0.99"})
        self.assertEqual((g.f5.source, g.f5.fallback, g.hmm_missing), ("SIMPLE", FALLBACK, "MISSING_FILTERED_P"))

    def test_fallback_provenance_and_abstention(self):
        veto = market("0.00101", "0.39")
        g = decide(veto, self.h)
        self.assertEqual((g.f5.decision, g.f5.source, g.f5.fallback, g.hmm_missing),
                         (BLOCK, "SIMPLE", FALLBACK, "NO_ELIGIBLE_SEED"))
        g = decide(veto, self.h, self.month, {11: "1.5"})
        self.assertEqual((g.f5.decision, g.hmm_missing), (BLOCK, "INVALID_FILTERED_P"))
        short = simple_history(ramp(99))
        g = decide(veto, short)
        self.assertEqual((g.f5.decision, g.f5.missing_reason, g.f5.fallback), (ABSTAIN, SHORT, None))
        self.assertEqual(g.ungated.decision, ADMIT, "insufficient history affects only the required gates")
        g = decide(veto, short, self.month, {11: "0.1"})
        self.assertEqual((g.f5.decision, g.f5.source, g.simple.decision), (ADMIT, "HMM", ABSTAIN))

    def test_nullable_contract(self):
        g = decide(market(), simple_history(ramp(99)), self.month, {11: "0.1"})
        self.assertEqual(g.panel_flags(), dict(market_available=True, f5=True, simple=None))
        with self.assertRaises(ValueError):
            g.v1_flags()
        self.assertEqual(decide(market(), self.h).v1_flags(), dict(market_available=True, f5=True, simple=True))


class PublicInterface(unittest.TestCase):
    def test_cli_reproduces_the_published_example_byte_for_byte(self):
        root = Path(__file__).resolve().parents[1]
        run = subprocess.run([sys.executable, "-B", "-m", "r3a"], cwd=root, capture_output=True, check=True,
                             input=(root / "r3a" / "example.in.json").read_bytes())
        self.assertEqual(run.stdout.replace(b"\r\n", b"\n"),
                         (root / "r3a" / "example.out.json").read_bytes().replace(b"\r\n", b"\n"))

if __name__ == "__main__":
    unittest.main()
