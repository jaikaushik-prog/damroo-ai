"""S3B: the C4C reporting adapter. Expected values below were worked out by hand.

`Hand` uses an invented six-session aggregate with a halt, breaches, a missing mark
and an unresolved book. The generated synthetic blocks contain none of these.
"""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from fortitude.c4b.adapter import digest
from fortitude.c4c.approvals import APPROVED
from submission import evaluation as ev

ROOT = Path(__file__).resolve().parents[1]
DAYS = ["2001-11-29", "2001-11-30", "2001-12-03", "2001-12-31", "2002-01-02", "2002-01-31"]
PATHS = {
    (60, "W0"): [100, 102, 96, 93, 93, 93],        # 93/102 is below 92% of the peak
    (60, "B"): [100, 101, 101, None, 99, 99],      # December has no confirmed end
    (60, "M"): [100, 100, 99, 99, 98, 98],         # final position unresolved
    (60, "WG"): [100, 100, 103, 104, 104, 110],
    (58, "B"): [100, 100, 100, 100, 101, 101],
    (58, "M"): [100, 100, 98, 98, 98, 98],
    (58, "WG"): [100, 100, 100, 99, 99, 99],
}
MONTHLY = {                                         # return, P&L for Nov, Dec and Jan
    (60, "W0"): [(.02, 2), (93/102-1, -9), (0, 0)],
    (60, "B"): [(.01, 1), (None, None), (None, None)],
    (60, "M"): [(0, 0), (-.01, -1), (98/99-1, -1)],
    (60, "WG"): [(0, 0), (.04, 4), (110/104-1, 6)],
    (58, "B"): [(0, 0), (0, 0), (.01, 1)],
    (58, "M"): [(0, 0), (-.02, -2), (0, 0)],
    (58, "WG"): [(0, 0), (-.01, -1), (0, 0)],
}
FACTS = {                                           # drawdown, target months, measured
    (60, "W0"): (-9/102, 1, 3), (60, "B"): (-2/101, 1, 1), (60, "M"): (-.02, 0, 3),
    (60, "WG"): (0, 2, 3), (58, "B"): (0, 1, 3), (58, "M"): (-.02, 0, 3), (58, "WG"): (-.01, 0, 3),
}
COLUMNS = ("minimum execution fee_bp slippage_bp sizing arm end_nav net_return max_drawdown fees "
           "slippage gross sell_win_rate wins sells scheduled trim stop halt_sale loss_breaches "
           "target_months measured_months stale_days unresolved halt").split()


def hand():
    books, monthly, pnl, reasons, paths, diffs = [], [], [], [], {}, []
    for q, clock, fee, slip in product((60, 58), ("09:20", "09:25"), (20, 40), (0, 5, 10)):
        net = {}
        for arm in ("W0", "B", "M", "MG", "WG"):
            main = (clock, fee, slip) == ("09:20", 20, 0)
            k = (q, arm) if main else None
            nav = PATHS.get(k, [100]*6)
            drawdown, target, measured = FACTS.get(k, (0, 0, 3))
            b = dict(minimum=q, execution=clock, fee_bp=fee, slippage_bp=slip, sizing="ATR", arm=arm,
                     end_nav=nav[-1], net_return=round(nav[-1]/100-1, 9), max_drawdown=round(drawdown, 9),
                     fees=0, slippage=0, gross=nav[-1]-100, sell_win_rate=None, wins=0, sells=0,
                     scheduled=0, trim=0, stop=0, halt_sale=0, loss_breaches=0, target_months=target,
                     measured_months=measured, stale_days=nav.count(None), unresolved=0, halt=None)
            if k == (60, "W0"):
                b.update(sells=8, wins=3, sell_win_rate=.375, scheduled=3, trim=1, stop=2, halt_sale=2,
                         loss_breaches=2, fees=1.25, gross=-5.75, halt="2001-12-31")
            if k == (60, "M"):
                b.update(unresolved=1, net_return=None, gross=None)
            net[arm] = b["net_return"]
            if main:
                paths[str(len(books))] = nav
            books.append([b[c] for c in COLUMNS])
            rows = MONTHLY.get(k, [(0, 0)]*3)
            monthly.append([None if r is None else round(r, 9) for r, _ in rows])
            pnl.append([v for _, v in rows])
            reasons.append(dict(status="unresolved" if b["unresolved"] else
                                "partial_marks" if b["stale_days"] else "complete"))
        diffs.append([q, clock, fee, slip, "ATR", *(
            None if None in (net["WG"], net[a]) else round(100*(net["WG"]-net[a]), 9)
            for a in ("W0", "B", "M"))])
    means = dict(W0=[90, 80, 40.5, 1], B=[90, 80, 65, 1], M=[90, 80, 74.5, 1], WG=[90, 80, 66, 1])
    empty = {a: [None]*4 for a in means}
    cover = {q: dict(in_bounds=5, gates=dict(ADMIT=4, DISCRETIONARY_BLOCK=1, MISSING_CURRENT_MARKET=0,
                                             INSUFFICIENT_HISTORY=0),
                     matched={"09:20": dict(complete=n, missing=4-n, means_bp=m),
                              "09:25": dict(complete=n, missing=4-n, means_bp=m)})
             for q, n, m in (("60", 3, means), ("58", 0, empty))}
    pin = json.loads((ROOT/"examples/c4c/checks.json").read_text())["engine_sha256"]
    return dict(schema="fortitude.c4c.aggregate.v1", block="alpha", starting_nav=100, calendar=DAYS,
                provenance=dict(source="synthetic", release_sha256="a"*64, engine_sha256=pin),
                coefficients=dict(W0=[1, 1, 1, 1], WG=[2, 2, 1, 1]),
                months=["2001-11", "2001-12", "2002-01"], columns=COLUMNS, books=books, monthly=monthly,
                monthly_pnl=pnl, reasons=reasons, primary_nav=paths, audit=dict(coverage=cover),
                comparison_columns=["a", "b", "c", "d", "e", "WG-W0_pp", "WG-B_pp", "WG-M_pp"],
                differences=diffs)


def cell(raw, name, value, book=0):
    raw["books"][book][COLUMNS.index(name)] = value


class Hand(unittest.TestCase):
    def setUp(self):
        self.raw = hand()
        self.books = ev.verify(self.raw)

    def test_headline(self):
        self.assertEqual([v for _, v in ev.headline(self.books)], [
            "−7.00%", "−6.00 pp", "Unavailable", "−8.82%", "37.5%", "1/3", "2/8", "1.25", "31 Dec 2001",
            "0.00%", "−1.00 pp", "+2.00 pp", "+10.00%", "−1.00%", "+17.00 pp", "−1.00 pp"])

    def test_missing_values_are_never_zero(self):
        text = ev.render(self.raw, self.books)
        self.assertIn("| 60/60 | M | Unavailable | −2.00% | No sales | 0/3 |", text)
        self.assertIn("| 60/60 | B | −1.00% | −1.98% | No sales | 1/1 |", text)
        self.assertIn("| 60/60 | WG (experiment) | +10.00% | 0.00% | No sales | 2/3 | No sales | 0.00 | No halt |", text)
        self.assertIn("| 2001-12 | −8.82% | Unavailable | −1.00% | +4.00% |", text)
        self.assertIn("B at 60/60 has 1 unconfirmed closes", text)
        self.assertIn("B at 60/60 has 2 unmeasured months", text)
        self.assertIn("M at 60/60 ended with 1 unresolved positions", text)
        self.assertIn("| 58/60 | 0/4 | "+"Unavailable | "*5+"Unavailable |", text)
        self.assertIn("first month covers 29 Nov 2001 to 30 Nov 2001 and the last 2 Jan 2002 to 31 Jan 2002", text)
        self.assertNotIn("None", text)
        self.assertNotIn("nan", text)

    def test_same_date_spread_uses_net_20_bp(self):
        self.assertIn("| 60/60 | 3/4 | +40.50 bp | +65.00 bp | +74.50 bp | +66.00 bp "
                      "| −24.50 bp | −34.00 bp |", ev.render(self.raw, self.books))

    def test_years_need_both_year_ends(self):
        rows = {a: [r for *_, r in ev.years(PATHS[60, a], DAYS)] for a in ("W0", "B", "WG")}
        self.assertAlmostEqual(rows["W0"][0], -.07)
        self.assertEqual(rows["W0"][1], 0)
        self.assertEqual(rows["B"], [None, None])
        self.assertAlmostEqual(rows["WG"][0], .04)
        self.assertAlmostEqual(rows["WG"][1], 6/104)
        self.assertEqual(ev.years(PATHS[60, "W0"], DAYS)[1][1], "2 Jan 2002 to 31 Jan 2002")

    def test_paired_days_skip_the_gap(self):
        mean, n, interval = ev.daily(*(ev.pick(self.books, a) for a in ("W0", "B")))
        self.assertEqual((n, interval), (3, None))       # +100, −588.235 and 0 bp
        self.assertAlmostEqual(mean, (100-10000*6/102)/3)

    def test_signs_and_small_values(self):
        self.assertEqual([ev.pct(x) for x in (-.00001, 0, .5, None)], ["0.00%", "0.00%", "+50.00%", "Unavailable"])
        self.assertEqual(ev.points(-1.0884), "−1.09 pp")

    def test_corruptions_are_rejected(self):
        def swap(raw):
            for row, name in zip(raw["books"][:2], ("B", "W0")):
                row[5] = name

        def edit(name, value, book=0):
            return lambda raw: cell(raw, name, value, book)
        errors = {
            "percent instead of fraction": edit("net_return", -7),
            "unresolved return filled in": edit("net_return", -.02, 2),
            "positive drawdown": edit("max_drawdown", .088235294),
            "drawdown in percent": edit("max_drawdown", -8.82),
            "understated drawdown": edit("max_drawdown", -.05),
            "win rate from buys": edit("sell_win_rate", .3),
            "win rate zero without sales": edit("sell_win_rate", 0, 1),
            "sales do not add up": edit("stop", 3),
            "more breaches than sales": edit("loss_breaches", 9),
            "fees dropped": edit("fees", 0),
            "fees as a fraction": edit("fees", .0125),
            "halt removed": edit("halt", None),
            "halt one close early": edit("halt", "2001-12-03"),
            "halt invented": edit("halt", "2001-12-03", 4),
            "halt outside the block": edit("halt", "2003-01-01"),
            "target months": edit("target_months", 2),
            "gap counted as a month": edit("measured_months", 3, 1),
            "stale closes hidden": edit("stale_days", 0, 1),
            "missing month as zero": lambda r: r["monthly"][1].__setitem__(1, 0),
            "missing amount as zero": lambda r: r["monthly_pnl"][1].__setitem__(1, 0),
            "monthly in percent": lambda r: r["monthly"][0].__setitem__(0, 2),
            "status": lambda r: r["reasons"][1].__setitem__("status", "complete"),
            "reversed difference": lambda r: r["differences"][0].__setitem__(5, -17),
            "missing difference as zero": lambda r: r["differences"][0].__setitem__(7, 0),
            "arms swapped": swap,
            "book missing": lambda r: r["books"].pop(),
            "book repeated": lambda r: r["books"].__setitem__(1, list(r["books"][0])),
            "daily path missing": lambda r: r["primary_nav"].pop("0"),
            "daily path edited": lambda r: r["primary_nav"].__setitem__("0", [100, 102, 97, 93, 93, 90]),
            "weights": lambda r: r["coefficients"].__setitem__("W0", [2, 2, 1, 1]),
            "calendar order": lambda r: r.__setitem__("calendar", DAYS[::-1]),
            "gate counts": lambda r: r["audit"]["coverage"]["60"].__setitem__("in_bounds", 6),
            "same-date counts": lambda r: r["audit"]["coverage"]["60"]["matched"]["09:20"].__setitem__("missing", 0),
        }
        for name, change in errors.items():
            with self.subTest(name):
                raw = deepcopy(self.raw)
                change(raw)
                with self.assertRaises((ev.Rejected, ValueError)):
                    ev.verify(raw)


class Access(unittest.TestCase):
    def historical(self):
        raw = hand()
        raw["block"] = "validation"
        raw["provenance"]["source"] = "historical"
        return raw

    def test_historical_needs_registry_and_receipt(self):
        raw = self.historical()
        grant = {"validation": "a"*64}
        for approved, receipt in (({}, digest(raw)), (grant, None), (grant, "b"*64),
                                  ({"reserved": "a"*64}, digest(raw)), ({"validation": "b"*64}, digest(raw))):
            with self.assertRaises(ev.Rejected):
                ev.authorise(raw, receipt, approved)
        ev.authorise(raw, digest(raw), grant)
        with self.assertRaises(ev.Rejected):
            ev.authorise(raw, digest(raw))               # the committed registry decides
        raw["provenance"]["release_sha256"] = None
        with self.assertRaises(ev.Rejected):
            ev.authorise(raw, digest(raw), {})

    def test_labels_cannot_be_mixed(self):
        for block, source in (("validation", "synthetic"), ("alpha", "historical"), ("alpha", "other")):
            raw = hand()
            raw["block"], raw["provenance"]["source"] = block, source
            with self.assertRaises(ev.Rejected):
                ev.authorise(raw, digest(raw), {"alpha": "a"*64})
        raw = hand()
        raw["provenance"]["engine_sha256"] = "0"*64
        with self.assertRaises(ev.Rejected):
            ev.authorise(raw)

    def test_strict_json(self):
        for text in ('{"a": NaN}', '{"a": Infinity}', '{"a": 1, "a": 2}'):
            with self.assertRaises(ev.Rejected):
                ev.parse(text)

    def test_command_line(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"x.json"
            for raw, code in ((hand(), 0), (self.historical(), 1), ({}, 1)):
                path.write_text(json.dumps(raw), encoding="ascii")
                r = subprocess.run([sys.executable, "-B", "-m", "submission.evaluation", str(path)],
                                   cwd=ROOT, capture_output=True, encoding="utf-8")
                self.assertEqual(r.returncode, code, r.stderr)
                self.assertEqual("SYNTHETIC, invented prices" in r.stdout, code == 0)
                self.assertEqual(r.stdout == "", code == 1)


class Published(unittest.TestCase):
    """The same cell functions on public development results. Nothing here is recomputed privately."""
    @classmethod
    def setUpClass(cls):
        cls.raw = json.loads((ROOT/"examples/c3c/aggregate.json").read_text(encoding="ascii"))
        cls.books = ev.view(cls.raw, {"F": "W0"})
        dev = json.loads((ROOT/"examples/c4c/development.json").read_text(encoding="ascii"))
        for row in dev["grid"]:
            b = dict(zip(dev["columns"], row, strict=True))
            key = tuple(b[k] for k in ("minimum", "execution", "fee_bp", "slippage_bp"))+("ATR",)
            for arm in ("W0", "B", "M", "MG"):
                assert cls.books[*key, arm]["net_return"] == b[arm]
            cls.books[*key, "WG"] = dict(net_return=b["WG"])
        text = (ROOT/"submission/BACKTEST-REPORT.md").read_text(encoding="utf-8")
        section = text.split("## Unseen evaluation")[1].split("## Pending or not done")[0]
        rows = [[c.strip() for c in line.strip("|").split("|")] for line in section.splitlines()
                if line.startswith("|")]
        cls.table = [r for r in rows if len(r) == 5][2:]
        cls.context = [r for r in rows if len(r) == 4][2:]

    def test_report_development_column(self):
        want = [(k, v) for k, v in ev.headline(self.books)]
        self.assertEqual([(r[0], r[2]) for r in self.table[:len(want)]], want)

    def test_validation_is_all_or_nothing_and_the_reserve_stays_sealed(self):
        """Publishing fills every validation cell together. Only a reserved release may unseal the rest."""
        rows = self.table+self.context
        self.assertEqual((len(self.table), len(self.context)), (17, 9))
        pending = sum(r[-2] == "Pending" for r in rows)
        self.assertIn(pending, (0, len(rows)))
        self.assertTrue(all(r[-2] for r in rows))
        if "reserved" not in APPROVED:
            self.assertEqual({r[-1] for r in rows}, {"Sealed"})

    def test_years_and_r4a_daily_means(self):
        f = ev.pick(self.books, "W0")
        self.assertEqual([ev.pct(r) for *_, r in ev.years(f["nav"], self.raw["calendar"])],
                         ["−1.54%", "−1.91%", "−5.24%", "0.00%", "0.00%", "0.00%"])
        for arm, mean in (("B", -.037), ("M", .032)):    # R4A, P03 §11C raw daily bp
            self.assertAlmostEqual(ev.daily(f, ev.pick(self.books, arm))[0], mean, places=3)

    def test_interval_against_a_separate_bartlett_sum(self):
        f, b = (ev.pick(self.books, a) for a in ("W0", "B"))
        mean, n, interval = ev.daily(f, b)
        gaps = [None]
        for t in range(1, len(f["nav"])):
            v = f["nav"][t-1], f["nav"][t], b["nav"][t-1], b["nav"][t]
            gaps.append(None if None in v else 1e4*(v[1]/v[0]-v[3]/v[2]))
        seen = [x for x in gaps if x is not None]
        centre = sum(seen)/len(seen)
        e = [0 if x is None else x-centre for x in gaps]     # gaps keep their place in time
        total = sum(x*x for x in e)+2*sum((1-k/21)*sum(e[t]*e[t-k] for t in range(k, len(e)))
                                          for k in range(1, 21))
        half = 1.96*total**.5/len(seen)
        self.assertEqual(n, 1329)                            # R4A raw n
        for got, want in zip((mean, *interval), (centre, centre-half, centre+half)):
            self.assertAlmostEqual(got, want, places=9)


class Generated(unittest.TestCase):
    """Real C4C output against C4B's separately computed synthetic report. About a minute."""
    @classmethod
    def setUpClass(cls):
        jobs = {(m, b): subprocess.Popen([sys.executable, "-B", "-m", f"fortitude.{m}", "synthetic", "--block", b],
                                         cwd=ROOT, stdout=subprocess.PIPE)
                for m in ("c4c", "c4b") for b in ("alpha", "beta")}
        cls.out = {k: json.loads(p.communicate()[0]) for k, p in jobs.items()}

    def test_c4c_alone_matches_c4b(self):
        pins = json.loads((ROOT/"examples/c4c/checks.json").read_text())
        for block in ("alpha", "beta"):
            new, old = self.out["c4c", block], self.out["c4b", block]
            if new["provenance"]["python"] == pins["python"]:
                self.assertEqual(digest(new), pins["synthetic_sha256"][block])
            ev.authorise(new)
            books, wide = ev.verify(new), ev.view(old, {"F": "W0"})
            shared = [k for k in books if k[-1] != "WG"]
            self.assertEqual(len(shared), 96)
            for k in shared:
                for name in new["columns"][6:-1]:
                    self.assertEqual(books[k][name], wide[k][name], (k, name))
            stated = {tuple(d[:5]): d[5:7] for d in old["differences"] if d[4] == "ATR"}
            self.assertEqual(len(stated), 24)
            for (q, when, fee, slip, _), values in stated.items():
                self.assertEqual([ev.gap(books, "W0", a, q=q, when=when, fee=fee, slip=slip)
                                  for a in ("B", "M")], values)
            for q, arm, eligible, complete, *_, mean in old["endpoints"]:
                if arm in ("F", "B"):
                    m = new["audit"]["coverage"][str(q)]["matched"]["09:20"]
                    self.assertEqual((m["complete"], complete), (eligible, eligible))
                    got = m["means_bp"]["W0" if arm == "F" else arm][2]
                    self.assertAlmostEqual(got, 10000*mean, places=4)
            text = ev.render(new, books)
            self.assertIn("SYNTHETIC, invented prices, not a result", text)
            self.assertNotIn("None", text)


if __name__ == "__main__":
    unittest.main()
