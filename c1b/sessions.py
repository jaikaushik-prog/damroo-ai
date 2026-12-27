"""Independent schedule, exception evidence and mutually exclusive timestamp accounting."""
from collections import Counter
import csv
import json
from datetime import date, timedelta
from statistics import median

from .custody import DOCUMENTS, START, END, require
from .observe import NORMAL, EXTRA, FIRST, FULL

# Weekday holidays (MMDD) in the annual CMTR notices. Muhurat sessions are
# restored explicitly, including those on weekends. Both 2019 polls are additional.
HOLIDAYS = {
    2015: (28337, "0126 0217 0306 0402 0403 0414 0501 0917 0925 1002 1022 1111 1112 1125 1225"),
    2016: (31297, "0126 0307 0324 0325 0414 0415 0419 0706 0815 0905 0913 1011 1012 1031 1114"),
    2017: (33746, "0126 0224 0313 0404 0414 0501 0626 0815 0825 1002 1019 1020 1225"),
    2018: (36475, "0126 0213 0302 0329 0330 0501 0815 0822 0913 0920 1002 1018 1107 1108 1123 1225"),
    2019: (39612, "0304 0321 0417 0419 0501 0605 0812 0815 0902 0910 1002 1008 1028 1112 1225"),
    2020: (42877, "0221 0310 0402 0406 0410 0414 0501 0525 1002 1116 1130 1225"),
    2021: (46623, "0126 0311 0329 0402 0414 0421 0513 0721 0819 0910 1015 1104 1105 1119"),
}
POLL = {date(2019, 4, 29), date(2019, 10, 21)}
BUDGET = {date(2015, 2, 28), date(2020, 2, 1)}
HALT = date(2021, 2, 24)
EXTERNAL = {
    "April election closure (secondary)": "https://zerodha.com/marketintel/bulletin/214493/trading-holiday-on-account-of-lok-sabha-elections-on-april-29-2019",
    "October election closure (NSE copy)": "https://www.achiieversequitiesltd.com/wp-content/uploads/2019/04/MSD42319.pdf",
    "2021 interruption and extension": "https://www.sebi.gov.in/sebi_data/attachdocs/feb-2021/1614256948318.pdf",
    "2021 normal reopening (secondary)": "https://zerodha.com/marketintel/bulletin/285206/trading-halted-on-nse",
    "2017 restart (secondary)": "https://www.business-standard.com/article/markets/trading-resumes-at-nse-after-a-3-hour-technical-glitch-117071000169_1.html",
    "March 2020 first circuit (secondary)": "https://www.businesstoday.in/markets/stocks/story/nifty-slides-market-trading-halted-sensex-trading-252036-2020-03-13",
    "March 2020 second circuit (secondary)": "https://upstox.com/announcements/risk-management/trading-halted-for-45-mins-on-monday-23rd-march-2020/",
}


def leads():
    with (DOCUMENTS / "Fortitude-C1-calendar.csv").open(encoding="utf-8-sig", newline="") as src:
        items = {date.fromisoformat(r["date_ist"]): r for r in csv.DictReader(src)}
    return {d: r for d, r in items.items() if START <= d <= END}


def schedule(exceptions):
    closed = {date(year, int(v[:2]), int(v[2:])) for year, (_, days) in HOLIDAYS.items()
              for v in days.split()} | POLL
    weekdays = {START + timedelta(days=i) for i in range((END - START).days + 1)
                if (START + timedelta(days=i)).weekday() < 5}
    short = {d for d, r in exceptions.items() if r["review_class"] == "muhurat"}
    return (weekdays - closed) | short | BUDGET


def clock(index):
    return f"{index // 12:02}:{index % 12 * 5:02}"


def window_mask(windows):
    result = 0
    for segment in windows.split("|"):
        a, b = [int(x[:2]) * 12 + int(x[3:]) // 5 for x in segment.split("-")]
        require(0 <= a < b <= 288)
        result |= ((1 << (b - a)) - 1) << a
    return result


def runs(mask):
    """Union of observed start labels as half-open ranges, never inferred trading hours."""
    intervals = []
    while mask:
        left = (mask & -mask).bit_length() - 1
        right = left
        while mask & (1 << right):
            mask ^= 1 << right
            right += 1
        intervals.append(clock(left) + "-" + clock(right))
    return intervals


def c1_bridge(c1):
    raw, g = c1["raw"], c1["grid"]
    require(c1["stocks"] == c1["aligned_stocks"] == c1["label_files"]["start"])
    require(not any(raw[k] for k in ("bad_timestamp", "bad_width", "duplicate_rows",
                                     "unaligned_timestamps")))
    require(g["complete"] + g["partial"] + g["absent"] == g["in_span"])
    require(75 * g["in_span"] == g["present_slots"] + g["missing_slots_partial"] + 75 * g["absent"])
    require(g["present_slots"] == g["positive_slots"] + g["zero_slots"] + g["invalid_slots"])
    delta = raw["retained_timestamps"] - g["present_slots"]
    # _slots() discards off-grid keys before the start-label 15:30 key is
    # removed. All residual in-band keys outside the grid fall on review dates.
    buckets = {"prelisting": raw["prelisting_timestamps"], "ordinary_grid": g["present_slots"],
               "opposite_endpoint_any_date": raw["opposite_endpoint"],
               "off_grid_any_date": raw["off_grid"],
               "review_in_band": delta - raw["opposite_endpoint"] - raw["off_grid"]}
    require(sum(buckets.values()) == raw["rows"] and delta == 389_961)
    return {"disjoint_rows": buckets, "outside_ordinary_after_quarantine": delta,
            "source": "Existing C1 counters and slot definitions only",
            "candidate_panel": c1["stocks"] * c1["calendar"]["regular_candidates"],
            "outside_spans": c1["stocks"] * c1["calendar"]["regular_candidates"] - g["in_span"],
            "full_valid_with_zero": g["full_valid"] - g["full_positive"],
            "special_vs_other_review_full_history": None,
            "limit": "C1 did not store date intersections for off-grid rows, endpoints or review subtypes."}


def inspect(panel, counts, c1):
    exc = leads()
    reports = json.loads((DOCUMENTS / "c1b/session_leads.json").read_text())
    require(set(exc) == {date.fromisoformat(x) for x in c1["calendar"]["review_dates"]
                         if START.isoformat() <= x <= END.isoformat()})
    scheduled = schedule(exc)
    observed = set(panel)
    daily = sorted(scheduled | observed)
    # Include missing scheduled ordinary dates as empty elapsed steps. Unexpected
    # dates cannot contribute path windows pending independent confirmation.
    regular = {d for d in scheduled if d not in exc or exc[d]["review_class"] == "regular_saturday"}
    # A data-only anomaly absent from the lead list cannot become a comparable day.
    unanchored = {d for d in regular & observed if not any(
        o.seen == NORMAL and not o.odd for o in panel[d].values())}
    regular -= unanchored
    ledger, clocks = [], {}
    for d in sorted(set(exc) | (scheduled ^ observed) | unanchored):
        lead = exc.get(d, {})
        windows = lead.get("continuous_windows_ist", "")
        if d == HALT:
            windows = "09:15-11:40|15:45-17:00"
        rows = list(panel.get(d, {}).values())
        seen = traded = 0
        for obs in rows:
            seen |= obs.seen
            traded |= obs.positive
        expected = window_mask(windows) if windows else 0
        if expected and d != HALT:
            clocks[d] = expected
        if lead.get("expected_5min_starts"):
            require(int(lead["expected_5min_starts"]) == expected.bit_count())
        evidence = lead.get("evidence", "unconfirmed")
        if d == HALT:
            evidence = "SEBI halt and extended close, secondary reopening time"
        if d == date(2015, 11, 11):
            evidence = "CMTR31047 indexed excerpt plus supplied timetable"
        if d == date(2020, 2, 1):
            evidence = "CMTR43290 rehosted copy, original not retrieved"
        ledger.append({
            "date": str(d), "class": lead.get("review_class", "schedule discrepancy"),
            "evidence": "schedule and secondary trade report" if str(d) in reports else evidence,
            "lead_url": lead.get("source_url", reports.get(str(d))),
            "regular_clock": d in regular, "scheduled_segments": windows or None,
            "expected_starts": expected.bit_count() or None,
            "labels_seen": len(rows), "timestamps": sum(o.seen.bit_count() + o.odd for o in rows),
            "union_observed": runs(seen), "union_positive": runs(traded),
            "median_slots": median(o.seen.bit_count() for o in rows) if rows else None,
            "ordinary_75_labels": sum(o.seen == NORMAL and not o.odd for o in rows),
            "complete_expected_labels": sum(o.seen == expected and not o.odd for o in rows)
            if expected else None,
            "missing_expected_union_slots": (expected & ~seen).bit_count() if expected else None,
            "unexpected_union_slots": (seen & ~expected).bit_count() if expected else None,
            "ordinary_endpoint_pairs": sum(o.slots() & 1 and o.slots() >> 74 for o in rows),
        })
    # Recreate C1 buckets solely for development, crossing the row and date axes.
    cross = {k: Counter(in_band=0, endpoint=0, off_grid=0) for k in
             ("c1_ordinary", "review_short", "review_saturday", "review_other")}
    for d, group in panel.items():
        kind = exc.get(d, {}).get("review_class")
        category = ("review_short" if kind == "muhurat" else "review_saturday" if d in BUDGET
                    else "review_other" if d in exc else "c1_ordinary")
        for o in group.values():
            cross[category]["in_band"] += (o.seen & NORMAL).bit_count()
            cross[category]["endpoint"] += bool(o.seen & EXTRA)
            cross[category]["off_grid"] += (o.seen & ~(NORMAL | EXTRA)).bit_count() + o.odd
    require(counts["rows"] == counts["prelisting"] + counts["duplicates"]
            + sum(c.total() for c in cross.values()))
    require(counts["prelisting"] == c1["raw"]["prelisting_timestamps"])
    summary = {
        "annual_NSE_notices": {str(y): f"https://nsearchives.nseindia.com/content/circulars/CMTR{v[0]}.pdf"
                               for y, v in HOLIDAYS.items()}, "additional_sources": EXTERNAL,
        "schedule_status": "Published schedule with exceptions, not an independent tape of actual prints",
        "expected": len(scheduled), "observed": len(observed), "matched": len(observed & scheduled),
        "missing": sorted(map(str, scheduled - observed)), "unexpected": sorted(map(str, observed - scheduled)),
        "missing_count": len(scheduled - observed), "unexpected_count": len(observed - scheduled),
        "daily_steps": len(daily), "regular_steps": len(regular), "exceptions": ledger,
        "unanchored": sorted(map(str, unanchored)), "development_c1_cross_tab": cross,
        "daily_proxy_note": "Opening and final nominal positive prints. Unresolved ordinary hours are conditional. No overnight calculations.",
    }
    # For unresolved daytime sessions only, use a conditional endpoint test.
    # A split day is never an intraday day, even if both endpoints are present.
    clocks[HALT] = window_mask("09:15-11:40|15:45-17:00")
    return daily, regular, clocks, summary
