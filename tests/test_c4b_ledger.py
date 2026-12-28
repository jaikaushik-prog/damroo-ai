"""No market files. Reproduce A3E-1 against both ledgers in the same process."""
from dataclasses import replace
from decimal import localcontext
import unittest

from c1b.custody import BoundaryError
from fortitude.c3c.engine import START
from fortitude.c3c.choices import settings
from fortitude.c4a.contract import fixture_block, preflight
from fortitude.c4a.formation import Series
from fortitude.c4a.ledger import BlockBook
from fortitude.c4b.engine import Window, Portfolio, development_clock
from fortitude.c4b.report import build, measure
from r3b.factors import DATES, FIRST


def invented():
    a = fixture_block(preflight()[0], "alpha")
    block = Window("alpha", a.lo, a.sessions)
    s = Series()
    s.close = [100.0]*block.stop
    s.atr = {379: 1., 384: 61.}
    s.bars = {i: [100., 100.]*75 for i in range(block.lo, block.stop)}
    frames = {i: {"gate": "ADMIT"} for i in block.signals}
    picks = {i: {k: (0,) for k in settings()["arms"]} for i in (379, 384)}
    picks[379]["BH10"] = (0,)
    return block, s, frames, picks


class Ledger(unittest.TestCase):
    def test_a3e_1(self):
        w, s, frames, picks = invented()
        args = w, "F", "ATR", "09:20", 20, 0
        old = BlockBook(*args).run([s], frames, picks)
        new = Portfolio(*args).run([s], frames, picks)
        self.assertEqual((old.c["trim"], old.c["buys"]), (1, 2))
        self.assertEqual((new.c["trim"], new.c["buys"], new.c["roll_at_target"]), (1, 1, 1))
        new.reconcile()
        self.assertEqual(float(old.cash), float(new.cash))

    def test_trim_never_rebuys_or_rejects(self):
        w, s, frames, picks = invented()
        for fee in (20, 40):
            for slip in (0, 5, 10):
                for px in (100., 104.):
                    for atr in (5., 61., 789., 98765.):
                        s.atr[384] = atr
                        s.bars[385] = [px, px]*75
                        b = Portfolio(w, "F", "ATR", "09:20", fee, slip)
                        with localcontext() as ctx:
                            ctx.prec = 36
                            b.freeze(379, frames[379], picks[379], [s], START)
                            b.execute(380, [s])
                            nav = b.close(380, [s])
                            b.freeze(384, frames[384], picks[384], [s], nav)
                            target, before = b.plan[0].target, b.bought
                            b.execute(385, [s])
                            self.assertEqual((b.held[0].units, b.bought), (target, before))
                            self.assertEqual((b.c["buys"], b.c["trim"], b.c["over_limit"]),
                                             (1, 1, 0))
                            b.close(385, [s])

    def test_cash_and_clip(self):
        w, s, frames, picks = invented()
        for name in ("alpha", "beta"):
            a = fixture_block(preflight()[0], name)
            block = Window(name, a.lo, a.sessions)
            self.assertEqual(a.signals, block.signals)
            self.assertEqual([i for i in block.signals if not block.owns(i)], [a.signals[-1]])
            empty = {i: {"gate": "ADMIT"} for i in block.signals}
            run = build(block, [], empty, {"60": {}, "58": {}}, {"source": "synthetic"})
            self.assertTrue(all(set(p) == {100} for p in run["primary_nav"].values()))
            self.assertEqual(len(run["books"]), 552)
        report = build(w, [s], frames, {"60": picks, "58": picks}, {"source": "synthetic"})
        self.assertEqual(report["audit"]["scheduled"], 4)
        self.assertEqual(report["reasons"][0]["decisions"]["ordered_cohorts"], 2)
        self.assertEqual(report["reasons"][0]["roll_at_target"], 1)
        self.assertEqual(len(report["monthly_pnl"][0]), 2)

    def test_pending_and_stale_end(self):
        w, s, frames, picks = invented()
        w = replace(w, sessions=w.sessions[:386])
        del s.bars[385]
        for final in (0, 100):
            s.close[385] = final
            b = Portfolio(w, "F", "ATR", "09:20", 20, 0).run(
                [s], {i: frames[i] for i in w.signals}, picks)
            b.reconcile()
            m, _, _ = measure(b, [5], 7)
            self.assertEqual(m["unresolved"], 1)
            self.assertIsNone(m["net_return"])
            self.assertIsNone(m["cagr"])
            with self.assertRaises(BoundaryError):
                b.execute(386, [s])

    def test_clock_matches_frozen_source_without_opening_it(self):
        w = Window("development", FIRST, development_clock())
        self.assertEqual(w.signals, DATES)
        self.assertEqual(sum(w.owns(i) for i in w.signals), 266)
