"""Full synthetic CSV/mask/feature/ledger tests. Neither vault is required."""
import json
import unittest

from fortitude.c3c.choices import settings
from fortitude.c4a.contract import read
from fortitude.c4a.report import build as rehearsal
from fortitude.c4b.adapter import digest
from fortitude.c4b.engine import Portfolio
from fortitude.c4b.fixture import example
from fortitude.c4b.formation import form
from fortitude.c4b.report import build


class EndToEnd(unittest.TestCase):
    def check_block(self, name):
        w, panel, provenance = example(name)
        self.assertTrue(all(min(s.bars) >= w.lo and max(s.bars) < w.stop for s in panel))
        self.assertEqual(provenance["source"], "synthetic")
        frames, plans = form(w, panel)
        self.assertEqual(tuple(frames), w.signals)
        # Frozen C4A checksum is an independent oracle over the exact C4B inputs.
        old = rehearsal(w, settings(), panel, frames, plans)
        expected = json.loads(read("examples/c4a/reference.json"))
        self.assertEqual(digest(old), expected["reports"][name])
        new = build(w, panel, frames, plans, provenance)
        for k in ("calendar", "signals", "rejected", "months", "monthly", "primary_nav",
                  "differences", "comparison_columns"):
            self.assertEqual(new[k], old[k])
        self.assertEqual(new["audit"]["coverage"], old["coverage"])
        self.assertEqual(len(new["reasons"]), 552)
        for j, row in enumerate(new["books"]):
            b = dict(zip(new["columns"], row, strict=True))
            counts = new["reasons"][j]["decisions"]
            self.assertEqual(sum(counts.values()), len(w.signals))
            self.assertEqual(counts["boundary"], 1)
            self.assertEqual(b["daily_pairs"], len(new["calendar"])-1)
            self.assertAlmostEqual(sum(new["monthly_pnl"][j]), b["end_nav"]-100, places=7)
        return w, panel, frames, plans

    def test_alpha_and_mutation(self):
        w, panel, frames, plans = self.check_block("alpha")
        before = Portfolio(w, "F", "ATR", "09:20", 20, 0).run(panel, frames, plans["60"])
        # Erase future observations in every representation, including ATR and bar masks.
        cut = 389
        for s in panel:
            for i in range(cut, w.stop):
                s.close[i] = s.positive[i] = s.whole[i] = s.seen[i] = 0
                s.bars.pop(i, None)
                s.atr[i] = None
                for k in range(76):
                    s.prices[76*i+k] = 0
        later, changed = form(w, panel)
        for i in (379, 384):
            self.assertEqual(frames[i], later[i])
            for q in plans:
                self.assertEqual(plans[q][i], changed[q][i])
        self.assertNotEqual(frames[cut], later[cut])
        self.assertEqual(later[cut]["gate"], "MISSING_CURRENT_MARKET")
        after = Portfolio(w, "F", "ATR", "09:20", 20, 0).run(panel, later, changed["60"])
        self.assertEqual(before.history[:cut-w.lo], after.history[:cut-w.lo])
        self.assertNotEqual(before.history[cut-w.lo:], after.history[cut-w.lo:])
        self.assertTrue(after.held)

    def test_beta_carries_only_features(self):
        w, panel, frames, plans = self.check_block("beta")
        book = Portfolio(w, "F", "ATR", "09:20", 20, 0).run(panel, frames, plans["60"])
        self.assertEqual(book.history[:2], [(100, 0., 0.)]*2)
        self.assertGreater(book.history[2][1], 0)
        self.assertFalse(book.held)
