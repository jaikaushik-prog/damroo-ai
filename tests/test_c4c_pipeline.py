"""Read invented partitions, form full panels, run every ledger and check chronology."""
import json
import unittest

from fortitude.c4a.contract import read
from fortitude.c4b.adapter import digest
from fortitude.c4b.formation import form
from fortitude.c4b.report import build
from fortitude.c4c.adapter import example
from fortitude.c4c.core import GRID, extend, simulate
from fortitude.c4c.report import aggregate


class Integration(unittest.TestCase):
    def comparison(self, target, signals):
        w, panel, source = example(target)
        self.assertEqual(w.signals, signals)
        self.assertTrue(all(w.lo <= min(s.bars) <= max(s.bars) < w.stop for s in panel))
        frames, old = form(w, panel)
        plans = extend(frames, old)
        runs = simulate(w, panel, frames, plans)
        new = aggregate(w, panel, frames, plans, runs, source)
        baseline = build(w, panel, frames, old, source)
        pins = json.loads(read("examples/c4c/checks.json"))
        self.assertEqual(source["engine_sha256"], pins["engine_sha256"])
        if source["python"] == pins["python"]:
            self.assertEqual(digest(new), pins["synthetic_sha256"][target])
        self.assertEqual(new["schema"], "fortitude.c4c.aggregate.v1")
        self.assertEqual(new["provenance"]["source"], "synthetic")
        self.assertEqual(new["rejected"], [signals[-1]])
        self.assertEqual(new["columns"][:-1], baseline["columns"][:-1])
        for k in ("signals", "rejected", "calendar", "months", "first_index"):
            self.assertEqual(new[k], baseline[k])
        for q, expected in baseline["audit"]["coverage"].items():
            counts = new["audit"]["coverage"][q]
            self.assertEqual({k: counts[k] for k in expected}, expected)
            for values in counts["matched"].values():
                self.assertEqual(values["complete"]+values["missing"], counts["gates"]["ADMIT"])
        self.assertEqual(len(new["books"]), 120)
        self.assertEqual(len(new["differences"]), 24)
        self.assertEqual(len(new["halt_splits"]), 72)
        self.assertEqual(len(new["primary_nav"]), 10)
        indices = {tuple(r[:6]): i for i, r in enumerate(baseline["books"])}
        found, controls = set(), 0
        for j, row in enumerate(new["books"]):
            d = dict(zip(new["columns"], row, strict=True))
            reasons = new["reasons"][j]
            self.assertEqual(sum(reasons["decisions"].values()), len(signals))
            self.assertEqual(reasons["decisions"]["boundary"], 1)
            self.assertEqual(reasons["status"], "complete")
            self.assertAlmostEqual(sum(new["monthly_pnl"][j]), d["end_nav"]-100, places=7)
            self.assertAlmostEqual(d["end_nav"]-100, d["gross"]-d["fees"]-d["slippage"], places=7)
            if row[5] == "WG":
                found.add(tuple(row[:4]))
                continue
            arm = "F" if row[5] == "W0" else row[5]
            i = indices[(*row[:5], arm)]
            controls += 1
            self.assertEqual(row[6:-1], baseline["books"][i][6:-1])
            for k in ("monthly", "monthly_pnl"):
                self.assertEqual(new[k][j], baseline[k][i])
            for k in ("status", "orders", "decisions"):
                self.assertEqual(reasons[k], baseline["reasons"][i][k])
            if str(i) in baseline["primary_nav"]:
                self.assertEqual(new["primary_nav"][str(j)], baseline["primary_nav"][str(i)])
        self.assertEqual(controls, 96)
        self.assertEqual(found, {(q, *x) for q in (60, 58) for x in GRID})
        for j, diff in enumerate(new["differences"]):
            group = new["books"][5*j:5*j+5]
            self.assertEqual([r[5] for r in group], ["W0", "B", "M", "MG", "WG"])
            for k, other in enumerate(group[:3]):
                self.assertAlmostEqual(diff[5+k], group[-1][6]-other[6], places=7)
        return w, panel, frames, plans, runs

    def test_first_close_and_future_erasure(self):
        w, panel, frames, plans, before = self.comparison("alpha", (379, 384, 389, 394))
        self.assertEqual(w.lo, 380)
        self.assertTrue(w.owns(w.lo-1))
        cut = 389
        for s in panel:
            for i in range(cut, w.stop):
                s.close[i] = s.positive[i] = s.whole[i] = s.seen[i] = 0
                s.bars.pop(i, None)
                s.atr[i] = None
                for k in range(76):
                    s.prices[76*i+k] = 0
        later, original = form(w, panel)
        changed = extend(later, original)
        self.assertNotEqual(frames[cut], later[cut])
        self.assertEqual(later[cut]["gate"], "MISSING_CURRENT_MARKET")
        after = simulate(w, panel, later, changed)
        n = cut-w.lo
        for q in plans:
            for i in (379, 384):
                self.assertEqual(frames[i], later[i])
                self.assertEqual(plans[q][i], changed[q][i])
            for a, b in zip(before[q], after[q], strict=True):
                for arm in a:
                    for field in ("nav", "exposure"):
                        self.assertEqual(a[arm][field][:n], b[arm][field][:n])
        self.assertNotEqual(before["60"][0]["WG"]["nav"][n:], after["60"][0]["WG"]["nav"][n:])
        self.assertEqual(after["60"][0]["WG"]["status"], "unresolved")

    def test_carry_features_reset_wealth_and_own_last_exit(self):
        w, _, frames, plans, runs = self.comparison("beta", (399, 404, 409, 414))
        self.assertEqual(w.lo, 398)
        self.assertEqual(w.stop-1, 409+6)
        self.assertTrue(w.owns(409))
        self.assertTrue(plans["60"][399]["WG"])
        self.assertEqual(frames[399]["gate"], "ADMIT")
        for cells in runs.values():
            for cell in cells:
                for d in cell.values():
                    self.assertEqual(d["nav"][:2], [100., 100.])
                    self.assertEqual(d["exposure"][:2], [0., 0.])
        self.assertGreater(runs["60"][0]["WG"]["exposure"][2], 0)
