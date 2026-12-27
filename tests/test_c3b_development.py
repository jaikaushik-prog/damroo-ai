"""Guarded adapter checks on invented rows. No private installation required."""
from datetime import datetime, timedelta
import unittest
from unittest.mock import patch

from c1b.custody import BoundaryError
from c1b.observe import NORMAL, Obs
from fortitude.c3b.common import Frame, settings
from fortitude.c3b.development import execute
from fortitude.c3b.guarded import observation
from fortitude.c3b.report import Book
from fortitude.factors.events import Event, defence, recovery
from fortitude.ledger import prints
from r2.clock import DAYS, REG_SET


def rows():
    stamp = datetime(2000, 1, 3, 9, 15)
    for k in range(75):
        yield stamp + timedelta(minutes=5*k), (b"100,120,60,90,0" if k == 10
                                               else b"100,102,98,101,20")


class Guard(unittest.TestCase):
    def test_tape_zero_volume_extrema_ignored_missing_not_zero(self):
        mask = Obs(NORMAL, NORMAL, NORMAL ^ (1 << (111 + 10)))
        op, hi, lo, close, prices, volumes, full = observation(rows(), mask, NORMAL, True)
        self.assertEqual((op, hi, lo, close, full), (100, 102, 98, 101, True))
        self.assertEqual((prices[10], volumes[10]), (90, 0))
        incomplete = Obs(NORMAL, mask.positive, mask.positive)
        _, hi, lo, close, prices, volumes, full = observation(rows(), incomplete, NORMAL, True)
        self.assertEqual((hi, lo, close, full), (None, None, 101, False))
        self.assertIsNone(volumes[10])
        with self.assertRaises(BoundaryError):
            observation(rows(), Obs(NORMAL, NORMAL, NORMAL), NORMAL, True)

    def test_decimal_leg_and_weaker_checkpoint(self):
        u = [0.1, 0.2, 0.0, -0.3] + [0.0] * 5
        event = Event("completed", 0, 3, 9)
        self.assertEqual(defence(event, u, 0.02).value, 0)
        self.assertEqual(recovery(event, u).value, 0)
        self.assertEqual(recovery(event, ["0.1", "0.2", "0", "-0.3"] + [0] * 5).value, 0)

    def test_no_evidence_preserves_nulls_calendar_and_all_arms(self):
        # Exercise the actual entry wrapper with an invented empty provider.
        class Empty:
            verified_keys = frozenset()
            calendar = [(d.isoformat(), i in REG_SET) for i, d in enumerate(DAYS)]

            def frames(self):
                for day, _ in self.calendar:
                    yield Frame(day, {}, [])

            def summary(self):
                return dict(verified_keys=0, counts=dict(retained_labels=446),
                            absent_dates=[d for d, _ in self.calendar[:18]])

        with patch("fortitude.c3b.development.Development", Empty):
            result = execute()
        self.assertEqual(result["status"], "BLOCKED_INPUTS")
        self.assertEqual(len(result["calendar"]), 1713)
        self.assertEqual(result["live"], sum(result["live_by_month"].values()))
        self.assertEqual(len(result["signals"]), 267)
        self.assertEqual(len(result["results"]), 4)
        for run in result["results"]:
            self.assertEqual(len(run["arms"]), 11)
            self.assertIsNone(run["f_equals_r"])
            self.assertTrue(all(x is None for x in run["contrasts"].values()))
            for book in run["arms"].values():
                self.assertIsNone(book["net_return"])
                self.assertIsNone(book["ending_paise"])
                self.assertIsNone(book["trades"])
                self.assertFalse(book["valid"])

    def test_delayed_fill_uses_its_own_print_and_precommitted_size(self):
        gate = dict(decision="ADMIT", missing_reason=None, fallback=None)
        plan = (dict(reason="ADMIT"), [dict(symbol="Z", quantity=3, stop=90)])
        book = Book(settings(), 40, True, True)
        book.step("2000-01-01", prints([]), {"Z": 100}, plan, gate, True)
        two = [dict(symbol="Z", instant="09:15", open=97, tradable=True),
               dict(symbol="Z", instant="09:20", open=101, tradable=True)]
        book.step("2000-01-02", prints(two), {"Z": 100}, None, None, False)
        event, = book.trace[-1]["events"]
        self.assertIn("09:20", event["instant"])
        self.assertEqual((event["quantity"], event["price"], event["charge"]), (3, "101.00", "1.21"))
        self.assertEqual(book.ledger.cash, 100000000 - 30300 - 121)
        self.assertIsNone(book.finish(False, True)["net_return"])

    def test_mandatory_exit_survives_abstention(self):
        book = Book(settings(), 20, False, True)
        for n in range(1, 8):
            plan = gate = None
            if n == 1:
                plan = (dict(reason="ADMIT"), [dict(symbol="Z", quantity=10)])
                gate = dict(decision="ADMIT", missing_reason=None, fallback=None)
            if n == 6:
                plan = (dict(reason="ABSTAIN"), [])
                gate = dict(decision="ABSTAIN", missing_reason="INSUFFICIENT_HISTORY", fallback=None)
            two = prints([dict(symbol="Z", instant="09:15", open=100, tradable=True)])
            book.step(f"2000-01-{n:02}", two, {"Z": 100}, plan, gate, n in (1, 6))
        self.assertEqual(book.trace[-1]["events"][0]["reason"], "SCHEDULED")
        result = book.finish(False, True)
        self.assertEqual(result["ending_paise"], 99999600)
        self.assertEqual(result["charges_paise"], 400)
        self.assertEqual(result["missing_history"], 1)
        self.assertEqual(result["gross_return"], 0)
        self.assertAlmostEqual(result["net_return"], -0.000004)
