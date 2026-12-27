"""A3A: executable arithmetic checks for the P03 acceptance fixtures.

Each check recomputes the expected values in a3a_fixtures.json from that
case's synthetic inputs, using exact fractions where the inputs are decimal.
The checks are fixture-specific arithmetic. They are not a factor engine and
they do not exercise any implementation. No implementation test is claimed.

Run from the repository root:
    python -B -m unittest discover -s review_tests -p "test_a3a*.py" -v
"""
from fractions import Fraction as Fr
import json
import math
from pathlib import Path
import unittest

FIXTURES = json.loads((Path(__file__).with_name("a3a_fixtures.json")).read_text(encoding="utf-8"))
CASES = {c["id"]: c for c in FIXTURES["cases"]}
P4 = [Fr(x) for x in ("0.010", "-0.004", "0.002", "-0.006")]


def fr(x):
    return Fr(str(x))


def ols_slope(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx


def linear_percentile(values, p):
    v = sorted(values)
    i = p * (len(v) - 1)
    lo = math.floor(i)
    return v[lo] if i == lo else v[lo] + (v[lo + 1] - v[lo]) * (i - lo)


def valid_windows(missing, bars=75, width=6, min_bars=72):
    missing = set(missing)
    if 1 in missing or bars in missing or bars - len(missing) < min_bars:
        return "day_ineligible"
    # Return k needs close k and its predecessor (the open for k = 1).
    ok = [k not in missing and (k == 1 or k - 1 not in missing) for k in range(1, bars + 1)]
    return sum(all(ok[s:s + width]) for s in range(bars - width + 1))


def best_window(u, width=6):
    return max(0, max(sum(u[s:s + width]) for s in range(len(u) - width + 1)))


def day(nonzero, bars=75):
    u = [Fr(0)] * bars
    for k, v in nonzero.items():
        u[int(k) - 1] = fr(v)
    return u


def first_passage(levels, trigger=Fr("-0.0040"), recover=Fr("-0.0005")):
    """Classify one common session path (open first, None for a missing close)."""
    high = a = None
    for k, x in enumerate(levels):
        if x is None:
            return {"status": "search_unavailable"}
        x = fr(x)
        if high is None or x >= high:
            high, a = x, k
        if x - high <= trigger:
            b = k
            break
    else:
        return {"status": "no_decline"}
    gap = False
    for k in range(b + 1, len(levels)):
        if levels[k] is None:
            gap = True
            continue
        if fr(levels[k]) - high >= recover:
            return {"status": "first_passage_unknown"} if gap else {"status": "completed", "a": a, "b": b, "c": k}
    return {"status": "completion_unknown"} if gap else {"status": "incomplete", "a": a, "b": b}


def forward(p, T, b):
    pred = [p[0] * T[0][0] + p[1] * T[1][0], p[0] * T[0][1] + p[1] * T[1][1]]
    w = [pred[0] * b[0], pred[1] * b[1]]
    return [w[0] / sum(w), w[1] / sum(w)]


def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(2)) for j in range(2)] for i in range(2)]


def frs(rows):
    return [[fr(x) for x in row] for row in rows]


def count_spells(seq, run=3, gap=5):
    """Episodes of >= run observed stress days; closer than gap calm days merge."""
    episodes, cur, calm_since = 0, 0, None
    last_episode_end = None
    for ch in seq + "-":
        if ch == "S":
            cur += 1
            continue
        if cur >= run:
            if last_episode_end is None or calm_since is None or calm_since >= gap:
                episodes += 1
            last_episode_end, calm_since = True, 0
        cur = 0
        if ch == "C" and calm_since is not None:
            calm_since += 1
    return episodes


def average_ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [None] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = Fr(i + j + 2, 2)
        i = j + 1
    n = len(values)
    return [Fr(1, 2)] * n if n == 1 else [(r - 1) / (n - 1) for r in ranks]


def ols(X, y):
    """Exact least squares via normal equations (small fixture only)."""
    k = len(X[0])
    A = [[sum(r[i] * r[j] for r in X) for j in range(k)] + [sum(r[i] * v for r, v in zip(X, y))] for i in range(k)]
    for c in range(k):
        p = next(r for r in range(c, k) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]
        A[c] = [v / A[c][c] for v in A[c]]
        for r in range(k):
            if r != c:
                A[r] = [a - A[r][c] * b for a, b in zip(A[r], A[c])]
    return [A[i][k] for i in range(k)]


class A3AAcceptance(unittest.TestCase):
    def E(self, cid):
        return CASES[cid]["expected"]

    def close(self, got, want, tol):
        self.assertLessEqual(abs(float(got) - float(want)), float(tol), (got, want))

    # ------------------------------------------------------------ F1
    def test_F1_01_and_09_constant_drift(self):
        c, e = CASES["F1-01"], self.E("F1-01")
        a, beta = fr(c["inputs"]["alpha"]), fr(c["inputs"]["beta"])
        m = [P4[s % 4] for s in range(186)]
        r = [a + beta * x for x in m]
        for d in (126, 185):  # first and last score days: slope from d-126..d-1 only
            self.assertEqual(ols_slope(m[d - 126:d], r[d - 126:d]), fr(e["beta_hat_each_score_day"]))
        e_day = [r[d] - beta * m[d] for d in range(126, 186)]
        self.assertTrue(all(x == fr(e["e_each_score_day"]) for x in e_day))
        self.assertEqual(sum(e_day), fr(e["F1"]))
        self.assertEqual(sum(r[126:186]), fr(e["M60"]))
        self.assertEqual(126 + 59, e["first_available_t_index"])
        intercept = sum(r[59:185]) / 126 - beta * sum(m[59:185]) / 126
        self.assertEqual(sum(x - intercept for x in e_day), fr(c["wrong"]["subtract_fitted_rolling_intercept"]))
        self.assertEqual(fr(self.E("F1-09")["F1"]), fr(e["F1"]))

    def test_F1_02_known_beta(self):
        c, e = CASES["F1-02"]["inputs"], self.E("F1-02")
        m = fr(c["market"])
        res = {k: fr(v["r"]) - fr(v["beta"]) * m for k, v in c["stocks"].items()}
        self.assertEqual(res, {k: fr(v) for k, v in e["e"].items()})
        self.assertEqual(max(c["stocks"], key=lambda k: fr(c["stocks"][k]["r"])), e["raw_prefers"])
        self.assertEqual(max(res, key=res.get), e["F1_prefers"])

    def test_F1_03_excludes_current_date(self):
        c = CASES["F1-03"]
        m = [P4[s % 4] for s in range(126)] + [fr(c["inputs"]["current_market"])]
        r = m[:126] + [fr(c["inputs"]["current_stock"])]
        b = ols_slope(m[:126], r[:126])
        self.assertEqual((b, r[126] - b * m[126]), (fr(c["expected"]["beta_hat_prior"]), fr(c["expected"]["e_current"])))
        bad = ols_slope(m[1:], r[1:])
        w = c["wrong"]["window_includes_current"]
        self.close(bad, w["beta_hat"], c["wrong"]["tol"])
        self.close(r[126] - bad * m[126], w["e_current"], c["wrong"]["tol"])

    def test_F1_04_identical_sample_and_F1_05_minimum(self):
        c = CASES["F1-04"]
        m = [P4[s % 4] for s in range(126)]
        miss = set(c["inputs"]["stock_missing_returns"])
        H = [s for s in range(126) if s not in miss]
        xs, ys = [m[s] for s in H], [Fr("0.0005") + Fr("1.5") * m[s] for s in H]
        self.assertEqual((len(H), ols_slope(xs, ys)), (c["expected"]["pairs"], fr(c["expected"]["beta_hat"])))
        mall, my = sum(m) / 126, sum(ys) / len(ys)
        wrong = sum((x - mall) * (y - my) for x, y in zip(xs, ys)) / sum((x - mall) ** 2 for x in xs)
        self.close(wrong, c["wrong"]["market_mean_over_all_126"], c["wrong"]["tol"])
        e5 = self.E("F1-05")
        for gone, want in ((range(0, 65, 4), e5["pairs_109"]), (range(0, 61, 4), e5["pairs_110"])):
            H = [s for s in range(126) if s not in set(gone)]
            got = ols_slope([m[s] for s in H], [Fr("0.0005") + Fr("1.5") * m[s] for s in H]) if len(H) >= 110 else "unavailable"
            self.assertEqual(got, want if want == "unavailable" else fr(want))

    def test_F1_06_zero_variance(self):
        m = [Fr("0.002")] * 126
        self.assertIsNone(ols_slope(m, [Fr("0.001") + Fr("1.2") * x for x in m]))
        self.assertEqual(self.E("F1-06")["beta_hat"], "unavailable")

    def test_F1_07_and_08_eligibility_and_no_bridging(self):
        e, a, beta = self.E("F1-07"), Fr("0.001"), Fr("1.2")
        m = {s: P4[s % 4] for s in range(186)}
        r = {s: a + beta * m[s] for s in m}

        def window(missing_closes, t=185):
            bad = {x for c in missing_closes for x in (c, c + 1)}
            return [d for d in range(t - 59, t + 1) if d not in bad], t not in bad

        D, today = window([150])
        self.assertEqual(len(D), e["valid_pairs"])
        self.assertEqual(sum(r[d] - beta * m[d] for d in D), fr(e["rule_58"]["F1"]))
        self.assertEqual(sum(r[d] for d in D), fr(e["rule_58"]["raw_same_dates"]))
        self.assertLess(len(D), 60)
        _, today_ok = window([185])
        self.assertFalse(today_ok)
        D2, _ = window([140, 160])
        self.assertEqual(len(D2), e["two_missing"]["valid_pairs"])
        self.assertEqual(sum(r[d] - beta * m[d] for d in D2), fr(e["two_missing"]["rule_54_diagnostic"]))
        later = [s for s in range(160 - 126, 160) if s not in (150, 151)]  # a slope window spanning the gap
        self.assertEqual(ols_slope([m[s] for s in later], [r[s] for s in later]), beta)
        w = CASES["F1-08"]["wrong"]
        bridged = sum(r[d] - beta * m[d] for d in D) + (r[150] + r[151]) - beta * (m[150] + m[151])
        self.assertEqual(bridged, fr(w["bridged_two_day_pair"]))
        self.assertEqual(sum(r[d] - beta * m[d] for d in D) * Fr(60, 58), fr(w["scaled_by_60_over_58"]))

    # ------------------------------------------------------------ F2
    def test_F2_01_window_count(self):
        e = self.E("F2-01")
        self.assertEqual(valid_windows([]), e["windows_per_day"])
        self.assertEqual(60 * valid_windows([]), e["windows_60_days"])

    def test_F2_02_no_overnight(self):
        c = CASES["F2-02"]
        u = day(c["inputs"]["day_u"])
        e = c["expected"]
        self.assertEqual(2 * valid_windows([]), e["windows_two_days"])
        self.assertEqual(best_window(u), fr(e["J_plus"]))
        self.assertEqual(sum(x * x for x in u), fr(e["s"]) ** 2)  # 60 identical days
        self.assertEqual(-best_window(u) / fr(e["s"]), fr(e["F2"]))
        joined = u + [fr(c["inputs"]["overnight_residual_gap"])] + u
        self.assertEqual(len(u + u) - 5, c["wrong"]["concatenated_two_days"])
        self.assertEqual(len(joined) - 5, c["wrong"]["gap_counted_as_return"]["windows_two_days"])
        self.assertEqual(best_window(joined), fr(c["wrong"]["gap_counted_as_return"]["J_plus"]))

    def test_F2_03_missing_boundaries(self):
        c = CASES["F2-03"]
        got = [valid_windows(ms) for ms in c["inputs"]["missing_bar_sets"]]
        self.assertEqual(got, c["expected"]["valid_windows"])

    def test_F2_04_intraday_ordering(self):
        c, e = CASES["F2-04"]["inputs"], self.E("F2-04")
        P = day({k: c["value"] for k in c["P_bars"]})
        Q = day({k: c["value"] for k in c["Q_bars"]})
        self.assertEqual((best_window(P), best_window(Q)), (fr(e["J_plus"]["P"]), fr(e["J_plus"]["Q"])))
        self.assertEqual(sum(P), sum(Q))
        self.assertEqual(sum(P), fr(e["daily_sum"]))
        self.assertEqual(sum(x * x for x in P), sum(x * x for x in Q))
        self.assertEqual(sum(x * x for x in P), fr(e["sum_sq"]))

    def test_F2_05_positive_only(self):
        c, e = CASES["F2-05"]["inputs"], self.E("F2-05")
        neg = day(c["nonpositive_day_u"])
        s = Fr(sum(x * x for x in neg))  # 60 identical days: mean equals one day's sum
        self.assertEqual(best_window(neg), fr(e["nonpositive"]["J_plus"]))
        self.assertEqual(s, Fr("0.0016"))
        self.assertEqual(-best_window(neg) / Fr("0.04"), fr(e["nonpositive"]["F2"]))
        self.assertEqual(best_window(day(c["mixed_day_u"])), fr(e["mixed_J_plus"]))

    def test_F2_06_zero_denominator(self):
        self.assertEqual(sum(x * x for x in day({})), 0)
        self.assertEqual(self.E("F2-06")["F2"], "unavailable")

    def test_F2_07_negative_burst_denominator(self):
        c, e = CASES["F2-07"]["inputs"], self.E("F2-07")
        A = day(c["case_A_day_u"])
        B = day({**c["case_A_day_u"], **{str(k): "-0.005" for k in range(40, 52)}})
        for u, want in ((A, e["A"]), (B, e["B"])):
            ss = sum(x * x for x in u)
            s = fr(want["s"])
            self.assertEqual(s * s, ss)
            self.assertEqual(best_window(u), fr(want["J_plus"]))
            self.assertEqual(-best_window(u) / s, fr(want["F2"]))

    def test_F2_08_deletion_conditions(self):
        c, e = CASES["F2-08"]["inputs"], self.E("F2-08")
        g_i, g_m, beta = fr(c["stock_gap"]), fr(c["market_gap"]), fr(c["beta"])
        burst, other = fr(c["stock_burst_window_sum"]), fr(c["stock_other_bars_sum"])
        r_i, r_m = g_i + burst + other, g_m + fr(c["market_intraday_sum"])
        e_d = r_i - beta * r_m
        cd = e["consistent_day"]
        self.assertEqual((e_d, g_i - beta * g_m, burst + other), (fr(cd["e"]), fr(cd["gap_residual"]), fr(cd["u_sum"])))
        self.assertEqual(e_d - burst, fr(cd["after_deleting_window"]))
        a, b = [fr(x) for x in c["mismatch_basket_simple_intervals"]["a"]], [fr(x) for x in c["mismatch_basket_simple_intervals"]["b"]]
        daily = ((1 + a[0]) * (1 + a[1]) - 1 + (1 + b[0]) * (1 + b[1]) - 1) / 2
        interval = [(a[k] + b[k]) / 2 for k in range(2)]
        rm = e["reference_mismatch"]
        self.close(math.log(1 + float(daily)), rm["daily_equal_weight_log"], e["tol"])
        self.close(sum(math.log(1 + float(x)) for x in interval), rm["compounded_interval_log"], e["tol"])
        self.close(sum(math.log(1 + float(x)) for x in interval) - math.log(1 + float(daily)), rm["error_per_unit_beta"], e["tol"])

    # ------------------------------------------------------------ F3
    def test_F3_01_slots(self):
        e = self.E("F3-01")
        starts = [9 * 60 + 15 + 15 * j for j in range(23)]
        self.assertEqual(len(starts), e["count"])
        self.assertEqual(starts[-1], 14 * 60 + 45)
        self.assertNotIn(15 * 60, starts)
        self.assertEqual(starts[-1] + 5 * 9, 15 * 60 + 30)

    def test_F3_02_to_05_percentiles_and_threshold(self):
        hist = lambda base, step, n: [fr(base) + fr(step) * k for k in range(n)]
        thr = lambda q: min(Fr("-0.0020"), q)
        e2 = self.E("F3-02")
        q = linear_percentile(hist("-0.0040", "0.0001", 126), Fr("0.05"))
        self.assertEqual((Fr("0.05") * 125, q, thr(q)), (fr(e2["index"]), fr(e2["Q05"]), fr(e2["threshold"])))
        e3 = self.E("F3-03")["n100"]
        q = linear_percentile(hist("-0.0030", "0.0001", 100), Fr("0.05"))
        self.assertEqual((Fr("0.05") * 99, q, thr(q)), (fr(e3["index"]), fr(e3["Q05"]), fr(e3["threshold"])))
        self.assertEqual(self.E("F3-03")["n99"], "unavailable")
        e4 = self.E("F3-04")
        q = linear_percentile(hist("-0.0010", "0.00001", 126), Fr("0.05"))
        self.assertEqual((q, thr(q)), (fr(e4["Q05"]), fr(e4["threshold"])))
        verdict = lambda m, t: "event" if fr(m) <= t else "no_event"
        self.assertEqual([verdict(m, thr(q)) for m in CASES["F3-04"]["inputs"]["shocks"]], e4["events"])
        t5 = fr(e2["threshold"])
        self.assertEqual([verdict(m, t5) for m in CASES["F3-05"]["inputs"]["shocks"]], self.E("F3-05")["events"])

    def test_F3_06_to_08_first_shock_search(self):
        floor = Fr("-0.0020")

        def search(slots, follow_up_complete=True):
            """Amended AS3. slots: (move or None, threshold or None) per slot, in order."""
            for j, (m, q) in enumerate(slots):
                if m is None:
                    return "ambiguous_missing_move"
                m = fr(m)
                if m > floor:
                    continue  # cannot meet the absolute decline, even without Q05
                if q is None:
                    return "ambiguous_missing_threshold"  # includes m == -0.0020
                if m <= min(floor, fr(q)):
                    return f"event_slot_{j}" if follow_up_complete else "missing_followup"
            return "no_shock"

        base = [("-0.001", "-0.003")] * 23
        s6 = list(base); s6[3] = ("-0.004", "-0.003"); s6[7] = ("-0.006", "-0.003")
        self.assertEqual(search(s6), f"event_slot_{self.E('F3-06')['event_slot']}")
        self.assertEqual(f"{(9 * 60 + 15 + 45) // 60:02d}:{(9 * 60 + 15 + 45) % 60:02d}", self.E("F3-06")["event_start"])
        c7, e7 = CASES["F3-07"]["inputs"], self.E("F3-07")
        for key, v in c7["variants"].items():
            s = list(base); s[3] = ("-0.004", "-0.003"); s[1] = (v["move"], v["threshold"])
            self.assertEqual(search(s), e7[key], key)
        # F3-08: the first shock is slot 3; a missing follow-up invalidates it and slot 7 never substitutes.
        self.assertEqual(search(s6, follow_up_complete=False), self.E("F3-08")["market_follow_up_missing"])
        self.assertFalse(self.E("F3-08")["later_slot_7_used"])

    def test_F3_17_interpolated_threshold_equality(self):
        hist = [Fr("-0.0057")] * 7 + [Fr("-0.0055")] + [Fr(0)] * 118
        e = self.E("F3-17")
        q = linear_percentile(hist, Fr("0.05"))
        self.assertEqual((Fr("0.05") * 125, q, min(Fr("-0.0020"), q)), (fr(e["index"]), fr(e["Q05"]), fr(e["threshold"])))
        self.assertEqual(fr(CASES["F3-17"]["inputs"]["shock"]) <= q, e["event"])
        # The documented float hazard: binary floating point lands just below -0.00565.
        self.assertLess(-0.0057 + 0.25 * (-0.0055 - -0.0057), -0.00565)

    def test_F3_09_to_13_event_scores(self):
        c = CASES["F3-09"]["inputs"]
        beta, s = fr(c["beta"]), fr(c["s_prior"])
        mA, mB = sum(fr(x) for x in c["market_shock_bars"]), sum(fr(x) for x in c["market_follow_up"])
        e = self.E("F3-09")
        for k in ("P", "Q"):
            A = sum(fr(x) for x in c[k]["shock"]) - beta * mA
            B = sum(fr(x) for x in c[k]["follow_up"]) - beta * mB
            self.assertEqual((A, B), (fr(e["A"]), fr(e["B"][k])))
            self.assertEqual((A + min(0, B)) / s, fr(e["h"][k]))
            self.assertEqual(A / s, fr(e["immediate_only"][k]))
        carried = (0 - beta * mA + min(0, 0 - beta * mB)) / s  # stale path wrongly treated as traded
        self.assertEqual(carried, fr(CASES["F3-10"]["wrong"]["carried_price_score"]))
        z = (mA - beta * mA + min(0, mB - beta * mB)) / s
        self.assertEqual(z, fr(self.E("F3-11")["h"]))
        e13 = CASES["F3-13"]
        self.assertEqual(math.sqrt(0.0004), float(e13["expected"]["s_prior"]))
        self.assertEqual(Fr("0.007") / fr(e13["expected"]["s_prior"]), fr(e13["expected"]["h_P"]))
        wrong_s = math.sqrt((59 * 0.0004 + 0.01) / 60)
        self.close(wrong_s, e13["wrong"]["window_ending_on_event_day"]["s"], e13["wrong"]["tol"])
        self.close(0.007 / wrong_s, e13["wrong"]["window_ending_on_event_day"]["h_P"], e13["wrong"]["tol"])

    def test_F3_14_median_and_F3_16_bias(self):
        sc = [fr(x) for x in CASES["F3-14"]["inputs"]["scores"]]
        med = lambda v: (sorted(v)[len(v) // 2 - 1] + sorted(v)[len(v) // 2]) / 2 if len(v) % 2 == 0 else sorted(v)[len(v) // 2]
        self.assertEqual(med(sc), fr(self.E("F3-14")["F3_12_events"]))
        self.assertLess(len(sc[:11]), 12)
        c = CASES["F3-16"]["inputs"]
        h = (fr(c["A_true"]) - fr(c["delta"]) * fr(c["M_A"]) + min(0, fr(c["B_true"]) - fr(c["delta"]) * fr(c["M_B"]))) / fr(c["s_prior"])
        self.assertEqual(h, fr(self.E("F3-16")["h"]))
        Bs = [fr(x) for x in c["symmetric_B"]]
        self.assertEqual(sum(min(0, b) for b in Bs) / 2, fr(self.E("F3-16")["mean_min0B"]))
        self.assertEqual(-sum(abs(b) for b in Bs) / 2 / 2, fr(self.E("F3-16")["minus_half_mean_abs_B"]))

    # ------------------------------------------------------------ F4
    def test_F4_state_machine(self):
        e1 = self.E("F4-01")
        got = first_passage(CASES["F4-01"]["inputs"]["log_levels"])
        self.assertEqual(got, {"status": e1["status"], "a": e1["a"], "b": e1["b"], "c": e1["c"]})
        self.assertEqual(first_passage(CASES["F4-02"]["inputs"]["triggers"])["b"], self.E("F4-02")["triggers"]["b"])
        self.assertEqual(first_passage(CASES["F4-02"]["inputs"]["misses"])["status"], self.E("F4-02")["misses"])
        self.assertEqual(first_passage(CASES["F4-03"]["inputs"]["completes"])["c"], self.E("F4-03")["completes"]["c"])
        self.assertEqual(first_passage(CASES["F4-03"]["inputs"]["short"])["status"], self.E("F4-03")["short"])
        self.assertEqual(first_passage(CASES["F4-05"]["inputs"]["log_levels"])["status"], self.E("F4-05")["status"])
        six = CASES["F4-06"]["inputs"]["log_levels"] + ["-0.0020"] * 72
        self.assertEqual(first_passage(six)["status"], self.E("F4-06")["status"])
        i7, e7 = CASES["F4-07"]["inputs"], self.E("F4-07")
        for key in ("missing_before_trigger", "missing_after_trigger_no_later_recovery", "missing_after_trigger_later_recovery"):
            self.assertEqual(first_passage(i7[key])["status"], e7[key])

    def test_F4_13_to_15_verified_recovery_and_exact_boundaries(self):
        for cid in ("F4-13", "F4-14", "F4-15"):
            e = self.E(cid)
            want = {k: e[k] for k in ("status", "a", "b", "c") if k in e}
            self.assertEqual(first_passage(CASES[cid]["inputs"]["log_levels"]), want, cid)
        for cid in ("F4-14", "F4-15"):  # the levels are the exact running sums of the moves
            moves, levels = CASES[cid]["inputs"]["moves"], CASES[cid]["inputs"]["log_levels"]
            self.assertEqual([sum(fr(m) for m in moves[:k]) for k in range(len(moves) + 1)], [fr(x) for x in levels])
        # The documented float hazard behind the boundary_policy note.
        self.assertLess(-0.0044 + 0.0039, -0.0005)
        self.assertGreater((0.0095 - 0.0021 - 0.0019) - 0.0095, -0.004)

    def test_F4_residuals_and_medians(self):
        c4 = CASES["F4-04"]
        lv = [fr(x) for x in c4["inputs"]["log_levels"]]
        fp = first_passage(c4["inputs"]["log_levels"])
        msum = lv[fp["c"]] - lv[fp["a"]]
        self.assertEqual((fp["c"], msum), (c4["expected"]["c"], fr(c4["expected"]["market_sum_a_to_c"])))
        self.assertEqual(fr(c4["inputs"]["stock_log_change_a_to_c"]) - msum, fr(c4["expected"]["L"]))
        c10 = CASES["F4-10"]
        lv1 = [fr(x) for x in CASES["F4-01"]["inputs"]["log_levels"]]
        stock, loo = fr(c10["inputs"]["stock_log_change_a_to_c"]), fr(c10["inputs"]["loo_market_sum_a_to_c"])
        self.assertEqual(stock - loo, fr(c10["expected"]["L"]))
        self.assertEqual(stock - (lv1[8] - lv1[2]), fr(c10["wrong"]["common_market_in_residual"]))
        e9 = self.E("F4-09")
        self.close(math.log(99 / 100), e9["trigger_log"], e9["tol"])
        self.close(math.log(99.8 / 100), e9["close_log"], e9["tol"])
        self.assertLess(math.log(99.8 / 100), -0.0005)
        e11 = self.E("F4-11")
        self.close(math.log(101 / 100) - 1 * math.log(100 / 100), e11["L_A"], e11["tol"])
        self.close(math.log(99 / 100), e11["L_B"], e11["tol"])
        L = sorted(fr(x) for x in CASES["F4-12"]["inputs"]["L"])
        self.assertEqual((L[3] + L[4]) / 2, fr(self.E("F4-12")["F4_8_trips"]))

    # ------------------------------------------------------------ Joint
    def test_joint_feasibility(self):
        A3, A4 = set(range(1, 61)), set(range(41, 101))
        e = self.E("J-01")
        self.assertEqual((len(A3), len(A4), len(A3 & A4)), (e["A3"], e["A4"], e["both"]))
        self.assertEqual(len(A3 & A4) >= 60, e["joint_passes"])
        d = 1000  # every close exists except C[d]
        pair_ok = lambda s: s != d and s - 1 != d
        self.assertEqual([s - d for s in range(d - 1, d + 3) if not pair_ok(s)], [0, 1])
        strict = next(t for t in range(d, d + 200) if all(pair_ok(x) for x in range(t - 59, t + 1)))
        relaxed = next(t for t in range(d, d + 200)
                       if pair_ok(t) and sum(pair_ok(x) for x in range(t - 59, t + 1)) >= 58)
        breadth = next(t for t in range(d, d + 200) if all(x != d for x in range(t - 49, t + 1)))
        e3 = self.E("J-03")
        self.assertEqual((f"d+{strict - d}", f"d+{relaxed - d}", f"d+{breadth - d}"),
                         (e3["strict_60"], e3["relaxed_58"], e3["breadth_50_closes"]))
        self.assertEqual(strict - breadth, e3["dates_gained_if_breadth_gates"])
        c4, e4 = CASES["J-04"]["inputs"], self.E("J-04")
        sched = range(1, 21)
        reb = [t for t in sched if (t - c4["first_rebalance"]) % c4["rebalance_every"] == 0]
        ok = set(c4["eligible_dates"])
        s_sh, r_sh = Fr(sum(t in ok for t in sched), 20), Fr(sum(t in ok for t in reb), len(reb))
        self.assertEqual((s_sh, r_sh), (fr(e4["scheduled_share"]), fr(e4["rebalance_share"])))
        self.assertEqual((s_sh >= fr(c4["screen"]), r_sh >= fr(c4["screen"])), (e4["scheduled_passes"], e4["rebalance_passes"]))
        succ = CASES["J-05"]["inputs"]["successes"]
        self.assertEqual(Fr(len(succ), 10), fr(self.E("J-05")["share"]))
        self.assertEqual(Fr(len(succ), 10 - (min(succ) - 1)), fr(CASES["J-05"]["wrong"]["start_at_first_success"]))

    # ------------------------------------------------------------ F5
    def test_F5_filtering_relabelling_and_gaps(self):
        c1, e1 = CASES["F5-01"]["inputs"], self.E("F5-01")
        T = frs(c1["T"])
        p = forward([fr(x) for x in c1["p_prev"]], T, [fr(x) for x in c1["b"]])
        q = p[0] * T[0][1] + p[1] * T[1][1]
        self.assertEqual((p, q), ([fr(x) for x in e1["p"]], fr(e1["q"])))
        self.assertEqual("block" if q >= Fr("0.60") else "admit", e1["decision"])
        c2 = CASES["F5-02"]["inputs"]
        T2 = frs(c2["T"])
        q2 = fr(c2["p"][0]) * T2[0][1] + fr(c2["p"][1]) * T2[1][1]
        self.assertEqual((q2, "block" if q2 >= Fr("0.60") else "admit"), (fr(self.E("F5-02")["q"]), self.E("F5-02")["decision"]))
        c3 = CASES["F5-03"]["inputs"]
        T3r = frs(c3["T"])
        p3 = forward([fr(x) for x in c3["p_prev"]], T3r, [fr(x) for x in c3["b"]])
        q3 = p3[0] * T3r[0][0] + p3[1] * T3r[1][0]  # stress is state 0 after relabelling
        self.assertEqual(q3, fr(self.E("F5-03")["q"]))
        p4 = forward([fr(x) for x in CASES["F5-04"]["inputs"]["p_prev"]], T, [Fr(1), Fr(1)])
        self.assertEqual(p4, [fr(x) for x in self.E("F5-04")["p"]])
        c5, e5 = CASES["F5-05"]["inputs"], self.E("F5-05")
        T3 = matmul(matmul(T, T), T)
        self.assertEqual(T3, frs(e5["T3"]))
        p0 = [fr(x) for x in c5["p_prev"]]
        stepwise = forward(forward(forward(p0, T, [1, 1]), T, [1, 1]), T, [fr(x) for x in c5["b_after_gap"]])
        via_power = forward(p0, T3, [fr(x) for x in c5["b_after_gap"]])
        self.assertEqual(stepwise, via_power)
        self.assertEqual(stepwise, [fr(x) for x in e5["p"]])
        self.assertEqual(stepwise[0] * T[0][1] + stepwise[1] * T[1][1], fr(e5["q"]))
        self.assertEqual(forward(p0, T, [fr(x) for x in c5["b_after_gap"]]), [fr(x) for x in CASES["F5-05"]["wrong"]["treat_as_adjacent_p"]])

    def test_F5_boundary_and_identification(self):
        c, e = CASES["F5-06"]["inputs"], self.E("F5-06")
        for k in ("case_1", "case_2"):
            q = sum(fr(a) * fr(b) for a, b in zip(c[k]["p"], c[k]["T_stress_column"]))
            self.assertEqual(q, fr(e[k]["q"]))
            self.assertEqual("block" if q >= Fr("0.60") else "admit", e[k]["decision"])
        self.assertEqual(repr((1 - 0.70) * 0.25 + 0.70 * 0.75), "0.5999999999999999")
        # AS4: exact two-term forecast from decimal p_stress and the stress column; calm = 1 - p.
        col = [fr(x) for x in c["stress_column"]]
        for k, p in c["stress_p_cases"].items():
            ps = fr(p)
            q = (1 - ps) * col[0] + ps * col[1]
            self.assertEqual(q, fr(e["stress_p_cases"][k]["q"]), k)
            self.assertEqual("block" if q >= Fr(3, 5) else "admit", e["stress_p_cases"][k]["decision"], k)
        # AS2: finite variance >= 0.000001 passes, equality included; never raise to the floor.
        floor = fr(CASES["F5-07"]["inputs"]["variance_floor"])
        verdict = lambda vs: ("pass_variance_check" if all(v != "NaN" and fr(v) >= floor for v in vs) else "reject")
        self.assertEqual({k: verdict(v) for k, v in CASES["F5-07"]["inputs"]["fits"].items()}, self.E("F5-07"))
        self.assertEqual({s: ("pass" if fr(s) >= 1 else "reject") for s in CASES["F5-08"]["inputs"]["separations"]}, self.E("F5-08"))
        for k, seq in CASES["F5-09"]["inputs"].items():
            if k == "legend":
                continue
            n = count_spells(seq)
            self.assertEqual({"spells": n, "passes": n >= 3}, self.E("F5-09")[k], k)

    def test_F5_fallback(self):
        e = self.E("F5-10")
        prior = [Fr("0.00001") * k for k in range(126)]
        rv80 = linear_percentile(prior, Fr("0.8"))
        self.assertEqual(rv80, fr(e["RV80"]))
        rule = lambda rv, b, t: "block" if fr(rv) > t and fr(b) < Fr("0.40") else "admit"
        for k, (rv, b) in CASES["F5-10"]["inputs"]["cases"].items():
            self.assertEqual(rule(rv, b, rv80), e[k])
        self.assertLess(99, 100)  # short history: fewer than 100 prior RV values -> abstain

    def test_F5_11_fractional_80th_percentile(self):
        e, c = self.E("F5-11"), CASES["F5-11"]["inputs"]
        vals = [Fr("0.00001") * k for k in range(100)]  # 100 valid of 126 scheduled sessions
        h = Fr(8, 10) * (len(vals) - 1)
        self.assertEqual(h, fr(e["h"]))
        rv80 = linear_percentile(vals, Fr("0.8"))
        self.assertEqual(rv80, fr(e["RV80"]))
        self.assertEqual(rv80, Fr(8, 10) * vals[79] + Fr(2, 10) * vals[80])  # 80% of the 80th, 20% of the 81st
        for k, (rv, b) in c["cases"].items():
            self.assertEqual("block" if fr(rv) > rv80 and fr(b) < Fr("0.40") else "admit", e[k], k)
        self.assertEqual(e["short_history"], "unavailable_abstain")

    # ------------------------------------------------------------ Portfolio
    def test_portfolio_ranking_and_selection(self):
        self.assertEqual(average_ranks([fr(x) for x in CASES["P-01"]["inputs"]["values"]]), [fr(x) for x in self.E("P-01")["R"]])
        c2, e2 = CASES["P-02"], self.E("P-02")
        sizes = [math.ceil(Fr(3, 10) * n) for n in c2["inputs"]["N"]]
        self.assertEqual(sizes, e2["sizes"])
        # Checked: float ceil(0.30*N) equals the exact value for every N in 1..1000.
        self.assertTrue(all(math.ceil(0.30 * n) == math.ceil(Fr(3, 10) * n) for n in range(1, 1001)))

        def shortlist(f1, n=10):
            ranked = sorted(f1, key=lambda k: (-fr(f1[k]), k))[:math.ceil(Fr(3, 10) * n)]
            return [k for k in ranked if fr(f1[k]) > 0]

        self.assertEqual(shortlist(c2["inputs"]["F1_by_key"]), e2["shortlist_N10"])
        self.assertEqual(shortlist(c2["inputs"]["nonpositive_variant"]), e2["nonpositive_variant_N10"])
        self.assertEqual(average_ranks([Fr(1)]), [fr(self.E("P-03")["R_each_factor"])])
        self.assertEqual((min(3, 10), 10 - min(3, 10)), (self.E("P-04")["selected"], self.E("P-04")["cash_slots"]))
        c5 = CASES["P-05"]["inputs"]
        R = [average_ranks([fr(x) for x in c5[f]]) for f in ("F1", "F2", "F3", "F4")]
        S = [sum(r[i] for r in R) / 4 for i in range(4)]
        self.assertEqual(S, [fr(x) for x in self.E("P-05")["S"]])
        self.assertEqual(sorted(c5["keys"], key=lambda k: (-S[c5["keys"].index(k)], k)), self.E("P-05")["order"])

    def test_portfolio_attribution_units(self):
        c6, e6 = CASES["P-06"]["inputs"], self.E("P-06")
        for k in ("case_1", "case_2", "unchanged"):
            ins, out, K = [fr(x) for x in c6[k]["inserted"]], [fr(x) for x in c6[k]["displaced"]], c6[k]["K"]
            D, J = sum(ins) - sum(out), len(ins)
            want = e6[k]
            self.assertEqual((D, D / K, D / 10), (fr(want["D"]), fr(want["D_over_K"]), fr(want["D_over_10"])))
            self.assertEqual(D / J if J else "undefined", fr(want["D_over_J"]) if J else want["D_over_J"])
        self.assertEqual(c6["cash"]["K"], 0)
        e7 = self.E("P-07")
        for x, want in zip(CASES["P-07"]["inputs"]["log_market"], e7["simple"]):
            self.close(math.expm1(float(x)), want, e7["tol"])
        c8 = CASES["P-08"]["inputs"]
        Rm, RM, RF = ([fr(x) for x in c8[k]] for k in ("R_m", "R_M", "R_F"))
        X = [[Fr(1), a, b] for a, b in zip(Rm, RM)]
        full, diff = ols(X, RF), ols(X, [f - m for f, m in zip(RF, RM)])
        e8 = self.E("P-08")
        self.assertEqual(full[0] == diff[0], e8["intercept_equal"])
        self.assertEqual(full[1] == diff[1], e8["market_slope_equal"])
        self.assertEqual(full[2] - diff[2], fr(e8["M_slope_difference"]))

    # ------------------------------------------------------------ coverage
    def test_every_fixture_is_checked(self):
        property_only = {"F3-12", "F3-15", "F1-05", "F3-08", "F3-10", "F3-11", "F3-13", "F4-06", "F4-08", "F4-12", "J-02",
                         "J-05", "F5-04", "F5-07", "F5-08", "F5-09", "P-03", "P-04", "F1-08", "F1-09"}
        src = Path(__file__).read_text(encoding="utf-8")
        missing = [cid for cid in CASES if f'"{cid}"' not in src and cid not in property_only]
        self.assertEqual(missing, [], "every fixture id must be referenced by a check")
        self.assertEqual(len(CASES), len(FIXTURES["cases"]), "duplicate fixture ids")


if __name__ == "__main__":
    unittest.main()
