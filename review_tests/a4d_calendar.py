"""A4D: the 2022-2023 NSE equity calendar, transcribed from exchange notices only.

No project code, private file or market record is used to build it. Sources and hashes are in
A4D-calendar.md. Print the counts, or compare a calendar file with this reference:
    python -B review_tests/a4d_calendar.py [calendar.json]
"""
from datetime import date, timedelta
from hashlib import sha256
import json
import sys

FIRST, LAST = date(2022, 1, 1), date(2023, 12, 31)
PREFIX = 1713                                # live sessions from 2015-02-02 to 2021-12-31
WARM = 379                                   # first index with enough history for a signal

# Weekday holidays as printed, with the printed day name.
CMTR50560 = """
2022-01-26 Wednesday  2022-03-01 Tuesday  2022-03-18 Friday  2022-04-14 Thursday
2022-04-15 Friday  2022-05-03 Tuesday  2022-08-09 Tuesday  2022-08-15 Monday
2022-08-31 Wednesday  2022-10-05 Wednesday  2022-10-24 Monday  2022-10-26 Wednesday
2022-11-08 Tuesday"""
CMTR54757 = """
2023-01-26 Thursday  2023-03-07 Tuesday  2023-03-30 Thursday  2023-04-04 Tuesday
2023-04-07 Friday  2023-04-14 Friday  2023-05-01 Monday  2023-06-28 Wednesday
2023-08-15 Tuesday  2023-09-19 Tuesday  2023-10-02 Monday  2023-10-24 Tuesday
2023-11-14 Tuesday  2023-11-27 Monday  2023-12-25 Monday"""
CMTR57285 = date(2023, 6, 28), date(2023, 6, 29)          # holiday moved from, to
MUHURAT = {date(2022, 10, 24): "CMTR54023", date(2023, 11, 12): "CMTR59124"}
HOURS = (9, 15), (15, 30)                                 # CMTR57270, item 2.2
MUHURAT_HOURS = (18, 15), (19, 15)                        # both notices, normal market

# SEBI Bulletin, "Trends in Cash Segment of NSE", number of trading days only.
SEBI_YEARS = {"2021-22": 248, "2022-23": 249, "2023-24": 246}
SEBI_APR_DEC_2021 = 187
SEBI_MONTHS = {"2023-04": 17, "2023-05": 22, "2023-06": 21, "2023-07": 21, "2023-08": 22,
               "2023-09": 20, "2023-10": 20, "2023-11": 21, "2023-12": 20}


def listed(text):
    words = text.split()
    return {date.fromisoformat(d): name for d, name in zip(words[::2], words[1::2])}


def starts(hours):
    """Five-minute bar starts, as five-minute steps from midnight. The close is excluded."""
    (a, b), (c, d) = hours
    return list(range((60*a+b)//5, (60*c+d)//5))


def holidays():
    moved, to = CMTR57285
    return (set(listed(CMTR50560)) | set(listed(CMTR54757))) - {moved} | {to}


def calendar():
    """[[day, slots, resolved]] in the order and shape of the release format."""
    closed, out, day = holidays(), [], FIRST
    while day <= LAST:
        if day in MUHURAT:
            out.append([day.isoformat(), starts(MUHURAT_HOURS), True])
        elif day.weekday() < 5 and day not in closed:
            out.append([day.isoformat(), starts(HOURS), True])
        day += timedelta(days=1)
    return out


def decisions(rows, prefix=PREFIX):
    """(signal, entry, exit) for every scheduled fifth close, None where past the block."""
    days, out = [r[0] for r in rows], []
    for i in range(max(prefix-1, WARM), prefix+len(days)):
        if i % 5 == 4:
            k = i-prefix
            out.append(tuple(days[k+n] if k+n < len(days) else None for n in (0, 1, 6))
                       if k >= 0 else ("prior close", days[0], days[5]))
    return out


def windows(slots):
    """Five-minute starts as readable trading windows, such as 09:15-15:30."""
    out = []
    for k in slots:
        if out and out[-1][1] == k:
            out[-1][1] = k+1
        else:
            out.append([k, k+1])
    return ", ".join(f"{a//12:02d}:{a%12*5:02d}-{b//12:02d}:{b%12*5:02d}" for a, b in out)


def reconcile(rows, reference=None):
    """Every difference between a calendar and the reference, as readable lines."""
    want, found, last = {r[0]: r[1:] for r in reference or calendar()}, [], ""
    seen = set()
    for day, slots, resolved in rows:
        if day <= last:
            found.append(f"{day}: repeated or out of order")
        last = max(last, day)
        seen.add(day)
        if day not in want:
            found.append(f"{day}: listed, but the exchange was closed")
        elif list(slots) != want[day][0]:
            found.append(f"{day}: hours {windows(slots)}, expected {windows(want[day][0])}")
        if resolved is not True:
            found.append(f"{day}: hours marked unresolved, the notices settle them")
    return found+[f"{d}: missing, the exchange was open" for d in want if d not in seen]


def digest(rows):
    return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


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
