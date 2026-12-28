"""A3E Part 1: independent checks of the C3C fractional execution engine.

System under test: fortitude/c3c/engine.py at 51b166a, driven through
Book.run / freeze / execute / close. Expected values come from two sources that
use none of its arithmetic:
  * hand-derived fixtures written from examples/c3c/PROTOCOL.md; and
  * `Ledger`, an exact-fraction replay of that protocol written for this review.
Every price is invented. No private data is read.

Run from the repository root:
    python -B -m unittest discover -s review_tests -p "test_a3e*.py" -v
"""
from array import array
from collections import Counter
from decimal import Decimal as D
from fractions import Fraction as Fr
from pathlib import Path
from random import Random
import sys
import types
import unittest

from c1c.diagnose import REVIEW, SPECIAL
from fortitude.c3c import engine
from fortitude.c3c.source import Series, TIMES
from r2.clock import DAYS
from r3b.factors import DATES, FIRST as FLOOR

OPEN = 111                       # the five-minute slot stamped 09:15, complete at 09:20
T = DATES[0]
ADMIT = {"gate": "ADMIT"}
ATR_DUST = 61.0
TOL = Fr(1, 10**24)


def session(i):
    """Five-minute stamps from the published session windows. No trades on review days."""
    day = DAYS[i]
    if day in REVIEW:
        return []
    out = []
    for span in SPECIAL.get(day, "09:15-15:30").split("|"):
        a, b = (int(x[:2])*12 + int(x[3:])//5 for x in span.split("-"))
        out += range(a, b)
    return out


GRID = [session(i) for i in range(len(DAYS))]


class Tape:
    """One invented security. bars[day][slot] = (close, low)."""
    def __init__(self, close=None, atr=None, bars=None, resets=()):
        self.close, self.atr = dict(close or {}), dict(atr or {})
        self.bars, self.resets = dict(bars or {}), set(resets)

    def series(self):
        closes = array("d", [0.0])*len(DAYS)
        for i, x in self.close.items():
            closes[i] = x
        rows = {}
        for i, slots in self.bars.items():
            if not GRID[i]:
                continue            # a review day has no trading record
            row = array("d", [0.0])*(2*(max(GRID[i][-1], OPEN + 74) - OPEN + 1))
            for k, (px, lo) in slots.items():
                row[2*(k-OPEN)], row[2*(k-OPEN)+1] = px, lo
            rows[i] = row
        return Series(bytearray(), bytearray(), closes, dict(self.atr), rows, set(self.resets))


def fr(x):
    return Fr(str(x))


class Ledger:
    """PROTOCOL.md 'Orders', as exact fractions. Written without the engine's helpers."""
    def __init__(self, tapes, frames, policies, arm="F", method="ATR", when="09:20",
                 fee=20, slip=0, digits=None):
        self.digits = digits            # None is exact. Random books keep 60 decimals.
        self.t, self.frames, self.policies = tapes, frames, policies
        self.arm, self.method = arm, method
        self.E = OPEN + (when == "09:25")
        self.c, self.s = Fr(fee, 10000), Fr(slip, 10000)
        self.cash = self.peak = Fr(100)
        self.pos, self.plan = {}, {}
        self.halt = None
        self.fees = self.slippage = self.notional = Fr(0)
        self.n, self.nav, self.log = Counter(), [], []

    def sell(self, i, k, j, q, ref, why):
        p = self.pos[j]
        px = ref*(1-self.s)
        self.cash += q*px*(1-self.c)
        self.fees += q*px*self.c
        self.slippage += q*ref*self.s
        self.notional += q*ref
        self.n[why] += 1
        self.log.append((i, k, j, "SELL", why, q, ref))
        p["q"] -= q
        if p["q"] == 0:
            del self.pos[j]

    def bar(self, i, k, j):
        return self.t[j].bars.get(i, {}).get(k)

    def watch(self, i, k):
        """A slot other than the designated one: old triggers fill, new lows only queue."""
        for j in list(self.pos):
            p, b = self.pos[j], self.bar(i, k, j)
            if p["broken"] or b is None:
                continue
            if p["due"]:
                self.sell(i, k, j, p["q"], fr(b[0]), p["due"])
                self.gone.add(j)
            elif fr(b[1]) <= p["stop"]:
                p["due"] = "stop"

    def trade(self, i):
        self.gone = set()
        for j in self.pos:
            self.pos[j]["broken"] |= i in self.t[j].resets
        for k in [k for k in GRID[i] if k < self.E]:
            self.watch(i, k)
        # The designated instant exists even when its bar is absent.
        spendable = self.cash
        for j in list(self.pos):
            p, b, o = self.pos[j], self.bar(i, self.E, j), self.plan.get(j)
            expired = i >= p["expiry"]
            if b is None or p["broken"]:
                if not p["due"] and self.halt is not None:
                    p["due"] = "halt_sale"
                elif not p["due"] and expired:
                    p["due"] = "scheduled"
                self.gone.add(j)
                continue
            ref = fr(b[0])
            if p["due"] or self.halt is not None or (expired and o is None):
                why = p["due"] or ("halt_sale" if self.halt is not None else "scheduled")
                self.sell(i, self.E, j, p["q"], ref, why)
                self.gone.add(j)
            elif fr(b[1]) <= p["stop"]:
                p["due"] = "stop"
                self.gone.add(j)
            elif o is not None:
                if p["q"] > o["q"]:
                    self.sell(i, self.E, j, p["q"]-o["q"], ref, "trim")
                p["stop"], p["expiry"] = ref-o["D"], o["expiry"]
                self.n["rolls"] += 1
        for j, o in self.plan.items():
            b = self.bar(i, self.E, j)
            if j in self.gone or b is None:
                continue
            have = self.pos[j]["q"] if j in self.pos else Fr(0)
            if o["q"] <= have:
                continue
            ref = fr(b[0])
            px, q = ref*(1+self.s), o["q"]-have
            cost = q*px*(1+self.c)
            if px > o["L"] or cost > spendable or (not have and len(self.pos) == 10):
                self.n["rejected"] += 1
                continue
            spendable -= cost
            self.cash -= cost
            self.fees += q*px*self.c
            self.slippage += q*ref*self.s
            self.notional += q*ref
            self.n["buys"] += 1
            self.log.append((i, self.E, j, "BUY", "", q, ref))
            if have:
                self.pos[j]["q"] = o["q"]
            else:
                self.pos[j] = dict(q=q, stop=px-o["D"], expiry=o["expiry"], due="",
                                   broken=False)
        self.plan = {}
        for k in [k for k in GRID[i] if k > self.E]:
            self.watch(i, k)

    def mark(self, i):
        total = self.cash
        for j, p in self.pos.items():
            x = self.t[j].close.get(i)
            if p["broken"] or not x:
                self.nav.append(None)
                return None
            total += p["q"]*fr(x)
        self.peak = max(self.peak, total)
        if self.halt is None and total <= Fr(92, 100)*self.peak:
            self.halt = i
        self.nav.append(total)
        return total

    def decide(self, i, nav):
        gate, picks = self.frames[i]["gate"], self.policies.get(i)
        if i+6 >= len(DAYS) or picks is None or nav is None or self.halt is not None:
            return
        if gate == "MISSING_CURRENT_MARKET" or (
                gate != "ADMIT" and self.arm not in ("M", "U", "O5")):
            return
        for j in picks[self.arm]:
            a = self.t[j].atr.get(i)
            if a is None or (j in self.pos and self.pos[j]["due"]):
                continue
            L = Fr(51, 50)*fr(self.t[j].close[i])
            dist = 2*fr(a)
            q = nav/10/L
            if self.method == "ATR":
                q = min(q, nav/200/(dist+2*self.c*L))
            if self.digits:
                q = Fr(round(q*10**self.digits), 10**self.digits)
            self.plan[j] = dict(q=q, L=L, D=dist, expiry=i+6)

    def run(self, stop=len(DAYS)):
        for i in range(FLOOR, stop):
            if self.pos or self.plan:
                self.trade(i)
            nav = self.mark(i)
            if i in self.frames:
                self.decide(i, nav)
        return self


def agree(book, mine):
    """None when equal, otherwise a description of the first difference."""
    for i, (row, x) in enumerate(zip(book.history, mine.nav, strict=True)):
        if (row[0] is None) != (x is None) or (x is not None and abs(Fr(row[0])-x) > TOL):
            return f"NAV {DAYS[FLOOR+i]}: engine {row[0]}, expected {x and float(x)}"
    dust = getattr(book, "dust", Counter())
    pairs = [(k, book.c[k]-dust[k], mine.n[k]) for k in
             ("buys", "scheduled", "trim", "stop", "halt_sale", "rolls")]
    pairs += [("halt", book.halt, mine.halt),
              ("rejected", book.c["over_limit"]+book.c["unfunded"]+book.c["no_slot"]
               - dust["over_limit"]-dust["unfunded"],
               mine.n["rejected"]), ("held", set(book.held), set(mine.pos))]
    for name, a, b in pairs:
        if a != b:
            return f"{name}: engine {a}, expected {b}"
    for name, a, b in (("cash", book.cash, mine.cash), ("fees", book.fees, mine.fees),
                       ("slippage", book.slippage, mine.slippage),
                       ("notional", book.notional, mine.notional)):
        if abs(Fr(a)-b) > TOL:
            return f"{name}: engine {a}, expected {float(b)}"
    for j, p in mine.pos.items():
        q = book.held[j]
        if (abs(Fr(q.units)-p["q"]) > TOL or abs(Fr(q.stop)-p["stop"]) > TOL
                or q.expiry != p["expiry"] or q.pending != p["due"]):
            return f"position {j} differs"


def make(module=engine, arm="F", method="ATR", when="09:20", fee=20, slip=0):
    """Tag the rounding-only top-ups of finding A3E-1. Never alter a trade."""
    class Tagged(module.Book):
        def __init__(self, *args):
            super().__init__(*args)
            self.dust = Counter()

        def buy(self, j, order, ref, power):
            held = self.held.get(j)
            tiny = held is not None and 0 < order.target-held.units < D("1e-30")
            before = Counter(self.c)
            power = super().buy(j, order, ref, power)
            if tiny:
                self.dust += self.c-before
            return power
    return Tagged(arm, method, when, fee, slip)


def steady(price, days, atr=None, low=None):
    """Constant close on every slot of the given days."""
    lo = price if low is None else low
    return Tape({i: price for i in days if GRID[i]}, {d: atr for d in DATES} if atr else {},
                {i: {k: (price, lo) for k in GRID[i]} for i in days if GRID[i]})


def one(tapes, picks=None, frames=None, **kw):
    """One cohort at T unless told otherwise. Returns (engine book, my ledger)."""
    frames = frames or {T: ADMIT}
    picks = picks or {T: {"F": tuple(range(len(tapes)))}}
    b = make(**kw).run([t.series() for t in tapes], frames, picks)
    return b, Ledger(tapes, frames, picks, **kw).run()


SPAN = range(T, T+14)


class Case(unittest.TestCase):
    def same(self, pair):
        self.assertIsNone(agree(*pair))
        return pair[0]

    def near(self, a, b):
        self.assertLess(abs(Fr(a)-Fr(b)), TOL)


class Clock(Case):
    def test_trading_slots_match_published_windows(self):
        self.assertEqual([list(x) for x in TIMES], GRID)
        self.assertEqual([len(GRID[i]) for i in range(T, T+8)], [75]*8)


class Sizing(Case):
    def test_risk_and_cap_branches_by_hand(self):
        # Close 50, ATR 2: L 51, D 4. 0.5/(4 + 2*.002*51) = 0.5/4.204 < 10/51.
        o = engine.size(D(100), 50, 2, D("0.002"), "ATR", T+6)
        self.near(o.target, Fr(500, 4204))
        # Close 200, ATR 3: 0.5/(6 + 0.816) > 10/204, so the 10% cap binds.
        o = engine.size(D(100), 200, 3, D("0.002"), "ATR", T+6)
        self.near(o.target, Fr(10, 204))
        # Doubling the fee shrinks only the risk branch: 0.5/(4 + 0.408).
        o = engine.size(D(100), 50, 2, D("0.004"), "ATR", T+6)
        self.near(o.target, Fr(500, 4408))
        self.near(engine.size(D(80), 50, 2, D("0.002"), "EW", T+6).target, Fr(8, 51))

    def test_worst_planned_loss_is_inside_half_a_percent_including_both_fees(self):
        for close, atr, fee in ((50, 2, 20), (50, 2, 40), (317.35, 11.4, 20), (9.95, .61, 40)):
            c = Fr(fee, 10000)
            o = engine.size(D(100), close, atr, D(fee)/10000, "ATR", T+6)
            entry, stop = Fr(o.limit), Fr(o.limit)-Fr(o.distance)
            loss = Fr(o.target)*(entry*(1+c)-stop*(1-c))
            self.assertLessEqual(loss, Fr(1, 2))
            self.assertGreater(loss, Fr(49, 100))

    def test_adverse_slippage_is_outside_the_risk_budget(self):
        """Documents the frozen formula. It is fee-inclusive and not slippage-inclusive."""
        c, s = Fr(2, 1000), Fr(1, 1000)
        o = engine.size(D(100), 50, 2, D("0.002"), "ATR", T+6)
        entry = Fr(o.limit)
        stop = entry-Fr(o.distance)
        loss = Fr(o.target)*(entry*(1+c)-stop*(1-s)*(1-c))
        self.assertGreater(loss, Fr(1, 2))
        self.assertLess(loss, Fr(51, 100))

    def test_missing_atr_leaves_the_slot_empty_for_both_methods(self):
        for method in ("ATR", "EW"):
            a, b = steady(100.0, SPAN, atr=2.0), steady(100.0, SPAN)
            b.atr = {T: None}
            book = self.same(one([a, b], method=method))
            self.assertEqual((book.c["buys"], book.c["no_atr"]), (1, 1))


class Timing(Case):
    def test_entry_at_t_plus_1_and_exit_at_t_plus_6_with_hand_nav(self):
        for when, slot in (("09:20", OPEN), ("09:25", OPEN+1)):
            for fee, slip in ((20, 0), (40, 10)):
                t = steady(100.0, SPAN, atr=2.0)
                t.bars[T+1][OPEN], t.bars[T+1][OPEN+1] = (99.0, 99.0), (101.0, 101.0)
                t.bars[T+6][OPEN], t.bars[T+6][OPEN+1] = (105.0, 105.0), (103.0, 103.0)
                b = self.same(one([t], when=when, fee=fee, slip=slip))
                buy, sale = (99, 105) if slot == OPEN else (101, 103)
                c, s = Fr(fee, 10000), Fr(slip, 10000)
                q = min(Fr(10, 102), Fr(1, 2)/(4+2*c*102))
                want = 100+q*(sale*(1-s)*(1-c)-buy*(1+s)*(1+c))
                self.near(b.history[-1][0], want)
                self.assertEqual([row[1] > 0 for row in b.history[T-FLOOR:T+7-FLOOR]],
                                 [False, True, True, True, True, True, False])

    def test_entry_bar_low_is_ignored_and_the_next_bar_is_not(self):
        for when, slot in (("09:20", OPEN), ("09:25", OPEN+1)):
            t = steady(100.0, SPAN, atr=2.0)            # stop 96
            t.bars[T+1][slot] = (100.0, 1.0)
            b = self.same(one([t], when=when))
            self.assertEqual((b.c["stop"], b.c["scheduled"]), (0, 1))
            t.bars[T+1][slot+1] = (100.0, 96.0)         # equality counts as a touch
            t.bars[T+1][slot+2] = (97.0, 97.0)
            b = self.same(one([t], when=when))
            self.assertEqual((b.c["stop"], b.c["scheduled"]), (1, 0))
            self.near(b.sold, Fr(10, 102)*97)

    def test_a_low_one_tick_above_the_stop_is_not_a_touch(self):
        t = steady(100.0, SPAN, atr=2.0, low=96.01)
        self.assertEqual(self.same(one([t])).c["touches"], 0)

    def test_earlier_0920_low_does_not_touch_a_0925_entry(self):
        t = steady(100.0, SPAN, atr=2.0)
        t.bars[T+1][OPEN] = (100.0, 5.0)
        self.assertEqual(self.same(one([t], when="09:25")).c["touches"], 0)

    def test_stop_sells_at_next_observation_across_a_gap_and_overnight(self):
        t = steady(100.0, SPAN, atr=2.0)
        last = GRID[T+2][-1]
        t.bars[T+2][last] = (95.0, 94.0)                # touched on the final bar
        t.close[T+2] = 95.0
        for k in (OPEN, OPEN+1, OPEN+2):
            del t.bars[T+3][k]
        t.bars[T+3][OPEN+3] = (80.0, 80.0)              # first later observation
        b = self.same(one([t]))
        q = Fr(10, 102)
        self.near(b.sold, q*80)                         # never 96, never 95
        self.near(b.stop_shortfall, q*16)
        self.assertEqual((b.c["stop"], b.c["stop_overruns"], b.c["loss_breaches"]), (1, 1, 1))


class Limits(Case):
    def test_slipped_buy_limit_boundary(self):
        # L = 102. At 10 bp: 101.89*1.001 = 101.99189 passes, 101.90*1.001 = 102.0019 fails.
        for ref, slip, bought in ((102.0, 0, 1), (102.01, 0, 0), (101.89, 10, 1),
                                  (101.90, 10, 0), (101.94, 5, 1), (101.95, 5, 0)):
            t = steady(100.0, SPAN, atr=2.0)
            t.bars[T+1][OPEN] = (ref, ref)
            b = self.same(one([t], slip=slip))
            self.assertEqual((ref, slip, b.c["buys"], b.c["over_limit"]),
                             (ref, slip, bought, 1-bought))

    def test_missing_entry_has_no_substitute_time(self):
        t = steady(100.0, SPAN, atr=2.0)
        del t.bars[T+1][OPEN]
        b = self.same(one([t]))
        self.assertEqual((b.c["missing_entry"], b.c["buys"]), (1, 0))
        self.assertEqual(self.same(one([t], when="09:25")).c["buys"], 1)


class Rolls(Case):
    def cohort(self, tapes, first, second, gate="ADMIT", **kw):
        frames = {T: ADMIT, T+5: {"gate": gate}}
        return one(tapes, {T: {"F": first}, T+5: {"F": second}}, frames, **kw)

    def test_roll_nets_trades_only_the_difference_and_resets_the_stop(self):
        """Price rises 25%. The 10% cap falls from 10/102 to about (100+gain)/10/127.5."""
        t = steady(100.0, SPAN, atr=2.0)
        for i in range(T+2, T+14):
            t.close[i] = 125.0
            t.bars[i] = {k: (125.0, 125.0) for k in GRID[i]}
        b = self.same(self.cohort([t], (0,), (0,)))
        self.assertEqual((b.c["buys"], b.c["trim"], b.c["rolls"], b.c["scheduled"]), (1, 1, 1, 1))
        # Reset stop = 125 - 4 = 121. A later 121 low would exit. The old stop was 96.
        t.bars[T+8][OPEN+5] = (122.0, 121.0)
        b = self.same(self.cohort([t], (0,), (0,)))
        self.assertEqual((b.c["stop"], b.c["scheduled"]), (1, 0))

    def test_failed_top_up_keeps_the_carried_balance_renews_expiry_and_stop(self):
        t = steady(100.0, SPAN, atr=4.0)                # risk branch: 0.5/(8+.408)
        t.atr[T+5] = 2.0                                # larger target next time
        t.bars[T+6][OPEN] = (103.0, 103.0)              # above 102, so the top-up is refused
        b = self.same(self.cohort([t], (0,), (0,)))
        self.assertEqual((b.c["buys"], b.c["over_limit"], b.c["rolls"]), (1, 1, 1))
        self.assertEqual((b.c["trim"], b.c["scheduled"]), (0, 1))
        self.near(b.bought, Fr(500, 8408)*100)
        # It exited at T+11, not T+6.
        self.assertTrue(b.history[T+10-FLOOR][1] > 0 and b.history[T+11-FLOOR][1] == 0)

    def test_blocked_roll_defers_a_mandatory_sale_and_cancels_the_instruction(self):
        t = steady(100.0, SPAN, atr=2.0)
        del t.bars[T+6][OPEN]
        t.bars[T+6][OPEN+1] = (101.0, 101.0)
        b = self.same(self.cohort([t], (0,), (0,)))
        self.assertEqual((b.c["scheduled"], b.c["rolls"], b.c["buys"]), (1, 0, 1))
        self.near(b.sold, Fr(10, 102)*101)

    def test_touch_on_the_roll_bar_beats_the_roll(self):
        t = steady(100.0, SPAN, atr=2.0)
        t.bars[T+6][OPEN] = (99.0, 96.0)
        t.bars[T+6][OPEN+1] = (98.0, 98.0)
        b = self.same(self.cohort([t], (0,), (0,)))
        self.assertEqual((b.c["stop"], b.c["rolls"], b.c["buys"]), (1, 0, 1))

    def test_vetoed_panel_still_releases_the_scheduled_exit(self):
        t = steady(100.0, SPAN, atr=2.0)
        b = self.same(self.cohort([t], (0,), (0,), gate="DISCRETIONARY_BLOCK"))
        self.assertEqual((b.c["scheduled"], b.c["buys"], b.c["DISCRETIONARY_BLOCK"]), (1, 1, 1))


class FindingOne(Case):
    """A3E-1 (P2). A completed trim can be followed by a phantom 1e-38 unit purchase."""
    def book(self):
        t = steady(100.0, SPAN, atr=1.0)                # 10/102 = 0.098 units
        t.atr[T+5] = ATR_DUST                           # next target is below 0.01 units
        frames, picks = {T: ADMIT, T+5: ADMIT}, {T: {"F": (0,)}, T+5: {"F": (0,)}}
        return make().run([t.series()], frames, picks)

    def test_the_phantom_purchase_moves_no_measurable_value(self):
        b = self.book()
        self.assertEqual((b.c["trim"], b.c["rolls"], b.c["buys"], b.dust["buys"]), (1, 1, 2, 1))

    @unittest.expectedFailure
    def test_regression_a_trimmed_roll_is_not_also_a_buy(self):
        b = self.book()
        self.assertEqual((b.c["trim"], b.c["buys"]), (1, 1))


class Funding(Case):
    def test_simultaneous_proceeds_cannot_fund_buys(self):
        """Ten 10% slots at 100/102 use 98.24 of cash. The new ten need 98.24 and get 1.76."""
        tapes = [steady(100.0, SPAN, atr=2.0) for _ in range(20)]
        frames = {T: ADMIT, T+5: ADMIT}
        picks = {T: {"F": tuple(range(10))}, T+5: {"F": tuple(range(10, 20))}}
        b = self.same(one(tapes, picks, frames, method="EW"))
        self.assertEqual((b.c["buys"], b.c["scheduled"], b.c["unfunded"]), (10, 10, 10))

    def test_priority_order_and_no_partial_fill(self):
        """At a 102 fill each EW slot costs 10.02, so nine fit and the tenth is refused."""
        tapes = [steady(100.0, SPAN, atr=2.0) for _ in range(10)]
        for t in tapes:
            t.bars[T+1][OPEN] = (102.0, 102.0)
        order = (7, 3, 9, 1, 0, 2, 4, 5, 6, 8)
        frames, picks = {T: ADMIT}, {T: {"F": order}}
        b = make(method="EW")
        panel = [t.series() for t in tapes]
        b.freeze(T, ADMIT, picks[T], panel, D(100))
        b.execute(T+1, panel)
        self.assertEqual((list(b.held), b.c["unfunded"]), (list(order[:9]), 1))
        self.same(one(tapes, picks, frames, method="EW"))

    def test_an_earlier_0920_sale_can_fund_0925_buys(self):
        """'Cash immediately before the instant' includes an already completed 09:20 sale."""
        tapes = [steady(100.0, SPAN, atr=2.0) for _ in range(11)]
        last = GRID[T+5][-1]
        for t in tapes[:10]:
            t.bars[T+5][last] = (100.0, 90.0)           # stopped at the close, fills at 09:20
        frames = {T: ADMIT, T+5: ADMIT}
        picks = {T: {"F": tuple(range(10))}, T+5: {"F": (10,)}}
        b = self.same(one(tapes, picks, frames, method="EW", when="09:25"))
        self.assertEqual((b.c["stop"], b.c["buys"], b.c["unfunded"]), (10, 11, 0))
        b = self.same(one(tapes, picks, frames, method="EW", when="09:20"))
        self.assertEqual((b.c["stop"], b.c["buys"], b.c["unfunded"]), (10, 10, 1))


class MissingAndIdentity(Case):
    def test_blocked_exit_waits_for_the_first_supported_close(self):
        t = steady(100.0, SPAN, atr=2.0)
        t.bars[T+6], t.close[T+6] = {}, 0
        t.bars[T+7] = {OPEN+40: (90.0, 90.0), GRID[T+7][-1]: (100.0, 100.0)}
        b = self.same(one([t]))
        self.assertEqual((b.c["scheduled"], b.c["blocked_exit_days"]), (1, 2))
        self.near(b.sold, Fr(10, 102)*90)
        self.assertEqual([DAYS[FLOOR+i] for i, r in enumerate(b.history) if r[0] is None],
                         [DAYS[T+6]])

    def test_stale_close_blocks_orders_peak_and_halt(self):
        a, z = steady(100.0, SPAN, atr=2.0), steady(100.0, SPAN, atr=2.0)
        a.close[T+5] = 0
        frames = {T: ADMIT, T+5: ADMIT}
        b = self.same(one([a, z], {T: {"F": (0,)}, T+5: {"F": (1,)}}, frames))
        self.assertEqual((b.c["stale_skip"], b.c["buys"]), (1, 1))

    def test_crash_seen_only_after_a_stale_day_halts_on_the_confirmed_close(self):
        tapes = [steady(100.0, SPAN, atr=2.0) for _ in range(10)]
        for t in tapes:
            t.bars[T+3], t.close[T+3] = {}, 0
            t.bars[T+4] = {GRID[T+4][-1]: (85.0, 85.0)}
            t.close[T+4] = 85.0
        b = self.same(one(tapes, method="EW"))
        self.assertEqual(b.halt, T+4)
        self.assertIsNone(b.history[T+3-FLOOR][0])

    def test_identity_break_freezes_the_position_without_inventing_cash(self):
        t = steady(100.0, SPAN, atr=2.0)
        t.resets.add(T+3)
        t.close[T+3] = 500.0
        t.bars[T+3] = {k: (500.0, 1.0) for k in GRID[T+3]}
        b = self.same(one([t]))
        self.assertEqual((b.c["sells"], len(b.held)), (0, 1))
        self.assertTrue(all(r[0] is None for r in b.history[T+3-FLOOR:]))


class Halt(Case):
    def fall(self, mark, fee=20):
        """Eight EW slots bought at exactly 51: 8*(10 + 0.02) spent, then one final mark."""
        tapes = []
        for _ in range(8):
            t = steady(50.0, SPAN, atr=20.0)            # wide stop, so the halt acts alone
            t.bars[T+1] = {k: (51.0, 51.0) for k in GRID[T+1]}
            t.close[T+1] = 51.0
            t.bars[T+2] = {k: (mark, mark) for k in GRID[T+2]}
            t.close[T+2] = mark
            tapes.append(t)
        return tapes

    def test_exact_eight_percent_from_real_trades(self):
        # NAV = 100 - 8*0.02 - 8*(10/51)*(51-46.002) = 92 exactly.
        b = self.same(one(self.fall(46.002), method="EW"))
        self.assertEqual(b.halt, T+2)
        self.near(b.history[T+2-FLOOR][0], 92)
        self.assertEqual(b.c["halt_sale"], 8)
        self.assertEqual(b.c["scheduled"], 0)

    def test_just_above_eight_percent_does_not_halt(self):
        b = self.same(one(self.fall(46.003), method="EW"))
        self.assertIsNone(b.halt)
        self.assertEqual(b.c["scheduled"], 8)

    def test_liquidation_is_next_session_can_lose_more_and_never_restarts(self):
        tapes = self.fall(46.0)
        for t in tapes:
            t.bars[T+3] = {k: (40.0, 40.0) for k in GRID[T+3]}
            t.close[T+3] = 40.0
        frames = {T: ADMIT, T+5: ADMIT}
        p = {"F": tuple(range(8))}
        b = self.same(one(tapes, {T: p, T+5: p}, frames, method="EW"))
        self.assertEqual((b.halt, b.c["halt_sale"], b.c["halt_skip"]), (T+2, 8, 1))
        self.assertLess(b.history[-1][0], 90)
        self.assertEqual(len({r[0] for r in b.history[T+3-FLOOR:]}), 1)

    def test_drawdown_uses_the_confirmed_peak_not_the_start(self):
        tapes = self.fall(60.0)                         # peak 100 - .16 + 8*(10/51)*9 = 113.9576
        for t in tapes:
            for i in range(T+3, T+14):
                t.close[i] = 54.0                       # NAV 104.55 = 91.74% of peak
                t.bars[i] = {k: (54.0, 54.0) for k in GRID[i]}
        self.assertEqual(self.same(one(tapes, method="EW")).halt, T+3)


def scenario(seed):
    """Random ticks, missing slots, outages, rolls, vetoes and exceptional sessions.

    One seed in four fills the whole grid. The others observe the first five, last
    three and about a tenth of the remaining slots, so gaps are common."""
    g = Random(seed)
    dense = seed % 4 == 0
    start = g.choice([d for d in DATES if any(d-3 <= x <= d+25 for x in
                      (430, 602, 672, 932, 1264, 1502))] + list(DATES[:40]))
    n, horizon = g.randint(3, 16), 32
    out = {i for i in range(start+1, start+horizon-8) if g.random() < .04}
    # A common fall on a signal close, or on the next session's first bar.
    crash = (start+5*g.randint(1, 3)+g.randint(0, 1), g.choice((0, -1)), g.uniform(.72, .97))
    tapes = []
    wild = g.choice((.0008, .002, .004))
    for _ in range(n):
        x = g.uniform(20, 900)
        t = Tape()
        for i in range(start, start+horizon):
            x = max(1, x*(1+g.gauss(0, wild*4)))
            slots = {}
            gap = g.random() < .03 and i < start+horizon-8
            for n_, k in enumerate(GRID[i]):
                if not dense and 5 <= n_ < len(GRID[i])-3 and g.random() > .1:
                    continue
                x = max(1, x*(1+g.gauss(0, wild if dense else 2*wild)))
                if i == crash[0] and k == GRID[i][crash[1]]:
                    x = max(1, x*crash[2])
                px = round(x, 2)
                if not gap and i not in out and g.random() > .02:
                    slots[k] = (px, round(px*(1-abs(g.gauss(0, wild))), 2))
            t.bars[i] = slots
            if GRID[i] and GRID[i][-1] in slots:
                t.close[i] = slots[GRID[i][-1]][0]
        t.atr = {d: None if g.random() < .05 else round(x*g.choice((.006, .015, .03, .06)), 4)
                 for d in DATES}
        tapes.append(t)
    frames, picks = {}, {}
    for d in range(start, start+horizon-10, 5):
        frames[d] = {"gate": g.choice(["ADMIT"]*7+["DISCRETIONARY_BLOCK", "INSUFFICIENT_HISTORY",
                                                 "MISSING_CURRENT_MARKET"])}
        ready = [j for j in range(n) if tapes[j].close.get(d)]
        g.shuffle(ready)
        if ready and g.random() < .95:
            picks[d] = {"F": tuple(ready[:10]), "U": tuple(ready[:10])}
    kw = dict(arm=g.choice("FU"), method=g.choice(("ATR", "EW")), when=g.choice(("09:20", "09:25")),
              fee=g.choice((20, 40)), slip=g.choice((0, 5, 10)))
    return tapes, frames, picks, kw


MECHANISMS = ("trim", "stop", "halt_sale", "scheduled", "unfunded", "over_limit",
              "missing_entry", "forced_cancel", "stale_skip", "blocked_exit_days",
              "halt_skip", "pending_skip", "stale_marks", "rolls")


class Shard:
    """Four independent seed ranges, 240 books in total. Run the classes in parallel."""
    first = 0

    def test_random_books_match_the_independent_ledger(self):
        seen = Counter()
        for seed in range(self.first, self.first+60):
            tapes, frames, picks, kw = scenario(seed)
            b = make(**kw).run([t.series() for t in tapes], frames, picks)
            m = Ledger(tapes, frames, picks, digits=60, **kw).run()
            self.assertIsNone(agree(b, m), f"seed {seed} {kw}")
            seen.update(k for k in MECHANISMS if b.c[k])
        self.assertEqual([k for k in MECHANISMS if not seen[k]], [], seen)


class DifferentialA(Shard, Case):
    pass


class DifferentialB(Shard, Case):
    first = 60


class DifferentialC(Shard, Case):
    first = 120


class DifferentialD(Shard, Case):
    first = 180


class Rewrite:
    """Rewrite everything after a cut. Nothing at or before the cut may move."""
    first = 0

    def test_future_rewrites_never_change_the_past(self):
        for seed in range(self.first, self.first+15):
            tapes, frames, picks, kw = scenario(seed)
            start = min(frames)
            for cut in (start+1, start+5, start+6, start+13):
                g = Random(seed*100+cut)
                alt = []
                for t in tapes:
                    u = Tape(t.close, t.atr, t.bars, t.resets)
                    for i in range(cut+1, start+32):
                        f = g.uniform(.5, 1.6)
                        u.bars[i] = {k: (a*f, b*f*g.uniform(.6, 1)) for k, (a, b) in
                                     t.bars[i].items() if g.random() < .8}
                        u.close[i] = t.close.get(i, 0)*f
                    u.atr = {d: a if d <= cut else 9.9 for d, a in t.atr.items()}
                    if g.random() < .3:
                        u.resets = {cut+2}
                    alt.append(u)
                live = {i: tuple(j for j, u in enumerate(alt) if u.close.get(i))[:3] for i in picks}
                f2 = {i: f if i <= cut else {"gate": "ADMIT"} for i, f in frames.items()}
                p2 = {i: p if i <= cut else {"F": live[i], "U": live[i]}
                      for i, p in picks.items()}
                a = make(**kw).run([t.series() for t in tapes], frames, picks)
                b = make(**kw).run([t.series() for t in alt], f2, p2)
                n = cut-FLOOR+1
                self.assertEqual(a.history[:n], b.history[:n], (seed, cut))
                if a.halt is not None and a.halt <= cut:
                    self.assertEqual(a.halt, b.halt)


class RewriteA(Rewrite, Case):
    pass


class RewriteB(Rewrite, Case):
    first = 15


class RewriteC(Rewrite, Case):
    first = 30


class RewriteD(Rewrite, Case):
    first = 45


class Leakage(Case):
    def test_state_and_orders_at_the_cut_are_identical(self):
        """Compare holdings, stops, cash and the frozen plan, beyond the NAV."""
        for seed in range(40):
            tapes, frames, picks, kw = scenario(seed)
            cut = min(frames)+5
            alt = [Tape({i: x if i <= cut else x*3 for i, x in t.close.items()}, t.atr,
                        {i: b if i <= cut else {} for i, b in t.bars.items()}) for t in tapes]
            states = []
            for world in (tapes, alt):
                panel, b = [t.series() for t in world], make(**kw)
                for i in range(FLOOR, cut+1):
                    if b.held or b.plan:
                        b.execute(i, panel)
                    nav = b.close(i, panel)
                    if i in frames:
                        b.freeze(i, frames[i], picks.get(i), panel, nav)
                states.append((b.cash, b.peak, b.halt, b.plan, dict(b.c),
                               {j: (p.units, p.stop, p.basis, p.expiry, p.pending)
                                for j, p in b.held.items()}))
            self.assertEqual(*states)

    def test_final_signal_would_cross_the_sealed_boundary(self):
        self.assertEqual(DAYS[-1].isoformat(), "2021-12-31")
        last = DATES[-1]
        self.assertGreaterEqual(last+6, len(DAYS))
        t = steady(100.0, range(last, len(DAYS)), atr=2.0)
        b = self.same(one([t], {last: {"F": (0,)}}, {last: ADMIT}))
        self.assertEqual((b.c["boundary"], b.c["buys"]), (1, 0))
        prior = DATES[-2]
        t = steady(100.0, range(prior, len(DAYS)), atr=2.0)
        b = self.same(one([t], {prior: {"F": (0,)}}, {prior: ADMIT}))
        self.assertEqual((b.c["buys"], b.c["scheduled"], len(b.held)), (1, 1, 0))


# (label, original text, planted error). Each must be caught by a test above.
MUTANTS = (
    ("entry-bar low", "if slot > k]", "if slot >= k]"),
    ("spend simultaneous proceeds", 'filled = self.c["buys"]',
     'filled = self.c["buys"]; power = self.cash'),
    ("limit before slippage", "if px > order.limit", "if dec(ref) > order.limit"),
    ("size without fees", "(distance + 2*fee*limit)", "distance"),
    ("stale stop after a roll", "p.stop = dec(ref)-order.distance", "pass"),
    ("expiry not renewed", "p.expiry = order.expiry", "pass"),
    ("exit one day late", "due = i >= p.expiry", "due = i > p.expiry"),
    ("peak from a stale mark", "        if stale:\n", "        if False:\n"),
    ("re-entry after a forced sale", "if j in forced or (", "if (j in self.held and j in forced) or ("),
    ("strict stop comparison", "elif dec(low) <= p.stop:", "elif dec(low) < p.stop*D9:"),
    ("halt restarts", "if self.halt is not None or nav is None:", "if nav is None:"),
    ("8% from start", "nav*100 <= self.peak*92", "nav*100 <= START*92"),
)


class Planted:
    """Negative control: the comparison has to reject known wrong engines."""
    part = 0

    def test_planted_errors_are_detected(self):
        path = Path(engine.__file__)
        text = path.read_text(encoding="utf8")
        worlds = [scenario(seed) for seed in range(60)]
        truth = [Ledger(*w[:3], digits=60, **w[3]).run() for w in worlds]
        for label, old, new in MUTANTS[self.part::3]:
            self.assertEqual(text.count(old), 1, label)
            module = types.ModuleType("fortitude.c3c.mutant")
            module.__package__ = "fortitude.c3c"
            module.D9 = D("0.99")
            sys.modules[module.__name__] = module
            try:
                exec(compile(text.replace(old, new), "mutant", "exec"), module.__dict__)
                caught = False
                for (tapes, frames, picks, kw), mine in zip(worlds, truth):
                    try:
                        b = make(module, **kw).run([t.series() for t in tapes], frames, picks)
                    except Exception:
                        caught = True       # its own accounting check fired
                        break
                    if agree(b, mine):
                        caught = True
                        break
            finally:
                del sys.modules[module.__name__]
            self.assertTrue(caught, label)


class PlantedA(Planted, unittest.TestCase):
    pass


class PlantedB(Planted, unittest.TestCase):
    part = 1


class PlantedC(Planted, unittest.TestCase):
    part = 2


if __name__ == "__main__":
    unittest.main()
