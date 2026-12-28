"""A4F: is C4C ready for one validation run? Invented prices, public dates, published text.

Adds to test_a4c_acceptance.py what the C4E repairs made testable. Nothing here approves a
release, calls the historical entry point or looks for private data. CalendarRehearsal takes
a few minutes. Run from the repository root:
    python -B -m unittest discover -s review_tests -p "test_a4f*.py"
"""
from array import array
from copy import deepcopy
from datetime import date, datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest import mock

import a4c_oracle as oracle
import a4d_calendar as a4d
import test_a3e_execution as base
import test_a4c_acceptance as a4c

ROOT = Path(__file__).resolve().parents[1]
ENGINE = "f2b18f0800dd594cbfcd2c3a3f23508c360af0dfc66dae374e639d5d8b0da223"   # C4C at 75ee3d9
RUNNER = "75ee3d93243b317457b5dccdf2904cf000d642c6"
PROTOCOL = "3390933a0a91897c1287043065f2b7740f3a65bb59cef54d3805ed888977f83b"  # R5A, no revision
FOLDERS = ("fortitude", "c1b", "c1c", "r2", "r3a", "r3b", "r4a", "r4c", "config", "examples")
REGISTRIES = {"fortitude/c4b/approvals.py", "fortitude/c4c/approvals.py"}


class Fingerprint(unittest.TestCase):
    """A4C-1, beyond the import check: files read as data, and files that do not exist yet."""
    def bound(self):
        from fortitude.c4b.adapter import engine_files
        from fortitude.c4c import adapter, core
        return set(engine_files()) | set(core.REFERENCE) | set(adapter.CODE)

    def test_every_repository_file_opened_by_a_run_is_bound(self):
        script = (
            "import sys; seen = []\n"
            "sys.addaudithook(lambda e, a: seen.append(str(a[0])) if e == 'open' else None)\n"
            "from fortitude.c4c import adapter, parity\n"
            "import fortitude.c3b.guarded, fortitude.c4c.__main__\n"
            "adapter.synthetic('alpha')\n"
            "print('\\n'.join(seen))")
        done = subprocess.run([sys.executable, "-B", "-c", script], cwd=ROOT, text=True,
                              capture_output=True)
        self.assertEqual(done.returncode, 0, done.stderr[-500:])
        opened = {Path(p).resolve() for p in done.stdout.splitlines()}
        inside = {p.relative_to(ROOT).as_posix() for p in opened if p.is_relative_to(ROOT)}
        source = {re.sub(r"__pycache__/(\w+)\.cpython-\d+\.pyc", r"\1.py", p) for p in inside}
        source = {p for p in source if (ROOT/p).is_file()}
        self.assertGreater(len(source), 50)
        # preflight compares this one with its own pinned digest instead. Attacked below.
        self.assertEqual(source-self.bound()-REGISTRIES, {"examples/c3c/aggregate.json"})

    def test_weight_change_cap_change_and_new_package_file_are_refused(self):
        """The two attacks from A4C, then an initializer added where none exists today."""
        script = ("from fortitude.c4c.adapter import preflight\n"
                  "print(preflight()['engine_sha256'])")
        attacks = {
            "": "",
            "r4c/__init__.py": "\nfrom . import formation as f\n_o = f.order\n"
                               "f.order = lambda s, i, w: _o(s, i, (1,2,1,2) if w==(2,2,1,1) else w)\n",
            "fortitude/c3c/__init__.py": "\nfrom . import engine\nengine.CAP *= 2\n",
            "examples/__init__.py": "\n", "config/c3c.json": " ",
            "examples/c3c/aggregate.json": " ", "r4c/PROTOCOL.md": " "}
        with TemporaryDirectory(prefix="A4F-copy-") as temp:
            for name in FOLDERS:
                shutil.copytree(ROOT/name, Path(temp)/name,
                                ignore=shutil.ignore_patterns("__pycache__"))
            for name, text in attacks.items():
                path = Path(temp)/name
                old = path.read_bytes() if name and path.exists() else None
                if name:
                    path.write_bytes((old or b"")+text.encode())
                done = subprocess.run([sys.executable, "-B", "-c", script], cwd=temp, text=True,
                                      capture_output=True)
                with self.subTest(name or "unchanged"):
                    self.assertEqual(done.stdout.strip() == ENGINE, not name)
                if name and old is None:
                    path.unlink()
                elif name:
                    path.write_bytes(old)

    def test_published_digest_is_the_running_one(self):
        from fortitude.c4c.adapter import preflight
        checks = json.loads((ROOT/"examples/c4c/checks.json").read_text())
        info = preflight()
        self.assertEqual((info["engine_sha256"], checks["engine_sha256"]), (ENGINE, ENGINE))
        self.assertEqual(info["approved"], sorted(a4c.OWNER["fortitude.c4c"]))
        # The registry is outside the fingerprint, so approving a release changes no engine code.
        from fortitude.c4c import adapter
        with mock.patch.object(adapter, "APPROVED", {}):
            self.assertEqual(preflight(), info | {"approved": []})


class Outages(unittest.TestCase):
    """A4C-2 through written files, the reader and the exported report."""
    def lists(self, target, silent=(), empty_volume=()):
        """Run the shipped example with chosen sessions emptied or given only zero volume."""
        from fortitude.c4a.formation import Fiction
        from fortitude.c4c import adapter
        from fortitude.c4b.report import unobserved_sessions

        class Quiet(Fiction):
            def __call__(self, i, clock):
                day, rows = super().__call__(i, clock)
                if i in silent:
                    rows = {}
                elif i in empty_volume:
                    rows = {n: {k: (*v[:4], 0.0) for k, v in r.items()} for n, r in rows.items()}
                return day, rows
        with mock.patch.object(adapter, "Fiction", Quiet):
            w, panel, provenance = adapter.example(target)
        got = unobserved_sessions(w, panel, provenance)
        return w, got["history_unobserved"], got["target_unobserved"]

    def test_each_empty_session_is_named_on_its_own_side(self):
        w, history, target = self.lists("alpha", silent=(300, 385))
        self.assertEqual(w.lo, 380)
        self.assertEqual(target, [w.sessions[385].day.isoformat()])
        self.assertEqual(history, ["2000-05-10", w.sessions[300].day.isoformat()])

    def test_an_earlier_block_becomes_history(self):
        w, history, target = self.lists("beta", silent=(385, 398))
        self.assertEqual(w.lo, 398)                 # the first session of the new block
        self.assertEqual(target, [w.sessions[398].day.isoformat()])
        self.assertEqual(history, ["2000-05-10", w.sessions[385].day.isoformat()])

    def test_known_limit_zero_volume_rows_count_as_observed(self):
        """Documented in C4E. A session of empty bars is not listed, so do not rely on it."""
        _, history, target = self.lists("alpha", empty_volume=(385,))
        self.assertEqual((history, target), (["2000-05-10"], []))

    def test_missing_evidence_is_an_error_on_real_data(self):
        from types import SimpleNamespace as NS
        from fortitude.c4b.report import unobserved_sessions
        w = a4c.bind()["engine"].Window("validation", 1, a4c.bind()["engine"].development_clock()[:3])
        for masks in ([None], [b""], [b"\1\1\1", None], [b"\1\1"]):
            with self.assertRaises(Exception):
                unobserved_sessions(w, [NS(seen=m) for m in masks], dict(source="historical"))
        self.assertEqual(unobserved_sessions(w, [NS(seen=b"\0\1\0")], dict(source="historical")),
                         dict(history_unobserved=[str(w.sessions[0].day)],
                              target_unobserved=[str(w.sessions[2].day)]))


class Parity(unittest.TestCase):
    """A4C-3. Would C4E's comparison have noticed an error? And do its figures add up?"""
    @classmethod
    def setUpClass(cls):
        from fortitude.c4b.formation import form
        from fortitude.c4c import adapter
        cls.w, cls.panel, _ = adapter.example("alpha")
        cls.frames, cls.plans = form(cls.w, cls.panel)
        cls.ids = {j: 3*j for j in range(len(cls.panel))}      # dense keys, same order
        cls.reference = []
        for i, f in cls.frames.items():
            stocks = [[cls.ids[r[0]], *r[1:]] for r in f["stocks"]]
            policies = {}
            for q in ("60", "58"):
                want = oracle.arms(stocks, int(q))
                if want is None:
                    continue
                scores = {r[0]: r[2:7] for r in stocks if r[1] >= int(q)}
                short, raw = ([j for j in ids[:-(-3*len(ids)//10)] if scores[j][c] > 0]
                              for c in (1, 0)
                              for ids in [sorted(scores, key=lambda j: (-scores[j][c], j))])
                policies[q] = dict(mask=sorted(scores), short=short, raw_short=raw, picks={
                    k: list(want[a]) for k, a in dict(F="F", B="B", M="M", **{
                        "134": "O2", "124": "O3", "123": "O4"}).items()})
            cls.reference.append(dict(i=i, pool=f["pool"], gate=f["gate"], stocks=stocks,
                                      policies=policies))

    def compare(self, reference=None, frames=None, plans=None):
        from examples.c4e.parity import compare
        return compare(self.w, frames or self.frames, plans or self.plans,
                       reference or self.reference, self.ids)

    def test_an_independent_reference_matches(self):
        out = self.compare()
        self.assertEqual(out["rows"], sum(len(f["stocks"]) for f in self.reference))
        self.assertGreater(out["rows"], 0)

    def test_every_planted_error_stops_the_comparison(self):
        at = next(n for n, f in enumerate(self.reference) if f["policies"])
        i, caught = self.reference[at]["i"], 0

        def row(k, change):
            def go(f):
                f[i]["stocks"][7][k] = change(f[i]["stocks"][7][k])
            return go
        nudge = lambda x: x*(1+2e-16) if x*(1+2e-16) != x else x*(1+4e-16)      # noqa: E731
        engine = {**{f"column {k}": row(k, nudge) for k in range(2, 8)},
                  "count": row(1, lambda n: n-1),
                  "row lost": lambda f: f[i]["stocks"].pop(),
                  "rows swapped": lambda f: f[i]["stocks"].reverse(),
                  "gate": lambda f: f[i].update(gate="DISCRETIONARY_BLOCK" if f[i]["gate"] == "ADMIT"
                                                else "ADMIT"),
                  "pool": lambda f: f[i].update(pool=f[i]["pool"]+1),
                  "signal lost": lambda f: f.pop(i)}
        for name, plant in engine.items():
            frames = deepcopy(self.frames)
            plant(frames)
            with self.subTest(name), self.assertRaises(Exception):
                self.compare(frames=frames)
            caught += 1
        for q in self.reference[at]["policies"]:
            for arm in ("F", "B", "M", "MG", "U", "R", "O1", "O2", "O3", "O4", "O5"):
                plans = deepcopy(self.plans)
                plans[q][i][arm] = plans[q][i][arm][::-1]
                with self.subTest(q=q, arm=arm), self.assertRaises(Exception):
                    self.compare(plans=plans)
                caught += 1
        with mock.patch("fortitude.c4c.core.WG", (1, 2, 2, 1)), self.assertRaises(Exception):
            self.compare()                          # C4C ranks with other weights
        self.assertGreaterEqual(caught, 23)

    def test_published_figures_are_consistent(self):
        text = (ROOT/"Fortitude-C4E.md").read_text(encoding="utf8")
        r3b = (ROOT/"Fortitude-R3B.md").read_text(encoding="utf8")
        for part in ("73,413 ordered stock rows, 267 gates and 267 pool sizes matched",
                     "117 eligible panels at 60/60 and 263 at 58/60", "4,182 C4B and 1,900 C4C",
                     "| Total including verification | 980.4 |", "603.5 MiB"):
            self.assertIn(part, text)
        self.assertIn("| 60/60 | 32,693 | 117 |", r3b)          # published before C4E
        self.assertIn("| 58/60 | 73,386 | 263 |", r3b)
        self.assertIn("| 54/60 diagnostic only | 73,413 |", r3b)
        panels = 117+263
        self.assertEqual((panels*11+2, panels*5), (4182, 1900))  # 11 arms, one passive list each
        self.assertLessEqual(818.9+155.3, 980.4)


class Protocol(unittest.TestCase):
    def test_r5a_changed_only_its_runner_revision(self):
        """PROTOCOL is the digest of R5A as frozen in 6c1e1c6, with the revision blanked."""
        text = (ROOT/"Fortitude-R5A.md").read_text(encoding="utf8")
        self.assertEqual(text.count(RUNNER), 1)
        blank = text.replace(RUNNER, "REV").encode()
        self.assertEqual(sha256(blank).hexdigest(), PROTOCOL)

    def test_the_runner_uses_the_settings_r5a_names(self):
        from fortitude.c4c import core
        self.assertEqual((core.W0, core.WG), ((1, 1, 1, 1), (2, 2, 1, 1)))
        self.assertEqual(list(core.LABEL.values()), ["W0", "B", "M", "MG", "WG"])
        self.assertEqual(set(core.RULES), {"60", "58"})
        self.assertEqual(set(core.GRID), {(t, f, s) for t in ("09:20", "09:25")
                                          for f in (20, 40) for s in (0, 5, 10)})


class SignOff(unittest.TestCase):
    """What R5D's calendar review can take from public evidence, fixed before any run."""
    HISTORY = "3e5d9bae33d28bee5a50f6747288db1bc87d68cb792c80f0c00d65e6d4d638a3"   # 1,713 dates
    TARGET = "e09fb935979041a83dd6935cbc3f4877d55b4f8c8271e216084845543c8d2b8a"    # 494 dates
    GAPS = "961cf46335e6520cf83d9355e8aaa9086bf107a3afba4961551bcb4a78521bad"      # 18 dates
    PREDICTED = ["2022-03-10", "2022-09-28", "2023-04-18", "2023-07-28", "2023-11-06"]

    @classmethod
    def setUpClass(cls):
        from fortitude.c4b.engine import development_clock
        clock, rows = development_clock(), a4d.calendar()
        cls.history, cls.target = [str(s.day) for s in clock], [r[0] for r in rows]
        cls.regular = [s.regular for s in clock]+[len(r[1]) == 75 for r in rows]
        audit = json.loads((ROOT/"outputs/c1c-diagnosis.json").read_text(encoding="utf8"))
        cls.gaps = [m["day"] for m in audit["calendar"]["missing"]]

    def cycle(self, live):
        """C1C's pattern: every 101st calendar day, counting 1 January 2015 as day 1."""
        days = (date(2015, 1, 1)+timedelta(days=101*k-1) for k in range(1, 40))
        return [str(d) for d in days if str(d) in set(live)]

    def eligible(self, gaps, signals, allowed):
        """Signals with a complete enough 60-return window if whole-market gaps were all."""
        days = self.history+self.target
        bad = {days.index(d) for d in gaps}
        return [i for i in signals if self.regular[i] and i not in bad
                and sum(j in bad or j-1 in bad for j in range(i-59, i+1)) <= allowed]

    def test_public_digests(self):
        for dates, n, want in ((self.history, 1713, self.HISTORY), (self.target, 494, self.TARGET),
                               (self.gaps, 18, self.GAPS)):
            self.assertEqual((len(dates), a4d.digest(dates)), (n, want))

    def test_the_pattern_explains_development_and_predicts_five_validation_gaps(self):
        self.assertEqual(set(self.gaps)-set(self.cycle(self.history)), {"2016-01-01"})
        self.assertLessEqual(set(self.cycle(self.history)), set(self.gaps))
        self.assertEqual(self.cycle(self.target), self.PREDICTED)

    def test_expected_coverage_if_the_pattern_continues(self):
        """The rule reproduces R3B's published 117 panels before it is applied to 2022-2023."""
        development = [i for i in range(self.history.index("2016-08-08"), 1713) if i % 5 == 4]
        self.assertEqual((len(development), len(self.eligible(self.gaps, development, 0))), (267, 117))
        inside = [i for i in range(1712, 2207-6) if i % 5 == 4]
        both = self.gaps+self.PREDICTED
        self.assertEqual([len(inside), len(self.eligible(both, inside, 0)),
                          len(self.eligible(both, inside, 2))], [98, 35, 95])


class CalendarRehearsal(unittest.TestCase):
    """The true 2022-2023 session list and seam, with invented prices for 65 invented names.

    The invented history starts at session 1330. Target rows pass through the release
    parser as text. No release record, registry, vault or file is involved.
    """
    ORIGIN, SILENT = 1330, (1713+301, 1713+452)
    PAUSE = range(1713+200, 1713+226)                # 26 sessions, so the identity resets
    DEAD, LISTED = 1713+333, 1713+120

    @classmethod
    def setUpClass(cls):
        from examples.c3a.fixture import NAMES, session
        from fortitude.c4b.engine import Window, development_clock
        from fortitude.c4b.inputs import Tape, append_split, calendar
        from fortitude.c4c import report
        prefix = development_clock()
        target = calendar(a4d.calendar(), (a4d.FIRST, a4d.LAST))
        clock = cls.clock = prefix+target
        cls.w = Window("invented", len(prefix), clock)
        n = len(NAMES)+3                             # a late listing, a copy that dies, a blank
        cls.panel = [Tape() for _ in range(n)]
        cls.truth = [base.Tape() for _ in range(n)]
        text, prior = [[] for _ in range(n)], {}
        for i, s in enumerate(clock):
            quotes = session(i-cls.ORIGIN, True, prior) if i >= cls.ORIGIN else {}
            quotes = [quotes.get(k) for k in NAMES]+[quotes.get(NAMES[k]) for k in (3, 5)]+[None]
            for j, q in enumerate(quotes):
                gone = (i in cls.SILENT or q is None or j == 60 and i in cls.PAUSE
                        or j == 62 and i < cls.LISTED or j == 63 and i >= cls.DEAD)
                rows, op = {}, q and q.opening
                if not gone:
                    for k, px, volume in zip(s.slots, q.closes, q.volume):
                        if (i+j+k) % 997 == 0:
                            volume = 0.0             # an untraded interval
                        rows[k] = op, max(op, px)*1.0005, min(op, px)*.9995, px, volume
                        op = px
                if i < len(prefix):
                    cls.panel[j].advance(s, rows, bool(rows), False)
                    continue
                if s.resolved and rows:
                    good = {k: v for k, v in rows.items() if v[4] and (i, j, k) != (1800, 9, 130)}
                    cls.truth[j].bars[i] = {k: (v[3], v[2]) for k, v in good.items()}
                    if s.slots[-1] in good:
                        cls.truth[j].close[i] = good[s.slots[-1]][3]
                stamp = lambda k: datetime(s.day.year, s.day.month, s.day.day, k//12, k%12*5)  # noqa: E731,B023
                if rows:
                    text[j].append((stamp(108), b"1,1,1,1,1\n"))           # pre-open print
                    for k, v in rows.items():
                        v = (v[0], v[2], v[1], *v[3:]) if (i, j, k) == (1800, 9, 130) else v
                        text[j].append((stamp(k), (",".join(map(str, v))+"\n").encode()))
                        if k == 140:                 # an off-grid row
                            text[j].append((stamp(k)+timedelta(minutes=1), b"9,9,9,9,9\n"))
                    text[j].append((stamp(s.slots[-1]+3), b"1,1,1,1,1\n"))  # closing session
        for tape, rows in zip(cls.panel, text):
            rows.sort(key=lambda r: r[0])
            append_split(tape, target, iter(rows), True)
        cls.truth[60].resets = {cls.PAUSE.stop}
        for tape, truth in zip(cls.panel, cls.truth):
            truth.atr = {i: v for i, v in tape.atr.items() if v is not None}
            truth.close[len(prefix)-1] = tape.close[len(prefix)-1]
        cls.frames, plans = report.form(cls.w, cls.panel)
        cls.plans = report.extend(cls.frames, plans)
        cls.runs = report.simulate(cls.w, cls.panel, cls.frames, cls.plans)
        cls.r = report.aggregate(cls.w, cls.panel, cls.frames, cls.plans, cls.runs,
                                 dict(source="synthetic"))

    def test_decisions_follow_the_public_calendar(self):
        plan = a4d.decisions(a4d.calendar())
        self.assertEqual([str(self.clock[i].day) for i in self.w.signals], [p[0] for p in plan])
        self.assertEqual((len(plan), len(self.r["rejected"])), (99, 1))
        self.assertEqual((len(self.r["calendar"]), len(self.r["months"])), (494, 24))

    def test_the_diwali_decision_opens_nothing_and_later_exits_still_work(self):
        i = next(i for i, s in enumerate(self.clock) if s.day == date(2023, 11, 12))
        self.assertEqual((self.frames[i]["gate"], self.frames[i]["stocks"]),
                         ("MISSING_CURRENT_MARKET", []))
        self.assertTrue(all(i not in p for p in self.plans.values()))

    def test_outages_and_picks(self):
        audit = self.r["audit"]
        self.assertEqual(audit["target_unobserved"], [str(self.clock[i].day) for i in self.SILENT])
        blank = [*range(self.ORIGIN), self.ORIGIN+92]
        self.assertEqual(audit["history_unobserved"], [str(self.clock[i].day) for i in blank])
        self.assertEqual([i for t in self.panel for i in sorted(t.resets)], [self.PAUSE.stop])
        ranked = 0
        for i, f in self.frames.items():
            for q in ("60", "58"):
                want = oracle.arms(f["stocks"], int(q))
                self.assertEqual(want is None, i not in self.plans[q])
                if want:
                    self.assertEqual(self.plans[q][i], {a: want[a] for a in (*a4c.CONTROL, "WG")})
                    ranked += 1
        self.assertGreater(ranked, 100)

    def test_books_match_an_independent_ledger(self):
        grid = [list(s.slots) if s.resolved else [] for s in self.clock]
        lo, stop, fills = self.w.lo, self.w.stop, 0
        with mock.patch.object(base, "GRID", grid), mock.patch.object(
                base, "DAYS", [s.day for s in self.clock]):
            for q, arm, when, fee, slip in (("58", "WG", "09:20", 20, 0), ("58", "F", "09:20", 20, 0),
                                            ("58", "M", "09:25", 40, 10), ("60", "WG", "09:20", 20, 0)):
                mine = oracle.BlockLedger(lo, stop, self.truth, self.frames, self.plans[q], arm=arm,
                                          when=when, fee=fee, slip=slip).run()
                engine = a4c.bind()["engine"].Portfolio(self.w, arm, "ATR", when, fee, slip)
                engine.run(self.panel, self.frames, self.plans[q])
                self.assertIsNone(base.agree(engine, mine), (q, arm))
                shown = next(b for b in self.r["books"] if b[:4] == [int(q), when, fee, slip]
                             and b[5] == {"F": "W0"}.get(arm, arm))
                end = dict(zip(self.r["columns"], shown))["end_nav"]
                self.assertEqual(end is None, mine.nav[-1] is None)
                if end is not None:
                    self.assertAlmostEqual(end, float(mine.nav[-1]), places=6)
                fills += mine.n["buys"]
        self.assertGreater(fills, 200)

    def test_report_arithmetic(self):
        self.wg, self.ranked, self.compared = True, (*a4c.CONTROL, "WG"), ("F", "WG", "B", "M")
        a4c.check_report(self, self.r, self.clock, self.w.lo)

    def review(self):
        """R5D's calendar record and the matching report, with fictional release digests."""
        r, lo = deepcopy(self.r), self.w.lo
        days = [str(s.day) for s in self.clock]
        r.update(block="validation", provenance=dict(
            source="historical", history=["development"], release_sha256="a"*64))
        return r, dict(schema="fortitude.r5d.calendar.v1", block="validation",
                       release_sha256="a"*64, history=days[:lo], target=days[lo:],
                       **{k: list(r["audit"][k]) for k in ("history_unobserved",
                                                           "target_unobserved")})

    def test_r5d_accepts_c4e_output_and_refuses_a_wrong_review(self):
        """The date checks alone. The approval path stays closed."""
        from c1b.custody import BLOCKS
        from r5b.calendar_audit import verify_clock
        r, good = self.review()
        self.assertEqual(verify_clock(r, good, BLOCKS), dict(
            status="verified", history_sessions=1713, target_sessions=494,
            history_unobserved_count=self.ORIGIN+1, target_unobserved_count=2))
        h, t = good["history"], good["target"]
        before, inside = good["history_unobserved"], good["target_unobserved"]
        for name, wrong in {
                "target day lost": dict(target=t[:-1]), "history day lost": dict(history=h[1:]),
                "target day changed": dict(target=[*t[:-1], "2023-12-30"]),
                "outage lost": dict(target_unobserved=inside[1:]),
                "outage added": dict(target_unobserved=sorted([*inside, t[9]])),
                "history outage lost": dict(history_unobserved=before[1:]),
                "outage on the wrong side": dict(history_unobserved=[*before, inside[0]],
                                                 target_unobserved=inside[1:]),
                "null list": dict(target_unobserved=None),
                "another release": dict(release_sha256="b"*64),
                "another block": dict(block="reserved")}.items():
            with self.subTest(name), self.assertRaises(ValueError):
                verify_clock(r, {**good, **wrong}, BLOCKS)

    def test_known_limit_r5d_does_not_compare_ordinary_history_dates(self):
        """The report omits them, so sign-off must check SignOff.HISTORY instead."""
        from c1b.custody import BLOCKS
        from r5b.calendar_audit import verify_clock
        r, review = self.review()
        k = review["history"].index("2021-02-26")
        review["history"][k] = "2021-02-27"          # a Saturday without trading
        self.assertEqual(verify_clock(r, review, BLOCKS)["status"], "verified")
        self.assertNotEqual(a4d.digest(review["history"]), SignOff.HISTORY)

    def test_full_length_report_passes_s3b_and_r5d_statistics(self):
        """Moved back 28 years so that it stays on the open synthetic route."""
        from r5b import analyze
        from submission.evaluation import verify
        back = lambda d: d and f"{int(d[:4])-28}{d[4:]}"                        # noqa: E731
        r = deepcopy(self.r)
        r.update(block="alpha", calendar=list(map(back, r["calendar"])),
                 months=list(map(back, r["months"])), provenance=dict(
                     source="synthetic", history=["formation"], python="3.13.14",
                     release_sha256="a"*64, engine_sha256=ENGINE))
        for k in ("history_unobserved", "target_unobserved"):
            r["audit"][k] = list(map(back, r["audit"][k]))
        for rows, columns, name in (("books", "columns", "halt"),
                                    ("halt_splits", "halt_columns", "trigger")):
            at = r[columns].index(name)
            for row in r[rows]:
                row[at] = back(row[at])
        self.assertEqual(len(verify(r)), 120)
        out = analyze(r)
        self.assertEqual((out["sessions"], out["scheduled"], len(out["comparisons"])), (494, 99, 120))
        self.assertEqual(out["calendar_audit"]["target_unobserved_count"], 2)
        self.assertIn("partial_marks", {f for c in out["comparisons"] for f in c["flags"]})


if __name__ == "__main__":
    unittest.main()
