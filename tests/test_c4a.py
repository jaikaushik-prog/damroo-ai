"""Invented partitions only. Never build or read a private archive."""
from dataclasses import replace
from decimal import localcontext
from hashlib import sha256
import json
import subprocess
import sys
import unittest
from unittest.mock import patch

from c1b.custody import BoundaryError
from c1b.observe import FIRST
from fortitude.c3c.engine import Book, START
from fortitude.c3c.report import measurable
from fortitude.c4a import contract
from fortitude.c4a.__main__ import encode
from fortitude.c4a.contract import Block, Session, fixture_block, preflight
from fortitude.c4a.formation import Fiction, Series, form
from fortitude.c4a.ledger import BlockBook
from fortitude.c4a.report import build, endpoints, summarize


def invoke(*args):
    return subprocess.run([sys.executable, "-B", "-m", "fortitude.c4a", *args],
                          cwd=contract.ROOT, capture_output=True, text=True, check=False)


class Isolation(unittest.TestCase):
    def test_refuse_historical_before_loading_readers(self):
        for name in ("validation", "reserved"):
            result = invoke("run", "--block", name)
            self.assertEqual(result.returncode, 3)
            self.assertIn("SEALED", result.stderr)
            self.assertFalse(result.stdout)

    def test_no_source_date_or_release_flag(self):
        for args in (("--block", "reserved"), ("--block", "alpha", "--path", "fake"),
                     ("--block", "alpha", "--release"), ("--block", "alpha", "--end", "any")):
            self.assertEqual(invoke("synthetic", *args).returncode, 2)

    def test_config_and_source_drift(self):
        real = contract.read
        for target, msg in (("config/c4a.json", "configuration_drift"),
                            ("fortitude/c3c/engine.py", "baseline_drift"),
                            ("config/c3c.json", "baseline_drift")):
            def altered(path):
                return real(path) + (b" " if path == target else b"")
            with patch.object(contract, "read", altered), self.assertRaisesRegex(ValueError, msg):
                preflight()

    def test_origin_and_half_open_edges(self):
        a, b = (fixture_block(preflight()[0], key) for key in ("alpha", "beta"))
        self.assertEqual(a.signals, (379, 384, 389, 394))
        self.assertEqual(b.signals, (399, 404, 409, 414))
        self.assertTrue(a.owns(a.lo-1))
        self.assertFalse(a.owns(a.lo-2))
        self.assertTrue(b.owns(409))  # t+6 equals the last live index
        self.assertFalse(b.owns(410))
        self.assertFalse(a.owns(394) or b.owns(394))
        self.assertEqual(a.sessions, b.sessions[:a.stop])
        self.assertFalse(a.sessions[44].regular)
        self.assertEqual(replace(a, lo=382).signals, (384, 389, 394))
        self.assertEqual(replace(a, lo=5, sessions=a.sessions[:20]).signals, ())

    def test_invalid_clock(self):
        a = fixture_block(preflight()[0], "alpha")
        with self.assertRaises(ValueError):
            replace(a, sessions=a.sessions+(a.sessions[-1],))
        with self.assertRaises(ValueError):
            replace(a, name="reserved")
        with self.assertRaises(ValueError):
            Session(a.sessions[0].day, (FIRST+1, FIRST))

    def test_date_check_before_payload(self):
        a = fixture_block(preflight()[0], "alpha")
        with self.assertRaisesRegex(ValueError, "partition_or_clock_mismatch"):
            form(a, lambda i, clock: (a.sessions[-1].day, object()))

    def test_missing_bar_and_invalid_input(self):
        s = Series()
        clock = Session(fixture_block(preflight()[0], "alpha").sessions[0].day)
        s.append(0, clock, {FIRST: (1, 2, 1, 2, 0)}, True, False)
        self.assertEqual(s.quote(0, FIRST), (0., 0.))
        self.assertIsNone(s.atr[0])
        with self.assertRaisesRegex(ValueError, "bar"):
            s.append(1, clock, {FIRST: (1, 2, 1, float("nan"), 1)}, True, False)
        with self.assertRaisesRegex(ValueError, "off_grid"):
            s.append(1, clock, {FIRST+75: (1, 2, 1, 2, 1)}, True, False)


class TerminalRisk(unittest.TestCase):
    def test_deferred_exit_stays_unresolved_at_cut(self):
        a = fixture_block(preflight()[0], "alpha")
        # Last allowed sale is exactly at the cut. A later print cannot rescue it.
        short = replace(a, sessions=a.sessions[:386])
        s = Series()
        s.close = [100]*386
        s.atr[379] = 2
        s.bars[380] = [100, 100]*75
        s.bars[386] = [120, 110]*75
        b = BlockBook(short, "F", "ATR", "09:20", 20, 0)
        frames = {i: {"gate": "ADMIT"} for i in short.signals}
        b.run([s], frames, {379: {"F": [0]}})
        self.assertEqual(b.c["blocked_exit_days"], 1)
        self.assertEqual(b.c["sells"], 0)
        self.assertEqual(b.held[0].pending, "scheduled")
        summary, _ = summarize(b, [5])
        self.assertEqual(summary["unresolved"], 1)
        self.assertIsNotNone(summary["end_nav"])
        self.assertIsNone(summary["net_return"])
        with self.assertRaises(BoundaryError):
            b.execute(386, [s])

    def test_market_veto_and_missing_history_preserve_exits(self):
        a = fixture_block(preflight()[0], "alpha")
        for gate in ("DISCRETIONARY_BLOCK", "MISSING_CURRENT_MARKET", "INSUFFICIENT_HISTORY"):
            for arm in ("F", "U"):
                s = Series()
                s.close = [100]*a.stop
                s.atr = {379: 2, 384: 2}
                s.bars = {i: [100, 100]*75 for i in range(a.lo, a.stop)}
                b = BlockBook(a, arm, "ATR", "09:20", 20, 0)
                frames = {i: {"gate": "ADMIT" if i == 379 else gate} for i in a.signals}
                b.run([s], frames, {379: {arm: [0]}, 384: {arm: [0]}})
                self.assertEqual(b.c["scheduled"], 1)
                self.assertFalse(b.held)
                self.assertEqual(b.c["rolls"], int(arm == "U" and gate != "MISSING_CURRENT_MARKET"))

    def test_next_block_does_not_inherit_halt(self):
        cfg = preflight()[0]
        a, b = (fixture_block(cfg, key) for key in ("alpha", "beta"))
        s = Series()
        s.close = [100]*a.stop
        s.close[a.lo] = 1
        s.bars = {380: [100, 100]*75, 381: [99, 99]*75}
        s.atr[379] = 2
        old = BlockBook(a, "F", "ATR", "09:20", 20, 0)
        old.run([s], {i: {"gate": "ADMIT"} for i in a.signals}, {379: {"F": [0]}})
        self.assertEqual((old.halt, old.c["halt_sale"]), (380, 1))
        fresh = BlockBook(b, "F", "ATR", "09:20", 20, 0)
        self.assertEqual((fresh.cash, fresh.peak, fresh.halt), (START, START, None))


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg, cls.grid = preflight()
        cls.a = fixture_block(cls.cfg, "alpha")
        cls.b = fixture_block(cls.cfg, "beta")
        cls.reads = []
        fixture = Fiction()

        def fenced(i, clock):
            if i >= cls.b.lo:
                raise AssertionError("later partition touched")
            cls.reads.append(i)
            return fixture(i, clock)

        cls.panel, cls.frames, cls.plans = form(cls.a, fenced)
        cls.out = build(cls.a, cls.grid, cls.panel, cls.frames, cls.plans)

    def test_real_scores_and_first_session_entry(self):
        self.assertEqual(self.reads, list(range(self.a.stop)))
        self.assertEqual(self.frames[379]["gate"], "ADMIT")
        self.assertEqual(len(self.frames[379]["stocks"]), 61)
        self.assertTrue(all(len(row) == 9 for row in self.frames[379]["stocks"]))
        self.assertGreaterEqual(len(self.plans["60"][379]["F"]), 1)
        self.assertTrue(all(379 not in s.bars for s in self.panel))
        self.assertTrue(all(s.atr[379] for s in self.panel[:60]))
        book = BlockBook(self.a, "F", "ATR", "09:20", 20, 0)
        book.run(self.panel, self.frames, self.plans["60"])
        self.assertGreater(book.history[0][1], 0)
        self.assertEqual(book.c["boundary"], 1)
        with self.assertRaises(BoundaryError):
            book.run(self.panel, self.frames, self.plans["60"])

    def test_against_original_execution_on_identical_invented_grids(self):
        for method, when, fee, slip in (("ATR", "09:20", 20, 0), ("EW", "09:25", 40, 10)):
            for arm in ("F", "B", "M", "U"):
                args = arm, method, when, fee, slip
                plans = self.plans["60"]
                actual = BlockBook(self.a, *args).run(self.panel, self.frames, plans)
                original = Book(*args)
                with localcontext() as ctx:
                    ctx.prec = 36
                    for i in range(self.a.lo-1, self.a.stop):
                        nav = START
                        if i >= self.a.lo:
                            original.execute(i, self.panel)
                            nav = original.close(i, self.panel)
                        if i in self.frames and self.a.owns(i):
                            original.freeze(i, self.frames[i], plans.get(i), self.panel, nav)
                original.c["boundary"] += 1
                for attr in ("cash", "history", "held", "fees", "slippage", "halt", "c"):
                    self.assertEqual(getattr(actual, attr), getattr(original, attr))

    def test_future_mutation(self):
        fixture = Fiction()

        def mutate(i, clock):
            day, rows = fixture(i, clock)
            if i >= 389:
                rows = {}
            return day, rows

        panel, frames, plans = form(self.a, mutate)
        for i in (379, 384):
            self.assertEqual(self.frames[i], frames[i])
            for q in ("60", "58"):
                self.assertEqual(self.plans[q][i], plans[q][i])
        self.assertEqual(frames[389]["gate"], "MISSING_CURRENT_MARKET")
        self.assertNotEqual(self.frames[389], frames[389])
        original = BlockBook(self.a, "F", "ATR", "09:20", 20, 0)
        changed = BlockBook(self.a, "F", "ATR", "09:20", 20, 0)
        original.run(self.panel, self.frames, self.plans["60"])
        changed.run(panel, frames, plans["60"])
        cut = 389-self.a.lo
        self.assertEqual(original.history[:cut], changed.history[:cut])
        self.assertNotEqual(original.history[cut:], changed.history[cut:])
        self.assertTrue(changed.held)
        m, _ = summarize(changed, [len(changed.history)-1])
        self.assertEqual(m["status"], "unresolved")
        self.assertIsNone(m["net_return"])
        self.assertIsNone(m["end_nav"])

    def test_label_boundary_before_quote(self):
        b = BlockBook(self.a, "F", "ATR", "09:20", 20, 0)
        plans = self.plans["60"]
        # No access to frames or prices is needed for a rejected horizon.
        result = endpoints(b, {}, {394: plans[394]}, [])
        self.assertEqual(result["complete"]+result["missing"], 0)
        result = endpoints(b, self.frames, plans, self.panel)
        original = measurable(self.panel, self.frames,
                              {i: p for i, p in plans.items() if self.a.owns(i)},
                              "F", b.slot, b.fee, b.slip)
        self.assertEqual(result["complete"], 3)
        self.assertEqual(list(result.values()), original[1:])

    def test_fresh_cash_and_prefix_only(self):
        panel, frames, plans = form(self.b, Fiction())
        self.assertEqual(set(frames), set(self.b.signals))
        self.assertTrue(plans["60"][399]["F"])
        for j, s in enumerate(panel):
            self.assertEqual(s.close[:self.a.stop], self.panel[j].close)
            self.assertFalse(any(i < self.b.lo for i in s.bars))
        book = BlockBook(self.b, "F", "ATR", "09:20", 20, 0)
        self.assertEqual((book.cash, book.peak, book.held, book.plan, book.halt),
                         (START, START, {}, {}, None))
        book.run(panel, frames, plans["60"])
        self.assertEqual(book.history[:2], [(START, 0., 0.)]*2)
        self.assertGreater(book.history[2][1], 0)
        self.assertEqual(book.c["boundary"], 1)
        self.assertFalse(book.held)
        with self.assertRaises(BoundaryError):
            book.execute(self.b.stop, panel)
        self.check_report(build(self.b, self.grid, panel, frames, plans))

    def check_report(self, out):
        reference = json.loads(contract.read("examples/c4a/reference.json"))
        self.assertEqual(sha256(encode(out).encode()).hexdigest(), reference["reports"][out["block"]])
        self.assertEqual(len(out["books"]), 552)
        self.assertEqual(len(out["differences"]), 48)
        self.assertEqual(len(out["endpoints"]), 22)
        self.assertEqual(len(out["primary_nav"]), 8)
        self.assertEqual(len(out["rejected"]), 1)
        for row, months in zip(out["books"], out["monthly"], strict=True):
            data = dict(zip(out["columns"], row, strict=True))
            self.assertEqual(len(months), len(out["months"]))
            self.assertGreaterEqual(data["end_cash"], 0)
            if data["arm"] != "BH10":
                self.assertEqual(data["end_positions"], 0)
                self.assertEqual(data["end_cash"], data["end_nav"])

    def test_full_grid(self):
        self.check_report(self.out)


if __name__ == "__main__":
    unittest.main()
