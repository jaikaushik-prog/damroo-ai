"""S5: the published validation tables. Invented fixture first, then the approved export."""
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

from submission import validation as v
from submission.evaluation import Rejected

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT/"submission/BACKTEST-REPORT.md"
RULES = {"0.5"}          # the planned loss per trade, a rule and not a result
START, END = "<!-- VALIDATION TABLES: START -->\n", "<!-- VALIDATION TABLES: END -->"


def invented():
    """The dashboard's invented C5B preview, plus the sales fields it leaves out."""
    code = ("import sys;sys.path[:0]=['.','dashboard/scripts'];"
            "import json,validation_fixture as f;print(json.dumps(f.preview()))")
    doc = json.loads(subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, check=True,
                                    capture_output=True, text=True).stdout)
    for b in doc["books"]:
        b.update(sells=0, wins=0, stop=0, loss_breaches=0, sell_win_rate=None)
        b.setdefault("unresolved", 0)
        b.setdefault("stale_days", 0)
    doc["matched_columns_bp"], doc["matched_means_bp"] = ["gross", "limit", "net_20", "net_40"], {}
    for q in ("60", "58"):
        gaps = doc["coverage"][q]["matched"]["09:20"]["differences_bp"]
        mean = {a: 10-gaps["WG-"+a]["net_20"] for a in ("W0", "B", "M")} | {"WG": 10}
        doc["matched_means_bp"][q] = {"09:20": {a: [None, None, x, None] for a, x in mean.items()}}
    return doc


def cells(text, label):
    return [[c.strip() for c in line.strip("|").split("|")] for line in text.splitlines()
            if line.startswith("|") and label in line]


class Tables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = invented()

    def test_layout_and_units(self):
        text = v.render(self.doc)
        self.assertNotIn("None", text)
        b = next(b for b in self.doc["books"] if (b["minimum"], b["execution"], b["fee_bp"], b["slippage_bp"],
                                                  b["arm"]) == (60, "09:20", 20, 0, "WG"))
        row = cells(text, "WG, experiment")[0]
        self.assertEqual(row[2], f"{b['end_nav']-100:+.2f}%".replace("-", "−"))
        self.assertEqual(row[3], f"{100*b['max_drawdown']:+.2f}%".replace("-", "−"))
        lines = text.splitlines()
        for i, line in enumerate(lines):              # every table row matches its header
            if set(line) == {"|", "-"}:
                j = i+1
                while j < len(lines) and lines[j].startswith("|"):
                    self.assertEqual(lines[j].count("|"), line.count("|"), lines[j])
                    j += 1

    def test_unavailable_is_not_zero(self):
        doc = deepcopy(self.doc)
        for b in doc["books"]:
            if (b["minimum"], b["execution"], b["fee_bp"], b["slippage_bp"], b["arm"]) == (60, "09:20", 20, 0, "B"):
                b.update(net_return=None, gross=None, unresolved=1)
        for c in doc["comparisons"]:
            if (c["minimum"], c["execution"], c["fee_bp"], c["slippage_bp"]) == (60, "09:20", 20, 0) and \
                    c["pair"].endswith("-B"):
                c.update(lift_pp=None, positive_lift=None, profitable_improvement=None,
                         halt=dict(status="unavailable", trigger=None, through_pp=None, after_pp=None),
                         monthly=dict(status="unavailable"))
        text = v.render(doc)
        self.assertEqual(cells(text, "B, F1 only")[0][2], "Unavailable")
        self.assertEqual(cells(text, "WG minus B")[0][1], "Unavailable")

    def test_planted_errors(self):
        def book(**change):
            return lambda d: d["books"][0].update(change)

        def pair(**change):
            return lambda d: d["comparisons"][0].update(change)
        first = self.doc["books"][0]
        errors = [book(net_return=first["net_return"]*100), book(net_return=0), book(fees=99),
                  book(sells=4, wins=2, sell_win_rate=.4), book(max_drawdown=.05),
                  book(target_months=24), book(flat_months=5), book(arm="WG"),
                  lambda d: d["books"][0]["monthly_return"].__setitem__(3, .5),
                  lambda d: d["books"][0]["monthly_pnl"].__setitem__(3, 5),
                  lambda d: d["books"].pop(), lambda d: d["comparisons"].pop(),
                  pair(lift_pp=-self.doc["comparisons"][0]["lift_pp"]), pair(pair="W0-M"),
                  pair(profitable_improvement=not self.doc["comparisons"][0]["profitable_improvement"]),
                  lambda d: d["primary"].update(minimum=58),
                  lambda d: d["coefficients"].update(W0=[2, 2, 1, 1])]
        for i, change in enumerate(errors):
            doc = deepcopy(self.doc)
            change(doc)
            with self.subTest(i), self.assertRaises((Rejected, KeyError)):
                v.verify(doc)

    def test_invented_data_cannot_be_published(self):
        with self.assertRaises(Rejected):
            v.published(self.doc)


class Report(unittest.TestCase):
    def setUp(self):
        self.text = REPORT.read_text(encoding="utf-8")
        self.assertEqual((self.text.count(START), self.text.count(END)), (1, 1))
        self.block = self.text.split(START)[1].split(END)[0]

    def test_report_tables_equal_the_export(self):
        if not v.EXPORT.exists():
            self.assertIn("**Pending.**", self.block)
            self.assertFalse(re.search(r"\d\.\d+%", self.block))
            return
        self.assertEqual(self.block.strip(), v.render(v.load()).strip())
        self.assertNotIn("Pending", self.block)

    def test_stated_results_follow_from_the_export(self):
        """Recompute every sentence-level claim in 'What validation showed'."""
        doc = v.load()
        books, pairs = v.verify(doc)
        main = {(q, a): v.main_book(books, q, a) for q in (60, 58) for a in v.ARMS}
        gap = {(q, p): pairs[q, "09:20", 20, 0, p] for q in (60, 58) for p in v.PAIRS}

        def count(test, items):
            return sum(map(test, items))

        def pct(x):
            return f"{100*x:.2f}%"

        def ci(x):
            return f"{x[0]:+.2f} to {x[1]:+.2f}".replace("-", "−")
        w0, wg = main[60, "W0"], main[60, "WG"]
        profit = {(a, fee): count(lambda k: k[4] == a and k[2] == fee and books[k]["net_return"] > 0, books)
                  for a in ("W0", "WG") for fee in (20, 40)}
        self.assertEqual(profit, {("W0", 20): 0, ("W0", 40): 0, ("WG", 20): 10, ("WG", 40): 1})
        wins = {p: count(lambda k: k[4] == p and pairs[k]["lift_pp"] > 0, pairs) for p in v.PAIRS}
        self.assertEqual(wins, {"WG-W0": 24, "WG-B": 14, "WG-M": 24, "W0-B": 0, "W0-M": 12})
        self.assertEqual(count(lambda k: k[4] == "WG-B" and k[0] == 60 and pairs[k]["lift_pp"] > 0, pairs), 12)
        halts = [b["halt"] for b in books.values()]
        self.assertEqual((min(halts), max(halts), len(halts)), ("2022-12-21", "2023-02-22", 120))
        self.assertEqual({b["stale_days"] for b in books.values()}, {1, 2})
        self.assertEqual((w0["halt"], wg["halt"]), ("2023-01-30", "2023-02-13"))
        for b, cash in ((w0, 11), (wg, 10)):
            self.assertEqual(b["monthly_return"][-cash:], [0]*cash)
            self.assertNotEqual(b["monthly_return"][-cash-1], 0)
        lead, relaxed = gap[60, "WG-W0"], gap[58, "WG-W0"]
        same = doc["coverage"]["60"]["matched"]["09:20"]
        facts = [
            f"W0 lost {pct(-w0['net_return'])}", f"WG gained {pct(wg['net_return'])}",
            f"about {pct(wg['cagr'])} a year",
            f"trailed F1 alone by {-gap[60, 'W0-B']['lift_pp']:.2f} points",
            f"beat raw momentum by {gap[60, 'W0-M']['lift_pp']:.2f}",
            f"W0 earned {w0['gross']:.2f} units before costs and paid {w0['fees']:.2f} in fees",
            f"in {w0['target_months']} of {w0['measured_months']} months",
            f"its worst fall was {pct(-wg['max_drawdown'])}, against {pct(-w0['max_drawdown'])}",
            f"{w0['loss_breaches']} of {w0['sells']} sales and WG on {wg['loss_breaches']} of {wg['sells']}",
            f"{lead['halt']['through_pp']:.2f} points ahead when W0 halted and lost {-lead['halt']['after_pp']:.2f}",
            f"August 2022, gave {lead['monthly']['signed_pp']:.2f} of the {lead['lift_pp']:.2f} points",
            f"was {lead['daily']['mean_bp']:.2f} bp a day, with a 95% interval of "
            f"{ci(lead['daily']['hac']['20']['ci95_bp'])} bp",
            f"A second method gives {ci(lead['daily']['bootstrap']['ci95_bp'])}",
            f"disagree: {ci(relaxed['daily']['hac']['20']['ci95_bp'])} and "
            f"{ci(relaxed['daily']['bootstrap']['ci95_bp'])}",
            f"same {same['complete']} dates",
            f"averaged {same['differences_bp']['WG-W0']['net_20']:.2f} bp better",
            f"trailed F1 alone by {-same['differences_bp']['WG-B']['net_20']:.2f} bp and raw momentum by "
            f"{-same['differences_bp']['WG-M']['net_20']:.2f}",
            f"The actual number was {doc['coverage']['60']['in_bounds']}.",
        ]
        self.assertEqual((w0["target_months"], lead["monthly"]["month"]), (wg["target_months"], "2022-08"))
        self.assertEqual((doc["calendar_counts"]["target_unobserved_count"], doc["sessions"]), (5, 494))
        self.assertTrue(all(doc["matched_means_bp"]["60"]["09:20"][a][2] < 0 for a in ("W0", "WG")))
        self.assertLess(lead["daily"]["hac"]["20"]["ci95_bp"][0], 0)
        for fact in facts:
            self.assertIn(fact, self.text)

    def test_short_documents_use_only_reported_figures(self):
        report = set(re.findall(r"\d+\.\d+", self.text))
        figure = re.compile(r"[+−]?(\d+\.\d+)(?:%| bp| pp| points)")
        for name in ("README.md", "submission/ONE-PAGER.md", "submission/JUDGE-QA.md",
                     "submission/PROJECT-DESCRIPTION.md", "submission/DEMO-SCRIPT.md"):
            text = (ROOT/name).read_text(encoding="utf-8").split("## Technical setup and audit")[0]
            self.assertEqual(sorted(set(figure.findall(text))-report-RULES), [], name)

    def test_the_reserve_stays_sealed(self):
        from fortitude.c4c.approvals import APPROVED
        if "reserved" not in APPROVED:
            self.assertIn("**Sealed. Not run and not approved.**", self.text)


if __name__ == "__main__":
    unittest.main()
