"""A4E reconciliation and C4C compatibility. Public dates and invented prices only."""
from collections import Counter
from datetime import date, timedelta
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import a4d_calendar as a4d
import a4e_calendar as ref

ROOT = Path(__file__).resolve().parents[1]
ROWS = ref.calendar()
SLOTS = {r[0]: r[1] for r in ROWS}
DAYS = [date.fromisoformat(d) for d in SLOTS]
ORDINARY = ref.starts(ref.HOURS)


def swap(day, slots):
    return [[d, slots if d == day else s, ok] for d, s, ok in ROWS]


class Notices(unittest.TestCase):
    def test_transcription(self):
        for text, year, count in ((ref.CMTR59722, 2024, 14), (ref.CMTR65587, 2025, 9)):
            found = ref.listed(text)
            self.assertEqual(({d.year for d in found}, len(found)), ({year}, count))
            for day, name in found.items():
                self.assertEqual(day.strftime("%A"), name)
                self.assertLess(day.weekday(), 5)

    def test_three_holidays_were_added_later(self):
        for day in ref.ADDED:
            self.assertLess(day.weekday(), 5)
            self.assertNotIn(day, ref.listed(ref.CMTR59722))
            self.assertNotIn(day, DAYS)

    def test_special_sessions(self):
        show = {d: a4d.windows(SLOTS[d]) for d in map(str, ref.SPECIAL)}
        split = "09:15-10:00, 11:30-12:30"
        self.assertEqual(show, {"2024-01-20": "09:15-15:30", "2024-03-02": split,
                                "2024-05-18": split, "2024-11-01": "18:00-19:00",
                                "2025-02-01": "09:15-15:30"})
        self.assertEqual([str(d) for d in DAYS if d.weekday() > 4],
                         ["2024-01-20", "2024-03-02", "2024-05-18", "2025-02-01"])
        self.assertEqual([d for d, s in SLOTS.items() if s != ORDINARY],
                         ["2024-03-02", "2024-05-18", "2024-11-01"])

    def test_recovery_site_days_are_ordinary(self):
        """CMTR61302, CMTR64204 and CMTR67028: normal hours, only the site changed."""
        for a, b, n in ((date(2024, 3, 26), date(2024, 3, 28), 3),
                        (date(2024, 9, 30), date(2024, 10, 1), 2),
                        (date(2025, 3, 10), date(2025, 3, 13), 4)):
            days = [str(a+timedelta(days=k)) for k in range((b-a).days+1)]
            self.assertEqual([SLOTS[d] for d in days], [ORDINARY]*n)


class Totals(unittest.TestCase):
    def test_totals(self):
        self.assertEqual(Counter(d.year for d in DAYS), {2024: 249, 2025: 163})
        self.assertEqual((len(ROWS), sum(map(len, SLOTS.values()))), (412, 409*75+2*21+12))
        self.assertEqual((DAYS[0], DAYS[-1]), (date(2024, 1, 1), date(2025, 8, 26)))

    def test_regulator_counts_agree(self):
        months = Counter(d.strftime("%Y-%m") for d in DAYS)
        for month, n in ref.SEBI_MONTHS.items():
            cut = ref.AUGUST_AFTER_BLOCK if month == "2025-08" else 0
            self.assertEqual(months[month], n-cut, month)
        year = sum(date(2024, 4, 1) <= d < date(2025, 4, 1) for d in DAYS)
        self.assertEqual(year, ref.SEBI_YEAR_2024_25)
        self.assertEqual(year+sum(ref.SEBI_MONTHS.values())-ref.AUGUST_AFTER_BLOCK, 412)


class Decisions(unittest.TestCase):
    def test_82_scheduled_and_81_usable(self):
        plan = ref.decisions(ROWS)
        usable = [p for p in plan if None not in p]
        self.assertEqual((ref.PREFIX, len(plan), len(usable)), (2207, 82, 81))
        self.assertEqual(plan[0], ("2024-01-03", "2024-01-04", "2024-01-11"))
        self.assertEqual(usable[-1], ("2025-08-12", "2025-08-13", "2025-08-21"))
        self.assertEqual(plan[-1][0], "2025-08-20")

    def test_no_decision_uses_an_unusual_session(self):
        """The budget Saturday is a formation day, but it kept ordinary hours."""
        unusual = {d for d, s in SLOTS.items() if s != ORDINARY}
        used = {d for p in ref.decisions(ROWS) for d in p}
        self.assertFalse(unusual & used)
        self.assertIn("2025-02-01", {p[0] for p in ref.decisions(ROWS)})

    def test_the_project_clock_reads_the_same_plan(self):
        from fortitude.c4a.contract import Session
        from fortitude.c4b.adapter import digest, session_rows
        from fortitude.c4b.engine import Window, development_clock
        from fortitude.c4b.inputs import calendar
        held = calendar(ROWS, (ref.FIRST, ref.LAST))            # the release parser
        self.assertEqual((session_rows(held), digest(session_rows(held))),
                         (ROWS, ref.digest(ROWS)))
        earlier = calendar(a4d.calendar(), (a4d.FIRST, a4d.LAST))
        clock = development_clock()+earlier+held
        w, plan = Window("calendar-only", ref.PREFIX, clock), ref.decisions(ROWS)
        self.assertEqual([str(clock[i].day) for i in w.signals], [p[0] for p in plan])
        self.assertEqual([w.owns(i) for i in w.signals], [None not in p for p in plan])
        self.assertEqual(sum(s.regular for s in held), 409)
        self.assertIsInstance(held[0], Session)


class Reconcile(unittest.TestCase):
    def test_every_single_day_error_is_named(self):
        self.assertEqual(ref.reconcile(ROWS), [])
        day = ref.FIRST
        while day <= ref.LAST:
            iso = day.isoformat()
            bad = ([r for r in ROWS if r[0] != iso] if iso in SLOTS
                   else sorted(ROWS+[[iso, ORDINARY, True]]))
            self.assertEqual([x[:10] for x in ref.reconcile(bad)], [iso])
            day += timedelta(days=1)

    def test_superseded_notices_are_caught(self):
        """The withdrawn January split plan, one missed window, and wrong evening hours."""
        split = SLOTS["2024-03-02"]
        for day, slots in (("2024-01-20", split), ("2024-03-02", split[:9]),
                           ("2024-05-18", ORDINARY), ("2024-11-01", ref.starts(((18, 15), (19, 15)))),
                           ("2024-11-01", ORDINARY)):
            found = ref.reconcile(swap(day, slots))
            self.assertEqual([x[:10] for x in found], [day])
            self.assertIn("expected", found[0])

    def test_command_line(self):
        call = lambda *a: subprocess.run(                                       # noqa: E731
            [sys.executable, "-B", "review_tests/a4e_calendar.py", *a], cwd=ROOT,
            capture_output=True, text=True)
        self.assertEqual(json.loads(call().stdout),
                         dict(sessions=412, starts=30729, scheduled=82, usable=81,
                              sha256=ref.digest(ROWS)))
        with TemporaryDirectory(prefix="A4E-public-") as temp:
            path = Path(temp)/"calendar.json"
            path.write_text(json.dumps(ROWS, indent=1))
            self.assertEqual(call(str(path)).returncode, 0)
            path.write_text(json.dumps(swap("2024-03-02", ORDINARY)))
            bad = call(str(path))
            self.assertEqual((bad.returncode, bad.stdout.strip()), (
                1, "2024-03-02: hours 09:15-15:30, expected 09:15-10:00, 11:30-12:30"))


class Engine(unittest.TestCase):
    """What C4B's ledger, which C4C uses, does on these sessions. One invented stock."""
    SPLIT, EVENING = SLOTS["2024-03-02"], SLOTS["2024-11-01"]

    def run_book(self, special, prices=None, extra=None):
        """Signal at 379, entry due at 380, exit due at 385. `special` maps index to slots."""
        from fortitude.c4a.contract import Session
        from fortitude.c4b.engine import Portfolio, Window, development_clock
        from fortitude.c4b.inputs import Tape
        clock = list(development_clock()[:391])
        for i in range(360, 391):                               # plain days near the signal
            clock[i] = Session(clock[i].day, tuple(special.get(i, ORDINARY)), True)
        tape = Tape()
        for i, s in enumerate(clock):
            row = {k: (100., 101., 99., 100., 5.) for k in s.slots} if s.resolved else {}
            row.update({k: v for k, v in (prices or {}).get(i, {}).items()})
            tape.advance(s, row, bool(row), i >= 380)
        w = Window("invented", 380, tuple(clock))
        frames = {i: {"gate": "ADMIT"} for i in w.signals}
        book = Portfolio(w, "WG", "ATR", "09:20", 20, 0)
        return book.run([tape], frames, {379: {"WG": (0,)}}), tape

    def test_entry_works_on_a_split_session_and_not_in_the_evening(self):
        b, _ = self.run_book({380: self.SPLIT})
        self.assertEqual((b.c["buys"], b.c["missing_entry"]), (1, 0))
        b, _ = self.run_book({380: self.EVENING})
        self.assertEqual((b.c["buys"], b.c["missing_entry"]), (0, 1))

    def test_a_stop_touched_before_the_gap_sells_after_it(self):
        """Low at 09:55, next traded close at 11:30. No sale is invented during the closure."""
        low = (96., 96., 90., 95., 5.)
        b, _ = self.run_book({382: self.SPLIT}, {382: {119: low, 138: (91., 91., 91., 91., 5.)}})
        plain, _ = self.run_book({})
        self.assertEqual((b.c["stop"], b.c["scheduled"], b.held), (1, 0, {}))
        self.assertEqual((plain.c["stop"], plain.c["scheduled"]), (0, 1))
        units = b.bought/100
        self.assertAlmostEqual(float(b.sold/units), 91.0, places=9)

    def test_an_exit_due_in_the_evening_uses_the_first_evening_close(self):
        b, _ = self.run_book({385: self.EVENING}, {385: {216: (97., 97., 97., 97., 5.)}})
        self.assertEqual((b.c["scheduled"], b.held), (1, {}))
        self.assertAlmostEqual(float(b.sold/(b.bought/100)), 97.0, places=9)

    def test_prints_inside_the_gap_are_ignored(self):
        """Pre-open and closing trades fall outside the listed starts."""
        from datetime import datetime
        from fortitude.c4a.contract import Session
        from fortitude.c4b.inputs import Tape, append_split
        tape, day = Tape(), date(2024, 3, 2)
        bar = b"100,101,99,100,5\n"
        stamps = [(9, 15), (9, 55), (10, 0), (11, 15), (11, 30), (12, 25), (12, 40)]
        append_split(tape, [Session(day, tuple(self.SPLIT), True)],
                     iter([(datetime(2024, 3, 2, *t), bar) for t in stamps]), True)
        kept = [k for k in range(111, 160) if tape.quote(0, k)[0]]
        self.assertEqual(kept, [111, 119, 138, 149])
        self.assertEqual((tape.close[0], tape.positive[0], tape.whole[0]), (100.0, 0, 0))


if __name__ == "__main__":
    unittest.main()
