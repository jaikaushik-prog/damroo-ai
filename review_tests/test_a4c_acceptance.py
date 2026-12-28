"""A4C acceptance criteria for the historical evaluation infrastructure.

The same checks run against C4B and against C4C, which wraps the C4B ledger with its own
ranking, adapter and report (`bind` below names the entry points). Only invented prices, the public calendar and published source are used. Nothing here approves a
release, opens a vault or reads market data. Run from the repository root:
    python -B -m unittest discover -s review_tests -p "test_a4c*.py"
"""
from array import array
from collections import Counter
from contextlib import contextmanager
from datetime import date, timedelta
from fractions import Fraction as Fr
from hashlib import sha256
from importlib import import_module
from importlib.util import find_spec
import json
import os
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest import mock

import a4c_oracle as oracle
import test_a3e_execution as base
import test_a3e_inputs as inputs
import test_a4b_recovery as worlds
from r4c.formation import order as r4c_order

T, FLOOR, ADMIT = base.T, base.FLOOR, base.ADMIT
ROOT = Path(__file__).resolve().parents[1]
GATES = ("ADMIT", "DISCRETIONARY_BLOCK", "MISSING_CURRENT_MARKET", "INSUFFICIENT_HISTORY")
OLD = ("M", "MG", "B", "F", "U", "R", "O1", "O2", "O3", "O4", "O5")


CONTROL = ("F", "B", "M", "MG")
NAME = {"W0": "F"}                                   # C4C publishes arm F as W0

# Releases Jai has approved in writing. A different registry fails until this is updated too.
OWNER = {"fortitude.c4b": {}, "fortitude.c4c": {
    "validation": "0827bda1fc084ea34dc84784fb47166ae7327c2687d0a81d9a74dcd0bebac7ec"}}
SOURCE = ("fortitude", "c1b", "c1c", "r2", "r3a", "r3b", "r4a", "r4c", "config", "examples")


@contextmanager
def isolated(pkg, grants):
    """A temporary copy of the source whose own registry holds `grants`. The real one is untouched."""
    with TemporaryDirectory(prefix="A4C-copy-") as temp:
        for name in SOURCE:
            shutil.copytree(ROOT/name, Path(temp)/name, ignore=shutil.ignore_patterns("__pycache__"))
        for each in OWNER:
            (Path(temp)/each.replace(".", "/")/"approvals.py").write_text(
                "from types import MappingProxyType\n"
                f"APPROVED = MappingProxyType({grants if each == pkg else {}!r})\n")
        yield Path(temp)


def bind():
    """C4C's own route to each stage, under the names the C4B modules use."""
    adapter, core, report = (import_module("fortitude.c4c."+x)
                             for x in ("adapter", "core", "report"))
    from fortitude.c4a.formation import select as original

    def form(w, panel):
        frames, plans = report.form(w, panel)
        return frames, core.extend(frames, plans)

    def select(rows, q):
        old = {k: {4: p} if (p := original(rows, k)) else {} for k in core.RULES}
        return core.extend({4: dict(gate="ADMIT", stocks=rows)}, old)[q].get(4)

    def build(w, panel, frames, plans, provenance):
        runs = core.simulate(w, panel, frames, plans)
        return report.aggregate(w, panel, frames, plans, runs, provenance)
    return dict(engine=SimpleNamespace(Window=adapter.Window, Portfolio=core.Portfolio,
                                       development_clock=adapter.development_clock),
                inputs=SimpleNamespace(Tape=adapter.Tape), report=SimpleNamespace(build=build),
                fixture=SimpleNamespace(example=adapter.example),
                formation=SimpleNamespace(form=form, select=select))


class Target(unittest.TestCase):
    pkg = None

    @classmethod
    def setUpClass(cls):
        if find_spec(cls.pkg) is None:
            raise unittest.SkipTest(cls.pkg+" has not landed")
        cls.wg = cls.pkg != "fortitude.c4b"
        cls.compared = ("F", "WG", "B", "M") if cls.wg else ("F", "B", "M")
        cls.ranked = (*CONTROL, "WG") if cls.wg else OLD
        cls.bound = bind() if cls.wg else {}

    @classmethod
    def part(cls, name):
        return cls.bound.get(name) or import_module(cls.pkg+"."+name)

    def window(self, lo, stop, clock=None):
        e = self.part("engine")
        return e.Window("invented", lo, (clock or e.development_clock())[:stop])

    def book(self, w, arm, when="09:20", fee=20, slip=0, method="ATR"):
        return self.part("engine").Portfolio(w, arm, method, when, fee, slip)


def block(seed):
    """An invented market cut to a random block. Every arm gets its own names and order."""
    g = Random(seed)
    tapes, frames, picks = (worlds.rally if seed % 4 == 3 else worlds.market)(seed)
    lo = T+1+g.choice((0, 0, 5, g.randint(1, 30)))
    stop = min(T+80, lo+g.randint(15, 60))
    names = range(len(tapes))
    if g.random() < .5:                              # two names stop trading as the block ends
        for j in (0, 1):
            for i in range(stop-g.randint(3, 6), stop):
                tapes[j].bars[i] = {}
    signals = oracle.rebalance(lo, stop, FLOOR)
    chosen = {}
    for i in signals:
        chosen[i] = {}
        for arm in OLD+("WG", "BH10"):
            order = [j for j in names if tapes[j].close.get(i)]
            g.shuffle(order)
            chosen[i][arm] = tuple(order[:10-g.randint(0, 5)])   # arms hold different names
        chosen[i].update(R=chosen[i]["F"], U=chosen[i]["F"], O5=chosen[i]["F"],
                         MG=chosen[i]["M"])
        if g.random() < .06:
            del chosen[i]
    frames = {i: frames.get(i, ADMIT) for i in signals}
    first = next((i for i in chosen if oracle.owned(i, lo, stop)
                  and frames[i]["gate"] != "MISSING_CURRENT_MARKET"), None)
    for i in chosen:                                 # the passive context buys once
        if i != first:
            del chosen[i]["BH10"]
    return lo, stop, tapes, frames, chosen


def differences(case, seed, arm, kw):
    """None when the target's book equals the independent one."""
    lo, stop, tapes, frames, picks = block(seed)
    w = case.window(lo, stop)
    if w.signals != tuple(frames):
        return "signals"
    b = case.book(w, arm, **kw).run([t.series() for t in tapes], frames, picks)
    mine = oracle.BlockLedger(lo, stop, tapes, frames, picks, arm=arm, **kw).run()
    return base.agree(b, mine) or ("length" if len(b.history) != stop-lo else None)


class Clock(Target):
    """Criteria 2 to 4: one clock across every seam."""
    def later(self, n, seed):
        """Invented sessions a century away, with short, unresolved and ordinary days."""
        g, S = Random(seed), type(self.part("engine").development_clock()[0])
        ordinary = tuple(range(111, 186))
        return tuple(S(date(2100, 1, 1)+timedelta(days=i),
                       *g.choice([(ordinary, True)]*8+[(ordinary[:12], True), (ordinary, False)]))
                     for i in range(n))

    def test_five_session_phase_and_cohort_ownership_across_two_seams(self):
        dev = self.part("engine").development_clock()
        self.assertEqual((len(dev), dev[FLOOR].day), (1713, date(2016, 8, 8)))
        for seed in range(6):
            g = Random(seed)
            a, b = g.randint(200, 520), g.randint(200, 420)
            clock = dev+self.later(a+b, seed)
            edges = [(FLOOR, len(dev)), (len(dev), len(dev)+a), (len(dev)+a, len(clock))]
            parts = [self.window(lo, hi, clock) for lo, hi in edges]
            for w, (lo, hi) in zip(parts, edges):
                self.assertEqual(w.signals, oracle.rebalance(lo, hi, FLOOR))
            every = sorted({i for w in parts for i in w.signals})
            self.assertEqual({y-x for x, y in zip(every, every[1:])}, {5})
            for i in every:
                owners = [k for k, w in enumerate(parts) if w.owns(i)]
                want = [k for k, (lo, hi) in enumerate(edges) if oracle.owned(i, lo, hi)]
                self.assertEqual(owners, want)
                crosses = any(i+1 < lo <= i+6 for lo, _ in edges[1:]) or i+6 >= len(clock)
                self.assertEqual(not owners, crosses)

    def test_development_signals_are_the_published_267(self):
        w = self.window(FLOOR, 1713)
        self.assertEqual((w.signals, len(w.signals)), (base.DATES, 267))
        self.assertEqual(sum(not w.owns(i) for i in w.signals), 1)

    def test_no_signal_before_the_feature_warm_up(self):
        self.assertEqual(self.window(1, FLOOR).signals, ())


class Books(Target):
    """Criteria 3, 6 and 7 against an independent ledger on invented markets."""
    seeds = range(0)

    def test_every_arm_matches_a_fresh_independent_ledger(self):
        seen = Counter()
        for seed in self.seeds:
            kw = worlds.settings(seed)
            for arm in self.compared+("U",):
                with self.subTest(seed=seed, arm=arm):
                    self.assertIsNone(differences(self, seed, arm, kw))
            lo, stop, tapes, frames, picks = block(seed)
            mine = oracle.BlockLedger(lo, stop, tapes, frames, picks, **kw).run()
            seen.update(halt=mine.halt is not None, prior=bool(lo-1 in frames and mine.log),
                        stale=None in mine.nav, open=bool(mine.pos), rolls=mine.n["rolls"])
        for need in ("halt", "prior", "stale", "open", "rolls"):
            self.assertTrue(seen[need], seen)


class Rules(Target):
    """Criterion 6: an arm's name may change its picks and its gate, and nothing else."""
    def test_identical_picks_give_identical_books_under_every_setting(self):
        for seed in range(12):
            lo, stop, tapes, frames, picks = block(seed)
            same = {i: dict.fromkeys(p, p["F"]) for i, p in picks.items()}
            free = {i: {"gate": "ADMIT"} for i in frames}
            panel, w = [t.series() for t in tapes], self.window(lo, stop)
            for when in ("09:20", "09:25"):
                for fee, slip in ((20, 0), (40, 10)):
                    for method in ("ATR", "EW"):
                        got = [self.book(w, a, when, fee, slip, method).run(panel, free, same)
                               for a in self.compared]
                        for b in got[1:]:
                            self.assertEqual((b.history, b.c, b.cash, b.fees, b.halt),
                                             (got[0].history, got[0].c, got[0].cash, got[0].fees,
                                              got[0].halt))

    def test_gate_table(self):
        tapes = [base.steady(100.0, range(T, T+20), 2.0) for _ in range(3)]
        w = self.window(T+1, T+12)
        for gate in GATES:
            frames = {i: {"gate": gate} for i in w.signals}
            picks = {i: dict.fromkeys(OLD+("WG", "BH10"), (0, 1, 2)) for i in w.signals}
            for arm in self.compared+("U", "MG"):
                b = self.book(w, arm).run([t.series() for t in tapes], frames, picks)
                trades = gate == "ADMIT" or (gate != "MISSING_CURRENT_MARKET"
                                             and arm in oracle.UNGATED)
                self.assertEqual(bool(b.c["buys"]), trades, (arm, gate))


class Halt(Target):
    """Criteria 3 and 7 on hand-checked paths."""
    def crash(self, mark):
        """Eight equal-weight names bought at 51 leave NAV = 19.84 + 80x/51 at mark x."""
        path = [50, 51, mark]+[mark]*50
        tapes, _, _ = worlds.books.world(path, names=8, atr=20.0, horizon=53)
        return [t.series() for t in tapes]

    def run_block(self, panel, lo, stop, arm):
        w = self.window(lo, stop)
        picks = {i: {arm: tuple(range(8))} for i in w.signals}
        return self.book(w, arm, method="EW").run(panel, {i: ADMIT for i in w.signals}, picks)

    def test_exact_eight_percent_then_next_session_exit_and_no_restart(self):
        for arm in self.compared:
            b = self.run_block(self.crash(46.002), T+1, T+40, arm)
            self.assertEqual((b.halt, b.history[1][0]), (T+2, 92))
            self.assertEqual((b.c["halt_sale"], b.held, b.c["buys"]), (8, {}, 8))
            self.assertEqual({x[0] for x in b.history[2:]}, {b.cash})
            self.assertIsNone(self.run_block(self.crash(46.003), T+1, T+4, arm).halt)

    def test_the_next_block_starts_with_new_cash_and_no_halt(self):
        panel = self.crash(46.002)
        for arm in self.compared:
            alone = self.run_block(panel, T+20, T+45, arm)
            self.assertIsNotNone(self.run_block(panel, T+1, T+20, arm).halt)
            after = self.run_block(panel, T+20, T+45, arm)
            self.assertEqual((alone.history, alone.c), (after.history, after.c))
            self.assertEqual(after.history[0], (100, 0.0, 0.0))
            self.assertIsNone(after.halt)
            self.assertGreater(after.c["buys"], 0)


class Ranking(Target):
    """Criterion 5: exact weights 2, 2, 1, 1 on average ranks inside the F1 shortlist."""
    NEAR = ((1, 1, 1, 1), (2, 2, 2, 1), (2, 2, 1, 2), (2, 1, 1, 1), (1, 2, 1, 1), (3, 3, 1, 1),
            (3, 3, 2, 2), (3, 2, 1, 1), (2, 2, 1, 0), (1, 1, 2, 2))

    @staticmethod
    def panels(n):
        g = Random(41)
        for _ in range(n):
            digits, shift = g.choice((0, 1, 6)), g.choice((0, -1, -3))
            yield {j: [round(g.gauss(shift, 2), digits) for _ in range(5)]
                   for j in sorted(g.sample(range(446), g.randint(60, 140)))}

    def test_reference_weights_and_that_the_panels_tell_neighbours_apart(self):
        split = Counter()
        for scores in self.panels(150):
            ids = sorted(scores, key=lambda j: (-scores[j][1], j))
            ids = [j for j in ids[:-(-3*len(ids)//10)] if scores[j][1] > 0]
            if ids:
                self.assertEqual(r4c_order(scores, ids, oracle.WG), oracle.vote(scores))
                self.assertEqual(r4c_order(scores, ids, (1,)*4), oracle.vote(scores, (1,)*4))
            for near in self.NEAR:
                split[near] += oracle.vote(scores, near) != oracle.vote(scores)
        self.assertTrue(all(split[near] > 5 for near in self.NEAR), split)

    def test_target_selection(self):
        select = self.part("formation").select
        for n, scores in enumerate(self.panels(60)):
            rows = [[j, 60 if j % 7 else 58, *v, 1.0, .02] for j, v in scores.items()]
            for q in (60, 58):
                got, want = select(rows, str(q)), oracle.arms(rows, q)
                self.assertEqual(got is None, want is None)
                for arm in self.ranked:
                    if got is not None:
                        self.assertEqual(tuple(got[arm]), want[arm], (n, q, arm))


class Formation(Target):
    """Criteria 1, 2 and 5 on 62 invented names over the public calendar."""
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.last = T+5
        cls.world = inputs.World(last=cls.last)
        for s in cls.world.panel:
            s.resets = set()
        clock = cls.part("engine").development_clock()
        cls.window_ = cls.part("engine").Window("invented", T+1, clock[:cls.last+1])
        cls.form = staticmethod(cls.part("formation").form)
        cls.frames, cls.plans = cls.form(cls.window_, cls.world.panel)

    def test_scores_after_the_seam_use_the_full_prior_history(self):
        """F1 to F4, beta, gate and pool rebuilt from P03, five sessions into a new block."""
        rows, gate, pool = self.world.rebuild()
        got = self.frames[self.last]
        self.assertEqual((got["gate"], got["pool"], len(got["stocks"])), (gate, pool, len(rows)))
        self.assertGreaterEqual(len(rows), 60)
        for a, b in zip(got["stocks"], rows):
            self.assertEqual(a[:2], list(b[:2]))
            for u, v in zip(a[2:8], b[2:8]):
                self.assertAlmostEqual(u, v, delta=1e-9*max(1, abs(v)))

    def test_picks_follow_the_published_rules(self):
        checked = Counter()
        for i, frame in self.frames.items():
            for q in (60, 58):
                want, got = oracle.arms(frame["stocks"], q), self.plans[str(q)].get(i)
                self.assertEqual(want is None, got is None)
                for arm in self.ranked:
                    if want:
                        self.assertEqual(tuple(got[arm]), want[arm], (i, q, arm))
                        checked[arm] += 1
        self.assertTrue(all(checked[a] >= 2 for a in self.ranked), checked)

    def test_rewriting_the_future_changes_no_earlier_decision(self):
        g, cut = Random(8), T
        panel = []
        for s in self.world.panel:
            c = type(s)(seen=bytearray(s.seen), whole=bytearray(s.whole), positive=list(s.positive),
                        close=array("d", s.close), prices=array("d", s.prices), resets=set())
            for i in range(cut+1, self.last+1):
                k = g.uniform(.2, 5)
                c.close[i] *= k
                for n in range(76*i, 76*i+76):
                    c.prices[n] *= k*g.uniform(.9, 1.1)
                if g.random() < .3:
                    c.positive[i] = c.whole[i] = 0
            panel.append(c)
        frames, plans = self.form(self.window_, panel)
        self.assertEqual(frames[cut], self.frames[cut])
        self.assertNotEqual(frames[self.last], self.frames[self.last])
        for q in ("60", "58"):
            self.assertEqual(plans[q].get(cut), self.plans[q].get(cut))

    def test_features_do_not_depend_on_where_the_block_starts(self):
        clock = self.part("engine").development_clock()
        other = self.part("engine").Window("invented", T+4, clock[:self.last+1])
        frames, _ = self.form(other, self.world.panel)
        self.assertEqual(frames[self.last], self.frames[self.last])


class Leakage(Target):
    def test_book_history_before_a_cut_ignores_everything_after_it(self):
        for seed in range(30):
            g = Random(seed)
            lo, stop, tapes, frames, picks = block(seed)
            cut, w = g.randint(lo, stop-2), self.window(lo, stop)
            for arm in self.compared:
                before = self.book(w, arm).run([t.series() for t in tapes], frames, picks)
                changed = []
                for t in tapes:
                    c = base.Tape(t.close, t.atr, t.bars, {i for i in t.resets if i <= cut})
                    for i in [i for i in c.close if i > cut]:
                        c.close[i] = round(c.close[i]*g.uniform(.3, 3), 2)
                        c.bars[i] = {k: (round(p*g.uniform(.3, 3), 2), .01)
                                     for k, (p, _) in c.bars[i].items()}
                    c.atr = {i: 9.9 if i > cut else v for i, v in c.atr.items()}
                    changed.append(c.series())
                later = {i: ADMIT if i > cut else f for i, f in frames.items()}
                after = self.book(w, arm).run(changed, later, picks)
                self.assertEqual(before.history[:cut-lo+1], after.history[:cut-lo+1])

    def test_nothing_past_the_block_is_ever_read(self):
        """A price request on or after the end of the block fails at once."""
        for seed in range(30):
            lo, stop, tapes, frames, picks = block(seed)
            panel = [t.series() for t in tapes]
            w = self.window(lo, stop)
            want = {a: self.book(w, a).run(panel, frames, picks).history for a in self.compared}
            for s in panel:
                for i in [i for i in s.bars if i >= stop]:
                    s.bars[i] = None                 # any use raises TypeError
                s.close = s.close[:stop]
                s.atr = {i: v for i, v in s.atr.items() if i < stop}
            for a in self.compared:
                self.assertEqual(self.book(w, a).run(panel, frames, picks).history, want[a])


# ---------------------------------------------------------------- published aggregate
def check_report(case, r, sessions, lo):
    """Criterion 9: shape, arithmetic and privacy of one exported aggregate."""
    text = json.dumps(r, allow_nan=False)
    case.assertNotIn("SIM", text)
    rows = [dict(zip(r["columns"], b, strict=True)) for b in r["books"]]
    for b in rows:
        b["arm"] = NAME.get(b["arm"], b["arm"])
    case.assertEqual((r["starting_nav"], r["first_index"]), (100, lo))
    case.assertEqual(r["calendar"], [s.day.isoformat() for s in sessions[lo:]])
    signals = oracle.rebalance(lo, len(sessions), FLOOR)
    case.assertEqual(tuple(r["signals"]), signals)
    case.assertEqual(r["rejected"], [i for i in signals if not oracle.owned(i, lo, len(sessions))])
    key = ("minimum", "execution", "fee_bp", "slippage_bp", "sizing")
    grid = Counter(tuple(b[k] for k in key) for b in rows if b["arm"] != "BH10")
    case.assertEqual(len(grid), 24 if case.wg else 48)   # every arm in every setting, once
    case.assertEqual(set(grid.values()), {len(case.ranked)})
    case.assertEqual({b["arm"] for b in rows}-{"BH10"}, set(case.ranked))
    case.assertEqual(len({(*(b[k] for k in key), b["arm"]) for b in rows}), len(rows))
    by = {(*(b[k] for k in key), b["arm"]): b for b in rows}
    shown = Counter()
    for n, nav in r["primary_nav"].items():
        b = rows[int(n)]
        shown[b["arm"]] += 1
        case.assertEqual([b[k] for k in key[1:]], ["09:20", 20, 0, "ATR"])
        want, monthly = oracle.statistics(nav, r["calendar"], b["fee_bp"])
        for k, v in want.items():
            if k in ("net_return", "cagr") and b["unresolved"]:
                case.assertIsNone(b[k])
            elif v is None:
                case.assertIsNone(b[k], k)
            else:
                case.assertAlmostEqual(b[k], v, delta=2e-7*max(1, abs(v)), msg=f"{b['arm']} {k}")
        for a, z in zip(r["monthly"][int(n)], monthly, strict=True):
            case.assertEqual(a is None, z is None)
            if z is not None:
                case.assertAlmostEqual(a, z, places=7)
        if b["halt"]:
            at = r["calendar"].index(b["halt"])
            peak = max([100]+[x for x in nav[:at+1] if x is not None])
            case.assertLessEqual(nav[at], .92*peak+1e-7)
    for arm in case.compared:
        case.assertEqual(shown[arm], 2, arm)         # both coverage rules
    for n, b in enumerate(rows):
        counts = r["reasons"][n]
        case.assertEqual(sum(counts["decisions"].values()), len(signals))
        if b["slippage_bp"] == 0:
            case.assertAlmostEqual(b["fees"], b["turnover"]*100*b["fee_bp"]/1e4, places=6)
        case.assertEqual(b["sells"], sum(b[k] for k in ("scheduled", "trim", "stop", "halt_sale")))
    for d in r["differences"]:
        d = dict(zip(r["comparison_columns"], d, strict=True))
        at = tuple(d[k] for k in key)
        for name, value in d.items():
            if name.endswith("_pp"):
                x, y = (NAME.get(a, a) for a in name[:-3].split("-"))
                a, z = by[(*at, x)]["net_return"], by[(*at, y)]["net_return"]
                case.assertEqual(value is None, None in (a, z))
                if value is not None:
                    case.assertAlmostEqual(value, 100*(a-z), places=5)
    if case.wg:
        case.assertEqual(r["comparison_columns"][-3:], ["WG-W0_pp", "WG-B_pp", "WG-M_pp"])
        case.assertEqual(r["coefficients"], {"W0": [1, 1, 1, 1], "WG": [2, 2, 1, 1]})
        check_splits(case, r, rows, by, key)
    return by


def check_splits(case, r, rows, by, key):
    """C4C's gross amounts and first-halt decomposition, from the other published columns."""
    paths = {(rows[int(n)]["minimum"], rows[int(n)]["arm"]): v for n, v in r["primary_nav"].items()}
    for b in rows:
        if b["unresolved"]:
            case.assertIsNone(b["gross"])
        elif not b["end_positions"]:
            case.assertAlmostEqual(b["gross"], b["end_nav"]-100+b["fees"]+b["slippage"], places=6)
    case.assertEqual(len(r["halt_splits"]), 72)
    for row in r["halt_splits"]:
        d = dict(zip(r["halt_columns"], row, strict=True))
        at, other = tuple(d[k] for k in key), NAME.get(d["vs"], d["vs"])
        a, z = by[(*at, "WG")], by[(*at, other)]
        days = [x["halt"] for x in (a, z) if x["halt"]]
        case.assertEqual(d["trigger"], min(days, default=None))
        case.assertEqual(d["first"], "neither" if not days else "tied" if a["halt"] == z["halt"]
                         else "WG" if a["halt"] == min(days) else "other")
        if d["net_pp"] is not None and d["through_pp"] is not None:
            case.assertAlmostEqual(d["net_pp"], d["through_pp"]+d["after_pp"], places=6)
        if at[1:] == ("09:20", 20, 0, "ATR") and days and d["net_pp"] is not None:
            k = r["calendar"].index(min(days))
            u, v = paths[at[0], "WG"][k], paths[at[0], other][k]
            case.assertEqual(d["through_pp"] is None, None in (u, v))
            if None not in (u, v):
                case.assertAlmostEqual(d["through_pp"], u-v, places=6)


def check_matched(case, r, tapes, frames, picks, lo, stop):
    """C4C's coverage counts and ten-slot endpoint means, from the invented prices."""
    owned = [i for i in picks if oracle.owned(i, lo, stop)]
    admitted = [i for i in owned if frames[i]["gate"] == "ADMIT"]
    price = lambda j, i, k: Fr(str((tapes[j].bars.get(i, {}).get(k) or (0,))[0]))
    for q in ("60", "58"):
        c = r["audit"]["coverage"][q]
        added = [len(set(picks[i]["WG"])-set(picks[i]["F"])) for i in owned]
        case.assertEqual((c["in_bounds"], c["wg_slots"], c["added"], c["changed_sets"]),
                         (len(owned), sum(len(picks[i]["WG"]) for i in owned), sum(added),
                          sum(n > 0 for n in added)))
        for k, clock in enumerate(("09:20", "09:25")):
            kept = []
            for i in admitted:
                row = {}
                for arm in case.compared:
                    legs = [(price(j, i+1, base.OPEN+k), price(j, i+6, base.OPEN+k),
                             Fr(str(tapes[j].close[i]))) for j in picks[i][arm]]
                    if any(not x or not z for x, z, _ in legs) or any(
                            i < d <= i+6 for j in picks[i][arm] for d in tapes[j].resets):
                        break
                    inside = [z/x for x, z, last in legs if x <= last*Fr(51, 50)]
                    row[arm] = [sum(z/x-1 for x, z, _ in legs), sum(v-1 for v in inside)]+[
                        sum(v*(10000-f)/(10000+f)-1 for v in inside) for f in (20, 40)]
                else:
                    kept.append(row)
            got = c["matched"][clock]
            case.assertEqual((got["complete"], got["missing"]),
                             (len(kept), len(admitted)-len(kept)))
            for label, values in got["means_bp"].items():
                for n, v in enumerate(values):
                    if kept:
                        want = sum(x[NAME.get(label, label)][n] for x in kept)/len(kept)*1000
                        case.assertAlmostEqual(v, float(want), places=6)
                    else:
                        case.assertIsNone(v)
            yield len(kept)


class Report(Target):
    """A full grid on markets with halts, vetoes, missing marks and open positions."""
    seeds = (1, 2, 17)

    def test_grid_arithmetic_and_books(self):
        seen = Counter()
        for seed in self.seeds:
            lo, stop, tapes, frames, picks = block(seed)
            w = self.window(lo, stop)
            r = self.part("report").build(w, [t.series() for t in tapes], frames,
                                          {"60": picks, "58": picks}, dict(source="synthetic"))
            if self.wg:
                seen["matched"] += sum(check_matched(self, r, tapes, frames, picks, lo, stop))
            by = check_report(self, r, w.sessions, lo)
            for (q, when, fee, slip, method, arm), b in by.items():
                if arm not in self.compared or q != 60 or (fee, slip) not in ((20, 0), (40, 10)):
                    continue
                mine = oracle.BlockLedger(lo, stop, tapes, frames, picks, arm=arm, method=method,
                                          when=when, fee=fee, slip=slip).run()
                last = mine.nav[-1]
                self.assertEqual(b["end_nav"] is None, last is None)
                if last is not None:
                    self.assertAlmostEqual(b["end_nav"], float(last), places=8)
                self.assertAlmostEqual(b["fees"], float(mine.fees), places=8)
                self.assertEqual((b["buys"], b["stop"], b["halt_sale"], b["end_positions"]),
                                 (mine.n["buys"], mine.n["stop"], mine.n["halt_sale"], len(mine.pos)))
                self.assertEqual(b["halt"], mine.halt and base.DAYS[mine.halt].isoformat())
                seen.update(halt=mine.halt is not None, stale=None in mine.nav, open=bool(mine.pos))
        self.assertTrue(seen["halt"] and seen["stale"] and seen["open"], seen)
        self.assertEqual(bool(seen["matched"]), self.wg)


class Rehearsal(Target):
    """The shipped synthetic run, end to end, through invented files."""
    name = "alpha"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        opened = cls.opened = []
        live = [True]
        sys.addaudithook(lambda event, args: opened.append(str(args[0]).replace("\\", "/"))
                         if live and event == "open" else None)
        cls.w, cls.panel, cls.provenance = cls.part("fixture").example(cls.name)
        live.clear()
        cls.frames, cls.plans = cls.part("formation").form(cls.w, cls.panel)
        cls.r = cls.part("report").build(cls.w, cls.panel, cls.frames, cls.plans, cls.provenance)

    def test_only_permitted_partitions_are_opened(self):
        folders = {p.split("/")[-2] for p in self.opened if p.endswith(".csv")}
        self.assertEqual(folders, {"alpha"} if self.name == "alpha" else {"alpha", "beta"})
        self.assertTrue(all(min(s.bars) >= self.w.lo for s in self.panel))   # no prior tape

    def test_export(self):
        with mock.patch.object(oracle, "rebalance", lambda lo, stop, first:
                               tuple(i for i in range(lo-1, stop) if i % 5 == 4)):
            check_report(self, self.r, self.w.sessions, self.w.lo)
        self.assertEqual(self.r["provenance"]["source"], "synthetic")

    def test_picks(self):
        differ = 0
        for i, frame in self.frames.items():
            for q in (60, 58):
                want = oracle.arms(frame["stocks"], q)
                for arm in self.ranked:
                    self.assertEqual(tuple(self.plans[str(q)][i][arm]), want[arm])
                differ += want["WG"] != want["F"]
        self.assertGreater(differ, 0)

    def test_adding_wg_leaves_every_c4b_book_unchanged(self):
        if not self.wg:
            self.skipTest("C4B is the reference")
        from fortitude.c4b import formation, report
        from fortitude.c4b.engine import Window
        w = Window(self.w.name, self.w.lo, self.w.sessions)
        frames, plans = formation.form(w, self.panel)
        self.assertEqual({i: f["stocks"] for i, f in frames.items()},
                         {i: f["stocks"] for i, f in self.frames.items()})
        old = report.build(w, self.panel, frames, plans, {})
        was = {tuple(b[:6]): dict(zip(old["columns"], b)) for b in old["books"]}
        matched = 0
        for row in self.r["books"]:
            b = dict(zip(self.r["columns"], row))
            b["arm"] = NAME.get(b["arm"], b["arm"])
            gross = b.pop("gross")
            self.assertTrue(gross is not None or b["unresolved"])
            if b["arm"] != "WG":
                other = was[tuple(b[k] for k in old["columns"][:6])]
                self.assertEqual(b, {k: other[k] for k in b})
                matched += 1
        self.assertEqual(matched, 96)

    def test_loaded_history_equals_one_continuous_read(self):
        """Criterion 2: no gap, reset or duplicate at a partition seam."""
        from fortitude.c4a.formation import Fiction, NAMES
        read, whole = Fiction(), [self.part("inputs").Tape() for _ in NAMES]
        for i, clock in enumerate(self.w.sessions):
            _, rows = read(i, clock)
            for s, key in zip(whole, NAMES, strict=True):
                s.advance(clock, rows.get(key, {}), key in rows, i >= self.w.lo)
        for a, b in zip(self.panel, whole, strict=True):
            for field in ("seen", "whole", "positive", "close", "prices", "atr", "bars", "resets"):
                self.assertEqual(getattr(a, field), getattr(b, field), field)

    def test_factors_and_gate_across_the_seam_against_p03(self):
        """The second signal of the block, rebuilt from the loaded files without the engine."""
        world = inputs.World.__new__(inputs.World)
        world.last = self.w.signals[1]
        world.n, world.names, world.panel = world.last+1, range(len(self.panel)), self.panel
        world.reg = [i for i in range(world.n) if self.w.sessions[i].regular]
        rows, gate, pool = world.rebuild()
        got = self.frames[world.last]
        self.assertGreater(world.last, self.w.lo)
        self.assertEqual((got["gate"], got["pool"], len(got["stocks"])), (gate, pool, len(rows)))
        for a, b in zip(got["stocks"], rows):
            self.assertEqual(a[:2], list(b[:2]))
            for u, v in zip(a[2:8], b[2:8]):
                self.assertAlmostEqual(u, v, delta=1e-9*max(1, abs(v)))

    def test_a_session_nobody_traded_is_visible_in_the_export(self):
        """Finding A4C-2. An outage and a wrongly listed holiday look the same to the loader."""
        gone, panel = self.w.lo+5, []                # not a signal session in either block
        for s in self.panel:
            c = type(s).__new__(type(s))
            c.__dict__.update(s.__dict__)
            c.seen, c.close, c.bars = bytearray(s.seen), array("d", s.close), dict(s.bars)
            c.seen[gone] = c.close[gone] = 0
            c.bars.pop(gone, None)
            panel.append(c)
        r = self.part("report").build(self.w, panel, self.frames, self.plans, {})
        words = ("outage", "absent", "empty", "unobserved")
        shown = [v for k, v in r["audit"].items() if any(w in k for w in words)]
        self.assertTrue(shown, "A4C-2 is back: the export hides sessions without data")
        self.assertIn(shown[0], (1, [gone], [r["calendar"][5]]))

    def test_published_checksum(self):
        path = ROOT/"examples"/self.pkg[-3:]/"checks.json"
        text = json.dumps(self.r, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        want = json.loads(path.read_text())
        want = want.get("synthetic_sha256", want)
        self.assertEqual(sha256(text.encode()).hexdigest(), want[self.name])


class RehearsalBeta(Rehearsal):
    name = "beta"


# ---------------------------------------------------------------- release safeguards
SPY = """
import atexit, os, runpy, sys
seen = []
sys.addaudithook(lambda e, a: seen.append(str(a[0])) if e in ('open', 'os.listdir', 'os.scandir') else None)
atexit.register(lambda: sys.stderr.write('\\nOPENED ' + '|'.join(seen)))
sys.argv = sys.argv[1:]
runpy.run_module(sys.argv[0], run_name='__main__', alter_sys=True)
"""


class Release(Target):
    """Criteria 8 and 9. Every sealed command must stop before it looks for data.

    Never send the live checkout a `run` for an approved block: that is the real command.
    Such commands go to an isolated copy, and TEMP always points at an invented folder.
    """
    def command(self, *args, temp, cwd=ROOT):
        live = Path(cwd).resolve() == ROOT
        if live and "run" in args and set(args) & set(self.part("approvals").APPROVED):
            raise AssertionError("this would be an authorised historical run")
        env = dict(os.environ, TEMP=temp, TMP=temp)
        return subprocess.run([sys.executable, "-B", "-c", SPY, self.pkg, *args], cwd=cwd,
                              env=env, capture_output=True, text=True)

    def bait(self, temp):
        """A self-approved record and a fake vault. Neither may be touched."""
        for name in ("validation", "reserved"):
            for owner in ("Fortitude-C4B", "Fortitude-C4C"):
                folder = Path(temp)/owner/name
                folder.mkdir(parents=True)
                (folder/"release.json").write_text(json.dumps(dict(owner="Jai", target=name)))
        vault = Path(temp)/"Fortitude-P02-C1B"/"reserved"
        vault.mkdir(parents=True)
        (vault/"BAIT.csv").write_text("date,open,high,low,close,volume\n")

    def sealed(self, cwd, cases):
        """Each command ends with its code, prints nothing and touches no private location."""
        with TemporaryDirectory(prefix="A4C-invented-") as temp:
            self.bait(temp)
            before = sorted(str(p) for p in Path(temp).rglob("*"))
            for args, code in cases:
                done = self.command(*args, temp=temp, cwd=cwd)
                self.assertEqual((done.returncode, done.stdout), (code, ""), done.stderr[-300:])
                opened = done.stderr.split("OPENED ")[-1].split("|")
                self.assertTrue([p for p in opened if "approvals" in p and str(cwd) in p])
                self.assertFalse([p for p in opened if "Fortitude-" in p.replace(str(cwd), "")
                                  or p.endswith(".csv")])
            self.assertEqual(sorted(str(p) for p in Path(temp).rglob("*")), before)

    BAD = ((("run", "--block", "development"), 2), (("run",), 2),
           (("run", "--block", "reserved", "--approve", "x"), 2))

    def test_historical_commands_are_sealed_before_any_lookup(self):
        """With no approval at all, in an isolated copy."""
        with isolated(self.pkg, {}) as copy:
            self.sealed(copy, ((("run", "--block", "validation"), 3),
                               (("run", "--block", "reserved"), 3),
                               (("run", "--block", "validation", "--approve", "x"), 2), *self.BAD))

    def test_unapproved_blocks_stay_sealed_in_this_checkout(self):
        shut = [b for b in ("validation", "reserved") if b not in self.part("approvals").APPROVED]
        self.assertIn("reserved", shut)
        self.sealed(ROOT, (*((("run", "--block", b), 3) for b in shut), *self.BAD))

    def test_one_approval_opens_neither_the_other_block_nor_another_release(self):
        with isolated(self.pkg, {"validation": "1"*64}) as copy:
            self.sealed(copy, ((("run", "--block", "reserved"), 3),))
            with TemporaryDirectory(prefix="A4C-invented-") as temp:
                self.bait(temp)
                before = sorted(str(p) for p in Path(temp).rglob("*"))
                done = self.command("run", "--block", "validation", temp=temp, cwd=copy)
                self.assertEqual((done.returncode, done.stdout), (1, ""))
                self.assertNotIn(".csv", done.stderr)
                self.assertEqual(sorted(str(p) for p in Path(temp).rglob("*")), before)  # no marker

    def test_live_runs_of_an_approved_block_are_never_sent(self):
        approvals = self.part("approvals")
        with mock.patch.object(approvals, "APPROVED", {"validation": "1"*64}), \
                mock.patch.object(subprocess, "run", side_effect=RuntimeError("launched")):
            with self.assertRaisesRegex(AssertionError, "authorised historical run"):
                self.command("run", "--block", "validation", temp="unused")

    def test_registry_holds_only_the_releases_jai_approved(self):
        approved = self.part("approvals").APPROVED
        self.assertEqual(dict(approved), OWNER[self.pkg], "registry change without a recorded approval")
        self.assertNotIn("reserved", approved)
        with self.assertRaises(TypeError):
            approved["reserved"] = "0"*64
        adapter = self.part("adapter")
        self.assertEqual(adapter.preflight()["approved"], sorted(OWNER[self.pkg]))
        two = [{"validation": "1"*64, "reserved": "2"*64}] if self.wg else []  # C4C allows one
        for bad in ({"development": "1"*64}, {"validation": "1"*63}, {"validation": "G"*64}, *two):
            with self.subTest(bad), mock.patch.object(adapter, "APPROVED", bad):
                with self.assertRaises(Exception):
                    adapter.preflight()

    def test_direct_calls_are_refused(self):
        """An empty registry, then the live one for every block it does not name."""
        from c1b.custody import BoundaryError
        adapter = self.part("adapter")
        names = ("validation", "reserved", "development", "alpha", "beta", "")
        for grants in ({}, dict(adapter.APPROVED)):
            for name in set(names)-set(grants):
                with self.subTest(name, grants=sorted(grants)), TemporaryDirectory(
                        prefix="A4C-invented-") as temp, mock.patch.object(
                        adapter, "APPROVED", grants), mock.patch.dict(
                        os.environ, TEMP=temp, TMP=temp), mock.patch.object(
                        Path, "open", side_effect=AssertionError("opened a file")):
                    with self.assertRaises(BoundaryError):
                        adapter.historical(name)

    def files(self, temp, rows=None, clock=None, manifest=None):
        """One invented security, one alpha partition and an unreadable beta partition."""
        S = type(self.part("engine").development_clock()[0])
        days = [S(date(2001, 1, 1)+timedelta(days=i)) for i in range(4)]
        root, slots = Path(temp), list(days[0].slots)
        vault = root/"invented"
        good = [f"{d.day} 09:15:00+05:30,100,101,99,100,10\n" for d in days[1:3]]
        body = ("date,open,high,low,close,volume\n"+"".join(rows or good)).encode()
        for folder in ("alpha", "beta"):
            (vault/folder).mkdir(parents=True)
        (vault/"alpha"/"SIM.csv").write_bytes(body)
        (vault/"beta"/"SIM.csv").write_bytes(b"POISON")
        manifest = manifest or [["SIM", len(rows or good), sha256(body).hexdigest()]]
        clock = clock or [[d.day.isoformat(), slots, True] for d in days[1:3]]
        part = dict(name="alpha")
        for kind, value in (("manifest", manifest), ("calendar", clock)):
            raw = json.dumps(value).encode()
            (root/f"alpha.{kind}.json").write_bytes(raw)
            part[kind] = sha256(raw).hexdigest()
        panel = [self.part("inputs").Tape()]
        panel[0].advance(days[0], {}, False, False)
        bounds = {"alpha": (days[1].day, days[2].day), "beta": (days[3].day, days[3].day)}
        adapter, prefix = self.part("adapter"), tuple(days[:1])
        if self.wg:
            return lambda: adapter.load("alpha", root, vault, "0"*64, dict(parts=[part]), prefix,
                                        panel, ["SIM"], bounds, None)

        def old():
            parts = adapter.approved_parts(root, dict(parts=[part]), ["SIM"], bounds, None)
            return adapter.consume("alpha", vault, parts, bounds, prefix, panel)
        return old

    def test_a_block_opens_only_its_own_partition(self):
        with TemporaryDirectory(prefix="A4C-invented-") as temp:
            call, opened, live = self.files(temp), [], [True]
            sys.addaudithook(lambda e, a: opened.append(str(a[0])) if live and e == "open" else None)
            w, got = call()
            live.clear()
        self.assertEqual((w.lo, w.stop, sorted(got[0].bars)), (1, 3, [1, 2]))
        self.assertTrue([p for p in opened if "alpha" in p])
        self.assertFalse([p for p in opened if "beta" in p])

    def test_damaged_or_misfiled_inputs_are_refused(self):
        line = "{} 09:{}:00+05:30,100,101,99,100,10\n".format
        a, b, after = "2001-01-02", "2001-01-03", "2001-01-04"
        slots, one = list(range(111, 186)), "1"*64
        bad = {
            "row after the block": dict(rows=[line(a, 15), line(b, 15), line(after, 15)]),
            "row before the block": dict(rows=[line("2001-01-01", 15), line(b, 15)]),
            "reordered days": dict(rows=[line(b, 15), line(a, 15)]),
            "duplicate bar": dict(rows=[line(a, 15), line(a, 15), line(b, 15)]),
            "wrong digest": dict(manifest=[["SIM", 2, one]]),
            "unknown security": dict(manifest=[["SIN", 2, one]]),
            "trading day missing from the clock": dict(clock=[[a, slots, True]]),
            "clock past the block": dict(clock=[[x, slots, True] for x in (a, b, after)]),
            "clock out of order": dict(clock=[[x, slots, True] for x in (b, a)]),
            "clock repeats a day": dict(clock=[[x, slots, True] for x in (a, a, b)])}
        for name, change in bad.items():
            with self.subTest(name), TemporaryDirectory(prefix="A4C-invented-") as temp:
                call = self.files(temp, **change)
                with self.assertRaises(Exception):
                    call()
        head = b"date,open,high,low,close,volume\n"
        body = head+"".join((line(a, 15), line(b, 15))).encode()
        for n in (1, 3):                             # right bytes, wrong row count
            with TemporaryDirectory(prefix="A4C-invented-") as temp:
                call = self.files(temp, manifest=[["SIM", n, sha256(body).hexdigest()]])
                with self.assertRaises(Exception):
                    call()

    def record(self, target="alpha", **change):
        """A complete release record for this package, with chosen fields replaced."""
        adapter = self.part("adapter")
        info, invented = adapter.preflight(), target in ("alpha", "beta")
        names = dict(alpha=["alpha"], beta=["alpha", "beta"], validation=["validation"],
                     reserved=["validation", "reserved"])[target]
        inner = dict(schema="fortitude.c4b.release.v1", owner="fixture" if invented else "Jai",
                     id="invented", target=target, python=info["python"], prefix_sha256="0"*64,
                     history=["formation" if invented else "development", *names[:-1]],
                     engine_sha256=info["c4b_sha256" if self.wg else "engine_sha256"],
                     parts=[dict(name=n, manifest="1"*64, calendar="2"*64) for n in names])
        outer = dict(schema="fortitude.c4c.release.v1", engine_sha256=info["engine_sha256"])
        for k, v in change.items():
            (outer if k.startswith("outer_") else inner)[k.removeprefix("outer_")] = v
        return dict(outer, inputs=inner) if self.wg else inner

    def begin(self, record, target="alpha", pin=None):
        """Claim a release in a scratch folder. Returns the claim markers left behind."""
        adapter = self.part("adapter")
        with TemporaryDirectory(prefix="A4C-invented-") as temp:
            raw = json.dumps(record).encode()
            (Path(temp)/"release.json").write_bytes(raw)
            args = Path(temp), target, pin or sha256(raw).hexdigest(), adapter.preflight()
            try:
                adapter.begin(*args)
                once = True
            except Exception:
                once = False
            marks = len(list(Path(temp).glob("*.started")))
            if once:
                with self.assertRaises(FileExistsError):
                    adapter.begin(*args)
            return once, marks

    def test_only_an_exact_record_can_be_claimed_and_only_once(self):
        self.assertEqual(self.begin(self.record()), (True, 1))
        wrong = [dict(owner="Jai"), dict(target="beta"), dict(history=[]), dict(id="a b"),
                 dict(history=["formation", "alpha"]), dict(python="3.13.13"), dict(extra=1),
                 dict(engine_sha256="0"*64), dict(schema="x"), dict(prefix_sha256="0"), dict(parts=[]),
                 dict(parts=self.record("beta")["inputs"]["parts"] if self.wg
                      else self.record("beta")["parts"])]
        if self.wg:
            wrong += [dict(outer_engine_sha256="0"*64), dict(outer_schema="fortitude.c4b.release.v1"),
                      dict(outer_extra=1)]
        for change in wrong:                         # refused, and no one-shot marker is spent
            self.assertEqual(self.begin(self.record(**change)), (False, 0), change)
        self.assertEqual(self.begin(self.record(), pin="3"*64), (False, 0))
        for target in ("validation", "reserved"):
            self.assertEqual(self.begin(self.record(target), target), (False, 0))
        # The approval is the only thing missing above, and it admits one block and one record.
        real = self.record("validation")
        pin = sha256(json.dumps(real).encode()).hexdigest()
        with mock.patch.object(self.part("adapter"), "APPROVED", {"validation": pin}):
            self.assertEqual(self.begin(real, "validation"), (True, 1))
            self.assertEqual(self.begin(self.record("validation", id="other"), "validation"), (False, 0))
            self.assertEqual(self.begin(self.record("reserved"), "reserved"), (False, 0))

    def test_real_targets_need_the_owner_and_their_full_history(self):
        """The record check alone, on invented descriptors. No file is involved."""
        from fortitude.c4b.adapter import validate_record
        for target in ("validation", "reserved"):
            check = lambda **c: validate_record(
                self.record(target, **c)["inputs"] if self.wg else self.record(target, **c), target,
                dict(self.part("adapter").preflight(), **(
                    {"engine_sha256": self.part("adapter").C4B} if self.wg else {})))
            check()
            for change in (dict(owner="fixture"), dict(history=[]), dict(history=["development",
                           "validation", "reserved"]), dict(target="alpha"), dict(parts=[])):
                with self.assertRaises(Exception):
                    check(**change)

    def test_the_two_packages_cannot_share_an_approval(self):
        if not self.wg:
            self.skipTest("checked from C4C")
        from fortitude.c4b import adapter as old, approvals
        new = self.part("adapter")
        self.assertIsNot(self.part("approvals").APPROVED, approvals.APPROVED)
        self.assertNotEqual(old.preflight()["engine_sha256"], new.preflight()["engine_sha256"])
        inner = self.record()["inputs"]
        self.assertEqual(self.begin(inner), (False, 0))
        with TemporaryDirectory(prefix="A4C-invented-") as temp:
            raw = json.dumps(self.record()).encode()
            (Path(temp)/"release.json").write_bytes(raw)
            with self.assertRaises(Exception):
                old.begin(Path(temp), "alpha", sha256(raw).hexdigest(), old.preflight())

    def test_history_lists_only_earlier_blocks(self):
        segments = self.part("adapter").SEGMENTS
        self.assertEqual(tuple(segments["validation"]), ("validation",))
        self.assertEqual(tuple(segments["reserved"]), ("validation", "reserved"))

    def test_failures_print_no_path_or_security(self):
        with TemporaryDirectory(prefix="A4C-invented-") as temp:
            done = self.command("parity", temp=temp)         # no vault, so it must stop
            message = done.stderr.split("\nOPENED ")[0]
            self.assertEqual((done.returncode, done.stdout), (1, ""))
            self.assertNotIn("Traceback", message)
            self.assertNotIn(temp, message)

    def unpinned(self):
        """Repository modules that a run executes but the approved digest does not cover."""
        script = (
            "import json, os, sys; sys.path.insert(0, '.')\n"
            f"from importlib import import_module as m; a = m('{self.pkg}.adapter')\n"
            f"[m('{self.pkg}.'+f[:-3]) for f in os.listdir('{self.pkg.replace('.', '/')}')"
            " if f.endswith('.py') and f != '__init__.py']\n"
            "import fortitude.c3b.guarded\n"
            "root = os.path.abspath('.'); first = a.preflight()['engine_sha256']; loose = []\n"
            "files = {os.path.abspath(v.__file__) for v in list(sys.modules.values())"
            " if getattr(v, '__file__', None)}\n"
            "for f in sorted(x for x in files if x.startswith(root + os.sep)):\n"
            "    raw = open(f, 'rb').read(); open(f, 'ab').write(b'\\n# drift\\n')\n"
            "    try: same = a.preflight()['engine_sha256'] == first\n"
            "    except Exception: same = False\n"
            "    open(f, 'wb').write(raw)\n"
            "    if same: loose.append(os.path.relpath(f, root).replace(os.sep, '/'))\n"
            "print(json.dumps(loose))\n")
        with TemporaryDirectory(prefix="A4C-copy-") as temp:
            for name in ("fortitude", "c1b", "c1c", "r2", "r3a", "r3b", "r4a", "r4c", "config",
                         "examples"):
                if (ROOT/name).exists():
                    shutil.copytree(ROOT/name, Path(temp)/name,
                                    ignore=shutil.ignore_patterns("__pycache__"))
            done = subprocess.run([sys.executable, "-B", "-c", script], cwd=temp,
                                  capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr[-600:])
            return json.loads(done.stdout)

    def test_the_approved_digest_covers_every_executed_module(self):
        """Finding A4C-1. The registry itself is exempt, since it holds the digest."""
        loose = set(self.unpinned())-{self.pkg.replace(".", "/")+"/approvals.py"}
        known = {"fortitude/c3c/__main__.py", "r4c/replay.py", "fortitude/c4b/approvals.py"}
        self.assertTrue(all(f.endswith("__init__.py") or f in known for f in loose), loose)
        loose -= {"fortitude/c4b/approvals.py"}      # the other registry, exempt by design
        self.assertEqual(loose, set(), "A4C-1 is back")


# ---------------------------------------------------------------- does the suite notice?
@contextmanager
def planted(engine, name):
    """One wrong rule in C4B, in memory only."""
    W, P = engine.Window, engine.Portfolio
    init, close, freeze = P.__init__, P.close, P.freeze

    def cheap(self, w, arm, *a):
        init(self, w, arm, *a)
        self.fee *= arm != "B"

    def roomy(self, w, arm, *a):
        init(self, w, arm, *a)
        if arm == "M":
            self.slip *= 0

    def restart(self, i, panel):
        nav = close(self, i, panel)
        if self.halt is not None and not self.held:
            self.halt = None
        return nav

    def lax(self, i, panel):
        self.peak = min(self.peak, 100)
        return close(self, i, panel)

    def early(self, i, frame, choices, panel, nav):
        if i >= self.block.lo:
            freeze(self, i, frame, choices, panel, nav)
    local = property(lambda w: tuple(i for i in range(w.lo-1, w.stop) if (i-w.lo) % 5 == 4))
    change = {
        "exit may fall on the next block": (W, "owns", lambda w, t: w.lo <= t+1 and t+6 <= w.stop),
        "entry before the block": (W, "owns", lambda w, t: t+6 < w.stop and t+2 >= w.lo+2),
        "clock restarts in each block": (W, "signals", local),
        "arm B trades free": (P, "__init__", cheap),
        "arm M has no slippage": (P, "__init__", roomy),
        "halt lifts once flat": (P, "close", restart),
        "drawdown from the start, not the peak": (P, "close", lax),
        "first signal of a block ignored": (P, "freeze", early)}[name]
    with mock.patch.object(*change):
        yield


class Planted(Target):
    pkg = "fortitude.c4b"
    NAMES = ("exit may fall on the next block", "entry before the block",
             "clock restarts in each block", "arm B trades free", "arm M has no slippage",
             "halt lifts once flat", "drawdown from the start, not the peak",
             "first signal of a block ignored")

    def failing(self):
        for seed in range(24):
            for arm in ("F", "B", "M"):
                kw = dict(worlds.settings(seed), slip=5)
                try:
                    if differences(self, seed, arm, kw):
                        return True
                except Exception:
                    return True
        return False

    def test_wrong_rules_are_noticed(self):
        self.assertFalse(self.failing())
        for name in self.NAMES:
            with planted(self.part("engine"), name):
                self.assertTrue(self.failing(), name)


class PlantedWG(Target):
    """The same question for the code C4C adds."""
    pkg = "fortitude.c4c"

    def ranking(self):
        select = self.part("formation").select
        for scores in Ranking.panels(25):
            rows = [[j, 60, *v, 1.0, .02] for j, v in scores.items()]
            if tuple(select(rows, "60")["WG"]) != oracle.arms(rows, 60)["WG"]:
                return True
        return False

    def books(self):
        for seed in range(24):
            try:
                if differences(self, seed, "WG", dict(worlds.settings(seed), slip=5)):
                    return True
            except Exception:
                return True
        return False

    def export(self):
        lo, stop, tapes, frames, picks = block(1)
        w = self.window(lo, stop)
        r = self.part("report").build(w, [t.series() for t in tapes], frames,
                                      {"60": picks, "58": picks}, {})
        try:
            by = check_report(self, r, w.sessions, lo)
            for arm in self.compared:
                mine = oracle.BlockLedger(lo, stop, tapes, frames, picks, arm=arm).run()
                self.assertAlmostEqual(by[60, "09:20", 20, 0, "ATR", arm]["fees"],
                                       float(mine.fees), places=8)
        except AssertionError:
            return True
        return False

    def test_wrong_rules_are_noticed(self):
        core, report = import_module("fortitude.c4c.core"), import_module("fortitude.c4c.report")
        ledger = import_module("fortitude.c4a.ledger")
        gate, P = ledger.admitted, core.Portfolio
        init, close, contrast = P.__init__, P.close, report.contrast

        def free(b, w, arm, *a):
            init(b, w, arm, *a)
            b.fee *= arm != "WG"

        def never(b, i, panel):
            nav = close(b, i, panel)
            if b.arm == "WG":
                b.halt = None
            return nav
        swap = dict(core.LABEL, F="B", B="W0")
        plants = [(self.ranking, core, "WG", w) for w in Ranking.NEAR]+[
            (self.books, ledger, "admitted", lambda a, g: gate("M" if a == "WG" else a, g)),
            (self.books, P, "__init__", free), (self.books, P, "close", never),
            (self.export, report, "LABEL", swap),
            (self.export, report, "contrast", lambda d, a, b: contrast(d, b, a)),
            (self.export, report, "WG", (1, 1, 1, 1))]
        for probe in (self.ranking, self.books, self.export):
            self.assertFalse(probe())
        for probe, where, name, wrong in plants:
            with self.subTest(name=name, wrong=str(wrong)), mock.patch.object(where, name, wrong):
                self.assertTrue(probe())


for _tag in ("C4B", "C4C"):
    for _kind, _extra in ((Clock, {}), (Rules, {}), (Halt, {}), (Ranking, {}), (Formation, {}),
                          (Leakage, {}), (Report, {}), (Rehearsal, {}), (RehearsalBeta, {}),
                          (Release, {}), *((Books, dict(seeds=range(n, n+40)))
                                           for n in (0, 40, 80))):
        _name = _kind.__name__+(str(_extra["seeds"].start) if _extra else "")+_tag
        globals()[_name] = type(_name, (_kind,), dict(_extra, pkg="fortitude."+_tag.lower(),
                                                      __module__=__name__))


def load_tests(loader, tests, pattern):
    """Only concrete classes. The generic ones above have no target."""
    suite = unittest.TestSuite()
    for value in list(globals().values()):
        if isinstance(value, type) and issubclass(value, Target) and value.pkg:
            suite.addTests(loader.loadTestsFromTestCase(value))
    return suite


if __name__ == "__main__":
    unittest.main()
