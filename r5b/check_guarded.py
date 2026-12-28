"""R5D integration. Only invented inputs and temporary in-process registry fixtures."""
from copy import deepcopy
from datetime import date, timedelta
from io import StringIO
import json
import os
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
from r5b.fixture import synthetic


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
    # Artificial prefix. No exchange dates or observations are looked up.
    first = raw["first_index"]
    prefix = [(date(2015, 2, 2)+timedelta(days=2*i)).isoformat() for i in range(first)]
    if block == "reserved":
        prefix[-18:] = [(date(2022, 1, 2)+timedelta(days=i)).isoformat() for i in range(18)]
    raw["audit"].update(history_unobserved=[prefix[5]], target_unobserved=[])
    review = dict(schema="fortitude.r5d.calendar.v1", block=block,
                  release_sha256=raw["provenance"]["release_sha256"], history=prefix,
                  target=list(raw["calendar"]), history_unobserved=[prefix[5]], target_unobserved=[])
    return raw, review


def evidence(review):
    return dict(review=review, review_sha256=digest(review))


def registry(values):
    # No public API accepts an approval, and nothing is registered on disk.
    return patch.object(approvals, "APPROVED", MappingProxyType(values))


class Guarded(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = invented("alpha")

    def setUp(self):
        self.raw, self.review = fixture(self.original, "validation")
        self.proof = receipt(self.raw)
        self.pin = self.proof["release_sha256"]

    def reject(self, raw, proof, block="validation", **kwargs):
        with patch("r5b.diagnostics.starts") as resample:
            with self.assertRaises(ValueError):
                analyze_authorized(raw, proof, block=block, **(evidence(self.review) | kwargs))
            resample.assert_not_called()

    def test_both_targets_use_real_s3b_checks(self):
        original = approvals.APPROVED
        for target, sample in (("validation", self.original), ("reserved", invented("beta"))):
            raw, review = fixture(sample, target)
            proof = receipt(raw)
            before = deepcopy(raw)
            with self.subTest(target=target), registry({target: proof["release_sha256"]}), \
                    patch.object(evaluation, "authorise", wraps=evaluation.authorise) as auth, \
                    patch.object(evaluation, "verify", wraps=evaluation.verify) as verify:
                out = analyze_authorized(raw, proof, block=target, **evidence(review))
                self.assertEqual((out["source"], out["block"]), ("historical", target))
                self.assertEqual(out["calendar_audit"], dict(
                    status="verified", history_sessions=sample["first_index"], target_sessions=18,
                    history_unobserved_count=1, target_unobserved_count=0))
                self.assertEqual(len(out["comparisons"]), 120)
                expected = analyze(sample)
                self.assertEqual(out["unsupported"], expected["unsupported"])
                self.assertEqual([row["daily"] for row in out["comparisons"]],
                                 [row["daily"] for row in expected["comparisons"]])
                self.assertNotIn(proof["release_sha256"], json.dumps(out))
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
            out = analyze_authorized(self.raw, self.proof, block="validation", **evidence(self.review))
            self.assertEqual(out["sessions"], 18)
            self.assertEqual(self.raw["calendar"], [])

    def test_cli_has_no_grant_switch_or_partial_output(self):
        data = dict(aggregate=self.raw, receipt=self.proof, review=self.review)
        request = json.dumps(data)
        args = ["r5b", "--block", "validation"]
        pin = digest(self.review)
        with registry({"validation": self.pin}), patch.object(sys, "argv", args), \
                patch.dict(os.environ, FORTITUDE_R5D_REVIEW_SHA256=pin), \
                patch.object(sys, "stdin", StringIO(request)), patch.object(sys, "stdout", StringIO()) as out:
            main()
            self.assertEqual(json.loads(out.getvalue()), analyze_authorized(
                self.raw, self.proof, block="validation", **evidence(self.review)))
        for grant, argv, body, trusted in (
                (False, args, request, pin), (True, args, request, ""), (True, args, request, "a"*64),
                (True, args, '{"receipt":0,"receipt":1}', pin),
                (True, args, json.dumps(data | {"review_sha256": pin}), pin),
                (True, args+["--approved"], request, pin), (False, ["r5b"], json.dumps(self.raw), pin)):
            with registry({"validation": self.pin} if grant else {}), patch.object(sys, "argv", argv), \
                    patch.dict(os.environ, FORTITUDE_R5D_REVIEW_SHA256=trusted), \
                    patch.object(sys, "stdin", StringIO(body)) as stream, \
                    patch.object(sys, "stdout", StringIO()) as out, self.assertRaises(SystemExit) as stop:
                main()
            if argv == args and (not grant or not trusted):
                self.assertEqual(stream.tell(), 0)
            self.assertEqual(out.getvalue(), "")
            self.assertNotIn(self.pin, str(stop.exception))

    def test_missing_or_malformed_arrays_even_with_new_receipt(self):
        with registry({"validation": self.pin}):
            for field, days in (("history_unobserved", self.review["history"]),
                                ("target_unobserved", self.review["target"])):
                doc = deepcopy(self.raw)
                del doc["audit"][field]
                self.reject(doc, receipt(doc))
                for value in (None, False, 0, days[0], {}, [None], [42], (days[0],),
                              ["2022-02-30"], [days[0].replace("-", "")], [days[0]+"T00:00:00"],
                              [days[0], days[0]], [days[1], days[0]]):
                    with self.subTest(field=field, value=value):
                        doc["audit"][field] = value
                        review = self.review | {field: value}
                        self.reject(doc, receipt(doc), **evidence(review))

    def test_outage_signoff_requires_exact_lists(self):
        with registry({"validation": self.pin}):
            self.reject(self.raw, self.proof, review=None)
            self.reject(self.raw, self.proof, review_sha256=None)
            self.reject(self.raw, self.proof, review_sha256="b"*64)
            for field, value in (("history_unobserved", [self.review["history"][6]]),
                                 ("target_unobserved", [self.review["target"][0]])):
                doc = deepcopy(self.raw)
                doc["audit"][field] = value
                self.reject(doc, receipt(doc))
                # Both lists altered together still fail the independently supplied pin.
                self.reject(doc, receipt(doc), review=self.review | {field: value})
                self.reject(doc, self.proof, **evidence(self.review | {field: value}))

    def test_bad_partition_even_when_both_records_agree(self):
        days, prefix = self.review["target"], self.review["history"]
        with registry({"validation": self.pin}):
            for name, bad in (("history_unobserved", days[0]), ("target_unobserved", prefix[-1]),
                              ("history_unobserved", "2015-02-03"), ("target_unobserved", "2022-12-31")):
                doc = deepcopy(self.raw)
                doc["audit"][name] = [bad]
                self.reject(doc, receipt(doc), **evidence(self.review | {name: [bad]}))

    def test_first_and_last_dates_stay_on_clock(self):
        prefix, target = self.review["history"], self.review["target"]
        with registry({"validation": self.pin}):
            baseline = analyze_authorized(self.raw, self.proof, block="validation", **evidence(self.review))
            for h, t in (([], []), ([prefix[-1]], [target[0], target[-1]])):
                changes = dict(history_unobserved=h, target_unobserved=t)
                doc = deepcopy(self.raw)
                doc["audit"].update(changes)
                out = analyze_authorized(doc, receipt(doc), block="validation",
                                         **evidence(self.review | changes))
                self.assertEqual(out["calendar_audit"]["target_unobserved_count"], len(t))
                for k in ("sessions", "scheduled", "rejected_boundary", "comparisons"):
                    self.assertEqual(out[k], baseline[k])

    def test_clock_and_approved_record_integrity(self):
        prefix, target = self.review["history"], self.review["target"]
        with registry({"validation": self.pin}):
            for key, bad in (("schema", "unknown"), ("release_sha256", "1"*64), ("block", "reserved"),
                             ("history", prefix[:-1]), ("history", prefix[:-1]+[target[0]]),
                             ("target", target[:-1]), ("target", target[::-1]),
                             ("history_unobserved", None), ("target_unobserved", 0)):
                self.reject(self.raw, self.proof, **evidence(self.review | {key: bad}))
            for key in self.review:
                self.reject(self.raw, self.proof, **evidence({k: v for k, v in self.review.items() if k != key}))
            for field, bad in (("signals", self.raw["signals"][1:]),
                               ("first_index", self.raw["first_index"]+1)):
                doc = self.raw | {field: bad}
                self.reject(doc, receipt(doc))

    def test_reserved_requires_prior_validation_sessions(self):
        raw, signed = fixture(self.original, "reserved")
        with registry({"reserved": signed["release_sha256"]}):
            signed["history"] = self.review["history"]
            self.reject(raw, receipt(raw), "reserved", **evidence(signed))

    def test_bootstrap_and_hac_unchanged_on_longer_invented_paths(self):
        original = synthetic(28)
        raw, review = fixture(original, "validation")
        # Supply the additional S3B bookkeeping fields for this statistical fixture.
        rows = evaluation.view(raw)
        for j, book in enumerate(rows.values()):
            nav = book["nav"]
            low, peak = 0, 100
            for value in nav or []:
                peak = max(peak, value)
                low = min(low, value/peak-1)
            metrics = dict(sells=0, wins=0, sell_win_rate=None, scheduled=0, stop=0, halt_sale=0,
                           loss_breaches=0, max_drawdown=low if nav else None, measured_months=1,
                           target_months=int(book["monthly"][0] >= .01))
            raw["books"][j].extend(metrics.values())
        raw["columns"].extend(metrics)
        with registry({"validation": review["release_sha256"]}):
            out = analyze_authorized(raw, receipt(raw), block="validation", **evidence(review))
        expected = analyze(original)
        for actual, baseline in zip(out["comparisons"], expected["comparisons"], strict=True):
            self.assertEqual(actual["daily"], baseline["daily"])
        self.assertEqual(out["comparisons"][0]["daily"]["bootstrap"]["valid"], 2000)
        self.assertEqual(out["unsupported"]["adjusted_alpha"]["status"], "unavailable")
