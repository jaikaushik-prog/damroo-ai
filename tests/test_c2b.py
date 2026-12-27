"""C2B synthetic tests. No price feeds, fitted models or historical observations."""
from copy import deepcopy
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import unittest

from examples.c2b.fixture import fixture
from fortitude.attribution import choice, months
from fortitude.c2b import run, schedule, summary
from fortitude.decisions import ARMS, ranks
from fortitude.ledger import Print


ROOT = Path(__file__).resolve().parents[1]


def first(scenario):
    return schedule(scenario)[-1][0]


def only(scenario, arm="F", **kw):
    return run(scenario, [arm], **kw)["arms"][arm]


class Selection(unittest.TestCase):
    def test_average_ties_singleton_and_stable_boundary(self):
        self.assertEqual(ranks({"A": -1, "B": 0, "C": 0, "D": 4}),
                         {"A": 0, "B": Fraction(1, 2), "C": Fraction(1, 2), "D": 1})
        data = fixture()
        rows = data["panels"][0]["stocks"]
        for i, row in enumerate(rows):
            row.update(f1=1, f2=0, f3=0, f4=0, eligible=i < 61)
        rows.reverse()
        ranked = first(data).rank("F")
        self.assertEqual([r["id"] for r in ranked], [f"X{i:03d}" for i in range(19)])
        self.assertTrue(all(r["score"] == 0.5 for r in ranked))
        for row in rows:
            row["f1"] = int(row["id"] == "X014")
        self.assertEqual(first(data).rank("F")[0]["ranks"], dict.fromkeys(("f1","f2","f3","f4"), 0.5))

    def test_local_ranks_and_distinct_orderings(self):
        p = first(fixture())
        self.assertEqual(len(p.audit["mask"]), 100)
        self.assertEqual([p.rank(a)[0]["id"] for a in ("M", "B", "F")], ["X099", "X000", "X029"])
        self.assertEqual(p.rank("F")[0]["ranks"]["f1"], 0)
        self.assertEqual(p.rank("F")[-1]["ranks"]["f1"], 1)
        self.assertEqual(len(p.rank("O1")), 100)
        self.assertEqual(len(p.rank("O2")), 30)
        self.assertEqual(p.audit["excluded"]["X100"], ["OUTSIDE_PRIOR"])

    def test_common_mask_and_sixty_floor(self):
        data = fixture()
        rows = data["panels"][0]["stocks"]
        for row in rows[60:]:
            row["eligible"] = False
        self.assertEqual(len(first(data).rank("F")), 18)
        rows[2]["missing"] = ["f3"]
        p = first(data)
        self.assertEqual(len(p.audit["mask"]), 59)
        self.assertTrue(all(p.decide(a)[0]["reason"] == "INSUFFICIENT_COVERAGE" for a in ARMS))
        rows[2]["missing"] = []
        rows[2]["f3"] = None
        self.assertEqual(first(data).audit["excluded"]["X002"], ["f3"])

    def test_empty_shortlist_and_unavailable_market(self):
        data = fixture()
        for row in data["panels"][0]["stocks"]:
            row["f1"] = 0
        p = first(data)
        self.assertEqual(p.decide("F")[0]["reason"], "EMPTY_SHORTLIST")
        self.assertTrue(p.rank("O1"))
        self.assertTrue(p.rank("M"))
        data["panels"][0].update(market_available=False, f5=None, simple=None)
        p = first(data)
        self.assertTrue(all(p.decide(a)[0]["reason"] == "MARKET_UNAVAILABLE" for a in ARMS))
        data["panels"].pop(0)
        self.assertEqual(first(data).audit["reason"], "MISSING_PANEL")

    def test_omitted_input_scramble_leaves_entire_book_unchanged(self):
        for j in range(1, 6):
            with self.subTest(factor=j):
                data, key = fixture(), f"f{j}"
                arm = f"O{j}"
                expected = only(data, arm)
                for panel in data["panels"]:
                    if j == 5:
                        panel[key] = not panel[key]
                    else:
                        for i, row in enumerate(panel["stocks"]):
                            row[key] = (97*i) % 31 - 100
                self.assertEqual(only(data, arm), expected)
                weights = run(data, [arm])["config"]["arms"][arm]["weights"]
                self.assertNotIn(key, weights)
                self.assertAlmostEqual(sum(weights.values()), 1)
                self.assertEqual(len(weights), 4 if j == 5 else 3)

    def test_conflicting_data_rejected(self):
        for mutate in ("source", "duplicate", "mark", "gate", "nan", "calendar", "orders"):
            with self.subTest(mutate=mutate), self.assertRaises(ValueError):
                data = fixture()
                panel = data["panels"][0]
                if mutate == "source":
                    data["source"] = "other"
                elif mutate == "duplicate":
                    panel["stocks"].append(panel["stocks"][0])
                elif mutate == "mark":
                    panel["stocks"][0]["signal_close"] = 7
                elif mutate == "gate":
                    panel["simple"] = 1
                elif mutate == "nan":
                    panel["stocks"][0]["f4"] = "NaN"
                elif mutate == "calendar":
                    data["calendar"].reverse()
                else:
                    data["sessions"][1]["orders"] = []
                run(data)


class Choices(unittest.TestCase):
    def test_known_twenty_basis_points(self):
        keep = [f"C{i}" for i in range(8)]
        f, b = keep + ["U", "V"], keep + ["W", "Z"]
        start = dict.fromkeys(f+b, Print(10000, True, 10000))
        end = {**start, "U": Print(10140, True, 10000), "V": Print(10140, True, 10000),
               "W": Print(10040, True, 10000), "Z": Print(10040, True, 10000)}
        row = choice(f, b, start, end)
        self.assertEqual((row["D"], row["D_over_K"], row["per_changed_slot"]), (.02, .002, .01))
        self.assertEqual(row["D_over_10"], .002)
        small = choice(["U", "V"], ["W", "Z"], start, end)
        self.assertEqual((small["D_over_K"], small["D_over_10"]), (.01, .002))
        self.assertEqual(choice(keep, keep, {}, {})["D_over_K"], 0)
        for k in ("D", "D_over_10", "D_over_K", "per_changed_slot"):
            self.assertIsNone(choice([], [], {}, {})[k])

    def test_incomplete_sides_never_replaced(self):
        blocked = Print(100, False, 100)
        open_ = Print(100, True, 100)
        r = choice(["A"], ["B"], {"A": open_, "B": blocked}, {"B": open_})
        self.assertEqual(r["failures"], {"A": ["missing_exit"], "B": ["untradable_entry"]})
        self.assertEqual(r["status"], "INCOMPLETE")
        self.assertIsNone(r["D_over_K"])

    def test_prices_cannot_select_or_block_the_discretionary_choice(self):
        data = fixture()
        reference = run(data)
        data["panels"][0]["f5"] = False
        replay = run(data)
        self.assertEqual(replay["selection"], reference["selection"])
        self.assertEqual(replay["arms"]["M"], reference["arms"]["M"])
        self.assertEqual(replay["arms"]["F"]["cohorts"][0]["actions"][0]["reason"], "F5_BLOCK")
        data["sessions"][6]["prints"][29]["tradable"] = False
        missing = run(data)
        self.assertIsNone(missing["selection"]["rows"][0]["D"])
        self.assertLess(missing["selection"]["coverage"]["measured_fraction"], 1)


class Portfolios(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = fixture()
        cls.report = run(cls.data, list(ARMS))
        cls.books = cls.report["arms"]

    def test_replay_every_cash_and_share_movement(self):
        for name, b in self.books.items():
            with self.subTest(arm=name):
                q, cash, fees, traded = {}, Decimal("1000000"), Decimal(0), Decimal(0)
                for event in b["events"]:
                    a, s, n = event["action"], event["symbol"], event["quantity"]
                    if a in ("BUY", "SELL"):
                        direction = 1 if a == "BUY" else -1
                        gross = n * Decimal(event["price"])
                        fee = (gross * Decimal(".002")).quantize(Decimal(".01"), ROUND_HALF_UP)
                        self.assertEqual(Decimal(event["charge"]), fee)
                        q[s] = q.get(s, 0) + direction * n
                        if not q[s]:
                            del q[s]
                        fees += fee
                        cash -= direction * gross + fee
                        traded += gross
                    self.assertEqual(q, event["holdings"])
                    self.assertLessEqual(len(q), 10)
                    self.assertGreaterEqual(cash, 0)
                    self.assertEqual(Decimal(event["cash"]), cash)
                self.assertEqual(Decimal(b["summary"]["charges"]), fees)
                self.assertEqual(Decimal(b["summary"]["turnover_inr"]), traded)
                self.assertEqual(Decimal(b["summary"]["ending_cash"]), cash)
                self.assertEqual(len(b["daily"]), 31)
                self.assertTrue(b["summary"]["reconciled"])
                self.assertFalse(q)
                wealth = 1_000_000
                for d in b["daily"]:
                    wealth *= 1 + d["net_return"]
                    self.assertAlmostEqual(wealth, float(d["confirmed_nav"]), places=6)
                self.assertEqual(sum(Decimal(m["pnl"]) for m in b["monthly"]), cash - 1_000_000)

    def test_gate_repeats_months_and_attribution(self):
        b, f, m = (self.books[k] for k in ("B", "F", "M"))
        self.assertEqual(f, only(self.data))
        self.assertEqual(self.books["U"], self.books["O5"])
        self.assertEqual(f["cohorts"][2]["reason"], "F5_BLOCK")
        self.assertEqual(m["cohorts"][2]["reason"], "ADMIT")
        self.assertEqual(self.books["R"]["cohorts"][4]["reason"], "SIMPLE_BLOCK")
        self.assertEqual(f["cohorts"][4]["reason"], "ADMIT")
        self.assertEqual(f["daily"][5]["charges"], "0.00")
        self.assertEqual({a["action"] for a in f["cohorts"][1]["actions"]}, {"HOLD"})
        self.assertEqual(b["events"][0]["instant"][:10], self.data["block"]["start"])
        self.assertEqual([m["full"] for m in f["monthly"]], [True, False])
        self.assertIsNone(f["monthly"][-1]["target_met"])
        self.assertEqual(self.report["selection"]["rows"][3]["K"], 4)
        for row in self.report["comparison"]["daily"]:
            self.assertTrue(row["identity_checked"])
            d = row["spreads"]
            self.assertAlmostEqual(d["F-M"], d["F-B"] + d["B-MG"] + d["MG-M"])

    def test_calendar_missing_mark_and_adjacent_returns(self):
        data = fixture()
        data["sessions"].pop(2)  # session stays on the calendar
        book = only(data)
        self.assertEqual(len(book["daily"]), 31)
        self.assertEqual(book["daily"][1]["date"], data["calendar"][2])
        self.assertIsNone(book["daily"][1]["confirmed_nav"])
        self.assertIsNone(book["daily"][1]["net_return"])
        self.assertIsNone(book["daily"][2]["net_return"])
        self.assertIsNotNone(book["daily"][3]["net_return"])
        self.assertIsNone(book["monthly"][0]["target_met"])
        self.assertIsNone(book["summary"]["net_return"])
        self.assertEqual(book["cohorts"][1]["date"], data["calendar"][5])

    def test_stale_cohort_and_boundary_exit(self):
        data = fixture()
        data["block"]["end"] = data["calendar"][11]
        data["sessions"][5]["marks"].pop("X029")
        book = only(data)
        self.assertTrue(book["daily"][4]["stale"])
        self.assertTrue(any(a["reason"] == "STALE_MARK" for a in book["cohorts"][1]["actions"]))
        self.assertFalse(any(e["action"] == "BUY" and e["instant"][:10] == data["calendar"][6]
                             for e in book["events"]))
        self.assertEqual(len(book["daily"]), 11)
        data = fixture()
        data["block"]["end"] = data["calendar"][6]
        data["sessions"][6]["prints"][29]["tradable"] = False
        book = only(data)
        self.assertEqual(book["cohorts"][1]["reason"], "BLOCK_BOUNDARY")
        self.assertIn("X029", book["summary"]["unresolved_holdings"])
        self.assertIsNone(book["summary"]["net_return"])
        data["block"]["end"] = data["calendar"][5]
        self.assertFalse(only(data)["events"])

    def test_blocked_sale_still_occupies_slot(self):
        data = fixture()
        # The new cohort targets ten completely different names.
        for i, row in enumerate(data["panels"][1]["stocks"]):
            row["f1"] = 1000 - i if 40 <= i < 70 else -1
        data["sessions"][6]["prints"][29]["tradable"] = False
        book = only(data, same_open_proceeds=True)
        self.assertIn("X029", book["daily"][5]["holdings"])
        self.assertEqual(len(book["daily"][5]["holdings"]), 10)
        self.assertTrue(any(e["reason"] == "SLOT_LIMIT" for e in book["events"]))

    def test_later_inputs_cannot_change_earlier_decisions_or_fills(self):
        data = fixture()
        cutoff = data["calendar"][5]
        data["sessions"][6]["prints"][29].update(open=80, low=70, volume=12345)
        for row in data["panels"][2]["stocks"]:
            row.update(prior=False, f1=-500)
        changed = run(data, list(ARMS))
        for k, b in self.books.items():
            other = changed["arms"][k]
            self.assertEqual(b["cohorts"][:2], other["cohorts"][:2])
            self.assertEqual(b["daily"][:5], other["daily"][:5])
            self.assertEqual([e for e in b["events"] if e["instant"][:10] <= cutoff],
                             [e for e in other["events"] if e["instant"][:10] <= cutoff])
        self.assertNotEqual(self.report["selection"]["rows"][0]["D"], changed["selection"]["rows"][0]["D"])

    def test_cost_and_funding_switches_and_halt(self):
        stress = run(self.data, ["M"], bps=40, same_open_proceeds=True)
        first_fill = stress["arms"]["M"]["events"][0]
        self.assertEqual(first_fill["charge"], "200.00")
        self.assertEqual(stress["config"]["fee_bps_per_side"], 40)
        self.assertTrue(stress["config"]["same_open_proceeds"])
        data = fixture()
        for i in range(20, 30):
            data["sessions"][2]["marks"][f"X{i:03d}"] = 80
        book = only(data)
        self.assertEqual(book["summary"]["halt_date"], data["calendar"][2])
        self.assertTrue(all(d["halted"] for d in book["daily"][1:]))
        self.assertFalse(book["daily"][2]["holdings"])

    def test_monthly_threshold_and_missing_month_boundary(self):
        cal = ["2000-12-29", "2001-01-02", "2001-01-31", "2001-02-02"]
        rows = [dict(date=cal[1], previous_nav="1000.00", confirmed_nav="1000.00", net_return=0),
                dict(date=cal[2], previous_nav="1000.00", confirmed_nav="1010.00", net_return=.01)]
        result, = months(rows, cal, 1)
        self.assertEqual((result["pnl"], result["net_return"], result["target_met"]), ("10.00", .01, True))
        rows[-1].update(confirmed_nav="1009.99", net_return=.00999)
        self.assertFalse(months(rows, cal, 1)[0]["target_met"])
        # January 31 itself proves the right boundary, even without a later session.
        self.assertTrue(months(rows, cal[:-1], 1)[0]["full"])
        rows[1]["date"] = cal[2] = "2001-01-30"
        self.assertIsNone(months(rows, cal[:-1], 1)[0]["target_met"])
        rows[0]["net_return"] = None
        self.assertIsNone(months(rows, cal, 1)[0]["net_return"])

    def test_no_cohort_can_skip_over_missing_entry(self):
        data = fixture()
        data["sessions"].pop(1)
        book = only(data)
        self.assertEqual(len(book["events"][:10]), 10)
        self.assertEqual({(e["action"], e["reason"]) for e in book["events"][:10]},
                         {("CANCEL", "NOT_TRADABLE")})
        self.assertTrue(all(not d["holdings"] for d in book["daily"][:5]))
        self.assertEqual(book["cohorts"][1]["date"], data["calendar"][5])

    def test_stress_fee_enters_sizing_and_budget_breach_is_flagged(self):
        data = fixture()
        for row in data["panels"][0]["stocks"]:
            row.update(atr=3, traded_value=100_000_000)
        data["sessions"][2]["prints"][29]["open"] = 80
        normal, stress = only(data), only(data, bps=40)
        # At limit 102 the per-share budget charge is 0.408 or 0.816.
        self.assertEqual(normal["events"][0]["quantity"], 780)
        self.assertEqual(stress["events"][0]["quantity"], 733)
        self.assertEqual(normal["risk_breaches"][0]["id"], "X029")
        self.assertEqual(normal["risk_breaches"][0]["budget_inr"], 5000)

    def test_generated_cli_summary_and_repeatability(self):
        raw = subprocess.check_output([sys.executable, "-B", "examples/c2b/fixture.py"], cwd=ROOT)
        self.assertEqual(json.loads(raw), self.data)
        output = subprocess.check_output([sys.executable, "-B", "-m", "fortitude.c2b",
                                          "-", "--summary"], input=raw, cwd=ROOT)
        expected = json.loads((ROOT / "examples/c2b/summary.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(output), expected)
        self.assertEqual(summary(run(deepcopy(self.data))), expected)


if __name__ == "__main__":
    unittest.main()
