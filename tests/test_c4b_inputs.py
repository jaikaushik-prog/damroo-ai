"""Adversarial tests on invented, disposable pre-2015 streams only."""
from datetime import date, timedelta
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from c1b import custody, observe
from fortitude.c4a.contract import ROOT, Session
from fortitude.c4b import adapter
from fortitude.c4b.fixture import save
from fortitude.c4b.inputs import (Tape, append_split, calendar, document, private,
                                   split_rows)

DAY = date(2001, 1, 2)
CLOCK = Session(DAY)
BOUNDS = (DAY, DAY)
HEAD = custody.HEADER + b"\n"
ROW = b"2001-01-02 09:15:00+05:30,100,101,99,100,10\n"


class Custody(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(prefix="C4B-invented-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "SIM.csv"

    def consume(self, rows, count=1, digest=None, masks=None):
        data = HEAD + rows
        self.path.write_bytes(data)
        tape = Tape()
        with self.path.open("rb") as f:
            stream = split_rows(f, count, digest or sha256(data).hexdigest(), BOUNDS)
            append_split(tape, (CLOCK,), stream, True, masks)
        return tape

    def test_closed_before_path_discovery(self):
        self.assertEqual(dict(adapter.APPROVED), {})
        with patch.object(adapter, "direct", side_effect=AssertionError):
            for name in ("validation", "reserved", "development", "alpha"):
                with self.assertRaises(custody.BoundaryError):
                    adapter.historical(name)

    def test_cli_denies_before_readers_and_no_override(self):
        for args, code in [(("run", "--block", "validation"), 3),
                           (("run", "--block", "reserved"), 3),
                           (("run", "--block", "validation", "--release", "fake"), 2),
                           (("synthetic", "--block", "beta", "--path", "fake"), 2)]:
            result = subprocess.run([sys.executable, "-B", "-m", "fortitude.c4b", *args],
                                    cwd=ROOT, capture_output=True)
            self.assertEqual(result.returncode, code)
            self.assertFalse(result.stdout)

    def test_invalid_date_never_decodes(self):
        with patch.object(observe, "decode", side_effect=AssertionError):
            for wrong in (ROW.replace(b"01-02", b"01-01"), ROW.replace(b"01-02", b"01-03"),
                          ROW.replace(b"+05:30", b"+00:00")):
                with self.assertRaises(custody.BoundaryError):
                    self.consume(wrong)

    def test_exhaustion_order_hash_and_mask(self):
        with self.assertRaisesRegex(ValueError, "stream_integrity"):
            self.consume(ROW, digest="0"*64)
        with self.assertRaisesRegex(ValueError, "exhaustion"):
            self.consume(ROW, count=2)
        for data in (ROW+ROW, ROW.replace(b"09:15", b"09:20")+ROW):
            with self.assertRaisesRegex(ValueError, "duplicate_or_reordered"):
                self.consume(data, count=2)
        with self.assertRaisesRegex(ValueError, "mask_drift"):
            self.consume(ROW, masks={DAY: observe.EMPTY})
        mask = observe.reduce_day({33300: (100., 10., False)})
        tape = self.consume(ROW, masks={DAY: mask})
        self.assertEqual(tape.quote(0, observe.FIRST), (100, 99))
        self.assertFalse(tape.whole[0])
        self.assertFalse(tape.close[0])

    def test_invalid_and_untraded_are_distinct_from_absence(self):
        for raw in (ROW.replace(b",10\n", b",0\n"), ROW.replace(b",99,", b",105,")):
            tape = self.consume(raw)
            self.assertTrue(tape.seen[0])
            self.assertFalse(tape.positive[0])
        self.assertFalse(self.consume(b"", count=0).seen[0])

    def test_id_reset_and_unresolved_clock(self):
        tape = self.consume(ROW)
        for i in range(1, 21):
            tape.advance(Session(DAY+timedelta(days=i)), {}, False, True)
        later = Session(DAY+timedelta(days=21), (observe.FIRST,), False)
        tape.advance(later, {observe.FIRST: (100, 101, 99, 100, 10)}, True, True)
        self.assertEqual(tape.resets, {21})
        self.assertFalse(tape.quote(21, observe.FIRST)[0])
        self.assertEqual(tape.close[21], 100)

    def test_private_path_and_record_tampering(self):
        pin = save(self.path, {"source": "fixture"})
        self.path.write_bytes(b"{}")
        with self.assertRaisesRegex(ValueError, "record_integrity"):
            document(self.path, pin)
        raw = b'{"part":1,"part":2}'
        self.path.write_bytes(raw)
        with self.assertRaisesRegex(ValueError, "duplicate_field"):
            document(self.path, sha256(raw).hexdigest())
        os.link(self.path, self.root / "alias")
        with self.assertRaises(custody.BoundaryError):
            private(self.path)
        with self.assertRaises(custody.BoundaryError):
            private(ROOT / "AGENTS.md")

    def test_explicit_calendar(self):
        rows = adapter.session_rows([CLOCK])
        self.assertEqual(calendar(rows, BOUNDS), (CLOCK,))
        for bad in ([], rows*2, [["2001-01-03", [111], True]],
                    [[str(DAY), [111, 111], True]], [[str(DAY), [111], 1]]):
            with self.assertRaises(ValueError):
                calendar(bad, BOUNDS)

    def test_record_binds_order_origin_and_horizon(self):
        info = adapter.preflight()
        keys = ["A", "B"]
        records = [[k, 1, "a"*64] for k in keys]
        spec = dict(name="alpha",
                    calendar=save(self.root / "alpha.calendar.json", adapter.session_rows([CLOCK])),
                    manifest=save(self.root / "alpha.manifest.json", records))
        record = dict(schema="fortitude.c4b.release.v1", owner="fixture", id="example",
                      target="alpha", history=["formation"], prefix_sha256="e"*64,
                      engine_sha256=info["engine_sha256"], python=info["python"], parts=[spec])
        pin = save(self.root / "release.json", record)
        with self.assertRaisesRegex(ValueError, "record_integrity"):
            adapter.begin(self.root, "alpha", "1"*64, info)
        self.assertEqual(adapter.begin(self.root, "alpha", pin, info), record)
        with self.assertRaises(FileExistsError):
            adapter.begin(self.root, "alpha", pin, info)
        for update in (dict(history=["formation", "beta"]), dict(engine_sha256="0"*64),
                       dict(parts=[spec, spec]), dict(python="0"), dict(override=True)):
            with self.assertRaises(ValueError):
                adapter.validate_record(dict(record, **update), "alpha", info)
        route = dict(files=[dict(id=k, counts={"alpha": 1}, sha256={"alpha": "a"*64})
                            for k in keys])
        def load(ids):
            return adapter.approved_parts(self.root, record, ids, {"alpha": BOUNDS}, route)
        with self.assertRaisesRegex(ValueError, "manifest_order"):
            load(keys[::-1])
        self.assertEqual(load(keys)[0][2], records)
        route["files"][0]["counts"]["alpha"] = 0
        with self.assertRaisesRegex(ValueError, "routing_mismatch"):
            load(keys)

    def test_formerly_unknown_key_and_day(self):
        with self.assertRaises(custody.BoundaryError):
            adapter.approved_parts(self.root, {}, ["../A"], {}, None)
        with self.assertRaisesRegex(ValueError, "unscheduled_day"):
            append_split(Tape(), (), [(custody.stamp_of(ROW), ROW[26:])], True)
