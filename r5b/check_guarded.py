"""R5C integration. Only invented inputs and temporary in-process registry fixtures."""
from copy import deepcopy
from io import StringIO
import json
import sys
from types import MappingProxyType
import unittest
from unittest.mock import patch

from fortitude.c4a.contract import read
from fortitude.c4b.adapter import digest
from fortitude.c4c import approvals
from submission import evaluation

from r5b import analyze, analyze_authorized
from r5b.__main__ import main
from r5b.check_synthetic import invented
from r5b.guarded import CalendarAuditPending, absence_count


def receipt(raw):
    return dict(schema="fortitude.c4c.receipt.v1", block=raw["block"],
                release_sha256=raw["provenance"]["release_sha256"],
                aggregate_sha256=digest(raw), books=len(raw["books"]))


def fixture(original, block):
    # Relabel invented observations solely to exercise the historical boundary.
    raw = deepcopy(original)
    year = "2022" if block == "validation" else "2024"
    raw["calendar"] = [year+d[4:] for d in raw["calendar"]]
    raw["months"] = [year+m[4:] for m in raw["months"]]
    halt = raw["columns"].index("halt")
    trigger = raw["halt_columns"].index("trigger")
    for rows, index in ((raw["books"], halt), (raw["halt_splits"], trigger)):
        for row in rows:
            if row[index]:
                row[index] = year+row[index][4:]
    pins = json.loads(read("examples/c4c/checks.json"))
    raw["block"] = block
    raw["provenance"] = dict(source="historical", engine_sha256=pins["engine_sha256"],
                             release_sha256=digest(["fiction", block]), python=pins["python"],
                             history=["development"]+([] if block == "validation" else ["validation"]))
    return raw


def registry(values):
    # No public API accepts an approval, and nothing is registered on disk.
    return patch.object(approvals, "APPROVED", MappingProxyType(values))


class Guarded(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = invented("alpha")

    def setUp(self):
        self.raw = fixture(self.original, "validation")
        self.proof = receipt(self.raw)
        self.pin = self.proof["release_sha256"]

    def reject(self, raw, proof, block="validation"):
        with patch("r5b.diagnostics.starts") as resample:
            with self.assertRaises(ValueError) as failure:
                analyze_authorized(raw, proof, block=block)
            self.assertNotIsInstance(failure.exception, CalendarAuditPending)
            resample.assert_not_called()

    def test_both_targets_use_real_s3b_checks(self):
        original = approvals.APPROVED
        for target in ("validation", "reserved"):
            raw = fixture(self.original, target)
            proof = receipt(raw)
            before = deepcopy(raw)
            with self.subTest(target=target), registry({target: proof["release_sha256"]}), \
                    patch.object(evaluation, "authorise", wraps=evaluation.authorise) as auth, \
                    patch.object(evaluation, "verify", wraps=evaluation.verify) as verify:
                with patch("r5b.diagnostics.starts") as resample, self.assertRaises(CalendarAuditPending):
                    analyze_authorized(raw, proof, block=target)
                resample.assert_not_called()
                auth.assert_called_once()
                verify.assert_called_once()
                self.assertIs(auth.call_args.args[0], verify.call_args.args[0])
                self.assertIsNot(raw, auth.call_args.args[0])
                self.assertEqual(auth.call_args.args[1], proof["aggregate_sha256"])
                self.assertEqual(auth.call_args.args[0], before)
                self.assertEqual(raw, before)
        self.assertIs(approvals.APPROVED, original)

    def test_no_wrong_or_ambiguous_approval(self):
        for pins in ({}, {"validation": "b"*64}, {"reserved": self.pin},
                     {"validation": self.pin, "reserved": "e"*64}):
            with self.subTest(keys=list(pins)), registry(pins):
                self.reject(self.raw, self.proof)

    def test_receipt_is_required_and_matches_every_field(self):
        bad = dict(schema="fortitude.c4c.aggregate.v1", release_sha256="a"*64, block="reserved",
                   aggregate_sha256="c"*64, books=119)
        with registry({"validation": self.pin}):
            for k, wrong in bad.items():
                with self.subTest(field=k):
                    self.reject(self.raw, self.proof | {k: wrong})
                    self.reject(self.raw, {a: b for a, b in self.proof.items() if a != k})
            for value in (None, self.proof["aggregate_sha256"], self.proof | {"approved": True}):
                self.reject(self.raw, value)

    def test_block_schema_and_prefix_binding(self):
        with registry({"validation": self.pin}):
            self.reject(self.raw, self.proof, "reserved")
            self.reject(self.raw, self.proof, "alpha")
            for raw in (self.raw | {"schema": "fortitude.c4c.parity.v1"},
                        self.raw | {"block": "reserved"}):
                self.reject(raw, receipt(raw))
            for k, bad in (("history", ["formation"]), ("source", "synthetic"),
                           ("engine_sha256", "d"*64), ("release_sha256", "a"*64)):
                with self.subTest(key=k):
                    raw = deepcopy(self.raw)
                    raw["provenance"][k] = bad
                    self.reject(raw, receipt(raw))

    def test_digest_covers_even_unused_fields(self):
        with registry({"validation": self.pin}):
            self.raw["scope"] = "altered fixture"
            self.reject(self.raw, self.proof)

    def test_altered_path_and_audit_are_bound_by_original_receipt(self):
        with registry({"validation": self.pin}):
            for field in ("primary_nav", "audit"):
                with self.subTest(field=field):
                    doc = deepcopy(self.raw)
                    if field == "primary_nav":
                        next(iter(doc[field].values()))[1] += 0.01
                    else:
                        doc[field]["extra_fixture_count"] = 1
                    self.reject(doc, self.proof)

    def test_finite_unambiguous_json_only(self):
        with registry({"validation": self.pin}):
            self.reject(self.raw | {"extra": float("nan")}, self.proof)
            self.reject(self.raw | {"extra": {1: 0, "1": 0}}, self.proof)

    def test_unknown_registry_digest_is_never_a_release(self):
        for pin in (None, "", "wrong", "A"*64):
            with registry({"validation": pin}):
                self.raw["provenance"]["release_sha256"] = pin
                self.reject(self.raw, receipt(self.raw))

    def test_outside_target_dates(self):
        with registry({"validation": self.pin}):
            self.raw["calendar"][0] = "2000-01-01"
            self.reject(self.raw, receipt(self.raw))

    def test_rehashed_bad_book_fails_s3b(self):
        with registry({"validation": self.pin}), \
                patch.object(evaluation, "verify", wraps=evaluation.verify) as verify:
            self.raw["books"][0][self.raw["columns"].index("wins")] = -1
            self.reject(self.raw, receipt(self.raw))
            verify.assert_called_once()

    def test_rehashed_bad_order_fails_r5b(self):
        with registry({"validation": self.pin}):
            self.raw["reasons"][0]["orders"] += 1
            evaluation.verify(self.raw)
            self.reject(self.raw, receipt(self.raw))

    def test_no_fallback_between_modes(self):
        with registry({"validation": self.pin}):
            with self.assertRaises(ValueError):
                analyze(self.raw)
            self.reject(self.original, receipt(self.original))
            self.reject(self.original, None, None)
            self.assertEqual(analyze(self.original)["source"], "synthetic")

    def test_verified_snapshot_cannot_change_under_caller(self):
        real = evaluation.verify

        def verify(doc):
            result = real(doc)
            self.raw["calendar"].clear()
            return result

        with registry({"validation": self.pin}), patch.object(evaluation, "verify", verify):
            with self.assertRaises(CalendarAuditPending):
                analyze_authorized(self.raw, self.proof, block="validation")
            self.assertEqual(self.raw["calendar"], [])

    def test_cli_has_no_grant_switch_or_partial_output(self):
        request = json.dumps(dict(aggregate=self.raw, receipt=self.proof))
        args = ["r5b", "--block", "validation"]
        with registry({"validation": self.pin}), patch.object(sys, "argv", args), \
                patch.object(sys, "stdin", StringIO(request)) as stream, patch.object(sys, "stdout", StringIO()) as out:
            with self.assertRaisesRegex(SystemExit, "C4E"):
                main()
            self.assertEqual(stream.tell(), 0)
            self.assertEqual(out.getvalue(), "")
        for argv, data in ((args, request), (args, '{"receipt":0,"receipt":1}'),
                           (args+["--approved"], request), (["r5b"], json.dumps(self.raw))):
            with registry({}), patch.object(sys, "argv", argv), patch.object(sys, "stdin", StringIO(data)), \
                    patch.object(sys, "stdout", StringIO()) as out, self.assertRaises(SystemExit) as stop:
                main()
            self.assertEqual(out.getvalue(), "")
            self.assertNotIn(self.pin, str(stop.exception))

    def test_calendar_absence_evidence_does_not_imply_permission(self):
        days, first = self.original["calendar"], self.original["first_index"]
        self.assertIsNone(absence_count(None, days, first))
        for evidence in (0, []):
            self.assertEqual(absence_count(evidence, days, first), 0)
        for evidence in (1, [first+5], [days[5]]):
            self.assertEqual(absence_count(evidence, days, first), 1)
        for bad in (-1, True, len(days)+1, [first-1], [days[1], days[1]],
                    [days[5], first+1], ["outside"], "1"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                absence_count(bad, days, first)
        with registry({"validation": self.pin}):
            self.raw["audit"]["fixture_only"] = 0
            with self.assertRaises(CalendarAuditPending):
                analyze_authorized(self.raw, receipt(self.raw), block="validation")
