"""A3B: independent black-box checks of the C2B comparison CLI.

Implementation under test: C2B at b1170e3 (fortitude/, examples/ and tests/ are
byte-identical at checkout 6ebc128). Every scenario is synthetic JSON piped to
`python -B -m fortitude.c2b -`. Expected values come from examples/c2b/README.md,
P03 r1.1 and the A3A fixtures. No fortitude module is imported. The rank helper
below is an independent reimplementation for expectations only.

Run from the repository root:
    python -B -m unittest discover -s review_tests -p "test_a3b*.py" -v
"""
import copy
from datetime import date, timedelta
from fractions import Fraction as Fr
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
ARMS = ["M", "MG", "B", "F", "U", "R", "O1", "O2", "O3", "O4", "O5"]
SPEC = {  # arm: (screen column or None for the whole mask, rank columns, gate)
    "M": ("momentum", ["momentum"], None), "MG": ("momentum", ["momentum"], "f5"),
    "B": ("f1", ["f1"], "f5"), "F": ("f1", ["f1", "f2", "f3", "f4"], "f5"),
    "U": ("f1", ["f1", "f2", "f3", "f4"], None), "R": ("f1", ["f1", "f2", "f3", "f4"], "simple"),
    "O1": (None, ["f2", "f3", "f4"], "f5"), "O2": ("f1", ["f1", "f3", "f4"], "f5"),
    "O3": ("f1", ["f1", "f2", "f4"], "f5"), "O4": ("f1", ["f1", "f2", "f3"], "f5"),
    "O5": ("f1", ["f1", "f2", "f3", "f4"], None)}


# ---------------------------------------------------------------- scenario building
def weekdays(start, n):
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def base_table(i):
    return {"f1": 70 - i, "f2": (13 * i) % 70, "f3": (29 * i) % 70, "f4": i % 7, "momentum": (17 * i) % 70 + 1}


def row(sid, vals, price=100):
    r = {"id": sid, "prior": True, "eligible": True, "missing": [],
         "signal_close": price, "atr": 2, "traded_value": 10_200_000}
    r.update(vals)
    return r


def scenario(n=70, days=None, block=None, table=base_table, signal_idx=None, price=100):
    days = days or weekdays(date(2001, 1, 1), 12)
    names = [f"S{i:03d}" for i in range(n)]
    sessions = [{"date": d, "marks": {s: price for s in names},
                 "prints": [] if k == 0 else [{"symbol": s, "instant": "09:15", "open": price, "tradable": True}
                                              for s in names]}
                for k, d in enumerate(days)]
    block = block or {"start": days[1], "end": days[-1]}
    if signal_idx is None:
        first = days.index(block["start"]) - 1
        signal_idx = list(range(first, days.index(block["end"]) + 1, 5))
    panels = [{"date": days[k], "market_available": True, "f5": True, "simple": True,
               "stocks": [row(s, table(i)) for i, s in enumerate(names)]} for k in signal_idx]
    return {"schema": "fortitude.c2b.scenario.v1", "source": "synthetic", "calendar": days,
            "block": block, "sessions": sessions, "panels": panels}


def session(doc, d):
    return next(s for s in doc["sessions"] if s["date"] == d)


def set_price(doc, d, sid, price, tradable=True, mark=True):
    s = session(doc, d)
    for p in s["prints"]:
        if p["symbol"] == sid:
            p["open"], p["tradable"] = price, tradable
    if mark:
        s["marks"][sid] = price


def drop_print(doc, d, sid):
    s = session(doc, d)
    s["prints"] = [p for p in s["prints"] if p["symbol"] != sid]


def run(doc, *args, expect_ok=True):
    proc = subprocess.run([sys.executable, "-B", "-m", "fortitude.c2b", "-", "--arms", "all", *args],
                          input=json.dumps(doc), capture_output=True, text=True, cwd=ROOT, timeout=300)
    if expect_ok and proc.returncode != 0:
        raise AssertionError(f"CLI exit {proc.returncode}: {proc.stderr.strip()[-400:]}")
    return json.loads(proc.stdout) if expect_ok else proc


# ---------------------------------------------------------------- independent expectations
def pct_ranks(values):
    n = len(values)
    if n == 1:
        return [Fr(1, 2)]
    order = sorted(range(n), key=lambda i: values[i])
    ranks, i = [None] * n, 0
    while i < n:
        j = i
        while j + 1 < n and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = Fr(i + j, 2) / (n - 1)
        i = j + 1
    return ranks


def mask_rows(panel):
    return [r for r in panel["stocks"] if r["prior"] and r["eligible"] and not r["missing"]]


def expected_ranking(panel, arm, rows=None):
    screen, cols, _ = SPEC[arm]
    rows = rows if rows is not None else mask_rows(panel)
    if screen:
        cut = sorted(rows, key=lambda r: (-Fr(str(r[screen])), r["id"]))[:math.ceil(Fr(3, 10) * len(rows))]
        rows = [r for r in cut if Fr(str(r[screen])) > 0]
    if not rows:
        return []
    ranks = {c: pct_ranks([Fr(str(r[c])) for r in rows]) for c in cols}
    scored = [(sum(ranks[c][k] for c in cols) / len(cols), r["id"], {c: ranks[c][k] for c in cols})
              for k, r in enumerate(rows)]
    return sorted(scored, key=lambda x: (-x[0], x[1]))


def expected_selected(panel, arm):
    return [sid for _, sid, _ in expected_ranking(panel, arm)[:10]]


def by_date(records):
    return {r["date"]: r for r in records}


def fills(report, arm, action=None, day=None):
    return [e for e in report["arms"][arm]["events"]
            if e["action"] in ("BUY", "SELL") and (action is None or e["action"] == action)
            and (day is None or e["instant"].startswith(day))]


def reconcile(testcase, report):
    """Independent accounting: replay fills from INR 1,000,000 and value holdings at marks."""
    for arm, book in report["arms"].items():
        cash = Fr(1_000_000)
        for e in book["events"]:
            if e["action"] in ("BUY", "SELL"):
                notional = e["quantity"] * Fr(e["price"])
                cash += (-notional if e["action"] == "BUY" else notional) - Fr(e["charge"])
                testcase.assertEqual(Fr(e["cash"]), cash, (arm, e["instant"]))
        testcase.assertEqual(Fr(book["summary"]["ending_cash"]), cash, arm)
        for d in book["daily"]:
            if not d["stale"]:
                value = Fr(d["cash"]) + sum(q * Fr(d["marks"][s]) for s, q in d["holdings"].items())
                testcase.assertEqual(value, Fr(d["confirmed_nav"]), (arm, d["date"]))
                testcase.assertGreaterEqual(Fr(d["cash"]), 0, (arm, d["date"]))


class Base(unittest.TestCase):
    maxDiff = None


# ---------------------------------------------------------------- items 1-6, 9 and A3A rank fixtures
class SelectionAndRanking(Base):
    @classmethod
    def setUpClass(cls):
        cls.doc = scenario()
        cls.rep = run(cls.doc)

    def test_09_arm_membership_matches_independent_derivation(self):
        panel = self.doc["panels"][0]
        for arm in ARMS:
            got = self.rep["arms"][arm]["cohorts"][0]["selected"]
            self.assertEqual(got, expected_selected(panel, arm), arm)

    def test_04_06_local_ranks_and_equal_weight_scores(self):
        panel = self.doc["panels"][0]
        for arm in ("F", "B", "O1", "O2", "M"):
            want = expected_ranking(panel, arm)
            got = self.rep["arms"][arm]["cohorts"][0]["ranking"]
            self.assertEqual([g["id"] for g in got], [w[1] for w in want], arm)
            for g, (score, _, ranks) in zip(got, want):
                self.assertAlmostEqual(g["score"], float(score), places=12)
                for c, v in ranks.items():
                    self.assertAlmostEqual(g["ranks"][c], float(v), places=12)

    def test_10_O5_equals_U(self):
        self.assertEqual(self.rep["arms"]["O5"], self.rep["arms"]["U"])

    def test_12_independent_ledgers_reconcile(self):
        reconcile(self, self.rep)


class MaskAndCoverage(Base):
    def test_01_common_mask_across_arms(self):
        doc = scenario()
        p = doc["panels"][0]
        rows = {r["id"]: r for r in p["stocks"]}
        rows["S005"]["missing"] = ["f3"]
        rows["S006"]["eligible"] = False
        rows["S069"]["prior"] = False
        del session(doc, p["date"])["marks"]["S007"]
        rep = run(doc)
        mask = set(rep["panels"][0]["mask"])
        for sid in ("S005", "S006", "S007", "S069"):
            self.assertNotIn(sid, mask)
            self.assertIn(sid, rep["panels"][0]["excluded"])
            for arm in ARMS:
                self.assertNotIn(sid, [g["id"] for g in rep["arms"][arm]["cohorts"][0]["ranking"]], arm)
        self.assertEqual(len(mask), 66)

    def test_02_exact_60_versus_59_boundary(self):
        doc = scenario(n=60)
        rep = run(doc)
        self.assertIsNone(rep["panels"][0]["reason"])
        self.assertTrue(fills(rep, "F", "BUY", doc["calendar"][1]))
        doc["panels"][0]["stocks"][59]["missing"] = ["f2"]
        rep = run(doc)
        self.assertEqual(len(rep["panels"][0]["mask"]), 59)
        self.assertIsNotNone(rep["panels"][0]["reason"])
        for arm in ARMS:
            self.assertEqual(fills(rep, arm, "BUY", doc["calendar"][1]), [], arm)

    def test_07_simple_rule_gates_only_R(self):
        doc = scenario()
        doc["panels"][0]["simple"] = False
        rep = run(doc)
        d1 = doc["calendar"][1]
        self.assertEqual(fills(rep, "R", "BUY", d1), [])
        for arm in ("F", "U", "B", "M"):
            self.assertEqual(len(fills(rep, arm, "BUY", d1)), 10, arm)

    def test_14_boundary_rejected_even_with_later_quotes(self):
        days = weekdays(date(2001, 1, 1), 18)
        doc = scenario(days=days, block={"start": days[1], "end": days[11]}, signal_idx=[0, 5, 10])
        rep = run(doc)
        self.assertEqual(rep["panels"][2]["reason"], "BLOCK_BOUNDARY")
        for arm in ARMS:
            book = rep["arms"][arm]
            self.assertTrue(all(e["instant"][:10] <= days[11] for e in book["events"]), arm)
            self.assertEqual(max(d["date"] for d in book["daily"]), days[11], arm)

    def test_14_first_signal_without_preceding_session(self):
        days = weekdays(date(2001, 1, 1), 12)
        doc = scenario(days=days, block={"start": days[0], "end": days[11]}, signal_idx=[0, 5, 10])
        rep = run(doc)
        self.assertEqual(fills(rep, "F", "BUY", days[0]), [])
        self.assertEqual(len(fills(rep, "F", "BUY", days[1])), 10)
        self.assertEqual(rep["panels"][0]["entry"], days[1])
        self.assertEqual(rep["panels"][0]["exit"], days[6])

    def test_08_missing_market_evidence_blocks_every_arm(self):
        doc = scenario()
        doc["panels"][0].update({"market_available": False, "f5": None, "simple": None})
        rep = run(doc)
        self.assertIsNotNone(rep["panels"][0]["reason"])
        for arm in ARMS:
            self.assertEqual(fills(rep, arm, "BUY", doc["calendar"][1]), [], arm)


class ShortlistEdges(Base):
    def test_03_tie_at_cutoff_uses_stable_id(self):
        def table(i):
            t = base_table(i)
            if i == 21:
                t["f1"] = 50  # ties S020 at the 21st place
            return t
        rep = run(scenario(table=table))
        ids = [g["id"] for g in rep["arms"]["B"]["cohorts"][0]["ranking"]]
        self.assertEqual(len(ids), 21)
        self.assertIn("S020", ids)
        self.assertNotIn("S021", ids)

    def test_03_nonpositive_dropped_after_cut(self):
        rep = run(scenario(table=lambda i: {**base_table(i), "f1": 17 - i}))
        self.assertEqual([g["id"] for g in rep["arms"]["B"]["cohorts"][0]["ranking"]],
                         [f"S{i:03d}" for i in range(17)])

    def test_05_singleton_shortlist(self):
        doc = scenario(table=lambda i: {**base_table(i), "f1": 5 if i == 0 else -i})
        rep = run(doc)
        c = rep["arms"]["F"]["cohorts"][0]
        self.assertEqual(c["selected"], ["S000"])
        self.assertEqual(c["ranking"][0]["ranks"], {"f1": 0.5, "f2": 0.5, "f3": 0.5, "f4": 0.5})
        self.assertEqual(c["ranking"][0]["score"], 0.5)
        self.assertEqual(len(fills(rep, "F", "BUY", doc["calendar"][1])), 1)

    def test_05_empty_shortlist(self):
        doc = scenario(table=lambda i: {**base_table(i), "f1": -i - 1})
        rep = run(doc)
        for arm in ("B", "F", "U", "R", "O2", "O3", "O4", "O5"):
            self.assertEqual(rep["arms"][arm]["cohorts"][0]["selected"], [], arm)
            self.assertEqual(fills(rep, arm, "BUY"), [], arm)

    def test_A3A_P01_ties_and_P04_fewer_than_ten(self):
        vals = [3, 1, 4, 1, 5]
        doc = scenario(table=lambda i: {**base_table(i), "f1": vals[i] if i < 5 else -i})
        c = run(doc)["arms"]["B"]["cohorts"][0]
        ranks = {g["id"]: g["ranks"]["f1"] for g in c["ranking"]}
        self.assertEqual([ranks[f"S{i:03d}"] for i in range(5)], [0.5, 0.125, 0.75, 0.125, 1.0])
        self.assertEqual(c["selected"], ["S004", "S002", "S000", "S001", "S003"])

    def test_A3A_P05_combined_score_and_stable_order(self):
        cols = {"f1": [4, 3, 2, 1], "f2": [1, 2, 3, 4], "f3": [2, 2, 1, 1], "f4": [1, 1, 1, 1]}
        doc = scenario(table=lambda i: {**base_table(i), **({c: v[i] for c, v in cols.items()} if i < 4
                                                           else {"f1": -i})})
        c = run(doc)["arms"]["F"]["cohorts"][0]
        self.assertEqual([g["id"] for g in c["ranking"]], ["S000", "S001", "S002", "S003"])
        for g, want in zip(c["ranking"], (Fr(7, 12), Fr(7, 12), Fr(5, 12), Fr(5, 12))):
            self.assertAlmostEqual(g["score"], float(want), places=12)


# ---------------------------------------------------------------- items 7, 11-16, 20
class GateLedgerAndMutation(Base):
    def test_07_12_20_f5_blocks_entries_not_ranks(self):
        doc = scenario()
        doc["panels"][0]["f5"] = False
        rep = run(doc)
        d1 = doc["calendar"][1]
        for arm in ("MG", "B", "F", "O1", "O2", "O3", "O4"):
            self.assertEqual(fills(rep, arm, "BUY", d1), [], arm)
        for arm in ("M", "U", "R", "O5"):
            self.assertEqual(len(fills(rep, arm, "BUY", d1)), 10, arm)
        f, u = rep["arms"]["F"]["cohorts"][0], rep["arms"]["U"]["cohorts"][0]
        self.assertEqual((f["ranking"], f["selected"]), (u["ranking"], u["selected"]))
        self.assertEqual(by_date(rep["arms"]["F"]["daily"])[d1]["cash"], "1000000.00")
        self.assertEqual(by_date(rep["arms"]["U"]["daily"])[d1]["cash"], "499000.00")
        reconcile(self, rep)
        # Item 20: spreads equal arm return differences and satisfy the identity.
        net = {a: by_date(rep["arms"][a]["daily"]) for a in ("F", "B", "MG", "M")}
        checked = 0
        for row_ in rep["comparison"]["daily"]:
            d, s = row_["date"], row_["spreads"]
            if not row_.get("identity_checked"):
                continue
            checked += 1
            for name, (x, y) in {"F-M": ("F", "M"), "F-B": ("F", "B"), "B-MG": ("B", "MG"), "MG-M": ("MG", "M")}.items():
                self.assertAlmostEqual(s[name], net[x][d]["net_return"] - net[y][d]["net_return"], places=15)
            self.assertAlmostEqual(s["F-M"], s["F-B"] + s["B-MG"] + s["MG-M"], places=15)
        self.assertGreater(checked, 0)
        # F skips the D1 entry fee that M pays (+0.001) and pays the same fee at D6 (-0.001).
        spreads = by_date(rep["comparison"]["daily"])
        self.assertAlmostEqual(spreads[d1]["spreads"]["F-M"], 0.001, places=15)
        self.assertAlmostEqual(spreads[doc["calendar"][6]]["spreads"]["F-M"], -0.001, places=15)
        self.assertAlmostEqual(rep["comparison"]["contrasts"]["F-M"]["mean_net_bp"], 0.0, places=9)

    def test_12_halt_in_one_book_does_not_halt_another(self):
        doc = scenario()
        doc["panels"][0]["f5"] = False  # F stays in cash on D1; U buys ten names
        for s in doc["sessions"][3:]:
            for sid in list(s["marks"]):
                set_price(doc, s["date"], sid, 83)
        for p in doc["panels"][1:]:
            for r in p["stocks"]:
                r["signal_close"] = 83
        rep = run(doc)
        u, f = rep["arms"]["U"], rep["arms"]["F"]
        d3, d6 = doc["calendar"][3], doc["calendar"][6]
        # The 83 open gaps through each 96 stop (entry 100 less 2 x ATR 2): ten stop sales at the open.
        stops = fills(rep, "U", "SELL", d3)
        self.assertEqual({(e["reason"], e["price"], e["charge"]) for e in stops}, {("STOP_OPEN", "83.00", "83.00")})
        self.assertEqual(len(stops), 10)
        # 499,000 + 415,000 - 830 = 913,170, an 8.683% drawdown, so the closing halt triggers.
        self.assertEqual(by_date(u["daily"])[d3]["confirmed_nav"], "913170.00")
        self.assertTrue(by_date(u["daily"])[d3]["halted"])
        self.assertEqual(fills(rep, "U", "BUY", d6), [])
        self.assertFalse(by_date(f["daily"])[d3]["halted"])
        self.assertEqual(len(fills(rep, "F", "BUY", d6)), 10)
        reconcile(self, rep)

    def test_15_stale_signal_close_blocks_only_books_holding_the_name(self):
        doc = scenario()
        doc["panels"][1]["stocks"] = [row(f"S{i:03d}", base_table((i + 35) % 70)) for i in range(70)]
        d5, d6 = doc["calendar"][5], doc["calendar"][6]
        del session(doc, d5)["marks"]["S000"]
        rep = run(doc)
        self.assertTrue(by_date(rep["arms"]["B"]["daily"])[d5]["stale"])
        self.assertEqual(fills(rep, "B", "BUY", d6), [], "a stale book takes no new risk")
        self.assertEqual(len(fills(rep, "B", "SELL", d6)), 10, "prior exit obligations still run")
        self.assertFalse(by_date(rep["arms"]["M"]["daily"])[d5]["stale"])
        self.assertTrue(fills(rep, "M", "BUY", d6), "a book without the stale name may still rotate")

    def test_12_ten_position_limit_counts_blocked_holding(self):
        doc = scenario()
        doc["panels"][1]["stocks"] = [row(f"S{i:03d}", base_table((i + 35) % 70)) for i in range(70)]
        d6 = doc["calendar"][6]
        set_price(doc, d6, "S000", 100, tradable=False)
        rep = run(doc, "--same-open-proceeds")  # cash is not binding, so only the limit can bind
        self.assertEqual(len(fills(rep, "B", "SELL", d6)), 9)
        self.assertEqual(len(fills(rep, "B", "BUY", d6)), 9)
        day6 = by_date(rep["arms"]["B"]["daily"])[d6]
        self.assertEqual(len(day6["holdings"]), 10)
        self.assertIn("S000", day6["holdings"])
        self.assertNotIn("S044", day6["holdings"], "the lowest-priority new name is the one left out")
        self.assertEqual(day6["cash"], "497200.00")  # 499,000 + 9 x 49,900 - 9 x 50,100

    def test_14_omitted_panel_blocks_risk_but_keeps_exits(self):
        doc = scenario()
        omitted = doc["panels"].pop(1)
        d6 = doc["calendar"][6]
        self.assertEqual(omitted["date"], doc["calendar"][5])
        rep = run(doc)
        for arm in ARMS:
            self.assertEqual(fills(rep, arm, "BUY", d6), [], arm)
        for arm in ("F", "B", "M", "U"):
            self.assertEqual(len(fills(rep, arm, "SELL", d6)), 10, arm)

    def test_16_fee_option_enters_sizing_and_fills(self):
        rep = run(scenario(), "--fee-bps", "40")
        buys = fills(rep, "F", "BUY")
        self.assertEqual({(e["quantity"], e["charge"]) for e in buys}, {(500, "200.00")})
        self.assertEqual(by_date(rep["arms"]["F"]["daily"])[scenario()["calendar"][1]]["cash"], "498000.00")

    def test_11_future_mutation_leaves_earlier_decisions(self):
        doc = scenario()
        base = run(doc)
        cut = doc["calendar"][5]
        mut = copy.deepcopy(doc)
        for s in mut["sessions"]:
            if s["date"] > cut:
                s["marks"] = {k: 140 for k in s["marks"]}
                for p in s["prints"]:
                    p["open"], p["tradable"] = 60, (p["symbol"] != "S003")
        for p in mut["panels"]:
            if p["date"] > cut:
                for r in p["stocks"]:
                    r["f1"], r["f2"], r["signal_close"] = -r["f1"], -r["f2"], 140
        got = run(mut)
        self.assertEqual(got["panels"][0], base["panels"][0])
        for arm in ARMS:
            a, b = base["arms"][arm], got["arms"][arm]
            self.assertEqual(a["cohorts"][0], b["cohorts"][0], arm)
            self.assertEqual([d for d in a["daily"] if d["date"] <= cut], [d for d in b["daily"] if d["date"] <= cut], arm)
            self.assertEqual([e for e in a["events"] if e["instant"][:10] <= cut],
                             [e for e in b["events"] if e["instant"][:10] <= cut], arm)

    def test_13_same_open_proceeds_sensitivity(self):
        doc = scenario()
        doc["panels"][1]["stocks"] = [row(f"S{i:03d}", base_table((i + 35) % 70)) for i in range(70)]
        d6 = doc["calendar"][6]
        for flag, cash, bought in (((), "547100.00", 9), (("--same-open-proceeds",), "497000.00", 10)):
            rep = run(doc, *flag)
            b = rep["arms"]["B"]
            self.assertEqual(len(fills(rep, "B", "SELL", d6)), 10, flag)
            self.assertEqual(len(fills(rep, "B", "BUY", d6)), bought, flag)
            self.assertEqual(by_date(b["daily"])[d6]["cash"], cash, flag)
            cancels = [e for e in b["events"] if e["action"] == "CANCEL" and e["instant"].startswith(d6)]
            self.assertEqual([e["symbol"] for e in cancels], ["S044"] if bought == 9 else [], flag)
            reconcile(self, rep)

    def test_14_16_scheduled_exit_boundary_and_net_results(self):
        doc = scenario()
        end = doc["calendar"][-1]
        for sid in doc["sessions"][-1]["marks"]:
            set_price(doc, end, sid, 102)
        rep = run(doc)
        self.assertEqual(rep["panels"][-1]["reason"], "BLOCK_BOUNDARY")
        f = rep["arms"]["F"]
        sells = fills(rep, "F", "SELL", end)
        self.assertEqual(len(sells), 10)
        self.assertTrue(all(e["reason"] == "SCHEDULED" and e["price"] == "102.00" for e in sells))
        self.assertEqual(fills(rep, "F", "SELL", doc["calendar"][6]), [], "repeat selection is netted")
        s = f["summary"]
        self.assertEqual((s["charges"], s["net_pnl"], s["ending_confirmed_nav"], s["turnover_inr"]),
                         ("2020.00", "7980.00", "1007980.00", "1010000.00"))
        daily = by_date(f["daily"])
        d1 = doc["calendar"][1]
        self.assertAlmostEqual(daily[d1]["exposure"], 500000 / 999000, places=12)
        self.assertAlmostEqual(daily[d1]["turnover"], 0.5, places=12)
        self.assertAlmostEqual(daily[end]["net_return"], 8980 / 999000, places=12)
        self.assertEqual(daily[end]["exposure"], 0)

    def test_15_stale_valuation(self):
        doc = scenario()
        d3, d4 = doc["calendar"][3], doc["calendar"][4]
        del session(doc, d3)["marks"]["S000"]  # S000 is held by B; M holds names chosen by momentum
        rep = run(doc)
        b = by_date(rep["arms"]["B"]["daily"])
        self.assertEqual((b[d3]["stale"], b[d3]["confirmed_nav"], b[d3]["net_return"]), (True, None, None))
        self.assertIsNone(b[d4]["net_return"], "the successor of a stale date has no return")
        self.assertIsNotNone(b[d4]["confirmed_nav"])
        s = rep["arms"]["B"]["summary"]
        self.assertIn(d3, s["stale_dates"])
        self.assertIsNone(s["net_pnl"])
        self.assertNotIn("S000", expected_selected(doc["panels"][0], "M"))
        self.assertFalse(by_date(rep["arms"]["M"]["daily"])[d3]["stale"])

    def test_15_unresolved_holding_at_block_end(self):
        doc = scenario()
        end = doc["calendar"][-1]
        set_price(doc, end, "S000", 100, tradable=False)
        rep = run(doc)
        s = rep["arms"]["B"]["summary"]
        self.assertEqual(s["unresolved_holdings"], {"S000": 500})
        self.assertIn("S000", s["pending_exits"])
        self.assertIsNone(s["net_pnl"])


# ---------------------------------------------------------------- item 17
class Months(Base):
    def test_17_full_versus_partial_month_denominator(self):
        days = weekdays(date(2001, 1, 29), 25)
        self.assertEqual((days[2], days[-2], days[-1]), ("2001-01-31", "2001-03-01", "2001-03-02"))
        doc = scenario(days=days, block={"start": "2001-01-31", "end": "2001-03-01"})
        for s in doc["sessions"]:
            if s["date"] >= "2001-02-02":
                for sid in list(s["marks"]):
                    set_price(doc, s["date"], sid, 103)
        for p in doc["panels"]:
            for r in p["stocks"]:
                r["signal_close"] = session(doc, p["date"])["marks"][r["id"]]
        rep = run(doc)
        f = rep["arms"]["F"]
        months = {m["month"]: m for m in f["monthly"]}
        self.assertEqual({k: m["full"] for k, m in months.items()}, {"2001-01": False, "2001-02": True, "2001-03": False})
        self.assertIsNone(months["2001-01"]["target_met"])
        self.assertIsNone(months["2001-03"]["target_met"])
        jan31 = Fr(by_date(f["daily"])["2001-01-31"]["confirmed_nav"])
        feb_end = Fr(by_date(f["daily"])["2001-02-28"]["confirmed_nav"])
        self.assertEqual(Fr(months["2001-02"]["pnl"]), feb_end - jan31)
        self.assertEqual(months["2001-02"]["target_met"], feb_end >= jan31 * Fr(101, 100))
        self.assertTrue(months["2001-02"]["target_met"])
        s = f["summary"]
        self.assertEqual((s["full_months"], s["target_hits"], s["target_fraction"]), (1, 1, 1.0))


# ---------------------------------------------------------------- items 18-19
def selection_doc():
    def table(i):
        t = {"f1": 70 - i, "f2": 70 - i, "f3": 70 - i, "f4": 70 - i, "momentum": (17 * i) % 70 + 1}
        if i in (10, 11):
            t.update({c: 1000 - i for c in ("f2", "f3", "f4")})
        if i in (8, 9):
            t.update({c: -1000 + i for c in ("f2", "f3", "f4")})
        return t
    doc = scenario(table=table)
    d6 = doc["calendar"][6]
    for sid, px in (("S010", 103), ("S011", 101), ("S008", 99)):
        set_price(doc, d6, sid, px)
    return doc


class SelectionMetrics(Base):
    def test_18_D_over_K_D_over_10_and_per_changed_slot(self):
        doc = selection_doc()
        f, b = expected_selected(doc["panels"][0], "F"), expected_selected(doc["panels"][0], "B")
        self.assertEqual((sorted(set(f) - set(b)), sorted(set(b) - set(f))), (["S010", "S011"], ["S008", "S009"]))
        row_ = run(doc)["selection"]["rows"][0]
        self.assertEqual((sorted(row_["added"]), sorted(row_["displaced"]), row_["K"], row_["changed_slots"]),
                         (["S010", "S011"], ["S008", "S009"], 10, 2))
        D = (Fr(3, 100) + Fr(1, 100)) - (Fr(-1, 100) + 0)
        for key, want in (("D", D), ("D_over_K", D / 10), ("D_over_10", D / 10), ("per_changed_slot", D / 2)):
            self.assertAlmostEqual(row_[key], float(want), places=12, msg=key)

    def test_19_missing_unchanged_label_cancels(self):
        doc = selection_doc()
        drop_print(doc, doc["calendar"][6], "S000")
        row_ = run(doc)["selection"]["rows"][0]
        self.assertAlmostEqual(row_["D"], 0.05, places=12)
        self.assertFalse(row_["joint_complete"])
        self.assertIn("S000", row_["failures"])

    def test_19_missing_changed_label_invalidates_spread(self):
        doc = selection_doc()
        drop_print(doc, doc["calendar"][6], "S010")
        rep = run(doc)
        row_ = rep["selection"]["rows"][0]
        self.assertIsNone(row_["D"])
        self.assertIsNone(row_["D_over_K"])
        self.assertIn("S010", row_["failures"])
        cov = rep["selection"]["coverage"]
        self.assertLess(cov["measured"], cov["planned_non_cash"])


# ---------------------------------------------------------------- contract and negative controls
class ContractAndNegativeControls(Base):
    def assert_rejected(self, doc):
        proc = run(doc, expect_ok=False)
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, "")

    def test_invalid_inputs_exit_nonzero(self):
        bad = scenario()
        bad["panels"][0]["f5"] = None
        self.assert_rejected(bad)
        dup = scenario()
        dup["panels"][0]["stocks"][1]["id"] = "S000"
        self.assert_rejected(dup)
        off = scenario()
        off["panels"][0]["date"] = "2001-01-06"  # a Saturday absent from the calendar
        self.assert_rejected(off)
        conflict = scenario()
        conflict["panels"][0]["stocks"][0]["signal_close"] = 101
        self.assert_rejected(conflict)
        many = scenario(n=101)
        self.assert_rejected(many)

    def test_negative_control_reconcile_detects_corruption(self):
        rep = run(scenario())
        broken = copy.deepcopy(rep)
        broken["arms"]["F"]["daily"][3]["cash"] = "499000.01"
        with self.assertRaises(AssertionError):
            reconcile(self, broken)

    def test_negative_control_wrong_tiebreak_is_detected(self):
        def table(i):
            t = base_table(i)
            t["f4"] = 0  # equal column
            t["f2"] = t["f3"] = 0
            return t
        doc = scenario(table=table)
        got = run(doc)["arms"]["O1"]["cohorts"][0]["selected"]
        right = expected_selected(doc["panels"][0], "O1")
        wrong = sorted([r["id"] for r in mask_rows(doc["panels"][0])], reverse=True)[:10]
        self.assertEqual(got, right)
        self.assertNotEqual(got, wrong)


if __name__ == "__main__":
    unittest.main()
