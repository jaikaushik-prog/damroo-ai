"""C3B integrated decisions and stateful books. No historical file is opened."""
from dataclasses import asdict
from datetime import date
from fractions import Fraction
from io import BytesIO
import json
import unittest

from c1b.custody import BoundaryError, guarded, HEADER
from r2.clock import DAYS, SIGNALS, REG_SET, start
from r3a.features import CrossSection, Market, RVHistory
from r3a.policy import decide, FALLBACK, MISSING, SHORT
from fortitude.c3b.common import TrueRange, settings
from fortitude.c3b.pipeline import schedule
from fortitude.c3b.report import Book
from fortitude.c3b.synthetic import DEFAULT, example
from fortitude.decisions import ARMS, freeze, freeze_v2
from fortitude.ledger import prints


def panel(market=True, history=True, veto=False):
    x = Market(Fraction(2), CrossSection(60, 60, Fraction(1 if veto else 3, 5), 0.1), market)
    gates = decide(x, RVHistory(126, 100 if history else 99, Fraction(1)))
    rows = [dict(id=f"TEST{i}", prior=True, eligible=True, missing=[], f1=i, momentum=i,
                 f2=-i, f3=i, f4=i, atr=2, traded_value=10000000, signal_close=100)
            for i in range(60)]
    data = dict(schema="fortitude.c2b.panel.v2", date="2000-01-01", stocks=rows,
                **gates.panel_flags())
    marks = {r["id"]: 100 for r in rows}
    return freeze_v2(data["date"], data, marks, False, gates), gates, data, marks


class Rules(unittest.TestCase):
    def test_frozen_phase_and_boundary(self):
        calendar = [(d.isoformat(), k in REG_SET) for k, d in enumerate(DAYS)]
        signals = schedule(calendar, start(126), settings())
        self.assertEqual(list(signals), sorted(i for i in SIGNALS if i >= start(126)))
        self.assertEqual(len(signals), 267)
        self.assertEqual(signals[min(signals)]["date"], "2016-08-12")
        self.assertEqual(signals[max(signals)]["date"], "2021-12-28")
        self.assertIsNone(signals[max(signals)]["exit"])
        self.assertEqual(sum(d["exit"] is not None for d in signals.values()), 266)
        self.assertTrue(all(not r["exit"] or r["exit"] <= "2021-12-31" for r in signals.values()))

    def test_custody_rejects_sealed_sentinel(self):
        with self.assertRaises(BoundaryError):
            next(guarded(BytesIO(HEADER + b"\n2022-01-03 09:15:00+05:30,NEVER_PARSE\n")))

    def test_atr_requires_contiguous_ranges(self):
        tr = TrueRange()
        for _ in range(14):
            self.assertIsNone(tr.advance(102, 97, 100))
        self.assertEqual(tr.advance(108, 102, 105), (13 * 5 + 8) / 14)
        self.assertIsNone(tr.advance(None, None, None))
        self.assertIsNone(tr.advance(102, 97, 100))

    def test_missing_evidence_vs_per_arm_null(self):
        missing, gates, _, _ = panel(market=False)
        self.assertEqual(gates.ungated.missing_reason, MISSING)
        self.assertTrue(all(not missing.decide(a)[1] for a in ARMS))
        short, gates, data, marks = panel(history=False)
        self.assertEqual(gates.f5.missing_reason, SHORT)
        for arm in ARMS:
            decision, orders = short.decide(arm)
            self.assertEqual(len(decision["selected"]), 10)
            ungated = arm in ("M", "U", "O5")
            self.assertEqual(decision["reason"], "ADMIT" if ungated else "ABSTAIN")
            self.assertEqual(len(orders), 10 if ungated else 0)
        data.pop("schema")
        with self.assertRaises(ValueError):
            freeze(data["date"], data, marks, False)

    def test_fallback_and_discretionary_veto(self):
        for veto in (True, False):
            frozen, gates, _, _ = panel(veto=veto)
            self.assertEqual(gates.f5.fallback, FALLBACK)
            self.assertEqual(gates.f5.source, "SIMPLE")
            self.assertEqual(frozen.decide("F")[0]["reason"], "F5_BLOCK" if veto else "ADMIT")
            self.assertEqual(frozen.decide("F")[1], frozen.decide("R")[1])
            self.assertIsNone(gates.simple.fallback)

    def test_stale_mark_and_blocked_exit_then_recovery(self):
        book = Book(settings(), 20, False, True)
        gate = asdict(panel()[1].f5)
        order = ({"reason": "ADMIT"}, [{"symbol": "Z", "quantity": 1, "stop": 95}])
        def step(i, price=100, trade=True, mark=True):
            groups = prints([dict(symbol="Z", instant="09:15", open=price, tradable=trade)])
            book.step(f"2000-01-{i:02}", groups, {"Z": price} if mark else {},
                      order if i == 1 else None, gate, True)
        for i in range(1, 7):
            step(i, mark=i != 4)
        self.assertIsNone(book.daily[3]["nav_paise"])
        step(7, trade=False)
        self.assertIn("Z", book.ledger.exits)
        step(8, 92)
        result = book.finish(False, True)
        self.assertEqual(result["ending_paise"], 100000000 - 800 - 20 - 18)
        self.assertEqual(result["blocked_exit_events"], 1)
        self.assertEqual(result["gap_through_stop"], 1)
        self.assertEqual(result["unclosed"], 0)
        self.assertIsNone(result["net_return"])


class Integrated(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = example(trace=True)

    def test_44_books_and_primary_boundary(self):
        self.assertEqual(len(self.out["results"]), 4)
        self.assertEqual(self.out["signals"][0]["index"], 374)
        self.assertIsNone(self.out["signals"][-1]["exit"])
        for result in self.out["results"]:
            self.assertEqual(set(result["arms"]), set(ARMS))
            self.assertTrue(result["f_equals_r"])
            self.assertEqual(result["arms"]["F"]["daily"], result["arms"]["R"]["daily"])
            for book in result["arms"].values():
                self.assertEqual(book["scheduled"], 7)
                self.assertEqual(book["unclosed"], 0)
                self.assertEqual(book["daily"][-1]["cash_paise"], book["ending_paise"])
                self.assertEqual(book["charges_paise"], sum(d["charges_paise"] for d in book["daily"]))
                self.assertEqual(book["trace"][-2]["decision"]["reason"], "BLOCK_BOUNDARY")
                self.assertTrue(book["valid"])
        base, stress = self.out["results"][:2]
        self.assertNotEqual(base["arms"]["F"]["charges_paise"], stress["arms"]["F"]["charges_paise"])

    def test_later_outage_never_changes_earlier_decisions(self):
        modified = example(dict(DEFAULT, changes=[dict(index=399, symbol="*", outage=True)]),
                           trace=True, runs=[(60, 20)])
        self.assertEqual(modified["signals"][-2]["market"]["gates"]["ungated"]["missing_reason"],
                         MISSING)
        for arm, book in modified["results"][0]["arms"].items():
            prior = self.out["results"][0]["arms"][arm]
            self.assertTrue(book["trace"][:27] == prior["trace"][:27])
            self.assertEqual(book["trace"][27]["decision"]["reason"], "MARKET_UNAVAILABLE")

    def test_62_name_stale_regression(self):
        output = example(dict(DEFAULT, names=62), runs=[(60, 20)])
        book = output["results"][0]["arms"]["F"]
        self.assertGreater(book["stale_days"], 0)
        self.assertIsNone(book["net_return"])
        self.assertEqual(book["unclosed"], 0)
