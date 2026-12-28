"""Optional repository integration checks. The standalone package imports none of this."""
from functools import lru_cache
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from c1b.custody import BoundaryError
from fortitude.c4a.contract import fixture_block, read
from fortitude.c4a.formation import Fiction, NAMES
from fortitude.c4b.adapter import SEGMENTS, digest, session_rows
from fortitude.c4b.fixture import write_part
from fortitude.c4b.inputs import Tape
from fortitude.c4b.report import unobserved_sessions
from fortitude.c4c.report import evaluate
from submission.evaluation import daily, gap, pick, view

from r5b import analyze
from r5b.fixture import synthetic


@lru_cache(maxsize=2)
def invented(block):
    """Reproduce the two published synthetic hashes without any historical inputs."""
    config = json.loads(read("config/c4a.json"))
    pins = json.loads(read("examples/c4c/checks.json"))
    window = fixture_block(config, block)
    fiction = Fiction()
    panel = [Tape() for _ in NAMES]

    def capture(i, clock):
        day, rows = fiction(i, clock)
        for tape, key in zip(panel, NAMES, strict=True):
            tape.advance(clock, rows.get(key, {}), key in rows, i >= window.lo)
        return day, rows

    prefix = window.sessions[:config["blocks"]["formation"][1]]
    for i, clock in enumerate(prefix):
        capture(i, clock)
    # Recreate the CLI's invented manifest digests while feeding tapes directly.
    parts = []
    with TemporaryDirectory() as tmp:
        for name in SEGMENTS[block]:
            lo, hi = config["blocks"][name]
            sessions = list(enumerate(window.sessions[lo:hi], lo))
            parts.append(write_part(Path(tmp), name, sessions, capture))
    history = ["formation", *SEGMENTS[block][:-1]]
    inputs = dict(schema="fortitude.c4b.release.v1", owner="fixture", id="fiction",
                  prefix_sha256=digest(session_rows(prefix)), target=block, history=history,
                  engine_sha256=pins["c4b_sha256"], python=pins["python"], parts=parts)
    record = dict(schema="fortitude.c4c.release.v1", engine_sha256=pins["engine_sha256"], inputs=inputs)
    provenance = dict(source="synthetic", history=history, python=pins["python"],
                      release_sha256=digest(record), engine_sha256=pins["engine_sha256"])
    return evaluate(window, panel, provenance)


class Integration(unittest.TestCase):
    def compare(self, raw, *, published=False):
        books = view(raw)
        if published:
            pins = json.loads(read("examples/c4c/checks.json"))
            self.assertEqual(digest(raw), pins["synthetic_sha256"][raw["block"]])
            self.assertEqual(raw["first_index"], {"alpha": 380, "beta": 398}[raw["block"]])
            self.assertEqual(raw["audit"]["history_unobserved"], ["2000-05-10"])
            self.assertEqual(raw["audit"]["target_unobserved"], [])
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
        self.compare(invented("alpha"), published=True)

    def test_beta(self):
        self.compare(invented("beta"), published=True)

    def test_presence_across_the_beta_boundary(self):
        block = fixture_block(json.loads(read("config/c4a.json")), "beta")
        # No usable bar anywhere. A seen record still counts, including in alpha.
        a = SimpleNamespace(seen=bytearray([1])*block.stop, positive=[0]*block.stop, bars={})
        b = SimpleNamespace(seen=bytearray(block.stop), positive=[0]*block.stop, bars={})
        for i in (block.lo-1, block.lo, block.lo+1, block.stop-1):
            a.seen[i] = 0
        b.seen[block.lo+1] = 1
        result = unobserved_sessions(block, [a, b], {"source": "synthetic"})
        self.assertEqual(result["history_unobserved"], [block.sessions[block.lo-1].day.isoformat()])
        self.assertEqual(result["target_unobserved"], [
            block.sessions[block.lo].day.isoformat(), block.sessions[-1].day.isoformat()])
        b.seen.clear()
        with self.assertRaises(BoundaryError):
            unobserved_sessions(block, [a, b], {"source": "synthetic"})
        a.seen.clear()
        with self.assertRaises(BoundaryError):
            unobserved_sessions(block, [a, b], {"source": "historical"})
        self.assertEqual(unobserved_sessions(block, [a, b], {"source": "synthetic"}),
                         dict(history_unobserved=None, target_unobserved=None))

    def test_longer_artificial_paths(self):
        self.compare(synthetic())
