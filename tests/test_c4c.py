"""Fixed WG. All observations below are invented. No development installation needed."""
from copy import deepcopy
from datetime import date
import os
from pathlib import Path
from runpy import run_module
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import MappingProxyType
import unittest
from unittest.mock import patch

from c1b.custody import BoundaryError
from fortitude.c4a.contract import ROOT, Session
from fortitude.c4a.formation import select
from fortitude.c4b.adapter import digest
from fortitude.c4b.engine import Portfolio
from fortitude.c4b.fixture import save
from fortitude.c4c import adapter, approvals, core
from fortitude.c4c.report import contrast, coverage
from r3b.choices import shortlist
from r4c.checks import rational
from tests.test_c4b_ledger import invented


class Ranking(unittest.TestCase):
    def test_local_ties_and_unchanged_controls(self):
        records = [[i, 58 if i < 3 else 60, i, 100-i, i % 3, i, i % 7]
                   for i in range(67)]
        frames = {4: dict(gate="ADMIT", stocks=records)}
        old = {q: {4: select(records, q)} for q in core.RULES}
        saved = deepcopy(old)
        new = core.extend(frames, old)
        self.assertEqual(old, saved)
        for q, plans in new.items():
            scores = {j: r for j, n, *r in records if n >= int(q)}
            short = shortlist(scores, 1)
            self.assertEqual(plans[4]["WG"], rational(scores, short, (2, 2, 1, 1)))
            self.assertNotEqual(plans[4]["WG"], plans[4]["F"])
            for arm in ("F", "B", "M", "MG"):
                self.assertEqual(plans[4][arm], saved[q][4][arm])
        old["60"][4]["F"] = ()
        with self.assertRaises(BoundaryError):
            core.extend(frames, old)

    def test_cut_singleton_empty_and_stable_key(self):
        for count, good in ((59, 59), (60, 0), (60, 1), (60, 60)):
            rows = [[j, 60, 1, int(j < good), 2, 1, 1] for j in reversed(range(count))]
            frames = {4: dict(gate="ADMIT", stocks=rows)}
            policies = {q: {4: select(rows, q)} if count >= 60 else {} for q in core.RULES}
            out = core.extend(frames, policies)
            for plans in out.values():
                if count < 60:
                    self.assertFalse(plans)
                else:
                    self.assertEqual(plans[4]["WG"], tuple(range(min(10, good))))

    def test_wg_gate_and_trim(self):
        w, tape, frames, plans = invented()
        for picks in plans.values():
            picks["WG"] = picks["F"]
        for gate in core.GATES:
            frames[384]["gate"] = gate
            for arm in ("F", "WG", "B", "M", "MG"):
                b = Portfolio(w, arm, "ATR", "09:20", 20, 0).run([tape], frames, plans)
                b.reconcile()
                roll = gate == "ADMIT" or (arm == "M" and gate != "MISSING_CURRENT_MARKET")
                self.assertEqual((b.c["trim"], b.c["buys"], b.c["scheduled"]), (int(roll), 1, 1))
                self.assertFalse(b.held)

    def test_reject_before_endpoint_access(self):
        w, _, _, _ = invented()
        row = coverage(w, [], {}, {394: {}})
        self.assertEqual(row["in_bounds"], 0)
        self.assertEqual(row["matched"]["09:20"]["complete"], 0)

    def test_first_halt_and_unresolved(self):
        x = dict(m=dict(halt="a", net_return=.15), nav=[95., 115.])
        y = dict(m=dict(halt="a", net_return=-.09), nav=[91., 91.])
        self.assertEqual(contrast(["a", "b"], x, y), [24., "a", "tied", 4., 20.])
        x["nav"][0] = None
        self.assertEqual(contrast(["a", "b"], x, y)[3:], [None, None])
        x["m"]["net_return"] = None
        self.assertIsNone(contrast(["a", "b"], x, y)[0])


def closed_cli():
    """Child process only. The CLI imports its own binding from approvals."""
    closed = MappingProxyType({})
    with (patch.object(approvals, "APPROVED", closed),
          patch.object(adapter, "APPROVED", closed),
          patch.object(adapter, "historical", side_effect=AssertionError("unexpected dispatch"))):
        run_module("fortitude.c4c", run_name="__main__", alter_sys=True)


class Release(unittest.TestCase):
    def test_closed_before_lookup(self):
        original = adapter.APPROVED
        with (patch.object(adapter, "APPROVED", MappingProxyType({})),
              patch.object(adapter, "direct", side_effect=AssertionError) as lookup):
            for target in ("validation", "reserved"):
                with self.subTest(target=target), self.assertRaises(BoundaryError):
                    adapter.historical(target)
            lookup.assert_not_called()
        self.assertIs(adapter.APPROVED, original)

    def test_approval_is_scoped_to_block_and_digest(self):
        pin = "a"*64
        with (patch.object(adapter, "APPROVED", MappingProxyType({"validation": pin})),
              patch.object(adapter, "direct", side_effect=AssertionError) as lookup,
              patch.object(adapter, "document", side_effect=AssertionError) as read):
            with self.assertRaises(BoundaryError):
                adapter.historical("reserved")
            with self.assertRaises(BoundaryError):
                adapter.begin(Path("."), "validation", "b"*64, {})
            lookup.assert_not_called()
            read.assert_not_called()

    def test_closed_cli_and_override_rejection(self):
        # A patch in the parent cannot seal an independent Python interpreter.
        command = [sys.executable, "-B", "-c", "from tests.test_c4c import closed_cli; closed_cli()"]
        with TemporaryDirectory() as folder:
            env = dict(os.environ, TEMP=folder, TMP=folder)
            for args, code in ((["run", "--block", "validation"], 3),
                               (["run", "--block", "reserved"], 3),
                               (["synthetic", "--block", "alpha", "--weights", "1"], 2),
                               (["run", "--block", "reserved", "--release", "fake"], 2)):
                with self.subTest(args=args):
                    r = subprocess.run([*command, *args], cwd=ROOT, env=env, capture_output=True)
                    self.assertEqual((r.returncode, r.stdout), (code, b""), r.stderr)
                    if code == 3:
                        self.assertEqual(r.stderr.strip(), b"SEALED: no C4C owner approval")
            self.assertFalse((Path(folder)/"Fortitude-C4C").exists())

    def test_independent_pins(self):
        with patch.object(core, "preflight", return_value={"engine_sha256": "x"}):
            with self.assertRaisesRegex(ValueError, "c4b_drift"):
                core.frozen()
        with patch.object(core, "fingerprint", return_value="x"):
            with self.assertRaisesRegex(ValueError, "r4c_drift"):
                core.frozen()

    def test_exact_record_and_exclusive_receipt(self):
        info = adapter.preflight()
        desc = dict(schema="fortitude.c4b.release.v1", owner="fixture", id="test",
                    engine_sha256=core.C4B, python=info["python"], prefix_sha256="0"*64,
                    target="alpha", history=["formation"],
                    parts=[dict(name="alpha", manifest="1"*64, calendar="2"*64)])
        with TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "release.json"
            wrong = save(path, desc)
            with self.assertRaisesRegex(ValueError, "c4c_release"):
                adapter.begin(root, "alpha", wrong, info)
            path.unlink()
            record = dict(schema="fortitude.c4c.release.v1", inputs=desc,
                          engine_sha256=info["engine_sha256"])
            pin = save(path, record)
            with self.assertRaisesRegex(ValueError, "record_integrity"):
                adapter.begin(root, "alpha", digest(desc), info)
            self.assertEqual(adapter.begin(root, "alpha", pin, info), desc)
            with self.assertRaises(FileExistsError):
                adapter.begin(root, "alpha", pin, info)

    def test_early_partition_has_no_sibling_descriptor(self):
        record = {"parts": [{"name": "alpha"}, {"name": "beta"}]}
        with patch.object(adapter, "approved_parts", side_effect=AssertionError):
            with self.assertRaises(BoundaryError):
                adapter.load("alpha", Path("."), Path("invented"), "", record,
                             (Session(date(2000, 1, 1)),), [], [], {}, None)
