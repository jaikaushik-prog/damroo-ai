"""A3D Part 1 and Part 3: independent checks of C3A (F1-F4, membership, leakage).

Implementation under test: C3A at cbd3b2a (fortitude/factors), main 0e71fac.
Expected values come from the A3A/A3C fixtures (written before C3A existed)
and from hand derivations in this file. C3A's public pure functions and
Engine are called as the system under test, never as the oracle.

Run from the repository root:
    python -B -m unittest discover -s review_tests -p "test_a3d*.py" -v
"""
from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction as Fr
import json
from math import ceil, log
from pathlib import Path
import unittest

from fortitude.factors import Engine, Gates, Tape
from fortitude.factors.engine import feasibility, joint, prior_basket
from fortitude.factors.events import (STARTS, ShockClock, cutoff, defence, event_score,
                                      excursion, first_shock, recovery)
from fortitude.factors.formation import Momentum, burst, deletion_example, fit_beta, risk
from fortitude.factors.returns import adjacent, references

FIX = {c["id"]: c for c in json.loads(
    (Path(__file__).with_name("a3a_fixtures.json")).read_text(encoding="utf-8"))["cases"]}
P4 = (0.010, -0.004, 0.002, -0.006)
TOL = 1e-12


def my_slope(pairs):
    """Independent exact OLS slope on (stock, market) float pairs."""
    xs = [Fr(m) for r, m in pairs]
    ys = [Fr(r) for r, m in pairs]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return float(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs))


def my_q05(values):
    """Independent linear fifth percentile at zero-based 0.05(n-1)."""
    v = sorted(Fr(str(x)) for x in values if x is not None)
    h = Fr(len(v) - 1, 20)
    k = int(h)
    return v[k] if h == k else v[k] + (h - k) * (v[k + 1] - v[k])


def momentum_run(n=186, alpha=0.001, beta=1.2, missing=()):
    mom = Momentum()
    for s in range(n):
        m = P4[s % 4]
        mom.advance(f"d{s}", None if s in missing else alpha + beta * m, m)
    return mom


def flat_tape(price=100.0, turnover=1_000_000.0, eligible=True, missing_bars=()):
    vol = tuple(0.0 if k + 1 in missing_bars else 1000.0 for k in range(75))
    return Tape(price, price, (price,) * 75, vol, turnover, 2.5, eligible)


def weekdays(n, start=date(2001, 1, 1)):
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


# ================================================================ F1
class F1(unittest.TestCase):
    def test_constant_drift_intercept_fitted_but_not_subtracted(self):
        mom = momentum_run()
        s = mom.scores(60)
        self.assertIsNone(s["reason"])
        self.assertAlmostEqual(s["f1"], float(FIX["F1-01"]["expected"]["F1"]), delta=TOL)
        self.assertAlmostEqual(s["momentum"], float(FIX["F1-01"]["expected"]["M60"]), delta=TOL)
        last = mom.window[-1].fit
        self.assertAlmostEqual(last.slope, 1.2, delta=TOL)
        self.assertAlmostEqual(last.intercept, 0.001, delta=TOL)  # fitted, then excluded from F1

    def test_first_available_at_index_185(self):
        self.assertEqual(momentum_run(185).scores(60)["reason"], "formation_warmup")
        self.assertIsNone(momentum_run(186).scores(60)["reason"])

    def test_rolling_ols_excludes_current_observation(self):
        mom = Momentum()
        for s in range(126):
            mom.advance(f"d{s}", P4[s % 4], P4[s % 4])
        point = mom.advance("now", 0.10, 0.05)
        self.assertAlmostEqual(point.fit.slope, float(FIX["F1-03"]["expected"]["beta_hat_prior"]), delta=TOL)
        self.assertAlmostEqual(point.adjusted, float(FIX["F1-03"]["expected"]["e_current"]), delta=TOL)

    def test_each_date_keeps_its_own_historical_slope(self):
        mom = Momentum()
        pairs = []
        for s in range(200):  # beta 1.0 for 126 days, then 2.0
            m = P4[s % 4] * (1 + (s % 7) / 10)
            r = (1.0 if s < 126 else 2.0) * m + (0.0003 if s % 3 else -0.0002)
            point = mom.advance(f"d{s}", r, m)
            if s >= 126:
                self.assertAlmostEqual(point.fit.slope, my_slope(pairs[-126:]), delta=1e-10, msg=s)
            pairs.append((r, m))
        frozen = [p.fit.slope for p in mom.window]
        for s in range(200, 210):
            mom.advance(f"d{s}", 5.0 * P4[s % 4], P4[s % 4])  # later data must not revise earlier fits
        self.assertEqual([p.fit.slope for p in list(mom.window)[:50]], frozen[10:])

    def test_aligned_sample_and_109_110_111_pairs(self):
        prior = [(0.0005 + 1.5 * P4[s % 4], P4[s % 4]) for s in range(126)]
        miss10 = [(None, m) if s in range(0, 40, 4) else (r, m) for s, (r, m) in enumerate(prior)]
        self.assertAlmostEqual(fit_beta(miss10).slope, 1.5, delta=TOL)
        for gone, want in ((17, None), (16, 1.5), (15, 1.5)):  # 109, 110, 111 pairs
            p = [(None, m) if s in range(0, 4 * gone, 4) else (r, m) for s, (r, m) in enumerate(prior)]
            fit = fit_beta(p)
            self.assertEqual(fit.count, 126 - gone)
            if want is None:
                self.assertEqual((fit.slope, fit.reason), (None, "too_few_pairs"))
            else:
                self.assertAlmostEqual(fit.slope, want, delta=TOL)

    def test_zero_market_variance(self):
        fit = fit_beta([(0.001 + 1.2 * 0.002, 0.002)] * 126)
        self.assertEqual((fit.slope, fit.reason), (None, "zero_market_variance"))

    def test_60_58_54_missing_pairs_no_bridging(self):
        e = FIX["F1-07"]["expected"]
        one = momentum_run(missing={150, 151}).scores
        self.assertEqual((one(60)["observed"], one(60)["f1"], one(60)["reason"]), (58, None, "too_few_matched_dates"))
        self.assertAlmostEqual(one(58)["f1"], float(e["rule_58"]["F1"]), delta=TOL)
        self.assertAlmostEqual(one(58)["momentum"], float(e["rule_58"]["raw_same_dates"]), delta=TOL)
        today = momentum_run(missing={185}).scores
        self.assertIsNone(today(60)["f1"])
        self.assertIsNone(today(58)["f1"])
        two = momentum_run(missing={140, 141, 160, 161}).scores
        self.assertIsNone(two(58)["f1"])
        self.assertAlmostEqual(two(54)["f1"], float(e["two_missing"]["rule_54_diagnostic"]), delta=TOL)

    def test_J03_recovery_dates_after_one_missing_close(self):
        d = 200  # after warm-up (F1 first available at 185); breaks pairs d and d+1
        for t, want58, want60 in ((d + 1, False, False), (d + 2, True, False), (d + 60, True, False), (d + 61, True, True)):
            mom = momentum_run(t + 1, missing={d, d + 1})
            self.assertEqual((mom.scores(58)["f1"] is not None, mom.scores(60)["f1"] is not None),
                             (want58, want60), t)

    def test_missing_close_breaks_two_pairs_in_engine(self):
        names = ("X", "Y")
        cal = [(d, True) for d in weekdays(5)]
        eng = Engine(cal, names)
        stock = []
        for i, (d, _) in enumerate(cal):
            eng.advance(d, {"X": flat_tape(100.0 + i), "Y": flat_tape()} if i != 2 else {"Y": flat_tape()})
            stock.append(eng.snapshot(Gates(False, None, None))["diagnostics"]["X"]["today"]["point"]["stock"])
        self.assertEqual([x is None for x in stock], [True, False, True, True, False])
        self.assertAlmostEqual(stock[4], float(adjacent(103.0, 104.0)), delta=TOL)


# ================================================================ F2
def burst_days(day_u, n=60, usable=True):
    return [burst(f"d{i}", day_u, usable) for i in range(n)]


def u_day(nonzero):
    u = [0.0] * 75
    for k, v in nonzero.items():
        u[int(k) - 1] = float(v)
    return tuple(u)


class F2(unittest.TestCase):
    def test_70_windows_and_missing_predecessor(self):
        self.assertEqual(burst("d", u_day({}), True).candidates, 70)
        got = []
        for gone in ([11], [2], [1], [75], [11, 31, 51], [11, 31, 51, 61]):
            g = flat_tape(missing_bars=gone).grid()
            got.append(burst("d", g.moves, g.usable).candidates if g.usable else "day_ineligible")
        self.assertEqual(got, FIX["F2-03"]["expected"]["valid_windows"])

    def test_no_overnight_window_and_positive_only_numerator(self):
        r = risk(burst_days(u_day(FIX["F2-02"]["inputs"]["day_u"])))
        self.assertAlmostEqual(r.positive, 0.001, delta=TOL)
        self.assertAlmostEqual(r.f2, -1.0, delta=TOL)
        neg = risk(burst_days(u_day(FIX["F2-05"]["inputs"]["nonpositive_day_u"])))
        self.assertEqual(neg.positive, 0.0)
        self.assertEqual(neg.f2, 0.0)
        self.assertAlmostEqual(burst("d", u_day(FIX["F2-05"]["inputs"]["mixed_day_u"])).maximum, 0.006, delta=TOL)

    def test_ordering_and_denominator_with_negative_burst(self):
        P = burst("d", u_day({k: 0.005 for k in (1, 2, 3, 4, 5, 6)}))
        Q = burst("d", u_day({k: 0.005 for k in (1, 3, 5, 7, 9, 11)}))
        self.assertAlmostEqual(P.maximum, 0.030, delta=TOL)
        self.assertAlmostEqual(Q.maximum, 0.015, delta=TOL)
        self.assertAlmostEqual(P.squares, Q.squares, delta=1e-18)
        A = {str(k): 0.005 for k in (1, 2, 3, 4)}
        B = {**A, **{str(k): -0.005 for k in range(40, 52)}}
        self.assertAlmostEqual(risk(burst_days(u_day(A))).f2, -2.0, delta=TOL)
        self.assertAlmostEqual(risk(burst_days(u_day(B))).f2, -1.0, delta=TOL)

    def test_zero_scale_and_insufficient_history(self):
        self.assertEqual((risk(burst_days(u_day({}))).f2, risk(burst_days(u_day({}))).reason), (None, "zero_risk"))
        day = u_day({"3": 0.002})
        self.assertEqual(risk(burst_days(day, 59)).reason, "risk_warmup")
        short = burst_days(day, 53) + burst_days(day, 7, usable=False)
        self.assertEqual(risk(short).reason, "too_few_usable_days")
        self.assertIsNone(risk(burst_days(day, 54) + burst_days(day, 6, usable=False)).reason)


class F2Deletion(unittest.TestCase):
    def test_F2_08_exact_deletion_only_on_a_same_basis_formation_date(self):
        days = burst_days(u_day({"40": "0.0001"}), 59) + [burst("d59", u_day({str(k): 0.020 / 6 for k in range(10, 16)}))]
        conc = risk(days)
        self.assertEqual(conc.date, "d59")
        formation = dict(f1=0.023, dates=["d58", "d59"])
        self.assertAlmostEqual(deletion_example(formation, conc, same_basis=True), 0.003, delta=1e-15)
        self.assertIsNone(deletion_example(dict(f1=0.023, dates=["d58"]), conc, same_basis=True))
        self.assertIsNone(deletion_example(formation, conc, same_basis=False))


# ================================================================ F3
def slots(base="-0.001", **over):
    moves = [base] * 23
    for j, v in over.items():
        moves[int(j[1:])] = v
    return moves


class F3(unittest.TestCase):
    def test_23_eligible_starts(self):
        self.assertEqual(len(STARTS), 23)
        self.assertEqual((STARTS[0], STARTS[-1], STARTS[-1] + 9), (0, 66, 75))

    def test_q05_interpolation_and_exact_equality(self):
        def hist(base, step, n):
            return [str(Decimal(base) + Decimal(step) * k) for k in range(n)] + [None] * (126 - n)
        for h, cid in ((hist("-0.0040", "0.0001", 126), "F3-02"), (hist("-0.0030", "0.0001", 100), "F3-03")):
            c = cutoff(h)
            want = FIX[cid]["expected"] if cid == "F3-02" else FIX[cid]["expected"]["n100"]
            self.assertEqual(c.index, Decimal(want["index"]))
            self.assertEqual((c.q05, c.threshold), (Decimal(want["Q05"]), Decimal(want["threshold"])))
        self.assertIsNone(cutoff(hist("-0.0030", "0.0001", 99)).q05)
        calm = cutoff(hist("-0.0010", "0.00001", 126))
        self.assertEqual((calm.q05, calm.threshold), (Decimal("-0.0009375"), Decimal("-0.0020")))
        c17 = cutoff(["-0.0057"] * 7 + ["-0.0055"] + ["0"] * 118)
        self.assertEqual(c17.q05, Decimal("-0.00565"))
        path = [0.0] * 75
        ev = first_shock(slots(s0="-0.00565"), [c17.threshold] * 23, path)
        self.assertEqual((ev.status, ev.slot), ("completed", 0), "F3-17 equality qualifies")
        self.assertEqual(first_shock(slots(s0="-0.003375"), ["-0.003375"] * 23, path).status, "completed")
        self.assertEqual(first_shock(slots(s0="-0.003374"), ["-0.003375"] * 23, path).status, "no_event")

    def test_amended_AS3_first_shock_and_no_replacement(self):
        path = [0.0] * 75
        thr = ["-0.003"] * 23
        e7 = FIX["F3-07"]
        for key, v in e7["inputs"]["variants"].items():
            moves = slots(s3="-0.004", s1=v["move"])
            t = list(thr)
            t[1] = v["threshold"]
            ev = first_shock(moves, t, path)
            got = f"event_slot_{ev.slot}" if ev.status == "completed" else ev.status
            self.assertEqual(got, e7["expected"][key], key)
        ev = first_shock(slots(s3="-0.004", s7="-0.006"), thr, path)
        self.assertEqual((ev.status, ev.slot, ev.a), ("completed", 3, 9))
        broken = list(path)
        broken[13] = None  # slot 3 follow-up interval
        ev = first_shock(slots(s3="-0.004", s7="-0.006"), thr, broken)
        self.assertEqual((ev.status, ev.slot), ("missing_followup", 3), "slot 7 never replaces it")
        late = list(path)
        late[70] = None  # a later missing bar cannot touch an earlier completed shock
        self.assertEqual(first_shock(slots(s3="-0.004"), thr, late).status, "completed")

    def test_defence_scores_lagged_scale_and_valid_zero(self):
        ev = first_shock(slots(s0="-0.004"), ["-0.003"] * 23, [0.0] * 75)
        mk = [-0.004, -0.003, -0.003] + [0.0] * 6
        P = [x - y for x, y in zip([-0.001] * 3 + [0.001, 0, 0, 0, 0, 0], mk)] + [0.0] * 66
        Q = [x - y for x, y in zip([-0.001] * 3 + [-0.003, -0.003, -0.003, 0, 0, 0], mk)] + [0.0] * 66
        self.assertAlmostEqual(defence(ev, P, 0.02).value, 0.35, delta=TOL)
        self.assertAlmostEqual(defence(ev, Q, 0.02).value, -0.10, delta=TOL)
        self.assertAlmostEqual(defence(ev, Q, 0.02).immediate_only, 0.35, delta=TOL)
        self.assertEqual(defence(ev, [0.0] * 75, 0.02).value, 0.0, "a traded zero counts")
        stale = list(P)
        stale[1] = None
        self.assertEqual(defence(ev, stale, 0.02).reason, "missing_aligned_path")
        self.assertEqual(defence(ev, P, 0.02, usable=False).reason, "stock_day_screen")
        self.assertEqual(defence(ev, P, None).reason, "prior_risk_unavailable")

    def test_F3_10_stale_carried_prices_are_missing_not_zero(self):
        g = flat_tape(missing_bars=(4, 5, 6)).grid()   # price carried, volume zero
        self.assertTrue(g.usable)
        self.assertEqual([x is None for x in g.moves[:8]], [False] * 3 + [True] * 4 + [False])
        ev = first_shock(slots(s0="-0.004"), ["-0.003"] * 23, [0.0] * 75)
        self.assertEqual(defence(ev, list(g.moves), 0.02).reason, "missing_aligned_path")

    def test_median_minimum_and_window(self):
        sc = [float(x) for x in FIX["F3-14"]["inputs"]["scores"]]
        obs = [None] * 114 + sc
        self.assertAlmostEqual(event_score(obs, 12)["value"], 0.225, delta=TOL)
        self.assertEqual(event_score([None] * 115 + sc[:11], 12)["reason"], "too_few_events")
        self.assertEqual(event_score([None] * 125, 12)["reason"], "event_warmup")


# ================================================================ F4
class F4(unittest.TestCase):
    def test_state_machine_matches_fixtures(self):
        for cid in ("F4-01", "F4-04", "F4-05", "F4-13", "F4-14", "F4-15"):
            e = FIX[cid]["expected"]
            ev = excursion(FIX[cid]["inputs"]["log_levels"])
            want = {k: e[k] for k in ("a", "b", "c") if k in e}
            self.assertEqual(ev.status, e.get("status", "completed"), cid)
            self.assertEqual({k: getattr(ev, k) for k in want}, want, cid)
        self.assertEqual(excursion(FIX["F4-02"]["inputs"]["triggers"]).b, 2)
        self.assertEqual(excursion(FIX["F4-02"]["inputs"]["misses"]).status, "no_decline")
        self.assertEqual(excursion(FIX["F4-03"]["inputs"]["completes"]).c, 3)
        self.assertEqual(excursion(FIX["F4-03"]["inputs"]["short"]).status, "incomplete")
        six = FIX["F4-06"]["inputs"]["log_levels"] + ["-0.0020"] * 72
        self.assertEqual(excursion(six).status, "incomplete")
        for key, want in FIX["F4-07"]["expected"].items():
            if key in FIX["F4-07"]["inputs"]:
                self.assertEqual(excursion(FIX["F4-07"]["inputs"][key]).status, want, key)

    def test_overshoot_legs_and_stock_only_gap(self):
        ev = excursion(FIX["F4-04"]["inputs"]["log_levels"])
        u = [0.0, 0.0060, 0.0070]  # residual moves a..c sum to 0.0130 (stock 0.0150 minus market 0.0020)
        r = recovery(ev, u)
        self.assertAlmostEqual(r.value, 0.0130, delta=TOL)
        self.assertAlmostEqual(r.first + r.second, r.value, delta=TOL)
        self.assertEqual(recovery(ev, [0.0, None, 0.0070]).reason, "missing_aligned_path")

    def test_F4_11_round_trip_illustration_and_F4_12_median(self):
        ev = excursion(["0", repr(log(99 / 100)), "0"])
        self.assertEqual((ev.status, ev.a, ev.b, ev.c), ("completed", 0, 1, 2))
        m = [log(99 / 100), log(100 / 99)]
        for end, want in ((101, FIX["F4-11"]["expected"]["L_A"]), (99, FIX["F4-11"]["expected"]["L_B"])):
            u = [log(100 / 100) - m[0], log(end / 100) - m[1]]
            self.assertAlmostEqual(recovery(ev, u).value, float(want), delta=1e-15)
        L = [float(x) for x in FIX["F4-12"]["inputs"]["L"]]
        self.assertAlmostEqual(event_score([None] * 118 + L, 8)["value"], 0.002, delta=TOL)
        self.assertEqual(event_score([None] * 119 + L[:7], 8)["reason"], "too_few_events")

    def test_no_overnight_completion(self):
        from math import log
        day1 = ["0", str(log(99 / 100)), str(log(99.8 / 100))]
        self.assertEqual(excursion(day1).status, "incomplete")
        self.assertEqual(excursion(["0", "0"]).status, "no_decline", "the next day starts a fresh search")


# ================================================================ joint and membership
class JointAndMembership(unittest.TestCase):
    def test_joint_intersection_and_denominators(self):
        self.assertEqual(joint(set(range(1, 61)), set(range(41, 101))),
                         {"f3": 60, "f4": 60, "both": 20, "passes": False})
        self.assertEqual(feasibility([t in (1, 6, 11, 16) for t in range(1, 21)])["passes"], False)
        self.assertEqual(feasibility([True] * 4)["passes"], True)
        self.assertEqual(feasibility([t >= 6 for t in range(1, 11)])["share"], 0.5)

    def test_prior_basket_ranking_ties_and_minimum(self):
        trailing = {f"K{i:03d}": [1000.0] * 60 for i in range(103)}
        trailing["K050"] = [None] * 7 + [5000.0] * 53  # 53 valid values
        trailing["K051"] = [None] * 6 + [5000.0] * 54  # 54 valid values
        trailing["K052"] = [1000.0] * 59                # only 59 slots elapsed
        chosen, values = prior_basket(trailing)
        self.assertNotIn("K050", values)
        self.assertNotIn("K052", values)
        self.assertIn("K051", chosen)
        self.assertEqual(len(chosen), 100)
        self.assertNotIn("K102", chosen, "equal medians resolve by ascending key")
        self.assertIn("K101", chosen)

    def test_leave_one_out_at_the_coverage_floor(self):
        """Documents P03's literal rule (methodological risk R-3, not a defect)."""
        names = [f"M{i:02d}" for i in range(60)]
        paths = {s: (0.001 if i < 54 else None,) for i, s in enumerate(names)}
        common, own = references(paths, names)
        self.assertIsNotNone(common[0])           # 54 of 60 meets ceil(90%)
        self.assertIsNone(own["M00"][0])          # a valid member: 53 of 59 < 53.1
        self.assertIsNotNone(own["M59"][0])       # an invalid member keeps 54 of 59


# ================================================================ Part 3: engine leakage audit
class EngineLeakage(unittest.TestCase):
    """Synthetic engine runs. Oracles are hand-derived timings or metamorphic equalities."""

    @classmethod
    def setUpClass(cls):
        from examples.c3a.fixture import CALENDAR, NAMES, session
        cls.calendar, cls.names = CALENDAR, NAMES
        eng = Engine(CALENDAR, NAMES)
        prev, cls.markets = {}, []
        for i, (d, regular) in enumerate(CALENDAR):
            eng.advance(d, session(i, regular, prev))
            cls.markets.append((d, regular, eng.market))
            if i == len(CALENDAR) - 2:
                cls.before = eng.snapshot(Gates(True, True, True))
            if i == 340:
                cls.at_cut = eng.snapshot(Gates(True, True, True))
        cls.final = eng.snapshot(Gates(True, True, True))
        cls.final58 = eng.snapshot(Gates(True, True, True), minimum=58)

    def test_L5_thresholds_use_only_prior_regular_slots(self):
        regular = [(d, m) for d, r, m in self.markets if r]
        checked = 0
        for i in range(126, len(regular), 4):
            d, market = regular[i]
            for j in range(23):
                past = [regular[k][1]["slots"][j]["move"] for k in range(i - 126, i)]
                if sum(x is not None for x in past) >= 100:
                    self.assertEqual(Fr(str(market["slots"][j]["q05"])), my_q05(past), (d, j))
                    checked += 1
                else:
                    self.assertIsNone(market["slots"][j]["q05"], (d, j))
        self.assertGreater(checked, 300)

    def test_L5_first_shock_matches_independent_scan(self):
        for d, regular, market in self.markets:
            if not regular or market["shock"]["status"] == "warmup":
                continue
            status, slot = "no_event", None
            for j, s in enumerate(market["slots"]):
                m = s["move"]
                if m is None:
                    status, slot = "ambiguous_missing_move", j
                    break
                if Fr(str(m)) > Fr("-0.002"):
                    continue
                if s["threshold"] is None:
                    status, slot = "ambiguous_missing_threshold", j
                    break
                if Fr(str(m)) <= Fr(str(s["threshold"])):
                    status, slot = "event", j
                    break
            got = market["shock"]
            if status == "event":
                self.assertIn(got["status"], ("completed", "missing_followup"), d)
                self.assertEqual(got["slot"], slot, d)
            else:
                self.assertEqual((got["status"], got["slot"]), (status, slot), d)

    def test_L6_current_event_risk_excluded_from_its_denominator(self):
        for s in self.names[:20]:
            prior = self.final["diagnostics"][s]["today"]["prior_scale"]
            yesterday = self.before["diagnostics"][s]["f2"]["scale"]
            self.assertIsNotNone(prior, s)
            self.assertEqual(prior, yesterday, s)
            self.assertNotEqual(prior, self.final["diagnostics"][s]["f2"]["scale"], s)

    def test_event_expiry_and_common_event_times(self):
        regular = [d for d, r, _ in self.markets if r][-126:]
        times = {}
        for s in self.names:
            for rec in self.final["diagnostics"][s]["observations"]:
                self.assertIn(rec["date"], regular, (s, rec["date"]))
                times.setdefault(rec["date"], set()).add((json.dumps(rec["shock"]), json.dumps(rec["trip"])))
        self.assertTrue(times)
        self.assertTrue(all(len(v) == 1 for v in times.values()), "event clocks are common to all stocks")

    def test_J05_support_denominator_starts_at_structural_warmup(self):
        # Basket from index 61 (60 regular dates, day 44 special), slope history +126 live,
        # prior risk +60 regular, event participation through 126 regular dates: index 372.
        support = self.final["support"]["dates"]
        self.assertEqual(support[0]["date"], self.calendar[372][0])
        self.assertEqual([r["date"] for r in support], [d for d, _ in self.calendar[372:]])
        self.assertEqual(self.final["support"]["regular"]["dates"], 8)
        self.assertEqual(self.final["support"]["rebalance"]["dates"], 2)

    def test_L11_rebalance_phase_is_calendar_index_4_mod_5(self):
        """P2 finding: phase is hard-coded, matching config phase_index 4 only from 2015-02-02."""
        index = {d: i for i, (d, _) in enumerate(self.calendar)}
        for row in self.final["support"]["dates"]:
            self.assertEqual(row["rebalance"], index[row["date"]] % 5 == 4)

    def test_L2_L3_L7_membership_uses_previous_60_regular_dates_only(self):
        cal = [(d, True) for d in weekdays(116)]
        names = [f"A{i:02d}" for i in range(61)] + ["X"]
        eng = Engine(cal, names)
        prior_flags = {}
        for i, (d, _) in enumerate(cal):
            quotes = {s: flat_tape(turnover=1_000_000.0 + k) for k, s in enumerate(names[:-1])}
            quotes["X"] = flat_tape(turnover=9e9, eligible=i >= 60)
            eng.advance(d, quotes)
            if i in (59, 60, 113, 114, 115):
                row = {r["id"]: r for r in eng.snapshot(Gates(False, None, None))["panel"]["stocks"]}
                prior_flags[i] = (row["X"]["prior"], row["A00"]["prior"])
        # X first has 54 valid values in the 60 preceding regular dates at index 114.
        self.assertEqual(prior_flags, {59: (False, False), 60: (False, True), 113: (False, True),
                                       114: (True, True), 115: (True, True)})

    def test_L10_absence_reset_after_20_live_steps_only(self):
        """19 absent live steps keep the slope history; 20 start a fresh one (config absence_reset)."""
        def run(absent):
            cal = [(d, True) for d in weekdays(95)]
            names = [f"A{i:02d}" for i in range(61)] + ["X"]
            eng = Engine(cal, names)
            back = 70 + absent
            for i, (d, _) in enumerate(cal):
                quotes = {s: flat_tape(100.0 + 0.01 * (i % 3)) for s in names[:-1]}
                if not 70 <= i < back:
                    quotes["X"] = flat_tape(100.0 + 0.01 * (i % 5))
                eng.advance(d, quotes)
                if i == back:
                    today = eng.snapshot(Gates(False, None, None))["diagnostics"]["X"]["today"]["point"]
                    return today["fit"]["count"], today["stock"]
        # Pairs need the market reference, which needs the 60-date basket: days 60..69 only.
        self.assertEqual(run(19), (10, None))  # kept, and the first pair after the gap is unbridged
        self.assertEqual(run(20), (0, None))   # fresh history

    def test_L9_disappearing_member_leaves_basket_only_after_7_missing_slots(self):
        cal = [(d, True) for d in weekdays(80)]
        names = [f"A{i:02d}" for i in range(61)] + ["X"]
        eng = Engine(cal, names)
        flags = {}
        for i, (d, _) in enumerate(cal):
            quotes = {s: flat_tape() for s in names[:-1]}
            if i < 70:
                quotes["X"] = flat_tape(turnover=9e9)
            eng.advance(d, quotes)
            if i >= 70:
                row = {r["id"]: r for r in eng.snapshot(Gates(False, None, None))["panel"]["stocks"]}["X"]
                flags[i] = (row["prior"], row["eligible"])
        self.assertEqual(flags[76], (True, False))   # 54 valid of the previous 60: still a member
        self.assertEqual(flags[77], (False, False))  # 53 valid
        self.assertTrue(all(not e for _, e in flags.values()), "absent names stay in the panel, ineligible")

    def test_L3_same_day_liquidity_and_exclusion_do_not_move_todays_basket(self):
        def final(turnover, eligible):
            cal = [(d, True) for d in weekdays(66)]
            names = [f"A{i:03d}" for i in range(105)]
            eng = Engine(cal, names)
            for i, (d, _) in enumerate(cal):
                quotes = {s: flat_tape(turnover=1e6 + k) for k, s in enumerate(names)}
                if i == 65:
                    quotes["A000"] = flat_tape(turnover=turnover, eligible=eligible)
                eng.advance(d, quotes)
            snap = eng.snapshot(Gates(False, None, None))
            return {r["id"]: (r["prior"], r["traded_value"]) for r in snap["panel"]["stocks"]}, snap["market"]
        base, m0 = final(1e6, True)
        for t, e in ((9e12, True), (0.0, True), (1e6, False)):
            got, m1 = final(t, e)
            self.assertEqual(got, base, (t, e))
            self.assertEqual(m1, m0, (t, e))
        self.assertFalse(base["A000"][0], "A000 has the lowest median and ranks outside the top 100")

    def test_L4_advance_is_strictly_one_scheduled_step(self):
        cal = [(d, True) for d in weekdays(3)]
        eng = Engine(cal, ["X"])
        with self.assertRaises(ValueError):
            eng.advance(cal[1][0], {})
        eng.advance(cal[0][0], {})
        with self.assertRaises(ValueError):
            eng.advance(cal[0][0], {})

    def test_L8_live_clock_counts_outages_and_special_sessions(self):
        dates = [d for d, _ in self.calendar]
        f = self.final["diagnostics"]["SIM000"]["formation"]
        self.assertEqual(f["dates"], dates[-60:])
        self.assertEqual(f["observed"], 60)
        regular = [d for d, r in self.calendar if r]
        self.assertEqual(self.final["diagnostics"]["SIM000"]["f2"]["days"], 60)
        for s in self.names[:60]:
            err = self.final["diagnostics"][s]["today"]["reconciliation_error"]
            self.assertLess(abs(err), 1e-12, s)  # daily log return = overnight + 75 intraday moves

    def test_L8_missing_close_policies_in_example(self):
        d = self.final["diagnostics"]
        self.assertEqual((d["SIM060"]["formation"]["observed"], d["SIM060"]["formation"]["reason"]),
                         (58, "too_few_matched_dates"))
        self.assertEqual(d["SIM061"]["formation"]["reason"], "missing_current_pair")
        self.assertEqual(self.final["eligible"], 60)
        self.assertEqual(self.final58["eligible"], 61)

    def test_L1_L7_future_calendar_flags_cannot_change_an_earlier_snapshot(self):
        from examples.c3a.fixture import session
        cut = 340
        mutated = list(self.calendar)
        for i in range(cut + 1, len(mutated), 3):
            mutated[i] = (mutated[i][0], not mutated[i][1])
        eng = Engine(mutated, self.names)
        prev = {}
        for i in range(cut + 1):
            eng.advance(mutated[i][0], session(i, mutated[i][1], prev))
        got = json.dumps(eng.snapshot(Gates(True, True, True)), sort_keys=True, default=str)
        self.assertEqual(got, json.dumps(self.at_cut, sort_keys=True, default=str))


if __name__ == "__main__":
    unittest.main()
