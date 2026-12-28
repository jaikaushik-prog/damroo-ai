"""Optional repository integration checks. The standalone package imports none of this."""
import json
import unittest

from fortitude.c4a.contract import fixture_block, read
from fortitude.c4a.formation import Fiction, NAMES
from fortitude.c4b.inputs import Tape
from fortitude.c4c.report import evaluate
from submission.evaluation import daily, gap, pick, view

from r5b import analyze
from r5b.fixture import synthetic


def invented(block):
    """In-memory C4C producer exercise, with fixture metadata only. No release or parity run."""
    window = fixture_block(json.loads(read("config/c4a.json")), block)
    fiction = Fiction()
    panel = [Tape() for _ in NAMES]
    for i, clock in enumerate(window.sessions):
        _, rows = fiction(i, clock)
        for tape, key in zip(panel, NAMES, strict=True):
            tape.advance(clock, rows.get(key, {}), key in rows, i >= window.lo)
    history = ["formation"] if block == "alpha" else ["formation", "alpha"]
    provenance = dict(source="synthetic", history=history, python="fixture",
                      release_sha256="0"*64, engine_sha256="1"*64)
    return evaluate(window, panel, provenance)


class Integration(unittest.TestCase):
    def compare(self, raw):
        books = view(raw)
        out = analyze(raw)
        self.assertEqual(len(out["comparisons"]), 120)
        paths = 0
        for row in out["comparisons"]:
            a, b = row["pair"].split("-")
            key = dict(q=row["minimum"], when=row["execution"], fee=row["fee_bp"],
                       slip=row["slippage_bp"])
            # S3B subtracts two independently rounded return fractions.
            self.assertAlmostEqual(gap(books, a, b, **key), row["lift_pp"], delta=1.02e-7)
            stats = row["daily"]
            if stats["status"] == "unavailable":
                continue
            paths += 1
            mean, n, interval = daily(pick(books, a, **key), pick(books, b, **key))
            self.assertEqual(n, stats["usable"])
            self.assertAlmostEqual(mean, stats["mean_bp"], delta=1e-10)
            bounds = stats["hac"]["20"]["ci95_bp"]
            if interval is None:
                self.assertIsNone(bounds)
            else:
                for expected, actual in zip(interval, bounds, strict=True):
                    self.assertAlmostEqual(expected, actual, delta=1e-10)
        self.assertEqual(paths, 10)

    def test_alpha(self):
        self.compare(invented("alpha"))

    def test_beta(self):
        self.compare(invented("beta"))

    def test_longer_artificial_paths(self):
        self.compare(synthetic())
