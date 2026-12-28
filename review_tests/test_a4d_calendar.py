"""A4D reconciliation. Public dates only, no private file and no market record."""
from collections import Counter
from copy import deepcopy
from datetime import date, timedelta
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import a4d_calendar as ref

ROOT = Path(__file__).resolve().parents[1]
ROWS = ref.calendar()
DAYS = [date.fromisoformat(r[0]) for r in ROWS]


def without(day):
    return [r for r in ROWS if r[0] != day]


def plus(day, slots=None):
    return sorted(ROWS+[[day, slots or ref.starts(ref.HOURS), True]])


class Notices(unittest.TestCase):
    def test_transcription(self):
        """The printed weekday catches a mistyped date."""
        for text, year, count in ((ref.CMTR50560, 2022, 13), (ref.CMTR54757, 2023, 15)):
            found = ref.listed(text)
            self.assertEqual(({d.year for d in found}, len(found)), ({year}, count))
            for day, name in found.items():
                self.assertEqual(day.strftime("%A"), name)
                self.assertLess(day.weekday(), 5)

    def test_june_2023_amendment(self):
        self.assertIn(date(2023, 6, 28), DAYS)
        self.assertNotIn(date(2023, 6, 29), DAYS)
        self.assertEqual(sum(d.year == 2023 for d in ref.holidays()), 15)

    def test_both_muhurat_sessions(self):
        rows = {r[0]: r[1] for r in ROWS}
        for day, name in (("2022-10-24", "Monday"), ("2023-11-12", "Sunday")):
            self.assertEqual(date.fromisoformat(day).strftime("%A"), name)
            clock = [f"{k//12}:{k%12*5:02d}" for k in rows[day]]
            self.assertEqual((len(clock), clock[0], clock[-1]), (12, "18:15", "19:10"))
        self.assertEqual([str(d) for d in DAYS if d.weekday() > 4], ["2023-11-12"])
        self.assertEqual(sum(len(s) != 75 for s in rows.values()), 2)

    def test_ordinary_hours(self):
        clock = [f"{k//12:02d}:{k%12*5:02d}" for k in ref.starts(ref.HOURS)]
        self.assertEqual((len(clock), clock[0], clock[-1]), (75, "09:15", "15:25"))


class Totals(unittest.TestCase):
    def test_claimed_totals(self):
        year = Counter(d.year for d in DAYS)
        plain = Counter(d.year for d, r in zip(DAYS, ROWS) if len(r[1]) == 75)
        self.assertEqual((year[2022], year[2023]), (248, 246))
        self.assertEqual((plain[2022], plain[2023]), (247, 245))
        self.assertEqual((len(ROWS), sum(len(r[1]) for r in ROWS)), (494, 36924))

    def test_regulator_counts_agree(self):
        """SEBI's own number of NSE trading days, which is independent of the notices."""
        early = sum(d < date(2022, 4, 1) for d in DAYS)
        middle = sum(date(2022, 4, 1) <= d < date(2023, 4, 1) for d in DAYS)
        self.assertEqual(early, ref.SEBI_YEARS["2021-22"]-ref.SEBI_APR_DEC_2021)
        self.assertEqual(middle, ref.SEBI_YEARS["2022-23"])
        months = Counter(d.strftime("%Y-%m") for d in DAYS)
        for month, n in ref.SEBI_MONTHS.items():
            self.assertEqual(months[month], n, month)
        self.assertEqual(early+middle+sum(ref.SEBI_MONTHS.values()), 494)

    def test_totals_alone_cannot_catch_the_june_change(self):
        """The unamended calendar has the same totals, so dates must be compared."""
        old = sorted(without("2023-06-28")+[["2023-06-29", ref.starts(ref.HOURS), True]])
        self.assertEqual((len(old), sum(len(r[1]) for r in old)), (494, 36924))
        self.assertEqual(len(ref.decisions(old)), 99)
        self.assertEqual(len(ref.reconcile(old)), 2)


class Decisions(unittest.TestCase):
    def test_99_scheduled_and_98_usable(self):
        plan = ref.decisions(ROWS)
        usable = [p for p in plan if None not in p]
        self.assertEqual((len(plan), len(usable)), (99, 98))
        self.assertEqual(plan[0], ("2022-01-04", "2022-01-05", "2022-01-12"))
        self.assertEqual(usable[-1], ("2023-12-19", "2023-12-20", "2023-12-28"))
        self.assertEqual(plan[-1][0], "2023-12-27")

    def test_the_2023_muhurat_session_is_a_formation_day(self):
        """So 98 decisions fit the calendar, but only 97 fall on a regular session."""
        special = {str(d) for d in ref.MUHURAT}
        hit = [p for p in ref.decisions(ROWS) if special & set(p)]
        self.assertEqual(hit, [("2023-11-12", "2023-11-13", "2023-11-21")])
        usable = [p for p in ref.decisions(ROWS) if None not in p]
        self.assertEqual(sum(p[0] not in special for p in usable), 97)

    def test_a_signal_on_a_muhurat_session_opens_nothing(self):
        """The engine's own rule, on 62 invented names with an evening signal session."""
        import test_a3e_inputs as invented
        from fortitude.c4a.contract import Session
        from fortitude.c4b.engine import Window, development_clock
        from fortitude.c4b.formation import form
        world = invented.World(last=384)
        clock = list(development_clock()[:385])
        clock[384] = Session(clock[384].day, tuple(ref.starts(ref.MUHURAT_HOURS)), True)
        for s in world.panel:
            s.resets, s.positive[384], s.whole[384] = set(), 0, 0
        frames, plans = form(Window("invented", 380, tuple(clock)), world.panel)
        self.assertEqual((frames[379]["gate"], len(frames[379]["stocks"])), ("ADMIT", 62))
        self.assertEqual((frames[384]["gate"], frames[384]["stocks"]), ("MISSING_CURRENT_MARKET", []))
        self.assertEqual({q: list(p) for q, p in plans.items()}, {"60": [379], "58": [379]})

    def test_the_project_engine_reads_the_same_plan(self):
        """Only the clock code is called. No reader, portfolio or approval."""
        from fortitude.c4a.contract import Session
        from fortitude.c4b.engine import Window, development_clock
        prefix = development_clock()
        self.assertEqual((len(prefix), prefix[-1].day), (ref.PREFIX, date(2021, 12, 31)))
        clock = prefix+tuple(Session(date.fromisoformat(d), tuple(s), ok) for d, s, ok in ROWS)
        w = Window("calendar-only", ref.PREFIX, clock)
        plan = ref.decisions(ROWS)
        self.assertEqual([str(clock[i].day) for i in w.signals], [p[0] for p in plan])
        self.assertEqual([w.owns(i) for i in w.signals], [None not in p for p in plan])
        self.assertEqual(sum(s.regular for s in clock[ref.PREFIX:]), 492)

    def test_the_release_parser_accepts_the_reference(self):
        from fortitude.c4b.adapter import digest, session_rows
        from fortitude.c4b.inputs import calendar
        parsed = calendar(deepcopy(ROWS), (ref.FIRST, ref.LAST))
        self.assertEqual(session_rows(parsed), ROWS)
        self.assertEqual(digest(session_rows(parsed)), ref.digest(ROWS))


class Reconcile(unittest.TestCase):
    def test_reference_matches_itself(self):
        self.assertEqual(ref.reconcile(ROWS), [])

    def test_every_single_day_error_is_named(self):
        present, day = {r[0] for r in ROWS}, ref.FIRST
        while day <= ref.LAST:
            iso = day.isoformat()
            found = ref.reconcile(without(iso) if iso in present else plus(iso))
            self.assertEqual([x[:10] for x in found], [iso])
            day += timedelta(days=1)

    def test_wrong_hours_flags_and_order(self):
        def change(day, slots=None, ok=True):
            return [[d, slots or s, ok] if d == day else [d, s, r] for d, s, r in ROWS]
        full, evening = ref.starts(ref.HOURS), ref.starts(ref.MUHURAT_HOURS)
        for bad in (change("2022-10-24", full), change("2023-11-12", evening[:-1]),
                    change("2022-06-01", full[1:]), change("2022-06-01", ok=False),
                    ROWS[:1]+ROWS, [ROWS[1], ROWS[0], *ROWS[2:]]):
            self.assertEqual(len(ref.reconcile(bad)), 1)

    def test_command_line(self):
        call = lambda *a: subprocess.run(                                       # noqa: E731
            [sys.executable, "-B", "review_tests/a4d_calendar.py", *a], cwd=ROOT,
            capture_output=True, text=True)
        self.assertEqual(json.loads(call().stdout),
                         dict(sessions=494, starts=36924, scheduled=99, usable=98,
                              sha256=ref.digest(ROWS)))
        with TemporaryDirectory(prefix="A4D-public-") as temp:
            path = Path(temp)/"calendar.json"
            path.write_text(json.dumps(ROWS))
            self.assertEqual(call(str(path)).returncode, 0)
            path.write_text(json.dumps(without("2023-06-28")))
            bad = call(str(path))
            self.assertEqual((bad.returncode, bad.stdout.strip()),
                             (1, "2023-06-28: missing, the exchange was open"))


if __name__ == "__main__":
    unittest.main()
