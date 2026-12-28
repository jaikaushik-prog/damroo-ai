"""A3E Parts 2 and 3: arithmetic of the published C3C aggregate, from the JSON alone.

Nothing here imports the engine or report code. `Interpretation` pins the facts
cited in A3E-verification.md, so the review fails if the aggregate is replaced.
"""
from collections import Counter
from datetime import date
import json
from math import log, prod, sqrt
from pathlib import Path
from statistics import fmean, stdev
import unittest

ROOT = Path(__file__).resolve().parents[1]
RAW = json.loads((ROOT/"examples/c3c/aggregate.json").read_text(encoding="ascii"))
REPORT = (ROOT/"Fortitude-C3C.md").read_text(encoding="utf8").replace("−", "-")
CAL, MONTHS = RAW["calendar"], RAW["months"]
KEYS = RAW["columns"][:6]
ROWS = [dict(zip(RAW["columns"], b, strict=True)) for b in RAW["books"]]
for row, rates in zip(ROWS, RAW["monthly"], strict=True):
    row["monthly"] = rates
BOOK = {tuple(b[k] for k in KEYS): b for b in ROWS}
ACTIVE = [b for b in ROWS if b["arm"] != "BH10"]
PASSIVE = [b for b in ROWS if b["arm"] == "BH10"]
PATH = {(ROWS[int(k)]["minimum"], ROWS[int(k)]["arm"]): v for k, v in RAW["primary_nav"].items()}
COHORT = {(e[0], e[1]): e[2:] for e in RAW["endpoints"]}


def get(arm, q=60, when="09:20", fee=20, slip=0, size="ATR"):
    return BOOK[q, when, fee, slip, size, arm]


def compound(rates):
    return prod(1+r for r in rates)-1


class Arithmetic(unittest.TestCase):
    def test_grid_is_the_frozen_product(self):
        cfg = json.loads((ROOT/"config/c3c.json").read_text())
        want = {(q, w, f, s, z, a) for q in cfg["minimum"] for w in cfg["execution"]
                for f in cfg["fee_bp"] for s in cfg["slippage_bp"] for z in cfg["sizing"]
                for a in cfg["arms"]+(["BH10"] if z == "EW" else [])}
        self.assertEqual((set(BOOK), len(ROWS)), (want, 552))

    def test_months_compound_to_terminal_nav_in_every_book(self):
        for b in ROWS:
            self.assertEqual((len(b["monthly"]), None in b["monthly"]), (65, False))
            self.assertAlmostEqual(compound(b["monthly"]), b["net_return"], delta=1e-7)
            self.assertAlmostEqual(b["end_nav"]/100-1, b["net_return"], delta=6e-10)
            self.assertEqual((b["target_months"], b["measured_months"]),
                             (sum(r >= .01 for r in b["monthly"]), 65))
            self.assertAlmostEqual(b["target_rate"], b["target_months"]/65, delta=1e-9)

    def test_cagr_uses_elapsed_calendar_time(self):
        years = (date.fromisoformat(CAL[-1])-date.fromisoformat(CAL[0])).days/365.25
        for b in ROWS:
            self.assertAlmostEqual(b["cagr"], (b["end_nav"]/100)**(1/years)-1, delta=2e-9)

    def test_daily_paths_reproduce_every_path_metric_and_month(self):
        self.assertEqual(set(PATH), {(q, a) for q in (60, 58) for a in "MBFU"})
        for (q, arm), nav in PATH.items():
            b = get(arm, q)
            self.assertEqual((len(nav), nav[0], nav[-1]), (1338, 100, b["end_nav"]))
            peak, worst, halt = 100, 0, None
            for d, v in zip(CAL, nav):
                if v is None:
                    continue
                peak = max(peak, v)
                worst = min(worst, v/peak-1)
                halt = halt or (d if v <= .92*peak else None)
            daily = [w/v-1 for v, w in zip(nav, nav[1:]) if v and w]
            self.assertEqual((halt, len(daily), nav.count(None)),
                             (b["halt"], b["daily_pairs"], b["stale_days"]))
            self.assertAlmostEqual(worst, b["max_drawdown"], delta=2e-9)
            self.assertAlmostEqual(stdev(daily)*sqrt(252), b["volatility"], delta=2e-8)
            self.assertAlmostEqual(fmean(daily)/stdev(daily)*sqrt(252), b["sharpe"], delta=2e-6)
            last = 100
            for m, r in zip(MONTHS, b["monthly"], strict=True):
                end = [v for d, v in zip(CAL, nav) if d[:7] == m][-1]
                self.assertAlmostEqual(end/last-1, r, delta=2e-9)
                last = end

    def test_volatility_and_sharpe_imply_the_terminal_nav_without_a_daily_path(self):
        """sum log(1+r) = n(mean - var/2) to second order. Stale gaps add a little error."""
        for b in ROWS:
            mean, var = b["sharpe"]*b["volatility"]/252, b["volatility"]**2/252
            implied = b["daily_pairs"]*(mean-var/2)
            self.assertLess(abs(implied-log(b["end_nav"]/100)), .035, b["arm"])

    def test_fees_and_slippage_follow_from_turnover_and_cash(self):
        """For a flat book, sales minus purchases = end - 100 + fees + slippage."""
        for b in ACTIVE:
            c, s, gross = b["fee_bp"]/1e4, b["slippage_bp"]/1e4, 100*b["turnover"]
            self.assertEqual((b["end_positions"], b["unresolved"], b["broken"]), (0, 0, 0))
            self.assertEqual(b["end_cash"], b["end_nav"])
            self.assertAlmostEqual(b["slippage"], gross*s, delta=2e-7)
            bought_less_sold = 100-b["end_nav"]-b["fees"]-b["slippage"]
            self.assertAlmostEqual(b["fees"], c*(gross+s*bought_less_sold), delta=2e-8)
        for b in PASSIVE:                               # purchases only
            c, s = b["fee_bp"]/1e4, b["slippage_bp"]/1e4
            self.assertAlmostEqual(b["fees"], 100*b["turnover"]*(1+s)*c, delta=2e-7)
            self.assertAlmostEqual(b["end_cash"], 100-100*b["turnover"]*(1+s)*(1+c), delta=3e-7)


class Conservation(unittest.TestCase):
    """Count identities that the production tests do not check."""
    def test_every_order_has_exactly_one_outcome(self):
        """This also shows that finding A3E-1 never occurred in the published books."""
        for b in ACTIVE:
            orders = b["selected"]-b["no_atr"]-b["pending_skip"]
            self.assertEqual(orders, sum(b[k] for k in (
                "buys", "trim", "over_limit", "no_slot", "unfunded", "missing_entry",
                "forced_cancel")))

    def test_position_lifecycle(self):
        for b in ACTIVE:
            closed = b["scheduled"]+b["stop"]+b["halt_sale"]
            self.assertEqual((b["sells"], b["touches"]), (closed+b["trim"], b["stop"]))
            failed = b["rolls"]-b["trim"]-(b["buys"]-closed)      # rolls without a trade
            self.assertTrue(0 <= failed <= b["over_limit"]+b["unfunded"])
            self.assertAlmostEqual(b["wins"]/b["sells"], b["sell_win_rate"], delta=1e-9)

    def test_admitted_panels_are_ordered_skipped_or_wholly_without_atr(self):
        for b in ACTIVE:
            c = RAW["audit"]["coverage"][str(b["minimum"])]
            self.assertEqual(sum(c["gates"].values()), c["in_bounds"])
            free = b["arm"] in ("M", "U", "O5")
            due = (c["in_bounds"]-c["gates"]["MISSING_CURRENT_MARKET"] if free
                   else c["gates"]["ADMIT"])
            rest = due-b["ordered_cohorts"]-b["halt_skip"]-b["stale_skip"]
            self.assertTrue(0 <= 10*rest <= b["no_atr"])

    def test_halts_match_drawdowns_and_books_go_to_cash(self):
        for b in ACTIVE:
            self.assertEqual(b["halt"] is None, b["max_drawdown"] > -.08)
            if b["halt"]:
                self.assertFalse(any(b["monthly"][MONTHS.index(b["halt"][:7])+1:]))
        self.assertEqual({b["halt"] for b in PASSIVE}, {None})

    def test_gated_pairs_and_differences(self):
        drop = ("arm",)
        for row in RAW["differences"]:
            k = tuple(row[:5])
            for a, b in (("F", "R"), ("U", "O5")):
                self.assertEqual({q: v for q, v in BOOK[k+(a,)].items() if q not in drop},
                                 {q: v for q, v in BOOK[k+(b,)].items() if q not in drop})
            for name, pp in zip(RAW["comparison_columns"][5:], row[5:], strict=True):
                other = BOOK[k+(name[2:-3],)]
                self.assertAlmostEqual(BOOK[k+("F",)]["end_nav"]-other["end_nav"], pp, delta=1.1e-7)

    def test_stale_days_bound_the_daily_pairs(self):
        for b in ROWS:
            self.assertTrue(1337-2*b["stale_days"] <= b["daily_pairs"] <= 1337-b["stale_days"])


class Document(unittest.TestCase):
    """Every number in the report's result tables, and the main sentences."""
    def table(self, header):
        lines = REPORT[REPORT.index(header):].splitlines()[2:]
        out = []
        for line in lines:
            if not line.startswith("|"):
                break
            out.append([c.strip() for c in line.strip("|").split("|")])
        return out

    def shown(self, text, value):
        text = text.replace("%", "")
        places = len(text.partition(".")[2])
        self.assertLessEqual(abs(float(text)-value), .5*10**-places+1e-9, (text, value))

    def test_primary_table(self):
        rows = self.table("| Arm | End NAV")
        self.assertEqual(len(rows), 11)
        for arm, *cells, halt in rows:
            b = get(arm)
            self.assertEqual(halt, str(b["halt"]))
            values = (b["end_nav"], 100*b["net_return"], 100*b["cagr"], 100*b["volatility"],
                      b["sharpe"], 100*b["max_drawdown"], 100*b["mean_exposure"])
            for t, v in zip(cells, values, strict=True):
                self.shown(t, v)

    def test_timing_and_fee_table_uses_percentage_points(self):
        rows = self.table("| Minimum | Time IST | Fee bp")
        self.assertEqual(len(rows), 8)
        for q, when, fee, net, *gaps, halt in rows:
            k = dict(q=int(q[:2]), when=when, fee=int(fee))
            f = get("F", **k)
            self.shown(net, 100*f["net_return"])
            self.assertEqual(halt, f["halt"])
            for t, arm in zip(gaps, "BMU", strict=True):
                self.shown(t, 100*(f["net_return"]-get(arm, **k)["net_return"]))

    def test_monthly_table_and_all_omitted_months_are_zero(self):
        columns = ("01", "04", "06", "07", "08", "09", "10", "11", "12")
        rates, listed = dict(zip(MONTHS, get("F")["monthly"])), set()
        for year, *cells in self.table("| Year | Jan"):
            for m, t in zip(columns, cells, strict=True):
                if t != "—":
                    self.shown(t, 100*rates[f"{year}-{m}"])
                    listed.add(f"{year}-{m}")
        self.assertFalse(any(r for m, r in rates.items() if m not in listed))

    def test_cohort_table(self):
        for q, *cells in self.table("| Minimum | F coverage"):
            for arm, cover, mean in zip("FBMU", cells[::2], cells[1::2], strict=True):
                e = COHORT[int(q[:2]), arm]
                self.assertEqual(cover, f"{e[1]}/{e[0]}")
                self.shown(mean, 100*e[4])

    def test_sentences(self):
        f = get("F")
        self.assertEqual(sum(b["halt"] is not None for b in ACTIVE), 514)
        self.assertEqual(sum(b["stale_days"] > 0 for b in ACTIVE), 294)
        self.assertTrue(all(b["net_return"] < 0 and b["halt"] for b in ACTIVE if b["arm"] == "F"))
        self.assertEqual([f[k] for k in (
            "halt_skip", "ordered_cohorts", "invested_cohorts", "rolls", "missing_entry",
            "over_limit", "unfunded", "blocked_exit_days", "buys", "sells", "scheduled", "trim",
            "stop", "halt_sale", "wins", "loss_breaches", "stop_overruns", "stale_marks",
            "missing_held_bars", "daily_pairs", "target_months")],
            [65, 24, 22, 72, 20, 8, 4, 15, 172, 172, 82, 36, 50, 4, 86, 18, 27, 36, 2760, 1329, 2])
        self.assertEqual([CAL[i] for i, v in enumerate(PATH[60, "F"]) if v is None],
                         ["2017-06-27", "2017-10-06", "2018-01-15", "2018-04-26"])
        self.assertEqual(get("F", size="EW")["planned_above_budget"], 97)
        wins = {a: [k for k in BOOK if k[4:] == ("ATR", "F")
                    and BOOK[k]["net_return"] > BOOK[k[:5]+(a,)]["net_return"]] for a in "BMU"}
        self.assertEqual(wins, dict(B=[(58, "09:25", 40, 10, "ATR", "F")], M=[], U=[]))
        for n in ("3.8442", "3.2375", "19.22", "833.70", "829.92", "-45.01%", "54.02%"):
            self.assertIn(n, REPORT)
        p = get("BH10", size="EW")
        for text, v in (("3.8442", f["fees"]), ("3.2375", f["stop_shortfall"]),
                        ("19.22", f["turnover"]), ("833.70", p["end_nav"]),
                        ("-45.01", 100*p["max_drawdown"]),
                        ("54.02", 100*p["passive_max_end_weight"]),
                        ("829.92", get("BH10", 58, size="EW")["end_nav"])):
            self.shown(text, v)


class Interpretation(unittest.TestCase):
    """Facts used in Part 3. These are not defects."""
    def test_f_led_b_for_their_whole_shared_life_after_the_first_month(self):
        f, b = PATH[60, "F"], PATH[60, "B"]
        stop = CAL.index("2017-09-28")                  # B's last trade
        self.assertAlmostEqual(f[stop]-b[stop], .920, delta=.001)
        self.assertAlmostEqual(f[-1]-b[-1], -1.088, delta=.001)
        self.assertEqual(len({v for v in b[stop:]}), 1)
        both = [(v, w) for v, w in zip(f[:stop+1], b[:stop+1]) if v and w and v != w]
        lead = sum(v > w for v, w in both)/len(both)
        self.assertGreater(lead, .9)
        f, b = PATH[58, "F"], PATH[58, "B"]
        stop = CAL.index("2017-09-14")
        self.assertGreater(f[stop], b[stop])

    def test_terminal_nav_of_a_halted_book_is_its_peak_less_about_nine_percent(self):
        for (q, arm), nav in PATH.items():
            v = [n for n in nav if n]
            self.assertTrue(-.10 < v[-1]/max(v)-1 < -.084)

    def test_ledger_order_disagrees_with_cohort_order(self):
        arms = ("MG", "B", "F", "O1", "O2", "O3", "O4")            # identical admitted dates
        self.assertEqual({tuple(COHORT[60, a][:3]) for a in arms}, {(89, 82, 7)})
        mean = {a: COHORT[60, a][4] for a in arms}
        self.assertTrue(all(m > 0 for m in mean.values()))
        self.assertEqual(sorted(mean, key=mean.get)[::-1][:4], ["O4", "MG", "B", "O3"])
        self.assertEqual([a for a in arms if get(a)["net_return"] > 0], ["O1", "O3"])
        self.assertEqual(COHORT[60, "M"][:2], [115, 106])          # M and U use other dates

    def test_o3_profit_postdates_the_other_halts_and_depends_on_survival(self):
        r, k = get("O3")["monthly"], MONTHS.index("2018-09")+1
        self.assertAlmostEqual(compound(r[:k]), -.0012, delta=1e-4)
        self.assertAlmostEqual(compound(r[k:]), .3134, delta=1e-4)
        best = sorted(r)[::-1]
        self.assertAlmostEqual((1+compound(r))/prod(1+x for x in best[:5])-1, .0015, delta=1e-4)
        self.assertAlmostEqual(fmean(r)/stdev(r)*sqrt(65), 1.66, delta=.01)
        good = [k for k, b in BOOK.items() if k[5] == "O3" and b["net_return"] > 0]
        self.assertEqual((len(good), {k[0] for k in good}, {k[4] for k in good}),
                         (11, {60}, {"ATR"}))
        self.assertLess(get("O3", fee=40, slip=10)["net_return"], -.08)
        self.assertGreater(get("O3", fee=40, slip=5)["net_return"], .13)

    def test_five_minutes_moves_o4_by_forty_two_points(self):
        a, b = get("O4"), get("O4", when="09:25")
        self.assertAlmostEqual(100*a["net_return"], -8.07, delta=.01)
        self.assertAlmostEqual(100*b["net_return"], 34.34, delta=.01)
        self.assertEqual((a["halt"], b["halt"]), ("2017-09-27", None))
        self.assertEqual(b, max(ACTIVE, key=lambda q: q["net_return"]))
        self.assertNotIn("34.34", REPORT)                          # reporting note A3E-2

    def test_survival_and_profit_almost_coincide(self):
        self.assertEqual(Counter((b["halt"] is None, b["net_return"] > 0) for b in ACTIVE),
                         {(False, False): 510, (False, True): 4, (True, True): 14})

    def test_passive_size_of_the_largest_winner(self):
        p = get("BH10", size="EW")
        value = p["passive_max_end_weight"]*p["end_nav"]
        self.assertAlmostEqual(value/(10/1.02), 45.9, delta=.1)    # price multiple of one name
        self.assertAlmostEqual((p["end_nav"]-value)/(90/1.02), 4.3, delta=.1)
        self.assertLess(max(p["monthly"]), .446)


if __name__ == "__main__":
    unittest.main()
