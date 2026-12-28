"""A4G on invented files only. Prices are random bytes, dates are public."""
from collections import Counter
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import unittest.mock

import a4d_calendar as a4d
import a4g_signoff as tool

ROOT = Path(__file__).resolve().parents[1]
CLOCK = a4d.calendar()
TARGET = [r[0] for r in CLOCK]
JUNK = b"\xff\x00not a price\xfe,,?\n"               # decoding this as text or a number fails


class Public(unittest.TestCase):
    def test_notices_are_transcribed_with_the_right_weekdays(self):
        counts = {}
        for notice, text in tool.NOTICES.items():
            days = tool.listed(text)
            counts[notice] = len(days)
            self.assertEqual(len({d.year for d in days}), 1)
            for day, name in days.items():
                self.assertEqual(day.strftime("%A"), name.rstrip("*"))
                self.assertTrue(day.weekday() < 5 or name.endswith("*"))
            self.assertEqual(sum(n.endswith("*") for n in days.values()), 1)
        self.assertEqual(list(counts.values()), [15, 16, 13, 16, 16, 13, 14])

    def test_history_from_notices_equals_the_engine_clock(self):
        """Built without project code, then compared with it."""
        from fortitude.c4b.adapter import digest
        from fortitude.c4b.engine import development_clock
        mine = tool.history()
        self.assertEqual(mine, [str(s.day) for s in development_clock()])
        self.assertEqual(digest(mine), tool.DIGESTS["history"])         # same convention
        years = Counter(d[:4] for d in mine)
        self.assertEqual(sum(years.values()), 1713)

    def test_gaps_match_c1c_and_its_pattern(self):
        audit = json.loads((ROOT/"outputs/c1c-diagnosis.json").read_text(encoding="utf8"))
        self.assertEqual([m["day"] for m in audit["calendar"]["missing"]], tool.C1C_GAPS)
        step = lambda d: ((date.fromisoformat(d)-date(2015, 1, 1)).days+1) % 101          # noqa: E731
        self.assertEqual([d for d in tool.C1C_GAPS if step(d)], ["2016-01-01"])
        self.assertEqual([d for d in tool.history() if not step(d) and d not in tool.C1C_GAPS], [])
        self.assertEqual([d for d in TARGET if not step(d)], tool.PREDICTED)
        self.assertLessEqual(set(tool.C1C_GAPS), set(tool.history()))

    def test_any_changed_date_is_refused(self):
        with unittest.mock.patch.object(tool, "C1C_GAPS", tool.C1C_GAPS[1:]):
            with self.assertRaises(tool.Stop):
                tool.public()
        with unittest.mock.patch.object(tool, "ELECTIONS", set()), self.assertRaises(tool.Stop):
            tool.public()


class Private(unittest.TestCase):
    """The whole procedure on 497 invented streams, most of them empty."""
    GONE = [*tool.PREDICTED[:4], "2022-05-09"]       # one prediction wrong, one gap unpredicted

    def setUp(self):
        temp = TemporaryDirectory(prefix="A4G-invented-")
        self.addCleanup(temp.cleanup)
        self.top = Path(temp.name)
        self.data, self.release, self.out = (self.top/x for x in ("validation", "release", "out"))
        for folder in (self.data, self.release, self.out, self.top/"reserved"):
            folder.mkdir()
        live = [d for d in TARGET if d not in self.GONE]
        row = lambda d, t: f"{d} {t}+05:30,".encode()+JUNK                       # noqa: E731
        self.rows = {f"S{n:03}": [] for n in range(497)}
        self.rows["S000"] = [row(d, "09:15:00") for d in live[::2]]
        self.rows["S001"] = [row(d, t) for d in live[1::2] for t in ("09:15:00", "15:25:00")]
        self.rows["S002"] = [row(live[7], "08:59:59")]                           # pre-open only
        self.rows["S002"] += [row("2023-11-12", "09:20:00")]                    # before Muhurat hours
        self.write()

    def write(self, clock=None, **files):
        manifest = []
        for key, rows in {**self.rows, **files}.items():
            raw = tool.HEADER+b"\n"+b"".join(rows)
            (self.data/(key+".csv")).write_bytes(raw)
            manifest.append([key, len(rows), sha256(raw).hexdigest()])
        part = dict(name="validation")
        for kind, value in (("manifest", manifest), ("calendar", clock or CLOCK)):
            raw = json.dumps(value).encode()
            (self.release/f"validation.{kind}.json").write_bytes(raw)
            part[kind] = sha256(raw).hexdigest()
        self.record(dict(target="validation", history=["development"], parts=[part]))

    def record(self, inputs):
        self.inputs = inputs
        (self.release/"release.json").write_text(json.dumps(dict(engine_sha256="0"*64,
                                                                 inputs=inputs)))

    def call(self, *args):
        return subprocess.run([sys.executable, "-B", "review_tests/a4g_signoff.py", *map(str, args)],
                              cwd=ROOT, capture_output=True, text=True)

    def scan(self, data=None, out=None):
        return self.call("scan", data or self.data, self.release, out or self.out)

    def refused(self, done, word):
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn(word, done.stderr)
        self.assertNotRegex(done.stderr, r"Traceback|S\d{3}|A4G-invented")       # nothing private

    def test_end_to_end_and_agreement_with_c4e_and_r5d(self):
        (self.data/"UNLISTED.csv").write_bytes(b"POISON")
        done = self.scan()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotRegex(done.stdout, r"20\d\d-")                             # dates stay in the file
        found = json.loads((self.out/"empty-sessions.json").read_text())
        self.assertEqual(found["target_unobserved"], sorted(self.GONE))
        self.assertEqual((found["predicted_but_observed"], found["not_predicted"]),
                         (["2023-11-06"], ["2022-05-09"]))
        done = self.call("review", self.release, self.out)
        self.assertEqual(done.returncode, 0, done.stderr)
        doc = json.loads((self.out/"calendar-review.json").read_text())

        # C4E's reader and definition on the same bytes. Its price decoder rejects the junk
        # and still counts the session as observed.
        from c1b.custody import BLOCKS
        from fortitude.c4b.adapter import digest
        from fortitude.c4b.engine import Window, development_clock
        from fortitude.c4b.inputs import Tape, append_split, calendar, split_rows
        from fortitude.c4b.report import unobserved_sessions
        from r5b.calendar_audit import verify_clock
        self.assertIn(digest(doc), done.stdout)
        bounds = a4d.FIRST, a4d.LAST
        clock, panel = calendar(CLOCK, bounds), []
        for key in ("S000", "S001", "S002", "S003"):
            path, tape = self.data/(key+".csv"), Tape()
            with path.open("rb") as stream:
                append_split(tape, clock, split_rows(stream, len(self.rows[key]), sha256(
                    path.read_bytes()).hexdigest(), bounds), True)
            panel.append(tape)
        from types import SimpleNamespace as NS
        gaps, prefix = set(tool.C1C_GAPS), development_clock()
        seen = [bytearray(str(s.day) not in gaps for s in prefix)+t.seen for t in panel]
        w = Window("validation", 1713, prefix+clock)
        audit = unobserved_sessions(w, [NS(seen=s) for s in seen], dict(source="historical"))
        report = dict(audit=audit, calendar=TARGET, first_index=1713, block="validation",
                      signals=[i for i in range(1712, 2207) if i % 5 == 4],
                      provenance=dict(source="historical", history=["development"],
                                      release_sha256=doc["release_sha256"]))
        self.assertEqual(verify_clock(report, doc, BLOCKS), dict(
            status="verified", history_sessions=1713, target_sessions=494,
            history_unobserved_count=18, target_unobserved_count=5))
        self.assertEqual(doc["release_sha256"],
                         sha256((self.release/"release.json").read_bytes()).hexdigest())

    def test_existing_evidence_is_never_overwritten(self):
        self.assertEqual(self.scan().returncode, 0)
        self.refused(self.scan(), "earlier scan")
        self.assertEqual(self.call("review", self.release, self.out).returncode, 0)
        self.refused(self.call("review", self.release, self.out), "FileExistsError")

    def test_wrong_folders_are_refused(self):
        self.refused(self.scan(data=self.top/"reserved"), "unexpected folder")
        self.refused(self.scan(out=ROOT), "outside the repository")
        self.record({**self.inputs, "target": "reserved"})
        self.refused(self.scan(), "not a validation release")

    def test_damaged_streams_are_refused(self):
        good = self.rows["S001"]
        cases = {"unordered": [good[1], good[0]], "repeated": [good[0]]*2,
                 "no zone": [b"2022-01-04 09:15:00,"+JUNK]}
        for name, rows in cases.items():
            with self.subTest(name):
                self.write(S001=rows)
                self.refused(self.scan(), "malformed or unordered")
        for day in ("2022-01-26", "2021-12-31", "2024-01-01"):
            with self.subTest(day):
                self.write(S003=[f"{day} 09:15:00+05:30,".encode()+JUNK])
                self.refused(self.scan(), "not exchange sessions")
        self.write()
        (self.data/"S001.csv").write_bytes(tool.HEADER+b"\n"+good[0])
        self.refused(self.scan(), "differs from the manifest")
        (self.data/"S001.csv").unlink()
        self.refused(self.scan(), "missing or linked")
        self.assertEqual(list(self.out.iterdir()), [])

    def test_calendar_and_release_changes_are_refused(self):
        self.write(clock=CLOCK[1:])
        self.refused(self.scan(), "differs from the exchange notices")
        self.write()
        self.assertEqual(self.scan().returncode, 0)
        path = self.release/"validation.manifest.json"
        path.write_bytes(path.read_bytes()+b"\n")
        self.refused(self.call("review", self.release, self.out), "not in the release")
        self.write(S005=[f"{TARGET[0]} 09:15:00+05:30,".encode()+JUNK])           # a new release
        self.refused(self.call("review", self.release, self.out), "other files")

    def test_source_neither_parses_prices_nor_imports_the_engine(self):
        text = (ROOT/"review_tests/a4g_signoff.py").read_text(encoding="utf8")
        self.assertNotRegex(text, r"\bfloat\(|split\(b|line\[|import (c1|r\d|fortitude)")


if __name__ == "__main__":
    unittest.main()
