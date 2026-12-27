"""A2C: independent black-box checks of the C2A CLI and v1 trace.

Expectations come from the A2B v2 cases in review_tests/A2B-ledger.md and
were derived before C2A existed. These tests never import fortitude.ledger.
Each scenario is piped to `python -B -m fortitude.c2a -` as synthetic JSON.

Run from the repository root:
    python -B -m unittest discover -s review_tests -p "test_a2c*.py" -v
"""
import copy
from decimal import Decimal as D
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
BIG = "1000000000.00"  # traded value large enough not to bind


def day(i):
    return f"2001-03-{i + 1:02d}"


def bar(symbol, instant, open_, tradable=True, **fields):
    row = {"symbol": symbol, "instant": instant, "open": open_, "tradable": tradable}
    row.update(fields)
    return row


def scenario(sessions, positions=None, **config):
    cfg = {"initial_cash": "1000000.00", "same_open_proceeds": False, "halt_mode": "block"}
    cfg.update(config)
    doc = {"schema": "fortitude.c2a.scenario.v1", "source": "synthetic",
           "config": cfg, "sessions": sessions}
    if positions:
        doc["positions"] = positions
    return doc


def run(doc):
    proc = subprocess.run([sys.executable, "-B", "-m", "fortitude.c2a", "-"],
                          input=json.dumps(doc), capture_output=True, text=True,
                          cwd=ROOT, timeout=60)
    if proc.returncode != 0:
        raise AssertionError(f"CLI exit {proc.returncode}: {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def events(trace, action=None, symbol=None):
    return [e for e in trace["events"]
            if (action is None or e["action"] == action)
            and (symbol is None or e["symbol"] == symbol)]


def on(event, i, hhmm="09:15"):
    return event["instant"] == f"{day(i)}T{hhmm}:00+05:30"


class Base(unittest.TestCase):
    def check_invariants(self, trace):
        """Ledger invariants that must hold in every trace."""
        for e in trace["events"]:
            self.assertGreaterEqual(D(e["cash"]), 0, e)
            for symbol, qty in e["holdings"].items():
                self.assertGreater(qty, 0, (symbol, e))
            if e["action"] in ("BUY", "SELL"):
                self.assertIs(e["tradable"], True, e)
            if e["action"] == "BUY" and e.get("limit"):
                self.assertLessEqual(D(e["price"]), D(e["limit"]), e)
        for c in trace["closes"]:
            self.assertGreaterEqual(D(c["cash"]), 0, c)

    def go(self, doc):
        trace = run(doc)
        self.check_invariants(trace)
        return trace


# ---------------------------------------------------------------- T1
def t1(open_="505.00", tradable=True, print_row=True, **bar_fields):
    d1 = {"date": day(1), "marks": {"ALFA": "508.00"}}
    if print_row:
        d1["prints"] = [bar("ALFA", "09:15", open_, tradable, **bar_fields)]
    return scenario([
        {"date": day(0), "marks": {"ALFA": "500.00"},
         "orders": [{"symbol": "ALFA", "atr": "10.00", "traded_value": "50000000.00",
                     "priority": 1, "limit": "510.00"}]},
        d1])


class T1NextOpen(Base):
    def test_sizes_at_signal_and_fills_at_next_open(self):
        tr = self.go(t1())
        order = tr["closes"][0]["orders"][0]
        self.assertEqual((order["target"], order["limit"], order["stop_distance"]),
                         (196, "510.00", "20.00"))
        self.assertEqual(tr["closes"][0]["cash"], "1000000.00")
        buys = events(tr, "BUY", "ALFA")
        self.assertEqual(len(buys), 1)
        b = buys[0]
        self.assertTrue(on(b, 1))
        self.assertEqual((b["quantity"], b["price"], b["charge"], b["cash"]),
                         (196, "505.00", "197.96", "900822.04"))
        c1 = tr["closes"][1]
        self.assertEqual((c1["confirmed_nav"], c1["stops"]["ALFA"]), ("1000390.04", "485.00"))

    def test_open_equal_to_limit_fills(self):
        b = events(self.go(t1("510.00")), "BUY", "ALFA")[0]
        self.assertEqual((b["price"], b["charge"], b["cash"]), ("510.00", "199.92", "899840.08"))

    def test_cancels_above_limit_untradable_or_absent(self):
        for doc in (t1("511.00"), t1(tradable=False), t1(print_row=False)):
            tr = self.go(doc)
            self.assertEqual(events(tr, "BUY"), [])
            self.assertEqual(len(events(tr, "CANCEL", "ALFA")), 1)
            self.assertEqual((tr["closes"][1]["cash"], tr["closes"][1]["holdings"]),
                             ("1000000.00", {}))


# ---------------------------------------------------------------- T2
def t2(d3_bar):
    return scenario([
        {"date": day(0), "marks": {"BETA": "1000.00"},
         "orders": [{"symbol": "BETA", "atr": "25.00", "traded_value": BIG, "limit": "1020.00"}]},
        {"date": day(1), "prints": [bar("BETA", "09:15", "1000.00")], "marks": {"BETA": "1000.00"}},
        {"date": day(2), "marks": {"BETA": "960.00"}},
        {"date": day(3), "prints": [d3_bar]}])


class T2GapStop(Base):
    def test_entry(self):
        b = events(self.go(t2(bar("BETA", "09:15", "930.00"))), "BUY", "BETA")[0]
        self.assertEqual((b["quantity"], b["charge"], b["cash"], b["stops"]["BETA"]),
                         (92, "184.00", "907816.00", "950.00"))

    def test_gap_sells_at_open(self):
        tr = self.go(t2(bar("BETA", "09:15", "930.00")))
        sells = events(tr, "SELL", "BETA")
        self.assertEqual(len(sells), 1)
        s = sells[0]
        self.assertTrue(on(s, 3))
        self.assertEqual((s["quantity"], s["price"], s["charge"], s["cash"], s["overshoot"],
                          s["assumed_intrabar"]),
                         (92, "930.00", "171.12", "993204.88", "20.00", False))

    def test_intrabar_touch_fills_at_stop_by_assumption(self):
        tr = self.go(t2(bar("BETA", "09:15", "955.00", high="960.00", low="945.00",
                            close="950.00")))
        s = events(tr, "SELL", "BETA")[0]
        self.assertEqual((s["price"], s["charge"], s["cash"], s["assumed_intrabar"]),
                         ("950.00", "174.80", "995041.20", True))


# ---------------------------------------------------------------- T3
LOCKED = [f"{h:02d}:{m:02d}" for h in (9, 10, 11) for m in range(0, 60, 5)
          if (9, 15) <= (h, m) <= (11, 25)]


def t3(blocked_all_day=False):
    s = [{"date": day(0), "marks": {"GAMA": "300.00"},
          "orders": [{"symbol": "GAMA", "atr": "7.50", "traded_value": BIG, "limit": "306.00"}]},
         {"date": day(1), "prints": [bar("GAMA", "09:15", "300.00")], "marks": {"GAMA": "300.00"}}]
    s += [{"date": day(i), "marks": {"GAMA": m}}
          for i, m in ((2, "295.00"), (3, "292.00"), (4, "291.00"), (5, "290.00"))]
    if blocked_all_day:
        s += [{"date": day(6), "prints": [bar("GAMA", "09:15", "259.00", False, volume=0)]},
              {"date": day(7), "prints": [bar("GAMA", "09:15", "262.00")]}]
    else:
        rows = [bar("GAMA", t, "259.00", False, volume=0) for t in LOCKED]
        rows.append(bar("GAMA", "11:30", "260.00", volume=1000))
        s.append({"date": day(6), "prints": rows})
    return scenario(s)


class T3BlockedExit(Base):
    def test_exit_waits_for_first_tradable_print(self):
        self.assertEqual(len(LOCKED), 27)
        tr = self.go(t3())
        b = events(tr, "BUY", "GAMA")[0]
        self.assertEqual((b["quantity"], b["charge"], b["cash"]), (308, "184.80", "907415.20"))
        sells = events(tr, "SELL", "GAMA")
        self.assertEqual(len(sells), 1, "scheduled exit and stop must make one sale")
        s = sells[0]
        self.assertTrue(on(s, 6, "11:30"))
        self.assertEqual((s["quantity"], s["price"], s["charge"], s["cash"]),
                         (308, "260.00", "160.16", "987335.04"))
        defers = [e for e in events(tr, "DEFER", "GAMA") if e["instant"] < s["instant"]]
        self.assertTrue(defers, "the blocked 09:15 exit should be recorded")

    def test_blocked_all_day_keeps_position_stale_then_sells_next_session(self):
        tr = self.go(t3(blocked_all_day=True))
        c6 = tr["closes"][6]
        self.assertEqual((c6["holdings"], c6["cash"], c6["stale"], c6["confirmed_nav"], c6["nav"]),
                         ({"GAMA": 308}, "907415.20", True, None, "996735.20"))
        self.assertIn("GAMA", c6["pending_exits"])
        s = events(tr, "SELL", "GAMA")
        self.assertEqual(len(s), 1)
        self.assertTrue(on(s[0], 7))
        self.assertEqual((s[0]["price"], s[0]["charge"], s[0]["cash"]),
                         ("262.00", "161.39", "987949.81"))


# ---------------------------------------------------------------- T4
NAMES = [f"A{i}" for i in range(1, 11)]


class T4FundingAfterCosts(Base):
    def test_tenth_order_cancelled_not_resized(self):
        tr = self.go(scenario([
            {"date": day(0), "marks": {s: "100.00" for s in NAMES},
             "orders": [{"symbol": s, "atr": "2.00", "traded_value": BIG, "limit": "102.00",
                         "priority": i} for i, s in enumerate(NAMES, 1)]},
            {"date": day(1), "prints": [bar(s, "09:15", "102.00") for s in NAMES],
             "marks": {s: "102.00" for s in NAMES}}]))
        buys = events(tr, "BUY")
        self.assertEqual([b["symbol"] for b in buys], NAMES[:9])
        for b in buys:
            self.assertEqual((b["quantity"], b["price"], b["charge"]), (980, "102.00", "199.92"))
        self.assertEqual(len(events(tr, "CANCEL", "A10")), 1)
        c1 = tr["closes"][1]
        self.assertEqual(c1["cash"], "98560.72")
        self.assertNotIn("A10", c1["holdings"])


# ---------------------------------------------------------------- T5
class T5MissingMark(Base):
    def test_stale_mark_blocks_new_risk_and_exit_still_runs(self):
        s = [{"date": day(0), "marks": {"DELT": "1000.00"},
              "orders": [{"symbol": "DELT", "atr": "40.00", "traded_value": BIG, "limit": "1020.00"}]},
             {"date": day(1), "prints": [bar("DELT", "09:15", "1000.00")], "marks": {"DELT": "1000.00"}}]
        s += [{"date": day(i), "marks": {"DELT": m}}
              for i, m in ((2, "1010.00"), (3, "1015.00"), (4, "1020.00"))]
        s += [{"date": day(5), "marks": {"ECHO": "100.00"},
               "orders": [{"symbol": "ECHO", "quantity": 100, "limit": "102.00"}]},
              {"date": day(6), "prints": [bar("DELT", "09:15", "980.00"), bar("ECHO", "09:15", "100.00")],
               "marks": {"ECHO": "100.00"}}]
        tr = self.go(scenario(s))
        b = events(tr, "BUY", "DELT")[0]
        self.assertEqual((b["quantity"], b["charge"], b["cash"]), (59, "118.00", "940882.00"))
        c4, c5 = tr["closes"][4], tr["closes"][5]
        self.assertEqual(c4["confirmed_nav"], "1001062.00")
        self.assertEqual((c5["holdings"], c5["stale"], c5["confirmed_nav"], c5["nav"]),
                         ({"DELT": 59}, True, None, "1001062.00"))
        self.assertEqual(c5["peak"], c4["peak"], "a stale estimate must not move the peak")
        self.assertEqual(events(tr, "BUY", "ECHO"), [], "new risk must be suppressed")
        # STAY_OUT is portfolio-level (no symbol); the order itself is cancelled.
        stay = [e for e in events(tr, "STAY_OUT") if on(e, 5, "15:30")]
        self.assertEqual([(e["symbol"], e["reason"]) for e in stay], [(None, "STALE_MARK")])
        cancel = events(tr, "CANCEL", "ECHO")
        self.assertEqual([(e["reason"], e["quantity"]) for e in cancel], [("STALE_MARK", 100)])
        self.assertEqual(c5["orders"][0]["reason"], "STALE_MARK")
        sale = events(tr, "SELL", "DELT")
        self.assertEqual(len(sale), 1)
        self.assertTrue(on(sale[0], 6))
        self.assertEqual((sale[0]["price"], sale[0]["charge"], sale[0]["cash"]),
                         ("980.00", "115.64", "998586.36"))


# ---------------------------------------------------------------- T6
MS = [f"M{i}" for i in range(1, 11)]


def t6(cash="80000.00", sessions=None):
    pos = {m: {"quantity": 940, "mark": "89.50", "stop": "88.00", "remaining_sessions": 5} for m in MS}
    if sessions is None:
        sessions = [
            {"date": day(4), "prints": [bar(m, "09:15", "89.60", high="89.80", low="88.50",
                                            close="89.50") for m in MS],
             "marks": {m: "89.50" for m in MS}},
            {"date": day(5), "marks": {**{m: "89.30" for m in MS}, "NOVA": "50.00"},
             "orders": [{"symbol": "NOVA", "quantity": 100, "limit": "51.00"}]},
            {"date": day(6), "prints": [bar(m, "09:15", "88.60") for m in MS]
             + [bar("NOVA", "09:15", "50.00")],
             "marks": {"NOVA": "50.00", "ORBT": "50.00"},
             "orders": [{"symbol": "ORBT", "quantity": 100, "limit": "51.00"}]},
            {"date": day(7), "prints": [bar("ORBT", "09:15", "50.00")]}]
    return scenario(sessions, positions=pos, initial_cash=cash, initial_peak="1000000.00")


class T6ClosingHalt(Base):
    def test_halt_at_second_close_and_per_fill_charges(self):
        tr = self.go(t6())
        c = tr["closes"]
        self.assertEqual((c[0]["confirmed_nav"], c[0]["halted"]), ("921300.00", False))
        self.assertEqual((c[1]["confirmed_nav"], c[1]["halted"]), ("919420.00", True))
        self.assertTrue(events(tr, "HALT"))
        sells = events(tr, "SELL")
        self.assertEqual(sorted(s["symbol"] for s in sells), sorted(MS))
        for s in sells:
            self.assertTrue(on(s, 6))
            # Charges are rounded per fill: 940 x 88.60 x 0.002 = 166.568 -> 166.57.
            self.assertEqual((s["quantity"], s["price"], s["charge"]), (940, "88.60", "166.57"))
        self.assertEqual(events(tr, "BUY"), [], "halted book must not buy")
        self.assertEqual((c[2]["cash"], c[2]["charges_total"], c[2]["holdings"]),
                         ("911174.30", "1665.70", {}))
        self.assertTrue(c[3]["halted"])

    def test_halt_liquidation_waits_for_blocked_name(self):
        doc = t6()
        d6 = doc["sessions"][2]
        d6["prints"] = [p for p in d6["prints"] if p["symbol"] != "M1"] + [
            bar("M1", "09:15", "87.00", False, volume=0), bar("M1", "09:20", "88.40")]
        tr = self.go(doc)
        m1 = [e for e in tr["events"] if e["symbol"] == "M1"]
        self.assertEqual([(e["action"], e["instant"][11:16]) for e in m1],
                         [("DEFER", "09:15"), ("SELL", "09:20")])
        # 940 x 88.40 = 83,096.00; charge 166.192 -> 166.19.
        self.assertEqual((m1[1]["price"], m1[1]["charge"]), ("88.40", "166.19"))
        self.assertEqual((tr["closes"][2]["cash"], tr["closes"][2]["holdings"]),
                         ("910986.68", {}))

    def boundary(self, cash):
        return self.go(t6(cash, [{"date": day(4), "marks": {m: "89.50" for m in MS}},
                                 {"date": day(5), "marks": {m: "89.30" for m in MS}}]))["closes"][1]

    def test_exact_eight_percent_halts(self):
        c = self.boundary("80580.00")
        self.assertEqual((c["confirmed_nav"], c["halted"]), ("920000.00", True))

    def test_one_paisa_above_does_not_halt(self):
        c = self.boundary("80580.01")
        self.assertEqual((c["confirmed_nav"], c["halted"]), ("920000.01", False))


# ---------------------------------------------------------------- T7
ES = [f"E{i}" for i in range(1, 11)]
NS = [f"N{i}" for i in range(1, 10)]


def t7(same_open_proceeds):
    pos = {e: {"quantity": 900, "mark": "104.80", "remaining_sessions": 1,
               "stop": "104.50" if e == "E3" else "100.00"} for e in ES}
    orders = [{"symbol": "E10", "quantity": 900, "priority": 1}]
    orders += [{"symbol": n, "quantity": 966, "limit": "98.94", "priority": i}
               for i, n in enumerate(NS, 2)]
    return scenario([
        {"date": day(5), "marks": {**{e: "104.80" for e in ES}, **{n: "97.00" for n in NS}},
         "orders": orders},
        {"date": day(6), "prints": [bar(e, "09:15", "104.00" if e == "E3" else "105.00") for e in ES]
         + [bar(n, "09:15", "97.50") for n in NS],
         "marks": {"E10": "105.00", **{n: "97.50" for n in NS}}}],
        positions=pos, initial_cash="20000.00", same_open_proceeds=same_open_proceeds)


class T7SameOpenRotation(Base):
    def exits_ok(self, tr):
        sells = events(tr, "SELL")
        self.assertEqual(sorted(s["symbol"] for s in sells), sorted(ES[:9]), "one sale per name")
        for s in sells:
            want = ("104.00", "187.20") if s["symbol"] == "E3" else ("105.00", "189.00")
            self.assertEqual((s["quantity"], s["price"], s["charge"]), (900,) + want)
        self.assertEqual([e for e in tr["events"] if e["symbol"] == "E10"
                          and e["action"] in ("BUY", "SELL")], [], "E10 is netted")

    def test_proceeds_usable_at_same_open(self):
        tr = self.go(t7(True))
        self.exits_ok(tr)
        buys = events(tr, "BUY")
        self.assertEqual([b["symbol"] for b in buys], NS)
        for b in buys:
            self.assertEqual((b["quantity"], b["price"], b["charge"]), (966, "97.50", "188.37"))
        c = tr["closes"][1]
        self.assertEqual(c["cash"], "18540.47")
        self.assertEqual(c["holdings"], {"E10": 900, **{n: 966 for n in NS}})

    def test_proceeds_not_usable_at_same_open(self):
        tr = self.go(t7(False))
        self.exits_ok(tr)
        self.assertEqual(events(tr, "BUY"), [])
        self.assertEqual(sorted(e["symbol"] for e in events(tr, "CANCEL")), sorted(NS))
        c = tr["closes"][1]
        self.assertEqual((c["cash"], c["holdings"]), ("867900.80", {"E10": 900}))


# ---------------------------------------------------------------- T8
FILL_KEYS = ("action", "instant", "symbol", "quantity", "price", "charge", "cash", "limit")


def fill(trace):
    return {k: events(trace, "BUY", "ALFA")[0][k] for k in FILL_KEYS}


class T8FutureMutation(Base):
    def test_decision_snapshot_ignores_later_data(self):
        base = self.go(t1())
        truncated = self.go(scenario(t1()["sessions"][:1]))
        self.assertEqual(truncated["closes"][0], base["closes"][0])
        mutated = t1("9999.00", tradable=False)
        mutated["sessions"][1]["marks"] = {"ALFA": "5080.00"}
        mutated["sessions"] += [{"date": day(i), "marks": {"ALFA": "1.00"}} for i in range(2, 8)]
        self.assertEqual(self.go(mutated)["closes"][0], base["closes"][0])

    def test_completed_bar_fields_cannot_change_opening_fill(self):
        base = fill(self.go(t1()))
        for fields in ({"high": "700.00", "low": "486.00", "close": "486.00", "volume": 1},
                       {"high": "505.00", "low": "505.00", "close": "505.00", "volume": 0}):
            self.assertEqual(fill(self.go(t1(**fields))), base, fields)

    def test_opening_price_and_tradability_do_change_the_fill(self):
        self.assertEqual(fill(self.go(t1("510.00")))["cash"], "899840.08")
        for doc in (t1("510.05"), t1(tradable=False)):
            tr = self.go(doc)
            self.assertEqual((events(tr, "BUY"), tr["closes"][1]["cash"]), ([], "1000000.00"))

    def test_stop_touch_ignores_later_bars(self):
        def doc(later):
            d = t1()
            d["sessions"] += [{"date": day(2), "marks": {"ALFA": "500.00"}},
                              {"date": day(3), "prints": [bar("ALFA", "09:15", "490.00",
                                                              high="491.00", low="484.00",
                                                              close="486.00")] + later}]
            return d
        quiet = self.go(doc([]))
        wild = self.go(doc([bar("ALFA", "09:20", "9.00", low="1.00"),
                            bar("ALFA", "09:25", "900.00")]))
        s = events(quiet, "SELL", "ALFA")
        self.assertEqual(len(s), 1)
        self.assertEqual((s[0]["price"], s[0]["charge"], s[0]["cash"], s[0]["assumed_intrabar"]),
                         ("485.00", "190.12", "995691.92", True))
        self.assertEqual(events(wild, "SELL", "ALFA"), s)

    def test_stop_touched_inside_entry_bar_is_flagged_assumption(self):
        # The open is the bar's first trade, so a later low in that bar follows the entry.
        tr = self.go(t1(high="506.00", low="480.00", close="490.00"))
        self.assertEqual(fill(tr), fill(self.go(t1())))
        s = events(tr, "SELL", "ALFA")
        self.assertEqual(len(s), 1)
        self.assertTrue(on(s[0], 1, "09:20"))
        self.assertEqual((s[0]["price"], s[0]["cash"], s[0]["assumed_intrabar"]),
                         ("485.00", "995691.92", True))


if __name__ == "__main__":
    unittest.main()
