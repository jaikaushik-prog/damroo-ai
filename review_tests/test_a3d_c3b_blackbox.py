"""A3D Part 4: black-box C3B integration checks through `python -m fortitude.c3b --stdin`.

Implementation under test: C3B at c266d2f (runner bb98cff). Synthetic recipes only
(fortitude.c3b.recipe.v1); no fortitude module is imported. Expected values were written
down before each run from the README contract, config/c3b.json and my own arithmetic.
Cash and NAV are replayed from the reported fills; charges are recomputed per fill.

Run from the repository root:
    python -B -m unittest discover -s review_tests -p "test_a3d*.py" -v
"""
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
ARMS = ("M", "MG", "B", "F", "U", "R", "O1", "O2", "O3", "O4", "O5")
F5_GATED = {"MG", "B", "F", "O1", "O2", "O3", "O4"}
_CACHE = {}


def live_dates(n):
    out, d = [], date(2000, 1, 3)
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


DATES = live_dates(406)


def run(changes=(), sessions=406, names=61, *flags, fee=20):
    key = (json.dumps(changes, sort_keys=True), sessions, names, flags, fee)
    if key not in _CACHE:
        recipe = dict(schema="fortitude.c3b.recipe.v1", source="synthetic", sessions=sessions,
                      names=names, changes=list(changes))
        args = [sys.executable, "-B", "-m", "fortitude.c3b", "--stdin", *flags]
        if "--all" not in flags:
            args += ["--trace", "--fee-bps", str(fee), "--minimum", "60"]
        done = subprocess.run(args, cwd=ROOT, input=json.dumps(recipe).encode(), capture_output=True)
        if done.returncode:
            raise AssertionError(done.stderr.decode()[-2000:])
        _CACHE[key] = json.loads(done.stdout)
    return _CACHE[key]


def book(out, arm):
    return out["results"][0]["arms"][arm]


def fills(arm_record):
    return [e for day in arm_record["trace"] for e in day["events"] if e["action"] in ("BUY", "SELL")]


def charge(price, qty, bp):
    return (Decimal(price) * qty * bp / 10000).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class Schedule(unittest.TestCase):
    def test_signals_entries_exits_and_last_cohort(self):
        out = run()
        got = [(s["index"], s["date"], s["entry"], s["exit"]) for s in out["signals"]]
        want = [(i, DATES[i], DATES[i + 1], DATES[i + 6] if i + 6 <= 405 else None)
                for i in range(374, 406, 5)]
        self.assertEqual(got, want)
        f = book(out, "F")
        self.assertEqual(f["reasons"].get("SIGNAL/BLOCK_BOUNDARY"), 1)  # 404 exits beyond 405
        buys = {e["instant"][:10] for e in fills(f) if e["action"] == "BUY"}
        self.assertTrue(buys <= {DATES[i + 1] for i in range(374, 400, 5)})
        self.assertTrue(all(e["instant"].endswith("T09:15:00+05:30") for e in fills(f)))

    def test_shorter_calendar_blocks_the_crossing_cohort(self):
        out = run(sessions=405)
        exits = {s["index"]: s["exit"] for s in out["signals"]}
        self.assertEqual((exits[394], exits[399], exits[404]), (DATES[400], None, None))
        self.assertEqual(book(out, "F")["reasons"].get("SIGNAL/BLOCK_BOUNDARY"), 2)


class Accounting(unittest.TestCase):
    def test_charges_cash_and_nav_replay_in_every_arm(self):
        out = run()
        for arm in ARMS:
            rec = book(out, arm)
            cash = Decimal("1000000.00")
            for day in rec["trace"]:
                for e in day["events"]:
                    if e["action"] not in ("BUY", "SELL"):
                        continue
                    value = Decimal(e["price"]) * e["quantity"]
                    self.assertEqual(Decimal(e["charge"]), charge(e["price"], e["quantity"], 20), (arm, e))
                    cash += (-value if e["action"] == "BUY" else value) - Decimal(e["charge"])
                    self.assertEqual(Decimal(e["cash"]), cash, (arm, e["instant"], e["symbol"]))
                close = day["close"]
                self.assertEqual(Decimal(close["cash"]), cash, (arm, day["date"]))
                nav = cash + sum(Decimal(close["marks"][s]) * q for s, q in close["holdings"].items())
                self.assertEqual(Decimal(close["nav"]), nav, (arm, day["date"]))
                self.assertLessEqual(len(close["holdings"]), 10)
            self.assertEqual(int(cash * 100) + 0, rec["daily"][-1]["cash_paise"], arm)

    def test_repeat_holdings_are_netted_not_round_tripped(self):
        for arm in ("F", "M"):
            by_instant = {}
            for e in fills(book(run(), arm)):
                by_instant.setdefault((e["instant"], e["symbol"]), set()).add(e["action"])
            self.assertFalse([k for k, v in by_instant.items() if v == {"BUY", "SELL"}], arm)

    def test_contrasts_and_F_minus_M_decomposition(self):
        r = run()["results"][0]
        net = {a: r["arms"][a]["net_return"] for a in ARMS}
        for name, value in r["contrasts"].items():
            a, b = name.split("-")
            self.assertAlmostEqual(value, net[a] - net[b], delta=1e-15, msg=name)
        self.assertAlmostEqual(net["F"] - net["M"], (net["F"] - net["B"]) + (net["B"] - net["MG"]) + (net["MG"] - net["M"]),
                               delta=1e-15)

    def test_F_equals_R_under_simple_only_gate_with_distinct_provenance(self):
        out = run()
        r = out["results"][0]
        self.assertTrue(r["f_equals_r"])
        f, rr = book(out, "F"), book(out, "R")
        self.assertEqual([d["nav_paise"] for d in f["daily"]], [d["nav_paise"] for d in rr["daily"]])
        gates = {s["index"]: s["market"]["gates"] for s in out["signals"]}
        self.assertTrue(all(g["f5"]["fallback"] == "HMM_UNAVAILABLE_SIMPLE_FALLBACK" and g["simple"]["fallback"] is None
                            for g in gates.values()))

    def test_fee_levels_are_independent_books(self):
        out = run((), 406, 61, "--all")
        self.assertEqual([(x["minimum"], x["fee_bps"]) for x in out["results"]], [(60, 20), (60, 40), (58, 20), (58, 40)])
        self.assertTrue(all(x["status"] == "COMPLETE" and x["f_equals_r"] for x in out["results"]))
        self.assertGreater(out["results"][0]["arms"]["F"]["ending_paise"], out["results"][1]["arms"]["F"]["ending_paise"])
        # Each fee level sizes from its own NAV: same first-cohort targets, own later targets.
        t20, t40 = run(), run(fee=40)
        for e in fills(book(t40, "F")):
            self.assertEqual(Decimal(e["charge"]), charge(e["price"], e["quantity"], 40), e)

        def targets(out):
            return {d["date"]: (d["close"]["confirmed_nav"], {o["symbol"]: o["target"] for o in d["close"]["orders"]})
                    for d in book(out, "F")["trace"] if d["close"]["orders"]}
        a, b = targets(t20), targets(t40)
        first = min(a)
        self.assertEqual(a[first], b[first])
        later = [d for d in a if d != first and a[d][1] != b[d][1]]
        self.assertTrue(later, "a later cohort is sized from the 40 bp book's lower NAV")
        self.assertTrue(all(Decimal(b[d][0]) < Decimal(a[d][0]) for d in later))


class GatesAndMissingness(unittest.TestCase):
    SHORT = [dict(index=i, symbol="*", gap_slot=70) for i in range(260, 287)]

    def test_insufficient_history_abstains_only_required_gates(self):
        out = run(self.SHORT)
        status = {s["index"]: (s["market"]["valid_rv"], s["market"]["gates"]["simple"]["decision"],
                               s["market"]["gates"]["simple"]["missing_reason"]) for s in out["signals"]}
        self.assertEqual([status[i] for i in (374, 379, 384, 389)],
                         [(99, "ABSTAIN", "INSUFFICIENT_HISTORY")] * 3 + [(102, "ADMIT", None)])
        for arm in ARMS:
            rec = book(out, arm)
            gated = arm in F5_GATED | {"R"}
            self.assertEqual(rec["abstentions"], 3 if gated else 0, arm)
            self.assertEqual(rec["vetoes"], 0, f"{arm}: abstentions are never counted as discretionary vetoes")
            self.assertEqual(rec["admitted_cohorts"], 3 if gated else 6, arm)

    def test_missing_current_market_blocks_all_arms_and_exits_continue(self):
        out = run([dict(index=379, symbol="*", gap_slot=70)])
        g = [s for s in out["signals"] if s["index"] == 379][0]
        self.assertEqual((g["market"]["gaps"], g["market"]["gates"]["market_available"]), (["RV_GRID"], False))
        for arm in ARMS:
            rec = book(out, arm)
            day = {d["date"]: d for d in rec["trace"]}[DATES[380]]
            sells = [e for e in day["events"] if e["action"] == "SELL"]
            self.assertEqual(({e["reason"] for e in sells}, len(sells)), ({"SCHEDULED"}, 10), arm)
            self.assertFalse([e for e in day["events"] if e["action"] == "BUY"], arm)
            self.assertEqual(rec["missing_market"], 1, arm)

    def test_one_missing_bar_removes_atr_for_14_live_steps(self):
        """Frozen ATR rule (complete daily ranges): risk R-12 in A3D-verification.md."""
        out = run([dict(index=379, symbol="*", gap_slot=70)])
        cov = {s["index"]: s["coverage"]["60"]["reason"] for s in out["signals"]}
        self.assertEqual([cov[i] for i in (384, 389, 394)], ["INSUFFICIENT_COVERAGE", "INSUFFICIENT_COVERAGE", None])


class Execution(unittest.TestCase):
    def test_gap_through_stop_fills_at_the_executable_open(self):
        out = run([dict(index=376, symbol="SIM057", opening="100", low="100")])
        for arm in ARMS:
            rec = book(out, arm)
            sale = [e for e in fills(rec) if e["symbol"] == "SIM057" and e["instant"].startswith(DATES[376])]
            self.assertEqual([(e["action"], e["reason"], e["price"], e["quantity"], e["charge"], e["assumed_intrabar"])
                              for e in sale], [("SELL", "STOP_OPEN", "100.00", 536, "107.20", False)], arm)
            self.assertEqual(rec["gap_through_stop"], 1, arm)

    def test_confirmed_halt_blocks_new_entries_without_restart(self):
        out = run([dict(index=376, symbol="*", opening="1", low="1")])
        for arm in ARMS:
            rec = book(out, arm)
            self.assertEqual(rec["halt_dates"], [DATES[376]], arm)
            self.assertFalse([e for e in fills(rec) if e["action"] == "BUY" and e["instant"] > DATES[376]], arm)

    def test_blocked_exit_waits_and_stale_mark_suppresses_performance(self):
        out = run([dict(index=380, symbol="SIM054", tradable=False), dict(index=377, symbol="SIM057", missing_close=True)])
        f = book(out, "F")
        exits = [e for e in fills(f) if e["symbol"] == "SIM054" and e["action"] == "SELL"]
        self.assertEqual([(e["instant"][:10], e["reason"]) for e in exits][:1], [(DATES[381], "SCHEDULED")])
        self.assertGreaterEqual(f["blocked_exit_events"], 1)
        self.assertGreaterEqual(f["stale_days"], 1)
        self.assertIsNone(f["net_return"], "a stale held mark makes the book's performance non-definitive")

    def test_delayed_sensitivity_moves_scheduled_fills_to_0920(self):
        out = run((), 406, 61, "--delayed")
        instants = {e["instant"][10:] for e in fills(book(out, "F"))}
        self.assertEqual(instants, {"T09:20:00+05:30"})


class FutureMutation(unittest.TestCase):
    def test_changes_after_391_leave_everything_through_391_identical(self):
        base = run()
        cut = DATES[391]
        mutated = run([dict(index=392, symbol="SIM010", tradable=False),
                       dict(index=393, symbol="SIM000", opening="50", low="50"),
                       dict(index=395, symbol="*", outage=True)])
        self.assertEqual([s for s in base["signals"] if s["index"] <= 389],
                         [s for s in mutated["signals"] if s["index"] <= 389])
        for arm in ARMS:
            a = [d for d in book(base, arm)["trace"] if d["date"] <= cut]
            b = [d for d in book(mutated, arm)["trace"] if d["date"] <= cut]
            self.assertEqual(json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True), arm)


if __name__ == "__main__":
    unittest.main()
