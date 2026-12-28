"""Invented aggregates and public calendars only. No runner or real stream access."""
import csv
from dataclasses import replace
from datetime import date, timedelta
from io import BytesIO
import json
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from c1b.custody import BoundaryError
from c5b import evidence as e, prepare as p, report
from fortitude.c4b.inputs import calendar


def invented(arm="WG"):
    b = dict.fromkeys(e.METRICS, 0)
    b.update(minimum=60, execution="09:20", fee_bp=20, slippage_bp=0, arm=arm, sizing="ATR",
             monthly=[0, .02, None, -.01], monthly_pnl=[0, 2, None, -1], measured_months=3,
             gross=None, halt=None, nav=[123], private_id="do-not-export",
             reasons=dict(status="unresolved", orders=1, exact_roll=0,
                          decisions=dict.fromkeys(e.REASONS, 0) | {"hidden": "do-not-export"}))
    return b


class Evidence(unittest.TestCase):
    def test_refuse_foreign_source_or_block(self):
        for raw in (dict(block="alpha"), dict(block="reserved"),
                    dict(block="validation", provenance=dict(source="synthetic"))):
            with self.assertRaises(BoundaryError):
                e.project(raw, {})

    def test_months_and_projection(self):
        out = e.project_book(invented())
        self.assertEqual([out[k+"_months"] for k in ("positive", "negative", "flat", "missing")],
                         [1, 1, 1, 1])
        self.assertEqual(out["positive_rate"], 1/3)
        self.assertNotIn("nav", out)
        self.assertNotIn("do-not-export", json.dumps(out))
        self.assertIsNone(out["gross"])
        with self.assertRaises(BoundaryError):
            e.project_book(invented() | {"measured_months": 2})

    def test_no_measurable_months(self):
        b = e.project_book(invented() | dict(monthly=[None], monthly_pnl=[None], measured_months=0))
        self.assertIsNone(b["positive_rate"])
        self.assertEqual(b["missing_months"], 1)
        self.assertIn("—", report.monthly(["2000-01"], [b]))

    def test_signed_differences_keep_rates_and_counts(self):
        a = e.project_book(invented() | dict(fees=.03, volatility=None, sells=3, wins=1))
        b = e.project_book(invented("W0") | dict(fees=.05, sells=6, wins=3))
        lookup = {(*e.PRIMARY, k["arm"]): k for k in (a, b)}
        pair = dict(zip(e.SETTINGS, e.PRIMARY), pair="WG-W0", lift_pp=None, exposure_gap_pp=0)
        row = e.contrast(pair, lookup)
        self.assertEqual(row["delta"]["fees"], -.02)
        self.assertIsNone(row["delta"]["volatility"])
        self.assertEqual([c["sells"] for c in row["counts"]], [3, 6])
        self.assertEqual(row["delta"]["sells"], -3)
        self.assertIn("WG-W0", report.differences([row]))

    @patch.object(e, "render", return_value="<p>Invented</p>")
    def test_archive_determinism_and_nulls(self, _):
        data = dict(books=[e.project_book(invented())], months=["a", "b", "c", "d"])
        body = e.package(data)
        self.assertEqual(body, e.package(data))
        with ZipFile(BytesIO(body)) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()), {"books.csv", "monthly.csv", "report.html", "dashboard.json"})
            self.assertEqual(json.loads(z.read("dashboard.json")), data)
            rows = list(csv.DictReader(z.read("monthly.csv").decode().splitlines()))
            self.assertEqual([r["net_return"] for r in rows], ["0", "0.02", "", "-0.01"])
            self.assertTrue(all(b"do-not-export" not in z.read(f) for f in z.namelist()))
        with self.assertRaises(ValueError):
            e.package(data | dict(extra=float("nan")))
        with self.assertRaises(ValueError):
            e.package(data | dict(months=["a"]))

    @patch.object(e, "render", return_value="<p>Invented</p>")
    def test_redaction_guard(self, _):
        for unsafe in ("1"*64, "C4C-"+"VAL-fiction", "C4C-"+"RES-fiction", "/home/private"):
            with self.assertRaises(BoundaryError):
                e.package(dict(books=[e.project_book(invented())], months=list("abcd"), note=unsafe))


class Preparation(unittest.TestCase):
    def test_public_calendar_and_phase(self):
        rows, triples = p.reference()
        target = calendar(rows, (date(2024, 1, 1), date(2025, 8, 26)))
        history = tuple(replace(target[0], day=date(2000, 1, 1)+timedelta(days=i)) for i in range(2207))
        prefix, earlier = history[:1713], history[1713:]
        p.check_window(prefix, earlier, target, triples)
        self.assertEqual(triples[0], ("2024-01-03", "2024-01-04", "2024-01-11"))
        self.assertEqual(triples[-2][2], "2025-08-21")
        self.assertIsNone(triples[-1][2])
        for bad in (triples[:-1], list(reversed(triples))):
            with self.assertRaises(BoundaryError):
                p.check_window(prefix, earlier, target, bad)
        with self.assertRaises(BoundaryError):
            p.check_window(prefix, earlier[:-1], target, triples)

    def test_prefix_preserved_without_registration(self):
        part = dict(name="validation", manifest="a"*64, calendar="b"*64)
        old = dict(schema="fortitude.c4b.release.v1", owner="Jai", id="sample", prefix_sha256="0"*64,
                   engine_sha256="1"*64, python="fiction", target="validation", history=["development"],
                   parts=[part])
        release = dict(schema="fortitude.c4c.release.v1", inputs=old, engine_sha256="2"*64)
        info = dict(c4b_sha256="1"*64, python="fiction")
        draft = p.candidate(release, [], [["X", 0, "3"*64]], "test", info)
        self.assertEqual(old["parts"], [part])
        self.assertEqual(draft["inputs"]["history"], ["development", "validation"])
        self.assertEqual(draft["inputs"]["parts"][0], part)
        self.assertEqual(draft["inputs"]["target"], "reserved")
        self.assertEqual(draft["engine_sha256"], release["engine_sha256"])
        with self.assertRaises(BoundaryError):
            p.candidate(release, [], [], "sample", info)


if __name__ == "__main__":
    unittest.main()
