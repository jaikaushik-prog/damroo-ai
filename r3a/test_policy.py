"""Admission, eligibility and the narrow C2B boundary. No orders."""
from dataclasses import replace
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import unittest

from .features import CrossSection, Market, simple_history
from .hmm import Candidate, choose_month, episodes, filter_step, forecast
from .policy import ABSTAIN, ADMIT, BLOCK, FALLBACK, MISSING, SHORT, decide


def training():
    return ([0.8]*3 + [0.5]*5)*3 + [0.2]*228


def candidate(seed=11, ll=-3):
    return Candidate(seed, True, ll, [-0.5, 0.5], [[1, 1, 1], [1, 1, 0.000001]],
                     [[0.75, 0.25], [0.25, 0.75]], training())


MARKET = Market(F(1, 100), CrossSection(60, 60, F(1, 3), 0.1), True)
VALID = simple_history([0]*126)
SHORT_RV = simple_history([0]*99 + [None]*27)


class Eligibility(unittest.TestCase):
    def test_all_checks_and_252_live_vectors(self):
        item = candidate()
        model = choose_month([item]).selected
        self.assertEqual((model.seed, model.observations, model.spells), (11, 252, 3))
        for field, value, reason in [
            ("converged", False, "NOT_CONVERGED"),
            ("log_likelihood", float("inf"), "INVALID_LIKELIHOOD"),
            ("training_stress", training()[:-1] + [None], "TRAINING_SUPPORT"),
            ("training_stress", training() + [None]*253, "TRAINING_SUPPORT"),
            ("training_stress", [0.9]*252, "INSUFFICIENT_EPISODES"),
            ("training_stress", training() + [1.01], "INVALID_EVIDENCE"),
            ("transition", [[1, 0], [0.1, 1]], "INVALID_EVIDENCE"),
            ("mean_log_rv_z", [0, 0.9999], "INSUFFICIENT_SEPARATION"),
            ("variances", [[1, 1, 1], [1, 1, 0.00000099]], "INVALID_VARIANCE"),
            ("variances", [[1, 1], [1, 1, 1]], "INVALID_VARIANCE"),
        ]:
            with self.subTest(field=field, reason=reason):
                month = choose_month([replace(item, **{field: value})])
                self.assertIsNone(month.selected)
                self.assertEqual(month.rejected[11], reason)
        full = replace(item, training_stress=training() + [None]*252)
        self.assertEqual(choose_month([full]).selected.observations, 252)

    def test_missing_training_slots_are_never_episodes(self):
        path = training()
        path[17] = None  # the middle of the third stressed run
        path.append(0.4)  # still 252 observed days
        self.assertEqual(episodes(path), 2)
        month = choose_month([replace(candidate(), training_stress=path)])
        self.assertIsNone(month.selected)
        self.assertEqual(month.rejected[11], "INSUFFICIENT_EPISODES")
        self.assertEqual(decide(MARKET, VALID, month, {11: 0.1}).f5.fallback, FALLBACK)

    def test_short_run_does_not_restart_calm_count(self):
        self.assertEqual(episodes([1]*3 + [0]*2 + [1]*2 + [0]*3 + [1]*3), 2)
        self.assertEqual(episodes([1]*3 + [0]*4 + [1]*3 + [0] + [1]*3), 1)

    def test_ranking_only_by_prior_evidence(self):
        a, b, c = candidate(11, -1), candidate(23, -2), candidate(47, -3)
        a.variances[0][1] = float("nan")
        month = choose_month([c, a, b])
        self.assertEqual(month.selected.seed, 23)
        self.assertEqual(month.rejected[11], "INVALID_VARIANCE")
        self.assertEqual(choose_month([c, candidate(11, -3)]).selected.seed, 11)
        self.assertIsNone(choose_month([b, replace(c, training_stress=training()+[None])]).selected)
        for items in [(a, a), (candidate(7),)]:
            with self.assertRaises(ValueError):
                choose_month(items)
        # Current p for a rejected or lower-ranked seed cannot determine the chosen model.
        gates = decide(MARKET, VALID, month, {11: 0.1, 47: 0.2})
        self.assertEqual(gates.f5.fallback, FALLBACK)
        self.assertEqual(gates.hmm_missing, "MISSING_FILTERED_P")
        b.training_stress.clear()
        b.transition.clear()
        self.assertEqual(decide(MARKET, VALID, month, {23: 0.7}).q, F(3, 5))

    def test_relabel_and_exact_forecast(self):
        swapped = replace(candidate(), mean_log_rv_z=[0.5, -0.5],
                          transition=[[0.8, 0.2], [0.1, 0.9]])
        month = choose_month([swapped])
        self.assertEqual(month.selected.stress_index, 0)
        self.assertEqual(decide(MARKET, VALID, month, {11: 0.4}).q, F(38, 100))
        self.assertLess(forecast("0.69999999999999999999999", "0.25", "0.75"), F(3, 5))
        for bad in [1.01, -0.1, float("nan"), True]:
            with self.assertRaises(ValueError):
                forecast(bad, 0, 1)
        with self.assertRaises(ValueError):
            filter_step([1, 0], [[1, 0], [0, 1]], [0, 0])


class Policies(unittest.TestCase):
    def test_simple_and_f5_can_disagree(self):
        month = choose_month([candidate()])
        gates = decide(MARKET, VALID, month, {11: 0.69})
        self.assertEqual((gates.f5.decision, gates.f5.source), (ADMIT, "HMM"))
        self.assertEqual((gates.simple.decision, gates.simple.source), (BLOCK, "SIMPLE"))
        self.assertEqual(gates.v1_flags(), dict(market_available=True, f5=True, simple=False))
        self.assertEqual(decide(MARKET, VALID, month, {11: 0.7}).f5.decision, BLOCK)

    def test_no_history_hmm_usable(self):
        gates = decide(MARKET, SHORT_RV, choose_month([candidate()]), {11: 0.7})
        self.assertEqual(gates.f5.decision, BLOCK)
        self.assertEqual(gates.ungated.decision, ADMIT)
        self.assertEqual((gates.simple.decision, gates.simple.missing_reason), (ABSTAIN, SHORT))
        self.assertEqual(gates.panel_flags(), dict(market_available=True, f5=False, simple=None))
        with self.assertRaises(ValueError):
            gates.v1_flags()

    def test_no_history_no_hmm(self):
        gates = decide(MARKET, SHORT_RV)
        self.assertEqual(gates.ungated.decision, ADMIT)
        self.assertEqual(gates.f5.decision, ABSTAIN)
        self.assertEqual(gates.f5.missing_reason, SHORT)
        self.assertIsNone(gates.f5.fallback)
        self.assertEqual(gates.hmm_missing, "NO_ELIGIBLE_SEED")
        self.assertEqual(gates.panel_flags(), dict(market_available=True, f5=None, simple=None))

    def test_fallback_admit_block_and_invalid_p(self):
        month = choose_month([candidate()])
        for prior, action in [(VALID, BLOCK), (simple_history([1]*126), ADMIT)]:
            result = decide(MARKET, prior, month, {11: float("nan")})
            self.assertEqual(result.hmm_missing, "INVALID_FILTERED_P")
            self.assertEqual(result.f5.fallback, FALLBACK)
            self.assertEqual(result.f5.source, "SIMPLE")
            self.assertEqual(result.f5.decision, action)
            self.assertIsNone(result.f5.missing_reason)
            self.assertEqual(result.f5.decision, result.simple.decision)

    def test_missing_vector_overrides_even_eligible_hmm(self):
        gates = decide(replace(MARKET, rv=None), SHORT_RV, choose_month([candidate()]), {11: 1})
        self.assertEqual(gates.v1_flags(), dict(market_available=False, f5=None, simple=None))
        for result in (gates.f5, gates.ungated, gates.simple):
            self.assertEqual((result.decision, result.missing_reason), (ABSTAIN, MISSING))
        self.assertIsNone(gates.q)

    def test_malformed_evidence_never_issues_a_veto(self):
        for sample in (replace(MARKET.sample, dispersion=float("nan")),
                       replace(MARKET.sample, breadth=F(-1, 4)),
                       replace(MARKET.sample, members=59)):
            self.assertFalse(decide(replace(MARKET, sample=sample), VALID).market_available)
        self.assertFalse(decide(replace(MARKET, rv=float("inf")), VALID).market_available)
        fake = replace(VALID, valid=99)
        self.assertEqual(decide(MARKET, fake).simple.missing_reason, SHORT)

    def test_c2b_v1_input_boundary_only(self):
        # Check only the existing input validator with empty synthetic stocks.
        from fortitude.decisions import freeze

        def parse(flags):
            return freeze("S0", dict(date="S0", stocks=[], **flags), {}, False)

        parse(decide(MARKET, VALID).v1_flags())
        parse(decide(replace(MARKET, daily_reference=False), VALID).v1_flags())
        short = decide(MARKET, SHORT_RV)
        with self.assertRaises(ValueError):
            short.v1_flags()
        with self.assertRaisesRegex(ValueError, "predetermined gate decisions"):
            parse(short.panel_flags())

    def test_json_reproduction(self):
        here = Path(__file__).resolve().parent
        command = [sys.executable, "-B", "-m", "r3a"]
        data = (here / "example.in.json").read_text()
        expected = (here / "example.out.json").read_text()
        proc = subprocess.run(command, input=data, capture_output=True, check=True,
                              text=True, cwd=here.parent)
        self.assertEqual(proc.stdout, expected)
        result = json.loads(proc.stdout)
        self.assertEqual(result["gates"]["simple"]["missing_reason"], SHORT)
        self.assertEqual(result["gates"]["f5"]["decision"], ADMIT)
        self.assertIsNone(result["c2b_v1"])
        self.assertNotEqual(subprocess.run(command, input=data.replace("synthetic", "other"),
                                          capture_output=True, text=True,
                                          cwd=here.parent).returncode, 0)
