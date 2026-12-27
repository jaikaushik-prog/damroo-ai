"""Invented bar sequences and public aggregate checks. No private data access."""
from array import array
from copy import deepcopy
from decimal import Decimal as D
import json
from math import isclose, prod, sqrt
from statistics import fmean, stdev
import unittest

from c1b.custody import BoundaryError
from c1b.observe import FIRST
from fortitude.c3c.__main__ import REVIEWED
from fortitude.c3c.choices import admitted, settings, verify
from fortitude.c3c.engine import Book, START, size
from fortitude.c3c.report import summarize, measurable, check_passive
from fortitude.c3c.source import Series, TIMES
from r2.clock import DAYS
from r3b.choices import choose, Placebo
from r3b.factors import DATES, FIRST as FLOOR

T = DATES[0]
GOOD = {"gate": "ADMIT"}


def series(price=100, atr=2):
    return Series(bytearray(), bytearray(), [price]*len(DAYS),
                  {T: atr, T+5: atr}, {}, set())


def bars(s, day, *pairs):
    data = array("d", [0])*150
    for k, value in enumerate(pairs):
        if value:
            px, low = value if isinstance(value, tuple) else (value, value)
            data[k*2], data[k*2+1] = px, low
    s.bars[day] = data


def book(arm="F", method="ATR", when="09:20", fee=20, slip=0):
    return Book(arm, method, when, fee, slip)


def enter(b, panel):
    b.freeze(T, GOOD, {b.arm: tuple(range(len(panel)))}, panel, START)
    b.execute(T+1, panel)
    return b


class Freeze(unittest.TestCase):
    def test_config_and_clock(self):
        cfg = settings()
        self.assertEqual(cfg["minimum"], [60, 58])
        self.assertEqual(len(cfg["arms"]), 11)
        self.assertEqual((len(DATES), T, len(DAYS)-FLOOR), (267, 379, 1338))
        self.assertTrue(all(b-a == 5 for a, b in zip(DATES, DATES[1:])))
        self.assertTrue(all(len(TIMES[T+x]) == 75 for x in range(1, 8)))
        b = book()
        b.freeze(DATES[-1], GOOD, {"F": [0]}, [], START)
        self.assertEqual((b.c["boundary"], b.plan), (1, {}))

    def test_as9(self):
        for arm in settings()["arms"]+["BH10"]:
            self.assertTrue(admitted(arm, "ADMIT"))
            self.assertFalse(admitted(arm, "MISSING_CURRENT_MARKET"))
            for gate in ("INSUFFICIENT_HISTORY", "DISCRETIONARY_BLOCK"):
                self.assertEqual(admitted(arm, gate), arm in ("M", "U", "O5", "BH10"))
        with self.assertRaises(BoundaryError):
            admitted("F", "UNKNOWN")

    def test_archive_order_and_omissions(self):
        scores = {i: [1, 60-i, i//2, i, i] for i in range(60)}
        frozen = choose(scores, 0, Placebo())
        plan = verify(scores, frozen)
        self.assertEqual(plan["M"], tuple(range(10)))
        self.assertEqual(plan["O1"], tuple(range(59, 49, -1)))
        self.assertEqual(plan["U"], plan["O5"])
        self.assertEqual(plan["F"], plan["R"])
        self.assertEqual(plan["O3"], tuple(frozen["picks"]["124"]))
        invalid = deepcopy(frozen)
        invalid["mask"].reverse()
        with self.assertRaises(BoundaryError):
            verify(scores, invalid)
        frozen["picks"]["F"].reverse()
        with self.assertRaises(BoundaryError):
            verify(scores, frozen)

    def test_size_cash_and_atr(self):
        x = size(START, 100, 5, D(".002"), "ATR", T+6)
        self.assertEqual(x.target, D(".5")/D("10.408"))
        self.assertEqual(x.limit, 102)
        self.assertEqual(x.distance, 10)
        self.assertLess(x.target, size(START, 100, 5, D(".002"), "EW", T+6).target)
        for method in ("EW", "ATR"):
            b = book(method=method)
            b.freeze(T, GOOD, {"F": [0]}, [series(atr=None)], START)
            self.assertEqual((b.c["no_atr"], b.plan), (1, {}))

    def test_future_mutation(self):
        paths = []
        for exit_price in (83, 121):
            s = series()
            bars(s, T+1, (100, 2))
            bars(s, T+6, exit_price)
            s.close[T+6] = exit_price
            b = book().run([s], {T: GOOD}, {T: {"F": [0]}})
            paths.append(b.history)
            self.assertEqual((b.c["stop"], b.c["scheduled"]), (0, 1))
        self.assertEqual(paths[0][:T+6-FLOOR], paths[1][:T+6-FLOOR])
        self.assertNotEqual(paths[0][-1], paths[1][-1])


class Accounting(unittest.TestCase):
    def test_two_fees_and_delayed_close(self):
        for when, entry, exit_px in [("09:20", 99, 105), ("09:25", 100, 104)]:
            for fee in (20, 40):
                for slip in (0, 5, 10):
                    s = series()
                    bars(s, T+1, 99, 100)
                    bars(s, T+6, 105, 104)
                    b = enter(book(when=when, fee=fee, slip=slip), [s])
                    b.execute(T+6, [s])
                    qty = 10/102
                    buy = entry*(1+slip/10000)*(1+fee/10000)
                    sale = exit_px*(1-slip/10000)*(1-fee/10000)
                    self.assertAlmostEqual(float(b.close(T+6, [s])), 100+qty*(sale-buy))
                    self.assertEqual((b.c["buys"], b.c["sells"]), (1, 1))

    def test_gap_stop_waits_for_observation_after_touch(self):
        s = series()
        bars(s, T+1, (100, 1), (99, 96), None, 90)
        b = enter(book(), [s])
        self.assertEqual((b.c["stop"], b.c["stop_overruns"]), (1, 1))
        self.assertEqual(b.c["loss_breaches"], 1)
        self.assertAlmostEqual(float(b.sold), 90*10/102)
        self.assertEqual(b.c["missing_held_bars"], 1)

    def test_no_retroactive_entry_low(self):
        s = series()
        bars(s, T+1, 10, (100, 1), 99)
        b = enter(book(when="09:25"), [s])
        self.assertEqual((b.c["touches"], len(b.held)), (0, 1))
        bars(s, T+2, (93, 90), 91)
        b.execute(T+2, [s])
        self.assertAlmostEqual(float(b.sold), 91*10/102)

    def test_failed_buys_and_slipped_limit(self):
        a, b, c = series(), series(), series()
        bars(a, T+1, None, 99)
        bars(b, T+1, 102, 90)
        bars(c, T+1, 101)
        ledger = enter(book(slip=5), [a, b, c])
        self.assertEqual(set(ledger.held), {2})
        self.assertEqual((ledger.c["missing_entry"], ledger.c["over_limit"]), (1, 1))
        self.assertIn(0, enter(book(), [b]).held)

    def test_blocked_roll_and_no_sale_reuse(self):
        panel = [series() for _ in range(20)]
        for s in panel:
            bars(s, T+1, 100)
            bars(s, T+6, 100)
        b = enter(book(), panel[:10])
        b.freeze(T+5, GOOD, {"F": list(range(10, 20))}, panel, START)
        b.execute(T+6, panel)
        self.assertEqual((b.c["unfunded"], b.c["sells"], len(b.held)), (10, 10, 0))
        b = enter(book(), panel[:1])
        b.freeze(T+5, GOOD, {"F": [0]}, panel, START)
        bars(panel[0], T+6, None, 101)
        b.execute(T+6, panel)
        self.assertEqual((b.c["blocked_exit_days"], b.c["missing_entry"]), (1, 1))
        self.assertEqual((b.c["sells"], len(b.held)), (1, 0))

    def test_roll_zero_trim_and_mandatory_stop(self):
        s = series()
        bars(s, T+1, 100)
        bars(s, T+6, 100)
        for equity in (100, 95):
            b = enter(book(), [s])
            b.freeze(T+5, GOOD, {"F": [0]}, [s], D(equity))
            b.execute(T+6, [s])
            self.assertEqual((b.c["buys"], b.c["trim"]), (1, int(equity < 100)))
            self.assertEqual((b.c["rolls"], b.held[0].expiry), (1, T+11))
            b.close(T+6, [s])
        b = enter(book(), [s])
        b.freeze(T+5, GOOD, {"F": [0]}, [s], START)
        bars(s, T+6, (100, 95), 91)
        b.execute(T+6, [s])
        self.assertEqual((b.c["stop"], b.c["forced_cancel"], len(b.held)), (1, 1, 0))

    def test_stale_mark_halt_and_no_restart(self):
        s = series()
        bars(s, T+1, 100)
        b = enter(book(), [s])
        s.close[T+1] = 0
        self.assertIsNone(b.close(T+1, [s]))
        self.assertEqual(b.peak, START)
        b.freeze(T+1, GOOD, {"F": [0]}, [s], None)
        self.assertEqual((b.plan, b.c["stale_skip"]), ({}, 1))
        s.close[T+2] = 10
        self.assertLess(b.close(T+2, [s]), 92)
        self.assertEqual(b.halt, T+2)
        b.execute(T+3, [s])
        self.assertEqual(b.held[0].pending, "halt_sale")
        bars(s, T+4, None, None, 97)
        b.execute(T+4, [s])
        self.assertEqual((b.c["halt_sale"], len(b.held)), (1, 0))
        b.freeze(T+5, GOOD, {"F": [0]}, [s], b.cash)
        self.assertEqual(b.c["halt_skip"], 1)

    def test_exact_halt_boundary(self):
        for nav, halted in [(D(92), True), (D("92.0000000001"), False)]:
            b = book()
            b.cash = nav
            b.realized = nav-START
            b.fees = START-nav
            b.close(T, [])
            self.assertEqual(b.halt is not None, halted)

    def test_quarantine_persists_and_no_invented_sale(self):
        s = series()
        bars(s, T+1, 100)
        b = enter(book(), [s])
        s.resets.add(T+25)
        bars(s, T+25, 300)
        b.execute(T+25, [s])
        self.assertIsNone(b.close(T+25, [s]))
        self.assertEqual((len(b.held), b.c["sells"]), (1, 0))
        self.assertTrue(b.held[0].broken)

    def test_passive_and_endpoint_bookkeeping_are_distinct(self):
        s = series()
        bars(s, T+1, 100)
        bars(s, T+6, 105)
        s.close[-1] = 120
        policies = {T: {"BH10": (0,), "F": (0,)}}
        b = book("BH10", "EW").run([s], {T: GOOD}, policies)
        self.assertGreater(check_passive(b, [s], policies), .10)
        m, _ = summarize(b)
        self.assertEqual((m["end_positions"], m["sells"], m["unresolved"]), (1, 0, 0))
        data = measurable([s], {T: GOOD}, policies, "F", FIRST, D(".002"), D(0))
        self.assertAlmostEqual(data[-1], (1.05*.998/1.002-1)/10)
        bars(s, T+6, None)
        self.assertEqual(measurable([s], {T: GOOD}, policies, "F", FIRST,
                                    D(".002"), D(0)), [1, 0, 1, 0, None])

    def test_invariant_and_no_bridge(self):
        b = book()
        b.cash += 1
        with self.assertRaises(BoundaryError):
            b.close(T, [])
        b = book().run([], {}, {})
        b.history[5] = (None, None, None)
        summary, _ = summarize(b)
        self.assertEqual(summary["daily_pairs"], len(b.history)-3)
        self.assertIsNone(summary["sharpe"])


class Reader(unittest.TestCase):
    def test_masked_ranges_zero_volume_and_post_expiry_support(self):
        from datetime import datetime
        from unittest.mock import patch
        from c1b.observe import NORMAL, Obs
        from fortitude.c3c.source import read_task

        records, masks = [], {}
        for i in [*range(T-14, T+2), T+10]:
            good = NORMAL if i != T+1 else NORMAL ^ (1 << FIRST)
            masks[DAYS[i]] = Obs(NORMAL, NORMAL, good)
            for k in TIMES[i]:
                stamp = datetime.combine(DAYS[i], datetime.min.time()).replace(
                    hour=k//12, minute=k%12*5)
                records.append((stamp, b"100,101,99,100,10" if (good >> k) & 1 else
                                b"100,101,1,100,0"))
        with patch("fortitude.c3c.source.observe.records",
                   return_value=iter([("FAKE", {"duplicates": 0}, masks)])), \
                patch("fortitude.c3c.source.custody.development", return_value=iter(records)):
            s = read_task((None, None, {T}))
        self.assertEqual(s.atr[T], 2)
        self.assertEqual(s.quote(T+1, FIRST), (0, 0))
        self.assertEqual(s.quote(T+1, FIRST+1), (100, 99))
        self.assertEqual(s.quote(T+10, FIRST), (100, 99))
        self.assertNotIn(T+6, s.bars)

    def test_absent_slot_invalidates_atr(self):
        from fortitude.c3b.common import TrueRange
        tr = TrueRange()
        for _ in range(15):
            x = tr.advance(101, 99, 100)
        self.assertEqual(x, 2)
        tr.advance(None, None, None)
        for _ in range(14):
            self.assertIsNone(tr.advance(101, 99, 100))
        self.assertEqual(tr.advance(101, 99, 100), 2)


class Release(unittest.TestCase):
    """Evaluate aggregate identities independently, without reading any local tape."""
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads(REVIEWED.read_text(encoding="ascii"))
        cls.rows = [dict(zip(cls.r["columns"], row, strict=True)) for row in cls.r["books"]]

    def test_grid_and_monthly_conservation(self):
        self.assertEqual(len(self.rows), 552)
        self.assertEqual(len({tuple(b[:6]) for b in self.r["books"]}), len(self.rows))
        for b, rates in zip(self.rows, self.r["monthly"], strict=True):
            self.assertEqual(len(rates), 65)
            valid = [r for r in rates if r is not None]
            self.assertEqual(sum(r >= .01 for r in valid), b["target_months"])
            self.assertEqual(len(valid), b["measured_months"])
            if len(valid) == len(rates):
                self.assertAlmostEqual(prod(1+r for r in rates)-1, b["net_return"], places=6)
            if b["arm"] != "BH10":
                self.assertEqual((b["unresolved"], b["end_positions"]), (0, 0))
                self.assertEqual(b["end_nav"], b["end_cash"])
            self.assertAlmostEqual(100*b["turnover"]*b["slippage_bp"]/10000,
                                   b["slippage"], places=7)
            self.assertEqual(b["sells"], b["trim"]+b["scheduled"]+b["stop"]+b["halt_sale"])

    def test_primary_paths(self):
        self.assertEqual(len(self.r["primary_nav"]), 8)
        self.assertEqual(self.r["calendar"], [str(d) for d in DAYS[FLOOR:]])
        for key, nav in self.r["primary_nav"].items():
            b = self.rows[int(key)]
            self.assertEqual(len(nav), len(self.r["calendar"]))
            self.assertEqual(nav[-1], b["end_nav"])
            peak, worst, halted = 100, 0, None
            for day, x in zip(self.r["calendar"], nav):
                if x is None:
                    continue
                peak = max(peak, x)
                worst = min(worst, x/peak-1)
                if x*100 <= 92*peak and halted is None:
                    halted = day
            self.assertEqual(b["halt"], halted)
            self.assertAlmostEqual(worst, b["max_drawdown"])
            rs = [y/x-1 for x, y in zip(nav, nav[1:]) if x is not None and y is not None]
            self.assertEqual(len(rs), b["daily_pairs"])
            self.assertAlmostEqual(stdev(rs)*sqrt(252), b["volatility"])
            self.assertAlmostEqual(fmean(rs)*sqrt(252)/stdev(rs), b["sharpe"])

    def test_pairs_and_omissions(self):
        books = {tuple(b[:6]): b[6:] for b in self.r["books"]}
        self.assertEqual(len(self.r["differences"]), 48)
        for row in self.r["differences"]:
            def read(arm):
                return books[tuple(row[:5])+(arm,)]
            self.assertEqual(read("R"), read("F"))
            self.assertEqual(read("U"), read("O5"))
            for k, arm in enumerate(("B", "M", "U", "O1", "O2", "O3", "O4", "O5"), 5):
                self.assertTrue(isclose(read("F")[0]-read(arm)[0], row[k], abs_tol=1.1e-7))


if __name__ == "__main__":
    unittest.main()
