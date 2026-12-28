"""A4B acceptance suite for the revised recovery policy. Every price is invented.

Three sources check one another:
  * hand-calculated state machine tests;
  * `oracle`, which rebuilds every date and total from the recorded path without the machine;
  * two ledgers, one of them a subclass of the unchanged C3C engine.
Run from the repository root:
    python -B -m unittest discover -s review_tests -p "test_a4b*.py"
"""
from collections import Counter
from fractions import Fraction as Fr
from pathlib import Path
from random import Random
import types
import unittest

import a4a_recovery
import a4b_books as books
import a4b_recovery
import test_a3e_execution as base
import test_a4a_recovery as a4a_suite

M = a4b_recovery                 # rebound by the planted-error tests
T, FLOOR, fr = base.T, base.FLOOR, base.fr


def order(name="a", units=Fr(1, 100)):
    """Plans to lose 4 a unit, so 0.02 by default once halved."""
    return M.Order(name, units, Fr(102), Fr(4))


def held(risk, name="a", pending=False):
    """One position whose stop is `risk` NAV units below its mark."""
    return {name: M.Holding(Fr(1), Fr(100), 100-fr(risk), pending)}


def ready(flat=92, peak=100, start=100):
    """Trigger on step 1, confirmed flat on step 2, twenty complete sessions by step 22."""
    m = M.Recovery(M.Policy(start=Fr(start)))
    m.close(0, peak, 8)
    m.close(1, fr(flat), 8)
    for i in range(2, 23):
        m.close(i, fr(flat), 0)
    return m


def trial(flat=92, **kw):
    m = ready(flat, **kw)
    assert m.state == M.READY and list(m.admit(22, fr(flat), [order()], {})) == ["a"]
    return m


def feed(m, *navs, holdings=1, unresolved=0):
    for x in navs:
        m.close(m.step+1, None if x is None else fr(x), holdings, unresolved)
    return m


class Permanent(unittest.TestCase):
    """RP1 and RP7."""
    def first(self, nav, holdings=8):
        m = M.Recovery()
        m.close(0, 100, 8)
        return feed(m, nav, holdings=holdings)

    def test_first_trigger_boundaries(self):
        for nav, state in (("92.000000000000000001", M.NORMAL), ("92", M.LIQUIDATING),
                           ("90.000000000000000001", M.LIQUIDATING), ("90", M.STOPPING)):
            self.assertEqual(self.first(nav).state, state, nav)

    def test_ten_percent_reached_during_the_first_liquidation_forbids_any_restart(self):
        m = feed(self.first("92"), "90", holdings=0)
        self.assertEqual((m.state, m.reasons), (M.HALTED, ("HARD_DRAWDOWN",)))
        for _ in range(60):
            feed(m, "90", holdings=0)
            self.assertEqual(m.admit(m.step, 90, [order()], {}), {})
        self.assertEqual((m.restarts, m.restart_nav, m.used), (0, None, 0))

    def test_ten_percent_stays_active_in_trial_and_after_recovery(self):
        self.assertEqual(feed(trial("91.33"), "90.0000001").state, M.TRIAL)
        m = feed(trial("91.33"), "90")
        self.assertEqual((m.reasons, m.remaining), (("HARD_DRAWDOWN",), fr("0.67")))
        m = feed(trial(), "110", "99")
        self.assertEqual(m.reasons, ("HARD_DRAWDOWN", "SECOND_SOFT_TRIGGER"))

    def test_a_permanent_stop_stays_latched_through_any_rebound(self):
        m = feed(trial(), "89", "95", "130", None, "140")
        self.assertEqual((m.state, m.headroom(140), m.size), (M.STOPPING, 0, 0))
        self.assertEqual(m.admit(m.step, 140, [order()], held(1)), {})
        feed(m, "140", holdings=0)
        self.assertEqual((m.state, m.restarts, m.reasons),
                         (M.HALTED, 1, ("HARD_DRAWDOWN", "ALLOWANCE_EXHAUSTED")))


class Waiting(unittest.TestCase):
    """RP2 to RP6, unchanged from A4A."""
    def test_twentieth_session_after_the_flat_close_is_the_first_eligible(self):
        m = M.Recovery()
        m.close(0, 100, 8)
        m.close(1, 92, 8)
        m.close(2, 92, 0)
        for i in range(3, 22):
            self.assertEqual(m.close(i, 92, 0), M.COOLDOWN)
            self.assertEqual(m.admit(i, 92, [order()], {}), {})
        self.assertEqual(m.close(22, 92, 0), M.READY)

    def test_blocked_exits_hold_the_clock(self):
        m = M.Recovery()
        m.close(0, 100, 8)
        m.close(1, 92, 8)
        for i in range(2, 30):
            self.assertEqual(m.close(i, None if i % 2 else 92, 1, 1), M.LIQUIDATING)
        self.assertEqual(m.close(30, 92, 0, 1), M.LIQUIDATING)
        self.assertEqual((m.close(31, 92, 0), m.flat), (M.COOLDOWN, 31))

    def test_restart_nav_is_captured_only_when_an_order_is_frozen(self):
        m = ready("91.7")
        self.assertEqual(m.admit(22, fr("91.7"), [], {}), {})
        self.assertEqual(m.admit(22, fr("91.7"), [order(units=Fr(10))], {}), {})
        self.assertEqual((m.state, m.restart_nav, m.restarts), (M.READY, None, 0))
        feed(m, "91.7", holdings=0)
        self.assertEqual(m.admit(23, fr("91.7"), [order()], {})["a"].units, Fr(1, 200))
        self.assertEqual((m.state, m.started, m.restart_nav, m.restarts),
                         (M.TRIAL, 23, fr("91.7"), 1))
        feed(m, "91.6")
        m.admit(24, fr("91.6"), [order("b")], held(".1"))
        self.assertEqual((m.started, m.restart_nav), (23, fr("91.7")))   # captured once

    def test_original_peak_and_quiet_soft_trigger_in_the_trial(self):
        m = feed(trial(), "91.9", "91", "91.5")
        self.assertEqual((m.state, m.peak, m.floor, m.size), (M.TRIAL, 100, 90, Fr(1, 2)))

    def test_no_second_restart(self):
        m = feed(trial(), "89", holdings=0)
        for _ in range(60):
            feed(m, "89", holdings=0)
            self.assertEqual(m.admit(m.step, 89, [order()], {}), {})
        self.assertEqual((m.state, m.restarts), (M.HALTED, 1))


class Confirmation(unittest.TestCase):
    """The assigned correction: a missing close cannot be replaced by the last good one."""
    def test_a_resupplied_nav_is_refused_after_an_unconfirmed_close(self):
        for make in (self.fresh, trial, lambda: feed(trial(), "100")):
            m = make()
            last = m.last
            feed(m, None)
            with self.assertRaises(ValueError):
                m.admit(m.step, last, [order("b")], held(1))
            feed(m, last)
            m.admit(m.step, last, [order("b")], held(1))   # a confirmed close is accepted

    def fresh(self):
        m = M.Recovery()
        m.close(0, 100, 1)
        return m

    def test_wrong_step_nav_or_book_is_refused(self):
        for step, nav, h in ((21, 92, {}), (22, 91, {}), (22, None, {}), (22, 92, held(1))):
            with self.assertRaises(ValueError):
                ready().admit(step, nav, [order()], h)

    def test_skipped_sessions_and_unconfirmed_cash_are_refused(self):
        for step, nav in ((22, 92), (24, 92), (23, None)):
            with self.assertRaises(ValueError):
                ready().close(step, nav, 0)

    def test_missing_closes_charge_nothing_then_the_net_level(self):
        m = feed(trial(), None, None)
        self.assertEqual((m.state, m.used), (M.TRIAL, 0))
        self.assertEqual(feed(m, "91.4").used, fr("0.6"))


class NetAllowance(unittest.TestCase):
    """RP10: used = max(0, restart NAV - current NAV)."""
    def test_used_follows_the_net_level_and_never_goes_negative(self):
        m = trial()
        for nav, used in (("91.5", "0.5"), ("91", "1"), ("91.8", "0.2"), ("92", "0"),
                          ("97", "0"), ("95", "0"), ("91.25", "0.75")):
            feed(m, nav)
            self.assertEqual((m.used, m.remaining), (fr(used), 2-fr(used)), nav)
        self.assertEqual((m.max_used, m.state), (1, M.TRIAL))

    def test_gains_never_raise_the_allowance_above_its_original_amount(self):
        m = feed(trial(), "99")
        self.assertEqual((m.remaining, m.headroom(99)), (2, 2))

    def test_a_large_give_back_above_the_restart_level_is_not_a_loss(self):
        m = feed(trial(), "99", "92.5")          # A4A stopped here after 6.5 of gross loss
        self.assertEqual((m.state, m.used), (M.TRIAL, 0))

    def test_exact_exhaustion_where_the_allowance_sits_above_the_floor(self):
        # Peak 200: trigger 184, floor 180. Allowance is 2 from the starting 100, so 182.
        self.assertEqual(feed(trial(184, peak=200), "182.0000001").state, M.TRIAL)
        m = feed(trial(184, peak=200), "182")
        self.assertEqual((m.state, m.reasons), (M.STOPPING, ("ALLOWANCE_EXHAUSTED",)))

    def test_allowance_uses_starting_nav(self):
        self.assertEqual(trial(184, peak=200, start=200).remaining, 4)

    def test_floor_and_allowance_on_one_close_are_both_recorded(self):
        self.assertEqual(feed(trial(), "90").reasons, ("HARD_DRAWDOWN", "ALLOWANCE_EXHAUSTED"))


class AfterRecovery(unittest.TestCase):
    """RP5 and RP9."""
    def test_equality_restores_full_size_and_one_tick_less_does_not(self):
        m = feed(trial(), "99.999999")
        self.assertEqual((m.state, m.size), (M.TRIAL, Fr(1, 2)))
        feed(m, "100")
        self.assertEqual((m.state, m.size, m.recovered), (M.RECOVERED, 1, m.step))
        big = order("b", Fr(5))                  # plans 20, so the trial cap must be gone
        self.assertEqual(m.admit(m.step, 100, [big], held(1))["b"].units, 5)

    def test_the_allowance_is_no_longer_charged(self):
        # Restart 184 and peak 200. After recovery a fall to 180.5 is a trial loss of 3.5.
        m = feed(trial(184, peak=200), "183", "200")
        self.assertEqual((m.used, m.max_used), (0, 1))
        feed(m, "184.01")
        self.assertEqual(m.state, M.RECOVERED)
        feed(m, "181")
        self.assertEqual((m.reasons, m.used, m.max_used, m.allowance_overshoot),
                         (("SECOND_SOFT_TRIGGER",), 0, 1, 0))

    def test_the_second_soft_trigger_uses_the_new_peak_and_is_permanent(self):
        m = feed(trial(), "104", "95.69")
        self.assertEqual((m.state, m.peak), (M.RECOVERED, 104))
        feed(m, "95.68")
        self.assertEqual((m.state, m.reasons), (M.STOPPING, ("SECOND_SOFT_TRIGGER",)))
        feed(m, "95", holdings=0)
        for _ in range(40):
            feed(m, "95", holdings=0)
            self.assertEqual(m.admit(m.step, 95, [order()], {}), {})
        self.assertEqual((m.state, m.restarts), (M.HALTED, 1))


class Stalled(unittest.TestCase):
    """RP12: stop only when flat, resolved, offered eligible orders and none fits."""
    def empty(self, nav="90.1"):
        return feed(trial(), nav, holdings=0)    # room 0.1

    def test_flat_with_orders_that_cannot_fit_is_permanent(self):
        m = self.empty()
        self.assertEqual(m.admit(m.step, fr("90.1"), [order(units=Fr(1)), order("b", Fr(2))], {}), {})
        self.assertEqual((m.state, m.reasons, m.stopped, m.halted),
                         (M.HALTED, ("TRIAL_STALLED",), m.step, m.step))
        self.assertEqual((m.liquidation_loss, m.floor_overshoot, m.allowance_overshoot), (0, 0, 0))

    def test_one_fitting_order_keeps_the_trial_alive(self):
        m = self.empty()
        got = m.admit(m.step, fr("90.1"), [order(units=Fr(1)), order("b", Fr(1, 20))], {})
        self.assertEqual((list(got), m.state), (["b"], M.TRIAL))   # 0.1 exactly fills the room

    def test_no_eligible_orders_or_no_call_is_not_a_stall(self):
        m = self.empty()
        for _ in range(50):
            self.assertEqual(m.admit(m.step, fr("90.1"), [], {}), {})
            feed(m, "90.1", holdings=0)
        self.assertEqual(m.state, M.TRIAL)

    def test_open_positions_or_unresolved_exits_are_not_a_stall(self):
        big = [order("b", Fr(1))]
        m = feed(trial(), "90.1")
        m.admit(m.step, fr("90.1"), big, held("0.05"))
        self.assertEqual(m.state, M.TRIAL)
        m = feed(trial(), "90.1", holdings=0, unresolved=1)
        m.admit(m.step, fr("90.1"), big, {})
        self.assertEqual(m.state, M.TRIAL)
        feed(m, "90.1", holdings=0)
        m.admit(m.step, fr("90.1"), big, {})
        self.assertEqual(m.state, M.HALTED)

    def test_before_the_restart_nothing_fitting_only_waits(self):
        m = ready("90.1")
        self.assertEqual(m.admit(22, fr("90.1"), [order(units=Fr(1))], {}), {})
        self.assertEqual((m.state, m.restarts), (M.READY, 0))


class Overshoot(unittest.TestCase):
    def test_regression_a_rise_from_100_to_120_reports_no_overshoot(self):
        m = M.Recovery()
        m.close(0, 100, 1)
        feed(m, "120")
        self.assertEqual((m.peak, m.floor, m.floor_overshoot), (120, 108, 0))
        feed(m, "111", "130")
        self.assertEqual((m.floor_overshoot, m.state), (0, M.NORMAL))

    def test_each_close_is_compared_with_its_own_floor_and_the_largest_is_kept(self):
        m = M.Recovery()
        m.close(0, 100, 1)
        feed(m, "120", "107", None, "105.5", "107.5")
        self.assertEqual(m.floor_overshoot, fr("2.5"))
        feed(m, "150")                           # a later, higher floor changes nothing
        self.assertEqual((m.floor_overshoot, m.state), (fr("2.5"), M.STOPPING))

    def test_exact_limits_are_zero_overshoot(self):
        m = feed(trial(), "90")
        self.assertEqual((m.floor_overshoot, m.allowance_overshoot), (0, 0))

    def test_final_liquidation_loss_and_later_overshoot_are_recorded(self):
        m = feed(trial(), "90")
        self.assertIsNone(m.liquidation_loss)
        feed(m, None, "88.5", "89", holdings=1)
        feed(m, "88.75", holdings=0)
        self.assertEqual((m.stop_nav, m.final_nav, m.liquidation_loss), (90, fr("88.75"), fr("1.25")))
        self.assertEqual((m.used, m.max_used), (fr("3.25"), fr("3.5")))
        self.assertEqual((m.allowance_overshoot, m.floor_overshoot), (fr("1.5"), fr("1.5")))

    def test_gap_breach_is_loss_beyond_the_planned_stops(self):
        m = ready()
        m.admit(22, 92, [order(units=Fr(1, 2))], {})         # plans 1.00, so 91.00 at worst
        self.assertEqual(feed(m, "91").gap_breach, 0)
        self.assertEqual(feed(m, "90.7", "90.9").gap_breach, fr("0.3"))

    def test_a_partly_hidden_gap_still_explains_a_later_overshoot(self):
        # The plan was 90.00 at worst. One name gapped, yet NAV still stands above that at
        # 90.50. The other holding risks 1.5 more, so an orderly fall now ends at 89.00.
        m = ready()
        m.admit(22, 92, [order(units=Fr(1))], {})
        feed(m, "90.5")
        self.assertEqual(m.gap_breach, 0)
        m.admit(m.step, fr("90.5"), [], held("1.5"))
        feed(m, "89")
        self.assertEqual((m.floor_overshoot, m.gap_breach), (1, 1))


class PlannedRisk(unittest.TestCase):
    """RP8, unchanged except that the room now uses the net allowance."""
    def test_room_is_the_smaller_limit(self):
        self.assertEqual(trial("91.33").headroom("91.33"), fr("1.33"))
        self.assertEqual(feed(trial(184, peak=200), "183").headroom(183), 1)

    def test_exact_fit_is_kept_and_a_hair_more_is_dropped(self):
        for units, ok in ((Fr(1), True), (Fr(1)+Fr(1, 10**20), False)):
            m = ready()
            self.assertEqual("a" in m.admit(22, 92, [order(units=units)], {}), ok)

    def test_whole_orders_are_dropped_in_priority_order(self):
        orders = [order(n, Fr(q, 100)) for n, q in (("a", 60), ("b", 60), ("c", 30), ("d", 20))]
        self.assertEqual(list(ready().admit(22, 92, orders, {})), ["a", "c"])

    def test_fees_and_slippage_are_part_of_planned_loss(self):
        got = M.entry_loss(1, Fr(102), Fr(4), Fr(2, 1000), Fr(1, 1000))
        self.assertEqual(got, fr("102.204")-fr("97.706196"))

    def test_carried_stop_risk_uses_the_room_first(self):
        o = [order("b", Fr(3, 10))]                          # 0.6 at half size
        for risk, ok in (("1.4", True), ("1.5", False)):
            m = feed(trial(), "92")
            self.assertEqual("b" in m.admit(23, 92, o, held(risk)), ok)

    def test_without_a_gap_the_cap_now_protects_both_limits(self):
        """A4A problem 2 is resolved: a give-back is not charged twice."""
        m = ready()
        m.admit(22, 92, [order(units=Fr(96, 100))], {})      # plans 1.92
        feed(m, "93", "90.08", holdings=0)
        self.assertEqual((m.state, m.allowance_overshoot, m.floor_overshoot, m.gap_breach),
                         (M.TRIAL, 0, 0, 0))


MACHINE = (Permanent, Waiting, Confirmation, NetAllowance, AfterRecovery, Stalled, Overshoot,
           PlannedRisk)


class PlantedErrors(unittest.TestCase):
    """Each wrong policy must fail at least one machine test above."""
    ERRORS = {
        "cooldown one session short": ("step-self.flat >=", "step-self.flat+1 >="),
        "cooldown one session long": ("step-self.flat >=", "step-self.flat >"),
        "floor equality survives": ("if nav <= self.floor:", "if nav < self.floor:"),
        "floor ignored before the restart": ("if nav <= self.floor:",
                                             "if self.started and nav <= self.floor:"),
        "floor ignored after recovery": ("if nav <= self.floor:",
                                         "if not self.recovered and nav <= self.floor:"),
        "soft equality survives": ("self.state == NORMAL and nav <=",
                                   "self.state == NORMAL and nav <"),
        "second soft trigger ignored": ('why.append("SECOND_SOFT_TRIGGER")', "pass"),
        "soft trigger refires in trial": ("self.state == RECOVERED and nav",
                                          "self.state in (TRIAL, RECOVERED) and nav"),
        "gross loss as in A4A": ("self.used = max(ZERO, net)",
                                 "self.used += max(ZERO, self.previous-nav)"),
        "gains enlarge the allowance": ("self.used = max(ZERO, net)", "self.used = net"),
        "allowance only ratchets up": ("self.used = max(ZERO, net)",
                                       "self.used = max(self.used, net)"),
        "allowance scales with peak": ("return self.p.allowance*self.p.start",
                                       "return self.p.allowance*self.peak"),
        "loss measured from the peak": ("net = self.restart_nav-nav", "net = self.peak-nav"),
        "restart NAV moves with each order": ("        if out and self.state == READY:",
                                              "        if out: self.restart_nav = self.last\n"
                                              "        if out and self.state == READY:"),
        "still charged after recovery": ("and self.recovered is None:", ":"),
        "peak reset at restart": ("self.restarts += 1", "self.restarts += 1; self.peak = self.last"),
        "recovery needs a new high": ("nav >= old_peak", "nav > old_peak"),
        "full size in trial": ("self.p.size if", "Fr(1) if"),
        "half size after recovery": ("(READY, TRIAL) else", "(READY, TRIAL, RECOVERED) else"),
        "stop released on a rebound": ("        if self.state == STOPPING:\n",
                                       "        if self.state == STOPPING and nav > self.peak*Fr(95, 100):\n"
                                       "            self.state = RECOVERED\n"
                                       "        if self.state == STOPPING:\n"),
        "stale NAV accepted": ("or not self.confirmed ", ""),
        "unlisted holdings accepted": ("if len(held) != self.holdings:", "if False:"),
        "unresolved exits ignored": ("not holdings and not unresolved", "not holdings"),
        "stall never stops": ('self.stop("TRIAL_STALLED")', "pass"),
        "no orders counts as a stall": ("elif orders and not out", "elif not out"),
        "stall while invested": ("self.state == TRIAL and not held and", "self.state == TRIAL and"),
        "stall with an exit unresolved": ("not held and not self.unresolved", "not held"),
        "stall before the restart": ("not out and self.state == TRIAL",
                                     "not out and self.state in (READY, TRIAL)"),
        "all-time low against latest floor": (
            "self.floor_overshoot = max(self.floor_overshoot, self.floor-nav)",
            "self.low = min(getattr(self, 'low', nav), nav); "
            "self.floor_overshoot = max(ZERO, self.floor-self.low)"),
        "only the last overshoot kept": (
            "self.floor_overshoot = max(self.floor_overshoot, self.floor-nav)",
            "self.floor_overshoot = max(ZERO, self.floor-nav)"),
        "final liquidation uncharged": ("self.recovered is None:",
                                        "self.recovered is None and self.stopped is None:"),
        "gap breach not recorded": ("max(self.gap_breach, self.planned_low-nav)", "ZERO"),
        "planned low sinks below a limit": ("max(self.last-sum(risk.values()), self.floor,",
                                            "min(self.last-sum(risk.values()), self.last,"),
        "risk check removed": ("if total <= room:", "if True:"),
        "carried risk ignored": ("total = sum(risk.values())-risk.get(o.name, 0)+loss",
                                 "total = loss"),
        "only the floor caps risk": ("min(self.remaining, exact(nav)-self.floor)",
                                     "exact(nav)-self.floor"),
        "only the allowance caps risk": ("min(self.remaining, exact(nav)-self.floor)",
                                         "self.remaining"),
        "slippage left out of risk": ("return (1-slip)*(1-fee)", "return 1-fee"),
    }

    def outcome(self, text):
        global M
        keep, M = M, types.ModuleType("a4b_recovery")
        try:
            exec(compile(text, "planted", "exec"), M.__dict__)
            result = unittest.TestResult()
            unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(c)
                               for c in MACHINE).run(result)
        finally:
            M = keep
        return result

    def test_all_are_detected(self):
        text = Path(a4b_recovery.__file__).read_text(encoding="utf8")
        # Lets the A4A rule be planted. It has no effect on the unmodified policy.
        text = text.replace("        self.last = nav = exact(nav)\n",
                            "        self.previous = self.last\n        self.last = nav = exact(nav)\n")
        control = self.outcome(text)
        self.assertTrue(control.wasSuccessful(), control.failures+control.errors)
        self.assertGreater(control.testsRun, 35)
        for name, (old, new) in self.ERRORS.items():
            self.assertEqual(text.count(old), 1, name)
            result = self.outcome(text.replace(old, new))
            broken = len(result.failures)+len(result.errors)
            self.assertTrue(0 < broken < control.testsRun, f"{name}: {broken}")


class Superseded(unittest.TestCase):
    """The two A4A defects that Jai reported, reproduced on the preserved A4A file."""
    def test_a4a_reports_eight_of_overshoot_on_a_rise(self):
        m = a4a_recovery.Recovery()
        m.close(0, 100, 1)
        m.close(1, 120, 1)
        self.assertEqual(m.overshoot["floor"], 8)

    def test_a4a_admits_on_a_resupplied_nav(self):
        m = a4a_suite.trial()
        m.close(23, None, 1)
        self.assertIn("b", m.admit(23, 92, [a4a_suite.small("b")], {}))


# --------------------------------------------- independent reconstruction of the policy
def record(ctl):
    """Keep what the ledger told the machine and which orders came back."""
    ctl.trace, close, admit = [], ctl.close, ctl.admit

    def close_(step, nav, holdings, unresolved=0):
        ctl.trace.append([step, nav if nav is None else Fr(nav), holdings, unresolved, None])
        return close(step, nav, holdings, unresolved)

    def admit_(step, nav, orders, held):
        got = admit(step, nav, orders, held)
        ctl.trace[-1][4] = (orders, held, list(got))
        return got
    ctl.close, ctl.admit = close_, admit_


def settle(units, order_, h, ref, fee, slip):
    """Cash change per position if it trades at `ref` and is then sold at its new stop."""
    sell, buy = (1-slip)*(1-fee), (1+slip)*(1+fee)
    if h is None:                                    # `ref` is the slipped price here
        return units*(ref-order_.distance)*sell-units*ref*(1+fee)
    now, cash = h.units, -h.units*h.mark
    if now > units:
        cash, now = cash+(now-units)*ref*sell, units
    elif ref*(1+slip) <= order_.limit:
        cash, now = cash-(units-now)*ref*buy, units
    return cash+now*(ref-order_.distance)*sell


def fits(orders, held_, room, fee, slip):
    """Names kept, from simulated cash flows rather than the machine's loss formulas."""
    sell = (1-slip)*(1-fee)
    risk = {j: h.units*h.mark-h.units*(h.mark if h.pending else min(h.mark, h.stop))*sell
            for j, h in held_.items()}
    names = []
    for o in orders:
        h, q = held_.get(o.name), o.units/2
        if h is not None and h.pending:
            continue
        # A carried position rolls anywhere from its stop to the buy limit.
        refs = [o.limit] if h is None else [min(h.stop, h.mark), o.limit/(1+slip)]
        loss = max(-settle(q, o, h, r, fee, slip) for r in refs)
        if h is not None and q > h.units:            # the top-up may be refused at the stop
            low = refs[0]
            loss = max(loss, h.units*h.mark-h.units*(low-o.distance)*sell)
        if sum(x for j, x in risk.items() if j != o.name)+loss <= room:
            risk[o.name] = loss
            names.append(o.name)
    return names, sum(risk.values())


def oracle(trace, fee, slip):
    """Walk the phases of the written policy in order. Uses none of the machine's code."""
    out = dict.fromkeys("trigger flat started recovered stopped halted restart_nav".split())
    out.update(reasons=(), max_used=Fr(0), used=Fr(0), floor=Fr(0), allowance=Fr(0), gap=Fr(0))
    top, tops = Fr(100), []
    for _, nav, *_ in trace:                         # confirmed high-water mark at each close
        top = top if nav is None else max(top, nav)
        tops.append(top)
    out["floor"] = max([Fr(0)]+[Fr(9, 10)*p-r[1] for r, p in zip(trace, tops) if r[1] is not None])
    soft = lambda n: trace[n][1] <= Fr(92, 100)*tops[n]
    hard = lambda n: trace[n][1] <= Fr(9, 10)*tops[n]
    seen = [n for n, r in enumerate(trace) if r[1] is not None]
    clear = lambda n: trace[n][2] == trace[n][3] == 0
    step = lambda n: trace[n][0]

    def final(n, *why):
        out["stopped"], out["reasons"] = step(n), why
        end = next((k for k in seen if k >= n and clear(k)), None)
        out["halted"] = None if end is None else step(end)
        out["liquidation"] = None if end is None else max(Fr(0), trace[n][1]-trace[end][1])

    def charge(first, last, low):
        """Net-loss totals over confirmed closes in (first, last]; `low` maps close to plan."""
        base_, losses = trace[first][1], []
        for n in seen:
            if first < n <= last:
                losses.append(base_-trace[n][1])
                out["gap"] = max(out["gap"], low[n]-trace[n][1])
        out["max_used"] = max([Fr(0)]+losses)
        out["used"] = max(Fr(0), losses[-1]) if losses else Fr(0)
        out["allowance"] = max([Fr(0)]+[x-2 for x in losses])

    out["liquidation"] = None
    t = next((n for n in seen if soft(n)), None)
    if t is None:
        return out
    if hard(t):
        final(t, "HARD_DRAWDOWN")
        return out
    out["trigger"] = step(t)
    f = next((n for n in seen if n > t and (clear(n) or hard(n))), None) if not clear(t) else t
    if f is None:
        return out
    if hard(f):
        final(f, "HARD_DRAWDOWN")
        return out
    out["flat"] = step(f)
    cash = trace[f][1]
    room = lambda n, start: min(2-max(Fr(0), start-trace[n][1]), trace[n][1]-Fr(9, 10)*tops[n])
    s = None
    for n in seen:
        if n >= f+20 and trace[n][4] and trace[n][4][0]:
            names, risk = fits(*trace[n][4][:2], room(n, cash), fee, slip)
            assert names == trace[n][4][2], "restart orders"
            if names:
                s = n
                break
    if s is None:
        return out
    out["started"], out["restart_nav"] = step(s), cash
    bottom = max(cash-2, Fr(9, 10)*tops[s])
    plan, low, last = max(cash-risk, bottom), {}, len(trace)-1
    for n in range(s+1, len(trace)):
        low[n], nav = plan, trace[n][1]
        if nav is None:
            continue
        why = ("HARD_DRAWDOWN",)*hard(n)+("ALLOWANCE_EXHAUSTED",)*(cash-nav >= 2)
        if why:
            final(n, *why)
            end = next((k for k in seen if k >= n and clear(k)), last)
            charge(s, end, low | dict.fromkeys(range(n, last+1), plan))
            return out
        if nav >= tops[n-1]:
            out["recovered"] = step(n)
            charge(s, n, low)
            z = next((k for k in seen if k > n and soft(k)), None)
            if z is not None:
                final(z, *("HARD_DRAWDOWN",)*hard(z), "SECOND_SOFT_TRIGGER")
            return out
        if trace[n][4]:
            names, risk = fits(*trace[n][4][:2], room(n, cash), fee, slip)
            assert names == trace[n][4][2], f"orders at {n}"
            if trace[n][4][0] and not names and clear(n):
                final(n, "TRIAL_STALLED")
                charge(s, n, low)
                return out
            plan = max(nav-risk, bottom)
    charge(s, last, low)
    return out


def summary(c):
    return dict(trigger=c.trigger, flat=c.flat, started=c.started, recovered=c.recovered,
                stopped=c.stopped, halted=c.halted, restart_nav=c.restart_nav, reasons=c.reasons,
                max_used=c.max_used, used=c.used, floor=c.floor_overshoot,
                allowance=c.allowance_overshoot, gap=c.gap_breach, liquidation=c.liquidation_loss)


# ------------------------------------------------------------------ whole ledgers
class Tagged(a4a_suite.Tagged, books.AdapterBook):
    """The revised adapter with A4A's tag for the rounding-only purchases of A3E-1."""


NEVER = a4b_recovery.Policy(hard=Fr(99, 100), cooldown=10**6)


def engine_book(args, policy=a4b_recovery.Policy(), arm="F", method="ATR", when="09:20", fee=20,
                slip=0):
    tapes, frames, picks = args
    return Tagged(arm, method, when, fee, slip, policy=policy).run(
        [t.series() for t in tapes], frames, picks)


def pair(args, **kw):
    r = books.ReviewBook(*args, digits=60, **kw)
    record(r.ctl)
    return engine_book(args, **kw), r.run()


def market(seed):
    """A4A's random markets. Half then fall again late, after some books have recovered."""
    args = a4a_suite.market(seed)
    g = Random(-seed-1)
    if g.random() < .5:
        day, factor = T+g.randint(50, 70), g.choice((.93, .9, .8))
        for t in args[0]:
            for i in [i for i in t.close if i >= day]:
                t.close[i] = round(t.close[i]*factor, 2)
                t.bars[i] = {k: (round(p*factor, 2), round(lo*factor, 2))
                             for k, (p, lo) in t.bars[i].items()}
    return args


def rally(seed):
    """A rally lifts the peak well above 100, so the allowance can sit above the floor.

    Then a fall just past 8%, the restart, and either a slow decline or a full recovery
    followed by a second fall.
    """
    g = Random(1000+seed)
    after = g.choice(("slip", "slip", "again", "again", "noise"))
    moves = {2: g.uniform(1.1, 1.4), 3: g.uniform(1.1, 1.4), 8: g.uniform(.905, .915)}
    if after == "again":
        moves |= {33: 1.5, 38: 1.5, 43: 1.4, 57: g.uniform(.89, .915)}
    tapes = []
    for _ in range(10):
        t, x, scale = base.Tape(), 100.0, g.uniform(.5, 2)
        for d in range(82):
            step = moves.get(d, 1)*(1+g.gauss(0, .0005))
            if d > 31 and after != "again":
                step *= .99 if after == "slip" else 1+g.gauss(0, .012)
            x, i = x*step, T+d
            # Wide stops until the first trigger, then stops close enough to fit the room.
            px, shut, grid = round(x*scale, 2), g.random() < .003, base.GRID[i]
            t.atr[i] = round(px*(.1 if d < 9 or d > 45 else g.choice((.01, .02))), 2)
            if not grid:
                continue                 # a review day has no prices at all
            t.close[i] = px
            t.bars[i] = {} if shut else {k: (px, px) for k in grid[:3]+grid[30:31]+grid[-1:]
                                         if g.random() > .003}
        tapes.append(t)
    days = [T+d for d in range(0, 74, 5)]
    order_ = list(range(10))
    g.shuffle(order_)
    return tapes, {d: base.ADMIT for d in days}, {d: {"F": tuple(order_)} for d in days}


settings = a4a_suite.settings


class Paths(unittest.TestCase):
    def named(self, name):
        old, first, new = books.compare(name)
        path = [round(x, 2) for x in books.SCENARIOS[name]]
        engine = engine_book(books.world(path, horizon=len(path)))
        self.assertIsNone(base.agree(engine, new))
        self.assertEqual(engine.ctl.events, new.ctl.events)
        return old, first, new

    def test_all_policies_share_the_path_through_the_first_restart_signal(self):
        for name in books.SCENARIOS:
            with self.subTest(name):
                old, first, new = self.named(name)
                end = (new.ctl.flat or new.ctl.stopped)-FLOOR+1
                self.assertEqual(old.nav[:end], new.nav[:end])
                end = (new.ctl.started or T+50)-FLOOR+1
                self.assertEqual(first.nav[:end], new.nav[:end])

    def test_stalled_book_is_now_halted(self):
        _, first, new = self.named("Falls, then keeps falling 1% a day")
        self.assertEqual((first.ctl.state, new.ctl.state, new.ctl.reasons),
                         ("TRIAL", "HALTED", ("TRIAL_STALLED",)))
        self.assertEqual(new.halt, new.ctl.stopped)
        self.assertEqual(first.nav[-1], new.nav[-1])

    def test_recovered_book_returns_to_full_size_then_stops_for_good(self):
        _, _, new = self.named("Falls, recovers fully, then falls again")
        c = new.ctl
        self.assertEqual((c.reasons, c.state), (("SECOND_SOFT_TRIGGER",), "HALTED"))
        signal = next(i for i in new.frames if i >= c.recovered)
        half = next(x for x in new.log if x[0] == c.started+1)
        full = next(x for x in new.log if x[0] == signal+1 and x[3] == "BUY")

        def normal(nav, i):
            limit = fr(new.t[0].close[i])*Fr(51, 50)
            return min(nav/10/limit, nav/200/(4+2*Fr(2, 1000)*limit))
        q = normal(new.nav[signal-FLOOR], signal)
        held_ = sum(x[5]*(1 if x[3] == "BUY" else -1) for x in new.log
                    if x[2] == full[2] and x[0] <= signal+1)
        self.assertEqual(held_, q)
        self.assertEqual(half[5], normal(c.restart_nav, c.started)/2)
        self.assertFalse([x for x in new.log if x[0] > c.stopped and x[3] == "BUY"])

    def test_gap_scenario_reports_every_measure(self):
        _, _, new = self.named("Falls, restarts, then gaps down 25%")
        c = new.ctl
        self.assertEqual(c.reasons, ("HARD_DRAWDOWN", "ALLOWANCE_EXHAUSTED"))
        self.assertEqual(c.allowance_overshoot, c.restart_nav-2-new.nav[-1])
        self.assertEqual(c.floor_overshoot, 90-new.nav[-1])
        self.assertGreaterEqual(c.gap_breach, c.floor_overshoot)

    def quiet(self, change):
        """The stalling market with one thing changed on every signal after the restart."""
        path = [round(x, 2) for x in books.SCENARIOS["Falls, then keeps falling 1% a day"]]
        tapes, frames, picks = books.world(path, horizon=len(path))
        change(tapes, frames, picks, [d for d in frames if d > T+36])
        for b in pair((tapes, frames, picks)):
            self.assertEqual((b.ctl.state, b.ctl.stopped), ("TRIAL", None))
            self.assertLess(b.ctl.headroom(b.ctl.last), Fr(1, 4))

    def test_vetoes_missing_signals_and_missing_data_are_not_stalls(self):
        def gate(value):
            return lambda t, f, p, days: [f.__setitem__(d, {"gate": value}) for d in days]
        for value in ("DISCRETIONARY_BLOCK", "MISSING_CURRENT_MARKET", "INSUFFICIENT_HISTORY"):
            self.quiet(gate(value))
        self.quiet(lambda t, f, p, days: [p.pop(d) for d in days])               # no panel
        self.quiet(lambda t, f, p, days: [p.__setitem__(d, {"F": ()}) for d in days])
        self.quiet(lambda t, f, p, days: [x.atr.update({d: None}) for x in t for d in days])

    def test_unavailable_trading_after_the_restart_is_not_a_stall(self):
        """The restart orders never fill. The next signal trades normally."""
        path = books.FALL+[92.0]*40
        for b in pair(books.world(path, drop=[(31, None, range(10))])):
            self.assertEqual((b.ctl.state, b.ctl.started), ("TRIAL", T+30))
            self.assertEqual(b.ctl.restart_nav, b.ctl.last+b.ctl.used)

    def test_an_identity_break_prevents_any_restart(self):
        tapes, frames, picks = books.world(books.FALL+[92.0]*40)
        tapes[0].resets = {T+8}
        for b in pair((tapes, frames, picks)):
            self.assertEqual((b.ctl.state, b.ctl.restarts), ("LIQUIDATING", 0))


class RandomBooks:
    """Mixed in below so that shards can run side by side."""
    make, method = staticmethod(market), None

    def test_ledgers_engine_and_oracle_agree(self):
        seen = Counter()
        for seed in self.seeds:
            args, kw = self.make(seed), settings(seed)
            kw["method"] = self.method or kw["method"]
            with self.subTest(seed=seed):
                e, r = pair(args, **kw)
                c = r.ctl
                self.assertIsNone(base.agree(e, r))
                self.assertEqual(e.ctl.events, c.events)
                want = oracle(c.trace, c.fee, c.slip)
                self.assertEqual(summary(c), want)
                for a, b in zip(summary(e.ctl).values(), want.values(), strict=True):
                    if isinstance(b, Fr):
                        self.assertLess(abs(a-b), base.TOL)
                    else:
                        self.assertEqual(a, b)
                old = base.Ledger(*args, digits=60, **kw).run()
                end = c.flat or c.stopped
                if end or not c.trigger:
                    end = end-FLOOR+1 if end else None
                    self.assertEqual(old.nav[:end], r.nav[:end])
                self.assertLessEqual(c.restarts, 1)
                if c.started and not c.recovered:
                    self.assertGreaterEqual(c.gap_breach, max(c.floor_overshoot, c.allowance_overshoot))
                if c.stopped:
                    self.assertFalse([x for x in r.log if x[0] > c.stopped and x[3] == "BUY"])
                seen.update(c.reasons)
                seen[c.reasons] += 1
                seen.update(e.after for e in c.events)
        for need in ("TRIAL", "HARD_DRAWDOWN")+self.need:
            self.assertTrue(seen[need], (need, seen))


class RandomA(RandomBooks, unittest.TestCase):
    seeds, need = range(0, 40), ("ALLOWANCE_EXHAUSTED", "RECOVERED")


class RandomB(RandomBooks, unittest.TestCase):
    seeds, need = range(40, 80), ("RECOVERED",)


class RandomC(RandomBooks, unittest.TestCase):
    seeds, need = range(80, 120), ("RECOVERED",)


class RandomD(RandomBooks, unittest.TestCase):
    seeds, need = range(120, 160), ("RECOVERED",)


class RallyA(RandomBooks, unittest.TestCase):
    make, method, seeds = staticmethod(rally), "EW", range(0, 40)
    need = (("ALLOWANCE_EXHAUSTED",), ("SECOND_SOFT_TRIGGER",))


class RallyB(RallyA):
    seeds = range(40, 80)


class NeverRestart:
    """With the restart and floor switched off, the adapter must be the original engine."""
    def test_adapter_reproduces_the_unchanged_engine(self):
        for seed in self.seeds:
            args, kw = market(seed), settings(seed)
            e = engine_book(args, policy=NEVER, **kw)
            plain = base.make(**kw).run([t.series() for t in args[0]], *args[1:])
            self.assertEqual((e.history, e.cash, e.fees, e.halt, e.peak),
                             (plain.history, plain.cash, plain.fees, plain.halt, plain.peak))
            self.assertEqual(+e.c, +plain.c)


class NeverRestartA(NeverRestart, unittest.TestCase):
    seeds = range(200, 215)


class NeverRestartB(NeverRestart, unittest.TestCase):
    seeds = range(215, 230)


class Mutation:
    def test_rewriting_everything_after_a_cut_changes_nothing_before_it(self):
        for seed in self.seeds:
            g = Random(seed)
            (tapes, frames, picks), kw = market(seed), settings(seed)
            cut = T+g.randint(28, 65)

            def past():
                r = books.ReviewBook(tapes, frames, picks, digits=60, **kw).run(cut+1)
                e = engine_book((tapes, frames, picks), **kw)
                return (r.nav, r.plan, r.log, r.halt, vars(r.ctl), e.history[:cut-FLOOR+1],
                        [x for x in e.ctl.events if x.step <= cut])
            before = past()
            for t in tapes:
                for i in [i for i in t.close if i > cut]:
                    t.close[i] = round(t.close[i]*g.uniform(.3, 3), 2)
                    t.bars[i] = {k: (round(p*g.uniform(.3, 3), 2), .01)
                                 for k, (p, _) in t.bars[i].items()}
                t.atr = {i: 9.9 if i > cut else x for i, x in t.atr.items()}
                t.resets = {i for i in t.resets if i <= cut} | {cut+1+g.randint(0, 9)}
            for i in [i for i in frames if i > cut]:
                frames[i] = {"gate": "ADMIT"}
                picks[i] = {"F": tuple(j for j in range(len(tapes)) if tapes[j].close.get(i))[:10]}
            self.assertEqual(before, past())


class MutationA(Mutation, unittest.TestCase):
    seeds = range(300, 312)


class MutationB(Mutation, unittest.TestCase):
    seeds = range(312, 324)


if __name__ == "__main__":
    unittest.main()
