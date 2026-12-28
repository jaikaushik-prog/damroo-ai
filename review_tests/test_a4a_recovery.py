"""A4A acceptance suite for the experimental recovery policy. Every price is invented.

Machine tests state each expected value by hand. Book tests run two separate ledgers and
the unchanged C3C engine on the same markets. Run from the repository root:
    python -B -m unittest discover -s review_tests -p "test_a4a*.py"
"""
from collections import Counter
from decimal import Decimal as D
from fractions import Fraction as Fr
from pathlib import Path
from random import Random
import types
import unittest

import a4a_books as books
import a4a_recovery
import test_a3e_execution as base

M = a4a_recovery                 # rebound by the planted-error tests
T, FLOOR = base.T, base.FLOOR
SMALL = dict(units=Fr(1, 100), limit=Fr(102), distance=Fr(4))    # plans 0.02 at half size


def small(name="a"):
    return M.Order(name, **SMALL)


def cooling(flat=Fr(92), **kw):
    """Peak 100 on step 0, trigger on step 1, confirmed flat on step 2."""
    m = M.Recovery(**kw)
    m.close(0, 100, 8)
    m.close(1, 92, 8)
    m.close(2, flat, 0)
    return m


def ready(flat=Fr(92), **kw):
    m = cooling(flat, **kw)
    for i in range(3, 23):
        m.close(i, flat, 0)
    return m


def trial(flat=Fr(92), **kw):
    m = ready(flat, **kw)
    assert list(m.admit(22, flat, [small()], {})) == ["a"]
    return m


def feed(m, *navs, holdings=1):
    for x in navs:
        m.close(m.step+1, None if x is None else base.fr(x), holdings)
    return m


class FirstTrigger(unittest.TestCase):
    def test_exact_eight_percent_fires_and_just_above_does_not(self):
        for nav, state in (("92", M.LIQUIDATING), ("92.000000000000000001", M.NORMAL)):
            self.assertEqual(self.first(nav), state)

    def first(self, nav, peak=100):
        m = M.Recovery()
        m.close(0, peak, 8)
        return m.close(1, base.fr(nav), 8)

    def test_drawdown_is_measured_from_the_confirmed_peak(self):
        self.assertEqual(self.first("110.4", 120), M.LIQUIDATING)
        self.assertEqual(self.first("110.41", 120), M.NORMAL)

    def test_a_first_fall_to_ten_percent_is_final(self):
        self.assertEqual(self.first("90.000000001"), M.LIQUIDATING)
        self.assertEqual(self.first("90"), M.STOPPING)

    def test_liquidation_loss_reaching_the_floor_forbids_the_restart(self):
        m = cooling(Fr(90))
        self.assertEqual((m.state, m.reasons), (M.HALTED, ("HARD_DRAWDOWN",)))
        for i in range(3, 60):
            m.close(i, 90, 0)
            self.assertEqual(m.admit(i, 90, [small()], {}), {})
        self.assertEqual((m.restarts, m.used), (0, 0))
        self.assertEqual(cooling(base.fr("90.01")).state, M.COOLDOWN)


class Cooldown(unittest.TestCase):
    def test_twentieth_session_after_the_flat_close_is_the_first_eligible(self):
        m = cooling()                                    # flat on step 2
        for i in range(3, 22):
            self.assertEqual(m.close(i, 92, 0), M.COOLDOWN)
            self.assertEqual(m.admit(i, 92, [small()], {}), {})
        self.assertEqual(m.close(22, 92, 0), M.READY)    # 20 sessions complete
        self.assertIn("a", m.admit(22, 92, [small()], {}))

    def test_blocked_exit_or_stale_book_holds_the_clock(self):
        m = M.Recovery()
        m.close(0, 100, 8)
        m.close(1, 92, 8)
        for i in range(2, 40):                           # one exit has no supported print
            m.close(i, None if i % 2 else 92, 1, 1)
            self.assertEqual(m.state, M.LIQUIDATING)
        m.close(40, 92, 0)
        self.assertEqual((m.state, m.flat), (M.COOLDOWN, 40))
        for i in range(41, 61):
            m.close(i, 92, 0)
        self.assertEqual((m.state, m.events[-1].step), (M.READY, 60))

    def test_an_unresolved_exit_alone_prevents_flat_status(self):
        m = M.Recovery()
        m.close(0, 100, 8)
        m.close(1, 92, 8)
        m.close(2, 92, 0, 1)
        self.assertEqual(m.state, M.LIQUIDATING)

    def test_skipped_or_repeated_sessions_are_refused(self):
        m = cooling()
        for step in (2, 4):
            with self.assertRaises(ValueError):
                m.close(step, 92, 0)


class Restart(unittest.TestCase):
    def test_the_restart_is_unused_until_an_order_is_frozen(self):
        m = ready()
        self.assertEqual(m.admit(22, 92, [], {}), {})
        huge = M.Order("b", Fr(10), Fr(102), Fr(4))      # plans 20, above the 2.0 room
        self.assertEqual(m.admit(22, 92, [huge], {}), {})
        self.assertEqual((m.state, m.restarts), (M.READY, 0))
        m.close(23, 92, 0)
        self.assertEqual(m.admit(23, 92, [small()], {})["a"].units, Fr(1, 200))
        self.assertEqual((m.state, m.restarts, m.started), (M.TRIAL, 1, 23))

    def test_admission_requires_the_confirmed_close_just_seen(self):
        m = ready()
        for step, nav in ((21, 92), (22, 91), (22, None)):
            with self.assertRaises(ValueError):
                m.admit(step, nav, [small()], {})

    def test_the_consumed_soft_trigger_stays_quiet_and_the_peak_is_kept(self):
        m = feed(trial(), "91.9", "91.8", "91.95", "91.7")
        self.assertEqual((m.state, m.peak, m.floor), (M.TRIAL, 100, 90))
        self.assertEqual(m.size, Fr(1, 2))

    def test_no_second_restart(self):
        m = feed(trial(), "89", holdings=0)
        self.assertEqual(m.state, M.HALTED)
        for _ in range(60):
            feed(m, "89", holdings=0)
            self.assertEqual(m.admit(m.step, 89, [small()], {}), {})
        self.assertEqual(m.restarts, 1)


class Allowance(unittest.TestCase):
    def test_every_negative_change_counts_and_gains_never_replenish(self):
        m = feed(trial(), "91.5", "95", "94.4", "96", "95.7")
        self.assertEqual((m.used, m.remaining), (Fr(14, 10), Fr(6, 10)))

    def test_exact_exhaustion_far_above_the_floor(self):
        m = feed(trial(), "95", "93.0000001")
        self.assertEqual(m.state, M.TRIAL)
        m = feed(trial(), "95", "93")
        self.assertEqual((m.state, m.reasons), (M.STOPPING, ("ALLOWANCE_EXHAUSTED",)))

    def test_allowance_is_two_percent_of_starting_nav(self):
        m = M.Recovery()
        m.close(0, 200, 8)
        m.close(1, 184, 8)
        for i in range(2, 23):
            m.close(i, 184, 0)
        m.admit(22, 184, [small()], {})
        self.assertEqual(feed(m, "182.01").state, M.TRIAL)
        self.assertEqual(feed(m, "182").state, M.STOPPING)

    def test_missing_marks_pause_every_test_then_charge_the_net_change_once(self):
        m = feed(trial(), None, None)
        self.assertEqual((m.state, m.used), (M.TRIAL, 0))
        feed(m, "91.4")
        self.assertEqual(m.used, Fr(6, 10))
        self.assertEqual(feed(m, "91.4").used, Fr(6, 10))

    def test_final_liquidation_losses_are_charged_and_overshoot_is_reported(self):
        m = feed(trial(), "95", "93")
        feed(m, "89.5", holdings=0)
        self.assertEqual((m.state, m.used), (M.HALTED, Fr(55, 10)))
        self.assertEqual(m.overshoot, dict(allowance=Fr(35, 10), floor=Fr(1, 2)))
        self.assertEqual(m.remaining, 0)


class Simultaneous(unittest.TestCase):
    def test_floor_and_allowance_on_one_close_are_both_recorded(self):
        m = feed(trial(), "90")
        self.assertEqual((m.state, m.reasons),
                         (M.STOPPING, ("HARD_DRAWDOWN", "ALLOWANCE_EXHAUSTED")))

    def test_floor_equality_binds_before_the_allowance(self):
        m = trial(base.fr("91.33"))
        self.assertEqual(feed(m, "90.01").state, M.TRIAL)
        feed(m, "90")
        self.assertEqual(m.reasons, ("HARD_DRAWDOWN",))
        self.assertEqual(m.remaining, base.fr("0.67"))

    def test_first_trigger_and_floor_together_never_enter_the_cooldown(self):
        m = M.Recovery()
        m.close(0, 100, 8)
        m.close(1, 85, 0)
        self.assertEqual([e.after for e in m.events], [M.STOPPING, M.HALTED])


class PeakRecovery(unittest.TestCase):
    def test_equality_restores_full_size_and_one_tick_less_does_not(self):
        m = feed(trial(), "99.999999")
        self.assertEqual((m.state, m.size), (M.TRIAL, Fr(1, 2)))
        feed(m, "100")
        self.assertEqual((m.state, m.size, m.peak), (M.RECOVERED, 1, 100))
        big = M.Order("b", Fr(1), Fr(102), Fr(4))
        self.assertEqual(m.admit(m.step, 100, [big], {})["b"].units, 1)

    def test_an_unconfirmed_close_cannot_recover(self):
        self.assertEqual(feed(trial(), "99", None).state, M.TRIAL)

    def test_the_next_soft_trigger_after_recovery_is_final(self):
        m = feed(trial(), "104", "95.7")
        self.assertEqual((m.state, m.peak), (M.RECOVERED, 104))
        feed(m, "95.68")                                 # 92% of the new peak
        self.assertEqual((m.state, m.reasons), (M.STOPPING, ("SECOND_SOFT_TRIGGER",)))
        self.assertEqual(feed(m, "95", holdings=0).state, M.HALTED)
        self.assertEqual(m.restarts, 1)


class PlannedRisk(unittest.TestCase):
    def test_room_is_the_smaller_limit(self):
        self.assertEqual(ready(base.fr("91.33")).headroom("91.33"), base.fr("1.33"))
        m = feed(trial(), "95", "94")
        self.assertEqual(m.headroom(94), 1)              # allowance binds, floor is 4 away

    def test_exact_fit_is_kept_and_a_hair_more_is_dropped(self):
        for units, ok in ((Fr(1), True), (Fr(1)+Fr(1, 10**20), False)):
            m = ready()                                  # half of 1 unit loses 4 on the stop
            o = M.Order("a", units, Fr(102), Fr(4))
            self.assertEqual("a" in m.admit(22, 92, [o], {}), ok)

    def test_whole_orders_are_dropped_in_priority_order_and_smaller_ones_may_follow(self):
        m = ready()
        orders = [M.Order(n, Fr(q, 100), Fr(102), Fr(4)) for n, q in
                  (("a", 60), ("b", 60), ("c", 30), ("d", 20))]
        self.assertEqual(list(m.admit(22, 92, orders, {})), ["a", "c"])  # 1.2 + 0.6

    def test_fees_and_slippage_are_part_of_planned_loss(self):
        # One unit at 102 with stop 98: 102*1.002 - 98*.998*.999
        got = M.entry_loss(1, Fr(102), Fr(4), Fr(2, 1000), Fr(1, 1000))
        self.assertEqual(got, base.fr("102.204")-base.fr("97.706196"))

    def test_existing_stop_risk_and_queued_exits_use_the_room_first(self):
        m = trial()
        held = {"a": M.Holding(Fr(1, 2), Fr(100), Fr(97))}               # 1.5 at risk
        o = [M.Order("b", Fr(3, 10), Fr(102), Fr(4))]                    # 0.6 at half size
        self.assertEqual(m.admit(22, 92, o, held), {})
        held = {"a": M.Holding(Fr(1, 2), Fr(100), Fr(97), True)}         # queued, no fee
        self.assertIn("b", m.admit(22, 92, o, held))

    def test_roll_bound_covers_every_reference_price_without_a_gap(self):
        g = Random(4)
        for _ in range(60):
            f, s = Fr(g.choice((20, 40)), 10000), Fr(g.choice((0, 5, 10)), 10000)
            k, m = (1-f)*(1-s), Fr(g.randint(50, 150))
            h = M.Holding(Fr(g.randint(1, 20), 10), m, m-Fr(g.randint(0, 15)))
            q, limit, dist = Fr(g.randint(1, 20), 10), m*Fr(51, 50), Fr(g.randint(1, 12))
            bound = M.roll_loss(q, h, limit, dist, f, s)
            self.assertGreaterEqual(bound, M.exit_loss(h, f, s))
            for n in range(41):
                ref = h.stop+(m*Fr(11, 10)-h.stop)*n/40
                cash, u = -h.units*m, h.units
                if u > q:
                    cash, u = cash+(u-q)*ref*k, q
                elif q > u and ref*(1+s) <= limit:
                    cash, u = cash-(q-u)*ref*(1+s)*(1+f), q
                self.assertLessEqual(-(cash+u*(ref-dist)*k), bound)

    def test_the_cap_protects_the_floor_but_cannot_protect_a_gross_loss_allowance(self):
        """A design limit, not a defect. No price gap occurs on this path."""
        m = ready()
        o = M.Order("a", Fr(96, 100), Fr(102), Fr(4))    # plans 1.92 of the 2.0 room
        self.assertIn("a", m.admit(22, 92, [o], {}))
        feed(m, "93", "90.08", holdings=0)               # up 1.00, then down to the stop
        self.assertGreater(m.lowest, m.floor)
        self.assertEqual(m.overshoot["allowance"], base.fr("0.92"))


MACHINE = (FirstTrigger, Cooldown, Restart, Allowance, Simultaneous, PeakRecovery, PlannedRisk)


class PlantedErrors(unittest.TestCase):
    """Each wrong policy must fail at least one machine test above."""
    ERRORS = {
        "cooldown one session short": ("step-self.flat >=", "step-self.flat+1 >="),
        "cooldown one session long": ("step-self.flat >=", "step-self.flat >"),
        "clock starts at the trigger": ("self.flat = step", "self.flat = self.trigger"),
        "unresolved exits ignored": ("not holdings and not unresolved", "not holdings"),
        "floor equality survives": ("if nav <= self.floor:", "if nav < self.floor:"),
        "soft equality survives": ("self.state == NORMAL and nav <=",
                                   "self.state == NORMAL and nav <"),
        "gains replenish": ("max(Fr(0), -change)", "-change"),
        "allowance scales with peak": ("self.p.allowance*self.p.start-self.used",
                                       "self.p.allowance*self.peak-self.used"),
        "peak reset at restart": ("self.started, self.restarts = step",
                                  "self.peak, self.started, self.restarts = self.last, step"),
        "soft trigger refires in trial": ("self.state == RECOVERED and nav",
                                          "self.state in (TRIAL, RECOVERED) and nav"),
        "second soft trigger ignored": ('why.append("SECOND_SOFT_TRIGGER")', "pass"),
        "recovery needs a new high": ("nav >= old_peak", "nav > old_peak"),
        "full size in trial": ("self.p.size if", "Fr(1) if"),
        "half size after recovery": ("(READY, TRIAL) else", "(READY, TRIAL, RECOVERED) else"),
        "final exit losses uncharged": ("or (self.state == STOPPING and self.from_trial)", ""),
        "risk check removed": ("if total <= room:", "if True:"),
        "carried risk ignored": ("total = sum(risk.values())-risk.get(o.name, 0)+loss",
                                 "total = loss"),
        "only the floor caps risk": ("min(self.remaining, exact(nav)-self.floor)",
                                     "exact(nav)-self.floor"),
        "only the allowance caps risk": ("min(self.remaining, exact(nav)-self.floor)",
                                         "self.remaining"),
        "restart spent without an order": ("if out and self.state == READY:",
                                           "if self.state == READY:"),
        "overshoot clipped": ("allowance=max(Fr(0), self.used", "allowance=min(Fr(0), self.used"),
        "slippage left out of risk": ("return (1-slip)*(1-fee)", "return 1-fee"),
    }

    def outcome(self, text):
        global M
        keep, M = M, types.ModuleType("a4a_recovery")
        try:
            exec(compile(text, "planted", "exec"), M.__dict__)
            result = unittest.TestResult()
            unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(c)
                               for c in MACHINE).run(result)
        finally:
            M = keep
        return result

    def test_all_are_detected(self):
        text = Path(a4a_recovery.__file__).read_text(encoding="utf8")
        control = self.outcome(text)             # the same route must pass when unmodified
        self.assertTrue(control.wasSuccessful())
        self.assertGreater(control.testsRun, 25)
        for name, (old, new) in self.ERRORS.items():
            self.assertEqual(text.count(old), 1, name)
            result = self.outcome(text.replace(old, new))
            broken = len(result.failures)+len(result.errors)
            self.assertTrue(0 < broken < control.testsRun, f"{name}: {broken}")


# ------------------------------------------------------------------ whole ledgers
class Tagged(books.AdapterBook):
    """Tag the rounding-only purchases of finding A3E-1, as in the A3E suite."""
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.dust = Counter()

    def buy(self, j, order, ref, power):
        held = self.held.get(j)
        tiny = held is not None and 0 < order.target-held.units < D("1e-30")
        before = Counter(self.c)
        power = super().buy(j, order, ref, power)
        if tiny:
            self.dust += self.c-before
        return power


NEVER = a4a_recovery.Policy(hard=Fr(99, 100), cooldown=10**6)


def pair(args, policy=a4a_recovery.Policy(), arm="F", method="ATR", when="09:20", fee=20, slip=0):
    tapes, frames, picks = args
    e = Tagged(arm, method, when, fee, slip, policy=policy)
    e.run([t.series() for t in tapes], frames, picks)
    r = books.ReviewBook(tapes, frames, picks, arm, method, when, fee, slip, digits=60,
                         policy=policy).run()
    return e, r


def market(seed):
    """Two losing cohorts, a lull, then one of several futures, with random gaps in the data."""
    g = Random(seed)
    n, horizon = g.randint(8, 12), 82
    future = g.choice(("up", "down", "noise", "crash", "jump", "jump"))
    fall = g.choice((.95, .95, .96, .94))
    tapes = []
    for j in range(n):
        t, x = base.Tape(), 100.0*g.uniform(.5, 2)
        first, scale = x, x
        for d in range(horizon):
            step = g.gauss(0, .002)
            if d in (4, 7):
                step += fall-1
            elif d > 30:
                step += dict(up=.012, down=-.008, noise=g.gauss(0, .015), crash=0, jump=0)[future]
                step -= .25*(future == "crash" and d == 33)
                step += 1.2*(future == "jump" and d in (33, 38, 43) and j < 6)
            x = round(max(1.0, x*(1+step)), 2)
            i = T+d
            slots = [base.GRID[i][k] for k in (0, 1, 2, 30, 74)] if len(base.GRID[i]) == 75 else \
                base.GRID[i][:3]
            quiet = g.random()
            if not slots:
                continue
            t.close[i] = 0 if quiet < .004 else x
            t.bars[i] = {} if quiet < .008 else {
                k: (x, round(x*(1-abs(g.gauss(0, .002))), 2)) for k in slots if g.random() > .01}
        atr = scale*g.choice((.005, .02, .02))
        t.atr = {d: round(atr, 2) if g.random() > .02 else None for d in base.DATES}
        if g.random() < .01:
            t.resets = {T+g.randint(3, 60)}
        tapes.append(t)
    if g.random() < .4:                  # one name cannot be sold when liquidation starts
        for d in range(8, 8+g.randint(1, 3)):
            tapes[g.randrange(3)].bars[T+d] = {}
    frames, picks = {}, {}
    for d in range(0, horizon-8, 5):
        gate = g.choice(("ADMIT",)*8+("DISCRETIONARY_BLOCK", "MISSING_CURRENT_MARKET"))
        frames[T+d] = {"gate": "ADMIT" if d < 10 else gate}
        order = [j for j in range(n) if tapes[j].close.get(T+d)]
        g.shuffle(order)
        picks[T+d] = {"F": tuple(order[:10])}
    return tapes, frames, picks


def settings(seed):
    return dict(method=("ATR", "EW")[seed % 7 == 0], when=("09:20", "09:25")[seed % 2],
                fee=(20, 40)[seed % 3 == 0], slip=(0, 5, 10)[seed % 5 % 3])


class Exact(unittest.TestCase):
    """Eight equal-weight names bought at 51 leave NAV = 19.84 + 80x/51 at mark x."""
    def book(self, mark, later=None):
        tapes, frames, picks = books.world([50, 51, mark]+[later or mark]*60, names=8, atr=20.0)
        return pair((tapes, frames, picks), method="EW")

    def test_eight_and_ten_percent_boundaries_from_real_trades(self):
        for mark, want in ((46.003, "NORMAL"), (46.002, "LIQUIDATING"), (44.728, "LIQUIDATING"),
                           (44.727, "STOPPING")):
            for b in self.book(mark):
                first = [e for e in b.ctl.events if e.step == T+2]
                self.assertEqual(first[0].after if first else "NORMAL", want, mark)

    def test_the_overnight_gap_before_liquidation_can_forbid_the_restart(self):
        for b in self.book(46.002, later=44.0):
            self.assertEqual((b.ctl.state, b.ctl.restarts), ("HALTED", 0))
            self.assertGreater(b.ctl.overshoot["floor"], 1)


class Paths(unittest.TestCase):
    def run_named(self, name):
        old, new = books.compare(name)
        path = [round(x, 2) for x in books.SCENARIOS[name]]
        engine, _ = pair(books.world(path, horizon=len(path)))
        self.assertIsNone(base.agree(engine, new))
        self.assertEqual(engine.ctl.events, new.ctl.events)
        return old, new

    def test_named_scenarios_agree_and_share_the_path_through_first_liquidation(self):
        for name in books.SCENARIOS:
            with self.subTest(name):
                old, new = self.run_named(name)
                end = (new.ctl.flat or new.ctl.stopped)-FLOOR+1
                self.assertEqual(old.nav[:end], new.nav[:end])
                self.assertLessEqual(new.ctl.restarts, 1)

    def test_restart_signal_and_half_size_are_as_calendar_counted(self):
        _, new = self.run_named("Falls, then climbs 1% a day")
        got = [(e.step-T, e.after) for e in new.ctl.events]
        # trigger T+7, flat T+8, twenty sessions T+28, next five-session signal T+30
        self.assertEqual(got, [(7, "LIQUIDATING"), (8, "COOLDOWN"), (28, "READY"), (30, "TRIAL")])
        i, _, _, side, _, q, _ = next(x for x in new.log if x[0] > T+8)
        nav, limit = new.nav[T+30-FLOOR], base.fr("93.84")
        self.assertEqual((i, side), (T+31, "BUY"))
        self.assertEqual(q, min(nav/10/limit, nav/200/(4+2*Fr(2, 1000)*limit))/2)

    def test_gap_through_every_stop_overshoots_and_is_reported(self):
        _, new = self.run_named("Falls, restarts, then gaps down 25%")
        self.assertEqual(new.ctl.reasons, ("HARD_DRAWDOWN", "ALLOWANCE_EXHAUSTED"))
        self.assertGreater(new.ctl.overshoot["floor"], 5)

    def test_a_worst_planned_cohort_filled_at_the_limit_stops_inside_the_floor(self):
        """Buy at the 102% limit, sell exactly at the stop. No gap, so no breach."""
        tapes, frames, picks = books.world(books.FALL+[92.0]*40, horizon=60)
        slots = sorted(tapes[0].bars[T+31])
        for t in tapes:
            t.bars[T+31] = dict(zip(slots, [(93.84, 93.84)]+[(89.84, 89.84)]*4))
            for d in range(31, 60):
                t.close[T+d] = 89.84
                if d > 31:
                    t.bars[T+d] = {k: (89.84, 89.84) for k in slots}
        for b in pair((tapes, frames, picks)):
            nav = [x[0] if isinstance(x, tuple) else x for x in
                   (b.history if hasattr(b, "history") else b.nav)][T+31-FLOOR]
            self.assertGreaterEqual(Fr(nav), b.ctl.floor)
            self.assertLess(Fr(nav)-b.ctl.floor, base.fr("0.25"))
            self.assertLess(b.ctl.used, 2)

    def test_a_stalled_trial_is_neither_recovered_nor_halted(self):
        """Documents decision RP12: too little room for one order, but no limit reached."""
        _, new = self.run_named("Falls, then keeps falling 1% a day")
        self.assertEqual((new.ctl.state, new.pos), ("TRIAL", {}))
        self.assertLess(new.ctl.headroom(new.ctl.last), Fr(1, 4))

    def test_blocked_exits_delay_the_clock_one_for_one(self):
        path = books.FALL+[92.0]*40
        restart = {}
        for blocked in (0, 1, 3):
            drop = [(8+n, None, (0,)) for n in range(blocked)]
            for b in pair(books.world(path, drop=drop)):
                self.assertEqual(b.ctl.flat, T+8+blocked)
                ready = next(e.step for e in b.ctl.events if e.after == "READY")
                self.assertEqual(ready, T+28+blocked)
                restart[blocked] = b.ctl.started
        self.assertEqual(restart, {0: T+30, 1: T+30, 3: T+35})

    def test_an_identity_break_during_liquidation_prevents_any_restart(self):
        tapes, frames, picks = books.world(books.FALL+[92.0]*40)
        tapes[0].resets = {T+8}
        for b in pair((tapes, frames, picks)):
            self.assertEqual((b.ctl.state, b.ctl.restarts), ("LIQUIDATING", 0))


class RandomBooks:
    """Mixed-in below so that shards can run side by side."""
    def test_books_agree_and_every_control_holds(self):
        seen = Counter()
        for seed in self.seeds:
            args, kw = market(seed), settings(seed)
            with self.subTest(seed=seed):
                e, r = pair(args, **kw)
                self.assertIsNone(base.agree(e, r))
                self.assertEqual(e.ctl.events, r.ctl.events)
                self.assertLess(abs(e.ctl.used-r.ctl.used), base.TOL)
                old = base.Ledger(*args, method=kw["method"], when=kw["when"], fee=kw["fee"],
                                  slip=kw["slip"], digits=60).run()
                self.controls(r, old)
                seen[r.ctl.state] += 1
                seen["restarts"] += r.ctl.restarts
                seen.update(r.ctl.reasons)
        for need in self.need:
            self.assertTrue(seen[need], (need, seen))

    def controls(self, r, old):
        c = r.ctl
        end = c.flat or c.stopped
        end = len(r.nav) if c.trigger is None and c.stopped is None else (
            None if end is None else end-FLOOR+1)
        if end:
            self.assertEqual(old.nav[:end], r.nav[:end])
        self.assertLessEqual(c.restarts, 1)
        # Rebuild the charge from the published NAV path alone.
        if c.started is not None:
            stop = next((e.step for e in c.events if e.after in ("RECOVERED", "HALTED")),
                        FLOOR+len(r.nav)-1)
            marks = [x for x in r.nav[c.started-FLOOR:stop-FLOOR+1] if x is not None]
            self.assertEqual(c.used, sum(max(Fr(0), a-b) for a, b in zip(marks, marks[1:])))
            self.assertGreaterEqual(c.started-c.flat, 20)
            self.assertFalse([x for x in r.log if c.flat < x[0] <= c.started])
        if c.stopped is not None:
            self.assertFalse([x for x in r.log if x[0] > c.stopped and x[3] == "BUY"])
        self.assertEqual(c.peak, max(x for x in r.nav if x is not None))


class RandomA(RandomBooks, unittest.TestCase):
    seeds, need = range(0, 40), ("TRIAL", "HALTED", "restarts", "HARD_DRAWDOWN")


class RandomB(RandomBooks, unittest.TestCase):
    seeds, need = range(40, 80), ("TRIAL", "HALTED", "restarts", "ALLOWANCE_EXHAUSTED")


class RandomC(RandomBooks, unittest.TestCase):
    seeds, need = range(80, 120), ("restarts", "RECOVERED")


class RandomD(RandomBooks, unittest.TestCase):
    seeds, need = range(120, 160), ("restarts", "RECOVERED")


class NeverRestart:
    """With the restart and floor switched off, both ledgers must be the originals."""
    def test_adapter_reproduces_the_unchanged_engine(self):
        for seed in self.seeds:
            (tapes, frames, picks), kw = market(seed), settings(seed)
            e, _ = pair((tapes, frames, picks), policy=NEVER, **kw)
            plain = base.make(**kw).run([t.series() for t in tapes], frames, picks)
            self.assertEqual((e.history, e.cash, e.fees, e.halt, e.peak),
                             (plain.history, plain.cash, plain.fees, plain.halt, plain.peak))
            self.assertEqual({k: v for k, v in e.c.items() if v},
                             {k: v for k, v in plain.c.items() if v})


class NeverRestartA(NeverRestart, unittest.TestCase):
    seeds = range(200, 215)


class NeverRestartB(NeverRestart, unittest.TestCase):
    seeds = range(215, 230)


class Mutation:
    def test_rewriting_everything_after_a_cut_changes_nothing_before_it(self):
        for seed in self.seeds:
            g = Random(seed)
            (tapes, frames, picks), kw = market(seed), settings(seed)
            cut = T+g.randint(5, 60)
            before = books.ReviewBook(tapes, frames, picks, digits=60, **kw).run(cut+1)
            whole, _ = pair((tapes, frames, picks), **kw)
            for t in tapes:
                for i in [i for i in t.close if i > cut]:
                    t.close[i] = round(t.close[i]*g.uniform(.3, 3), 2)
                    t.bars[i] = {k: (round(p*g.uniform(.3, 3), 2), .01)
                                 for k, (p, _) in t.bars[i].items()}
                t.atr = {i: 9.9 if i > cut else x for i, x in t.atr.items()}
                t.resets = {i for i in t.resets if i <= cut} | {cut+1+g.randint(0, 9)}
            for i in frames:
                if i > cut:
                    frames[i] = {"gate": "ADMIT"}
                    picks[i] = {"F": tuple(j for j in range(len(tapes)) if tapes[j].close.get(i))[:10]}
            after = books.ReviewBook(tapes, frames, picks, digits=60, **kw).run(cut+1)
            changed, _ = pair((tapes, frames, picks), **kw)
            self.assertEqual((before.nav, before.plan, before.log, before.ctl.__dict__),
                             (after.nav, after.plan, after.log, after.ctl.__dict__))
            n = cut-FLOOR+1
            self.assertEqual(whole.history[:n], changed.history[:n])
            self.assertEqual([x for x in whole.ctl.events if x.step <= cut],
                             [x for x in changed.ctl.events if x.step <= cut])


class MutationA(Mutation, unittest.TestCase):
    seeds = range(300, 312)


class MutationB(Mutation, unittest.TestCase):
    seeds = range(312, 324)


class Arithmetic(unittest.TestCase):
    def test_gains_needed_before_exhaustion(self):
        # From 92 to 100 while losing at most 2: gains of 10 against losses of 2.
        self.assertEqual(books.ratio_needed(92, 100), 5)
        self.assertAlmostEqual(books.sharpe_needed(5), 10.1, places=1)
        # Published C3C F: peak 100.205, last NAV 91.517569.
        self.assertAlmostEqual(books.ratio_needed(91.517569, 100.205), 5.34, places=2)


if __name__ == "__main__":
    unittest.main()
