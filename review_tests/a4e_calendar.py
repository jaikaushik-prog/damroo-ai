"""A4E: the NSE equity calendar for 1 January 2024 to 26 August 2025, from exchange notices only.

Same method and output shape as A4D. No private file, reserved data or market record is used.
Sources and hashes are in A4E-calendar.md. Print the counts, or compare a calendar file:
    python -B review_tests/a4e_calendar.py [calendar.json]
"""
from datetime import date, timedelta
import json
import sys

import a4d_calendar as a4d
from a4d_calendar import HOURS, digest, listed, starts

FIRST, LAST = date(2024, 1, 1), date(2025, 8, 26)
PREFIX = a4d.PREFIX+len(a4d.calendar())      # development, then A4D's 494 validation sessions

CMTR59722 = """
2024-01-26 Friday  2024-03-08 Friday  2024-03-25 Monday  2024-03-29 Friday
2024-04-11 Thursday  2024-04-17 Wednesday  2024-05-01 Wednesday  2024-06-17 Monday
2024-07-17 Wednesday  2024-08-15 Thursday  2024-10-02 Wednesday  2024-11-01 Friday
2024-11-15 Friday  2024-12-25 Wednesday"""
CMTR65587 = """
2025-02-26 Wednesday  2025-03-14 Friday  2025-03-31 Monday  2025-04-10 Thursday
2025-04-14 Monday  2025-04-18 Friday  2025-05-01 Thursday  2025-08-15 Friday
2025-08-27 Wednesday"""                                   # later 2025 holidays are out of range
ADDED = {date(2024, 1, 22): "CMTR60338", date(2024, 5, 20): "CMTR61518",
         date(2024, 11, 20): "CMTR64960"}                 # closed after the annual list

SPLIT = ((9, 15), (10, 0)), ((11, 30), (12, 30))          # primary site, then recovery site
SPECIAL = {                                               # date: notice, trading windows
    date(2024, 1, 20): ("MSD60340", (HOURS,)),            # replaced the split plan of MSD59999
    date(2024, 3, 2): ("MSD60677", SPLIT),
    date(2024, 5, 18): ("MSD61893", SPLIT),
    date(2024, 11, 1): ("CMTR64628", (((18, 0), (19, 0)),)),
    date(2025, 2, 1): ("CMTR65729", (HOURS,))}

# SEBI Bulletin, "Trends in Cash Segment of NSE", number of trading days only.
SEBI_YEAR_2024_25 = 249
SEBI_MONTHS = {"2024-01": 22, "2024-02": 21, "2024-03": 19, "2025-04": 19, "2025-05": 21,
               "2025-06": 21, "2025-07": 23, "2025-08": 19}
AUGUST_AFTER_BLOCK = 2                                    # 28 and 29 August 2025, 27 is closed


def holidays():
    return set(listed(CMTR59722)) | set(listed(CMTR65587)) | set(ADDED)


def calendar():
    closed, out, day = holidays(), [], FIRST
    while day <= LAST:
        if day in SPECIAL:
            out.append([day.isoformat(), [k for w in SPECIAL[day][1] for k in starts(w)], True])
        elif day.weekday() < 5 and day not in closed:
            out.append([day.isoformat(), starts(HOURS), True])
        day += timedelta(days=1)
    return out


def decisions(rows):
    return a4d.decisions(rows, PREFIX)


def reconcile(rows):
    return a4d.reconcile(rows, calendar())


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], "rb") as stream:
            problems = reconcile(json.load(stream))
        print("\n".join(problems) or "Matches the exchange notices")
        sys.exit(bool(problems))
    table, plan = calendar(), decisions(calendar())
    print(json.dumps(dict(sessions=len(table), starts=sum(len(r[1]) for r in table),
                          scheduled=len(plan), usable=sum(None not in p for p in plan),
                          sha256=digest(table))))
