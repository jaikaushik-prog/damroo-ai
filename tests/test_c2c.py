"""Black-box checks of synthetic dashboard inputs against the published C2B CLI."""
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = "examples/dashboard/fixture.py"
CASES = ("01", "02", "03")
FEES = (20, 40)
ARMS = {"M", "MG", "B", "F", "U", "R", "O1", "O2", "O3", "O4", "O5"}


def cli(*args, payload=None):
    return subprocess.check_output([sys.executable, "-B", *args], cwd=ROOT,
                                   input=payload, timeout=60)


def fills(book, symbol):
    return [e for e in book["events"] if e["symbol"] == symbol and e["action"] in ("BUY", "SELL")]


def receipt(book, symbol):
    buy, sell = fills(book, symbol)
    return (Decimal(sell["price"]) * sell["quantity"] - Decimal(sell["charge"])
            - Decimal(buy["price"]) * buy["quantity"] - Decimal(buy["charge"]))


class Dashboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs, cls.reports = {}, {}
        for case in CASES:
            raw = cli(FIXTURE, "--case", case)
            cls.inputs[case] = json.loads(raw)
            for bps in FEES:
                out = cli("-m", "fortitude.c2b", "-", "--arms", "all", "--fee-bps", str(bps),
                          payload=raw)
                cls.reports[case, bps] = json.loads(out)

    def test_synthetic_only_and_deterministic(self):
        for case, scenario in self.inputs.items():
            self.assertEqual(scenario["schema"], "fortitude.c2b.scenario.v1")
            self.assertEqual(scenario["source"], "synthetic")
            self.assertEqual(json.loads(cli(FIXTURE, "--case", case)), scenario)
            panel, = scenario["panels"]
            self.assertTrue(panel["market_available"])
            self.assertEqual(len(panel["stocks"]), 70)
            self.assertEqual(sum(row["f1"] > 0 for row in panel["stocks"]), 21)
            for row in panel["stocks"]:
                self.assertEqual(set(row), {"id", "prior", "eligible", "missing", "momentum", "f1",
                                            "f2", "f3", "f4", "signal_close", "atr", "traded_value"})
                if row["id"] in ("A", "B"):
                    self.assertEqual(row["momentum"], .12)
            self.assertTrue(all("orders" not in d for d in scenario["sessions"]))

    def test_metadata_only_for_display(self):
        meta = json.loads((ROOT / "examples/dashboard/cases.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["schema"], "fortitude.dashboard.cases.v1")
        self.assertEqual(meta["source"], "synthetic")
        self.assertEqual(tuple(x["id"] for x in meta["cases"]), CASES)
        art = meta["illustration"]
        self.assertEqual(art["session_offsets"], list(range(-60, 1, 5)))
        for name in ("A", "B"):
            path = art["paths"][name]
            self.assertEqual((len(path), path[0], path[-1]), (13, 100, 112))

    def test_local_ranks_and_disputed_slot(self):
        core = {"X" + str(i) for i in range(11, 20)}
        for report in self.reports.values():
            self.assertEqual(report["schema"], "fortitude.c2b.report.v1")
            self.assertEqual(report["source"], "synthetic")
            panel = report["panels"][0]
            self.assertEqual((panel["prior_count"], len(panel["mask"]), panel["excluded"]), (70, 70, {}))
            self.assertIsNone(panel["reason"])
            arms = report["arms"]
            full = arms["F"]["cohorts"][0]
            by_id = {r["id"]: r for r in full["ranking"]}
            self.assertEqual(len(by_id), 21)
            for s, ranks, score in (("A", [.55, .15, .40, .75], .4625),
                                    ("B", [.50, .80, .65, .45], .6000)):
                self.assertEqual([by_id[s]["ranks"][k] for k in ("f1", "f2", "f3", "f4")], ranks)
                self.assertEqual(by_id[s]["score"], score)
            for arm, winner in (("B", "A"), ("F", "B"), ("O2", "A"), ("U", "B")):
                chosen = arms[arm]["cohorts"][0]["selected"]
                self.assertEqual(len(chosen), 10)
                self.assertEqual(set(chosen[:9]), core)
                self.assertEqual(chosen[9], winner)
            self.assertNotIn("f2", report["config"]["arms"]["O2"]["weights"])
            comparison, = report["selection"]["rows"]
            self.assertEqual((comparison["added"], comparison["displaced"]), (["B"], ["A"]))
            self.assertEqual(comparison["D_over_10"], .005)

    def test_profitable_ticket_and_whole_book(self):
        book = self.reports["01", 20]["arms"]["F"]
        plan, = [x for x in book["cohorts"][0]["frozen"] if x["symbol"] == "B"]
        self.assertEqual((plan["target"], plan["limit"], plan["stop_distance"]), (900, "102.00", "5.00"))
        buy, sale = fills(book, "B")
        self.assertEqual((buy["price"], buy["charge"], buy["stops"]["B"]), ("100.00", "180.00", "95.00"))
        self.assertEqual((sale["price"], sale["charge"], sale["reason"]), ("105.00", "189.00", "SCHEDULED"))
        self.assertEqual(sale["instant"][:10], self.inputs["01"]["calendar"][6])
        self.assertEqual(receipt(book, "B"), Decimal("4131.00"))
        self.assertEqual(book["daily"][0]["cash"], "98200.00")
        self.assertEqual(book["summary"]["net_pnl"], "891.00")
        self.assertEqual(self.reports["01", 20]["arms"]["B"]["summary"]["net_pnl"], "-3600.00")

    def test_one_future_print_changes_no_prior_decision_or_entry(self):
        base, loss = self.inputs["01"], self.inputs["02"]
        # Substitute exactly one leaf on a fresh copy and demand full input equality.
        copy = json.loads(json.dumps(base))
        gap_day = copy["sessions"][3]
        quote, = [q for q in gap_day["prints"] if q["symbol"] == "B"]
        self.assertEqual(quote["open"], 102)
        quote["open"] = 92
        self.assertEqual(copy, loss)
        for bps in FEES:
            for arm in ARMS:
                before = self.reports["01", bps]["arms"][arm]
                after = self.reports["02", bps]["arms"][arm]
                self.assertEqual(before["cohorts"][0], after["cohorts"][0])
                self.assertEqual(before["daily"][:2], after["daily"][:2])
                def prior(book):
                    return [e for e in book["events"] if e["instant"][:10] < gap_day["date"]]
                self.assertEqual(prior(before), prior(after))
        book = self.reports["02", 20]["arms"]["F"]
        buy, sale = fills(book, "B")
        self.assertEqual((buy["quantity"], buy["stops"]["B"]), (900, "95.00"))
        self.assertEqual((sale["reason"], sale["price"], sale["charge"], sale["overshoot"]),
                         ("STOP_OPEN", "92.00", "165.60", "3.00"))
        self.assertTrue(sale["instant"].startswith(gap_day["date"] + "T09:15"))
        self.assertEqual(receipt(book, "B"), Decimal("-7545.60"))
        self.assertEqual(book["summary"]["net_pnl"], "-10785.60")
        self.assertEqual([b["id"] for b in book["risk_breaches"]], ["B"])

    def test_veto_preserves_selection_and_ungated_trades(self):
        copy = json.loads(json.dumps(self.inputs["01"]))
        copy["panels"][0].update(f5=False, simple=False)
        self.assertEqual(copy, self.inputs["03"])
        for bps in FEES:
            books = self.reports["03", bps]["arms"]
            reference = self.reports["01", bps]["arms"]
            for arm in ARMS:
                first = books[arm]["cohorts"][0]
                self.assertEqual(first["ranking"], reference[arm]["cohorts"][0]["ranking"])
                if arm in ("M", "U", "O5"):
                    self.assertEqual(books[arm], reference[arm])
                    self.assertEqual(len(books[arm]["daily"][0]["holdings"]), 10)
                    continue
                self.assertEqual(first["reason"], "SIMPLE_BLOCK" if arm == "R" else "F5_BLOCK")
                self.assertEqual(first["frozen"], [])
                self.assertEqual([a["action"] for a in first["actions"]], ["STAY_OUT"])
                self.assertEqual(books[arm]["events"], [])
                self.assertTrue(all(d["confirmed_nav"] == "1000000.00" and not d["holdings"]
                                    for d in books[arm]["daily"]))
            self.assertEqual(books["U"]["events"], reference["F"]["events"])
            self.assertEqual([e["price"] for e in fills(books["U"], "B")], ["100.00", "105.00"])

    def test_all_books_funded_and_reconciled_at_both_costs(self):
        for (case, bps), report in self.reports.items():
            self.assertEqual(set(report["arms"]), ARMS)
            self.assertEqual(report["config"]["fee_bps_per_side"], bps)
            self.assertFalse(report["config"]["same_open_proceeds"])
            for arm, book in report["arms"].items():
                with self.subTest(case=case, bps=bps, arm=arm):
                    summary = book["summary"]
                    self.assertTrue(summary["complete"] and summary["reconciled"])
                    cash, charges, positions = Decimal(1_000_000), Decimal(0), {}
                    for e in book["events"]:
                        self.assertIn(e["action"], ("BUY", "SELL"))
                        n, name = e["quantity"], e["symbol"]
                        self.assertEqual(n, 900 if bps == 20 else 859)
                        sign = 1 if e["action"] == "BUY" else -1
                        gross = n * Decimal(e["price"])
                        fee = (gross * bps / 10000).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
                        self.assertEqual(Decimal(e["charge"]), fee)
                        charges += fee
                        cash -= sign * gross + fee
                        positions[name] = positions.get(name, 0) + sign * n
                        if not positions[name]:
                            del positions[name]
                        self.assertEqual(positions, e["holdings"])
                        self.assertGreaterEqual(cash, 0)
                        self.assertEqual(cash, Decimal(e["cash"]))
                        nav = cash + sum(q * Decimal(e["marks"][s]) for s, q in positions.items())
                        self.assertEqual(nav, Decimal(e["nav"]))
                    self.assertFalse(positions)
                    self.assertEqual(Decimal(summary["charges"]), charges)
                    self.assertEqual(Decimal(summary["ending_cash"]), cash)
                    self.assertEqual(Decimal(summary["net_pnl"]), cash - 1_000_000)
                    if book["cohorts"][0]["reason"] == "ADMIT":
                        self.assertEqual(len(book["events"]), 20)
                        self.assertEqual(len(book["daily"][0]["holdings"]), 10)


if __name__ == "__main__":
    unittest.main()
