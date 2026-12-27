"""Synthetic C2A acceptance tests. No market files or external services."""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from fortitude.ledger import Ledger, Print, SCENARIO, TRACE, simulate


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "c2a"
DAYS = ("2001-01-05", "2001-01-08", "2001-01-09", "2001-01-10", "2001-01-11",
        "2001-01-12", "2001-01-15", "2001-01-16", "2001-01-17")


def make(n, positions=None, **config):
    return {"schema": SCENARIO, "source": "synthetic", "config": config,
            "sessions": [{"date": d} for d in DAYS[:n]], "positions": positions or {}}


def bar(price, s="A", instant="09:15", tradable=True, **extra):
    return dict(symbol=s, open=price, instant=instant, tradable=tradable, **extra)


def order(qty, s="A", **extra):
    return dict(symbol=s, quantity=qty, **extra)


def seed(qty, mark, left=5, **extra):
    return dict(quantity=qty, mark=mark, remaining_sessions=left, **extra)


def sized(close, atr, price, n=2):
    case = make(n)
    days = case["sessions"]
    days[0].update(marks={"A": close}, orders=[dict(symbol="A", atr=atr,
                                                     traded_value=50_000_000, priority=1)])
    days[1]["prints"] = [bar(price)]
    for day in days[1:]:
        day["marks"] = {"A": price}
    return case


def events(trace, action):
    return [e for e in trace["events"] if e["action"] == action]


def cli(*args, data=None):
    return subprocess.run([sys.executable, "-B", "-m", "fortitude.c2a", *args], cwd=ROOT,
                          input=data, capture_output=True, text=True, timeout=15)


def run_case(scenario):
    result = cli("-", data=json.dumps(scenario))
    if result.returncode:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


class Acceptance(unittest.TestCase):
    def test_t1_open_limit_and_cancellation(self):
        for price, ok, cash, fee in [(505, True, "900822.04", "197.96"),
                                      (510, True, "899840.08", "199.92"),
                                      (511, True, "1000000.00", "0.00"),
                                      (505, False, "1000000.00", "0.00")]:
            with self.subTest(price=price, tradable=ok):
                case = sized(500, 10, price)
                case["sessions"][1].update(prints=[bar(price, tradable=ok), bar(500, instant="09:20")],
                                           marks={"A": 508})
                trace = run_case(case)
                first, last = trace["closes"]
                self.assertEqual(first["holdings"], {})
                self.assertEqual(first["orders"][0]["limit"], "510.00")
                self.assertEqual(first["orders"][0]["delta"], 196)
                event, = trace["events"]
                self.assertTrue(event["instant"].startswith(DAYS[1] + "T09:15"))
                self.assertEqual((event["cash"], event["charge"]), (cash, fee))
                self.assertEqual(event["action"], "BUY" if fee != "0.00" else "CANCEL")
                if price == 505 and ok:
                    self.assertEqual(last["stops"], {"A": "485.00"})
                    self.assertEqual(last["nav"], "1000390.04")

    def test_t2_gap_and_intrabar(self):
        case = sized(1000, 25, 1000, 4)
        d3 = case["sessions"][3]
        d3["prints"] = [bar(930)]
        buy, sale = run_case(case)["events"]
        self.assertEqual((buy["quantity"], buy["charge"], buy["cash"], buy["stops"]["A"]),
                         (92, "184.00", "907816.00", "950.00"))
        self.assertEqual((sale["price"], sale["charge"], sale["cash"], sale["overshoot"]),
                         ("930.00", "171.12", "993204.88", "20.00"))
        self.assertEqual(1_000_000 - Decimal(sale["cash"]), Decimal("6795.12"))
        d3["prints"] = [bar(955, low=945)]
        sale, = events(run_case(case), "SELL")
        self.assertEqual((sale["price"], sale["cash"]), ("950.00", "995041.20"))
        self.assertTrue(sale["assumed_intrabar"])
        self.assertIn("09:20", sale["instant"])

    def test_t3_blocked_exit_and_late_proceeds(self):
        case = sized(300, "7.50", 300, 7)
        case["config"]["same_open_proceeds"] = True
        d5, d6 = case["sessions"][5:]
        d5.update(marks={"A": 290, "B": 100}, orders=[order(9100, "B")])
        blocked = [bar(259, instant=f"{t//60:02d}:{t%60:02d}", tradable=False, volume=0)
                   for t in range(555, 690, 5)]
        d6.update(prints=blocked + [bar(100, "B")], marks={})
        trace = run_case(case)
        self.assertEqual([e["action"] for e in trace["events"]], ["BUY", "DEFER", "CANCEL", "STAY_OUT"])
        self.assertEqual(events(trace, "CANCEL")[0]["reason"], "INSUFFICIENT_POWER")
        last = trace["closes"][-1]
        self.assertEqual((last["holdings"], last["cash"], last["nav"], last["confirmed_nav"]),
                         ({"A": 308}, "907415.20", "996735.20", None))
        self.assertEqual(last["pending_exits"]["A"]["quantity"], 308)
        d6["prints"].append(bar(260, instant="11:30"))
        sale, = events(run_case(case), "SELL")
        self.assertIn("11:30", sale["instant"])
        self.assertEqual((sale["quantity"], sale["price"], sale["charge"], sale["cash"]),
                         (308, "260.00", "160.16", "987335.04"))

    def test_t4_funding_by_priority_no_resize(self):
        case = make(2)
        d0, d1 = case["sessions"]
        names = [f"S{i}" for i in range(10)]
        d0.update(marks=dict.fromkeys(names, 100),
                  orders=[dict(symbol=s, atr=2, traded_value=10**9, priority=i)
                          for i, s in reversed(list(enumerate(names)))])
        d1.update(prints=[bar(102, s) for s in names], marks=dict.fromkeys(names, 102))
        trace = run_case(case)
        buys = events(trace, "BUY")
        self.assertEqual([e["symbol"] for e in buys], names[:-1])
        self.assertTrue(all((e["quantity"], e["charge"]) == (980, "199.92") for e in buys))
        fail, = events(trace, "CANCEL")
        self.assertEqual((fail["symbol"], fail["cash"], fail["quantity"], fail["reason"]),
                         ("S9", "98560.72", 980, "INSUFFICIENT_POWER"))

    def test_t5_missing_mark_and_scheduled_exit(self):
        case = sized(1000, 40, 1000, 7)
        d4, d5, d6 = case["sessions"][4:]
        d4["marks"] = {"A": 1020}
        d5.update(marks={"B": 100}, orders=[order(1, "B")])
        d6["prints"] = [bar(980), bar(100, "B")]
        trace = run_case(case)
        stale, = events(trace, "STAY_OUT")
        self.assertEqual((stale["holdings"], stale["nav"], stale["cash"]),
                         ({"A": 59}, "1001062.00", "940882.00"))
        self.assertEqual(stale["stale_symbols"], ["A"])
        self.assertEqual(len(events(trace, "BUY")), 1)
        self.assertIsNone(trace["closes"][5]["confirmed_nav"])
        sale, = events(trace, "SELL")
        self.assertEqual((sale["reason"], sale["charge"], sale["cash"]),
                         ("SCHEDULED", "115.64", "998586.36"))

    def test_t6_halt_liquidation_and_lockout(self):
        names = [f"H{i}" for i in range(10)]
        case = make(4, {s: seed(940, 90, stop=88) for s in names},
                    initial_cash=80_000, initial_peak=1_000_000)
        d4, d5, d6, d7 = case["sessions"]
        d4.update(prints=[bar(90, s, low="88.50") for s in names],
                  marks=dict.fromkeys(names, "89.50"))
        d5.update(marks={**dict.fromkeys(names, "89.30"), "B": 10},
                  orders=[order(1, "B"), order(940, names[0])])
        d6.update(prints=[bar("88.60", s) for s in names], marks={"B": 10}, orders=[order(1, "B")])
        d7["prints"] = [bar(10, "B")]
        trace = run_case(case)
        self.assertEqual(trace["closes"][0]["nav"], "921300.00")
        self.assertFalse(trace["closes"][0]["halted"])
        halt, = events(trace, "HALT")
        self.assertEqual(halt["nav"], "919420.00")
        self.assertEqual(len(events(trace, "CANCEL")), 2)
        self.assertFalse(events(trace, "BUY"))
        sales = events(trace, "SELL")
        self.assertEqual(sum(e["quantity"] for e in sales), 9400)
        # A2B's printed total rounds a single aggregate. These are ten fills.
        self.assertEqual([e["charge"] for e in sales], ["166.57"] * 10)
        self.assertEqual(sum(Decimal(e["charge"]) for e in sales), Decimal("1665.70"))
        last = trace["closes"][-1]
        self.assertEqual((last["cash"], last["holdings"], last["halted"]),
                         ("911174.30", {}, True))

    def test_t7_netting_rotation_and_power(self):
        old = [f"E{i}" for i in range(1, 11)]
        new = [f"N{i}" for i in range(1, 10)]
        case = make(2, {s: seed(900, "104.80", 1) for s in old}, initial_cash=20000)
        case["positions"]["E3"]["stop"] = "104.50"
        d5, d6 = case["sessions"]
        d5.update(marks={**dict.fromkeys(old, "104.80"), **dict.fromkeys(new, 97)},
                  orders=[order(900, "E10")] + [order(966, s, limit="98.94") for s in new])
        d6.update(prints=[bar(104 if s == "E3" else 105, s) for s in old] +
                         [bar("97.50", s) for s in new], marks={"E10": 105, **dict.fromkeys(new, 98)})
        for reuse in [False, True]:
            with self.subTest(same_open_proceeds=reuse):
                if reuse:
                    case["config"]["same_open_proceeds"] = True
                trace = run_case(case)
                self.assertIs(trace["config"]["same_open_proceeds"], reuse)
                rows = trace["events"]
                self.assertEqual([r["action"] for r in rows], ["SELL"] * 9 +
                                 ["BUY" if reuse else "CANCEL"] * 9)
                self.assertFalse(any(r["symbol"] == "E10" for r in rows))
                e3, = [r for r in rows if r["symbol"] == "E3"]
                self.assertEqual((e3["price"], e3["reason"]), ("104.00", "STOP_OPEN"))
                self.assertEqual(rows[8]["cash"], "867900.80")
                self.assertEqual(rows[8]["buying_power"], "867900.80" if reuse else "20000.00")
                self.assertEqual(rows[-1]["cash"], "18540.47" if reuse else "867900.80")

    def test_t8_prefix_and_open_mutations(self):
        base = sized(500, 10, 505, 5)
        days = base["sessions"]
        days[3]["prints"] = [bar(490, low=485)]
        original = run_case(base)
        sale, = events(original, "SELL")
        self.assertEqual((sale["price"], sale["charge"], sale["cash"]),
                         ("485.00", "190.12", "995691.92"))
        days[4].update(prints=[bar(890)], marks={"A": 1})
        self.assertEqual(run_case(base)["events"], original["events"])
        days[1]["prints"] = [bar(505, high=900, low=480, close=601, volume=0)]
        mutated = run_case(base)
        self.assertEqual(mutated["events"][0], original["events"][0])
        self.assertEqual(len(events(mutated, "SELL")), 1)
        for price, tradable, cash in [(510, True, "899840.08"), ("510.05", True, "1000000.00"),
                                      (505, False, "1000000.00")]:
            days[1]["prints"] = [bar(price, tradable=tradable, low=450)]
            changed = run_case(base)
            self.assertEqual(changed["closes"][0], original["closes"][0])
            self.assertEqual(changed["events"][0]["cash"], cash)
        self.assertEqual(run_case({**base, "sessions": days[:1]})["closes"], original["closes"][:1])


class Safeguards(unittest.TestCase):
    def test_exact_halt_boundary_and_blocked_halt_exit(self):
        for price, halted in [("920.01", False), (920, True), ("919.99", True)]:
            case = make(3, {"A": seed(1000, 1000)}, initial_cash=0)
            d0, d1, d2 = case["sessions"]
            d0["marks"] = {"A": price}
            d1.update(prints=[bar(900, tradable=False)], marks={})
            d2.update(prints=[bar(930)], marks={"A": 930})
            trace = simulate(case)
            self.assertEqual(trace["closes"][0]["halted"], halted)
            self.assertEqual(len(events(trace, "DEFER")), int(halted))
            self.assertEqual(len(events(trace, "SELL")), int(halted))
            if halted:
                self.assertEqual(events(trace, "SELL")[0]["reason"], "HALT_EXIT")
                self.assertTrue(trace["closes"][-1]["halted"])

    def test_stale_nav_cannot_change_peak_or_halt(self):
        case = make(3, {"A": seed(5, 100), "B": seed(5, 100)}, initial_cash=0)
        high, low, recovered = case["sessions"]
        high["marks"] = {"A": 200}
        low["marks"] = {"A": 25, "B": None}
        recovered["marks"] = {"A": 101, "B": 99}
        trace = simulate(case)
        self.assertEqual([x["nav"] for x in trace["closes"]], ["1500.00", "625.00", "1000.00"])
        self.assertEqual([x["confirmed_nav"] for x in trace["closes"]], [None, None, "1000.00"])
        self.assertTrue(all(x["peak"] == "1000.00" and not x["halted"] for x in trace["closes"]))
        self.assertEqual([x["action"] for x in trace["events"]], ["STAY_OUT", "STAY_OUT"])

    def test_forced_exit_beats_repeat_or_increase(self):
        for tradable in [True, False]:
            case = make(2, {"A": seed(12, 100, 1, stop=95)}, same_open_proceeds=True)
            signal, execution = case["sessions"]
            signal.update(marks={"A": 100}, orders=[order(20)])
            execution["prints"] = [bar(94, tradable=tradable), bar(100, instant="09:20")]
            trace = simulate(case)
            self.assertFalse(events(trace, "BUY"))
            self.assertEqual(events(trace, "CANCEL")[0]["reason"], "FORCED_EXIT")
            sale, = events(trace, "SELL")
            self.assertEqual((sale["quantity"], sale["price"]), (12, "94.00" if tradable else "100.00"))

    def test_repeat_only_delta_and_renewed_expiry(self):
        for target, action in [(13, "BUY"), (7, "SELL"), (10, None)]:
            case = make(7, {"A": seed(10, 100, 1, stop=80)})
            days = case["sessions"]
            for d in days:
                d.update(prints=[bar(100)], marks={"A": 100})
            days[0]["orders"] = [order(target)]
            trace = simulate(case)
            first, final = trace["events"][:-1], trace["events"][-1]
            self.assertEqual([(e["action"], e["quantity"]) for e in first],
                             [(action, 3)] if action else [])
            self.assertEqual(final["quantity"], target)
            self.assertEqual(final["reason"], "SCHEDULED")
            self.assertTrue(final["instant"].startswith(DAYS[6]))
            self.assertEqual(trace["closes"][5]["stops"], {"A": "80.00"})

    def test_half_paisa_and_cash_invariant(self):
        case = make(3, initial_cash="2.51")
        d0, d1, d2 = case["sessions"]
        d0.update(marks={"A": "2.50"}, orders=[order(1)])
        d1.update(prints=[bar("2.50")], marks={"A": "2.50"}, orders=[order(0)])
        d2.update(prints=[bar("2.50")])
        buy, sale = simulate(case)["events"]
        self.assertEqual((buy["charge"], buy["cash"]), ("0.01", "0.00"))
        self.assertEqual((sale["charge"], sale["cash"]), ("0.01", "2.49"))
        case["config"]["initial_cash"] = "2.50"
        self.assertEqual(simulate(case)["events"][0]["reason"], "INSUFFICIENT_POWER")

    def test_missing_open_no_retry_even_when_low_touches(self):
        for first in ([], [bar(511, low=490)]):
            case = sized(500, 10, 505)
            case["sessions"][1]["prints"] = first + [bar(495, instant="09:20")]
            only, = simulate(case)["events"]
            self.assertEqual(only["action"], "CANCEL")

    def test_liquidity_bound_and_limit_never_rounds_above_cap(self):
        case = sized("10.03", 1, "10.23")
        # 0.5% of 10,230 permits 5 shares at the maximum executable price.
        case["sessions"][0]["orders"][0]["traded_value"] = 10230
        trace = simulate(case)
        plan, = trace["closes"][0]["orders"]
        self.assertEqual((plan["delta"], plan["limit"]), (5, "10.23"))
        case["sessions"][1]["prints"] = [bar("10.24")]
        self.assertEqual(simulate(case)["events"][0]["reason"], "ABOVE_LIMIT")

    def test_stale_resumption_requires_a_confirmed_close(self):
        case = make(4, {"A": seed(10, 100)})
        d0, d1, d2, d3 = case["sessions"]
        d0.update(orders=[order(5, "B")], marks={"B": 10})
        d1.update(orders=[order(5, "B")], prints=[bar(10, "B")], marks={"A": 101, "B": 10})
        d2.update(prints=[bar(10, "B")], marks={"A": 100, "B": 10})
        d3.update(marks={"A": 100, "B": 10})
        trace = simulate(case)
        only, = events(trace, "BUY")
        self.assertTrue(only["instant"].startswith(DAYS[2]))
        self.assertFalse(only["stale"])

    def test_internal_invariants_are_enforced(self):
        book = Ledger({}, {"A": seed(1, 100, 0)})
        with self.assertRaisesRegex(ValueError, "nontradable"):
            book.sell("A", 555, Print(10000, False, 10000), book.exits["A"])
        book.cash = -1
        with self.assertRaisesRegex(ValueError, "cash"):
            book.state()
        book.cash = book.power
        book.book["A"].qty = -1
        with self.assertRaisesRegex(ValueError, "holdings"):
            book.state()


class Interface(unittest.TestCase):
    def test_file_stdin_and_golden_trace(self):
        path = EXAMPLE / "scenario.json"
        expected = (EXAMPLE / "trace.json").read_text(encoding="utf-8")
        result = cli("-", data=path.read_text(encoding="utf-8"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, expected)
        self.assertEqual(json.loads(expected)["schema"], TRACE)
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "trace.json"
            result = cli(path, "-o", target)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(target.read_text(encoding="utf-8"), expected)
            self.assertNotEqual(cli(path, "-o", target).returncode, 0)

    def test_invalid_cli_scenarios_emit_no_trace(self):
        bad_cash = make(1, initial_cash=-1)
        bad_holding = make(1, {"A": seed(-1, 10)})
        blocked = make(1)
        blocked["sessions"][0]["prints"] = [bar(10, tradable=1)]
        for scenario in [bad_cash, bad_holding, blocked, {**make(1), "source": "historical"},
                         make(1, halt_mode="cool_off")]:
            result = cli("-", data=json.dumps(scenario))
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")

    def test_bad_timing_and_duplicate_records(self):
        base = sized(500, 10, 505)
        for change in [{"date": DAYS[0]}, {"prints": [bar(1), bar(2)]},
                       {"prints": [bar(1, instant="15:30")]},
                       {"orders": [order(1, cohort_date=DAYS[0])]},
                       {"orders": [order(1), order(2)]}, {"orders": [order(5, limit=999)]}]:
            case = deepcopy(base)
            case["sessions"][1].update(change)
            with self.assertRaises(ValueError):
                simulate(case)


if __name__ == "__main__":
    unittest.main()
