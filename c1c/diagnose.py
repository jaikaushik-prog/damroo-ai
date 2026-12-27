"""C1C. Compare development date prefixes with pinned masks. Print aggregates only."""
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from statistics import median
import gzip
import json
import os
import sys

from c1b.custody import START, END, ID, direct, require, BoundaryError, header_ok
from c1b.observe import EMPTY, FULL, NORMAL, Obs, VERSION, fingerprint
from c1b.sessions import HOLIDAYS, POLL, BUDGET, HALT, window_mask

# Digest of the existing C1B development mask checksum list, not the mixed manifest.
PIN = "08b8cf51d74858428c284dc75dab70e6ac702a29c8cc6cf2081ed0e2b9ea6164"
EPOCH = date(2015, 1, 1)
CUTS = (60, 58, 54)
# Freeze the development subset of C1B's session decisions. Missing ordinary
# sessions consume a step on both clocks. No later calendar is loaded.
SPECIAL = {
    date(2015, 11, 11): "17:45-18:45", date(2016, 10, 30): "18:30-19:30",
    date(2017, 10, 19): "18:30-19:30", date(2018, 11, 7): "17:30-18:30",
    date(2019, 10, 27): "18:15-19:15", date(2020, 11, 14): "18:15-19:15",
    date(2021, 11, 4): "18:15-19:15", HALT: "09:15-11:40|15:45-17:00",
}
REVIEW = {date(2015, 2, 28), date(2015, 3, 16), date(2015, 12, 22), date(2017, 7, 10),
          date(2019, 9, 23), date(2020, 3, 13), date(2020, 3, 23)}


def calendar():
    closed = POLL | {date(y, int(mmdd[:2]), int(mmdd[2:]))
                     for y, (_, codes) in HOLIDAYS.items() if START.year <= y <= END.year
                     for mmdd in codes.split()}
    span = (START + timedelta(days=i) for i in range((END - START).days + 1))
    days = [d for d in span if d in BUDGET or d in SPECIAL or (d.weekday() < 5 and d not in closed)]
    return days, set(days).difference(SPECIAL, REVIEW)


def date_prefixes(stream):
    """Read only the date field, independently of any C1B exclusion or validity mask."""
    header_ok(stream.readline())
    floor, ceiling = START.isoformat().encode(), END.isoformat().encode()
    distinct = set()
    for row in stream:
        day = row[:10]
        if not (floor <= day <= ceiling and row[10:11] == b" "):
            raise BoundaryError()
        distinct.add(day)
    return {date.fromisoformat(key.decode("ascii")) for key in distinct}


def mask_records():
    require((START, END) == (date(2015, 2, 2), date(2021, 12, 31)))
    folder = direct(Path(os.environ["TEMP"]) / "Fortitude-P02-C1B" / VERSION)
    hashes = direct(folder / "checksums.json")
    require(fingerprint(hashes) == PIN)
    allow = json.loads(hashes.read_text(encoding="ascii"))
    for name, digest in allow.items():
        require(ID.fullmatch(name))
        src = direct(folder / (name + ".json.gz"))
        require(src.stat().st_nlink == 1 and fingerprint(src) == digest)
        with gzip.open(src, "rt", encoding="ascii") as stream:
            block = json.load(stream)
        require(block["id"] == name)
        dates = {}
        for iso, masks in block["days"].items():
            d = date.fromisoformat(iso)
            require(START <= d <= END)
            dates[d] = Obs(*masks)
        # Use the development digest in the pinned record, never the mixed manifest.
        csv = direct(folder.parent / "development" / (name + ".csv"))
        require(csv.is_file() and csv.stat().st_nlink == 1)
        require(fingerprint(csv) == block["input_sha256"])
        with csv.open("rb") as stream:
            unfiltered = date_prefixes(stream)
        require(dates.keys() <= unfiltered)
        yield dates, unfiltered


def verify_cycle(days, observed, edges):
    scheduled = set(days)
    missing = scheduled - observed
    flags = {d for d in scheduled if ((d - EPOCH).days + 1) % 101 == 0}
    # Independent calendar construction, including non-trading multiples.
    boundaries = [EPOCH + timedelta(days=i * 101 - 1)
                  for i in range(1, ((END - EPOCH).days + 1) // 101 + 1)]
    boundaries = [d for d in boundaries if START <= d <= END]
    require(flags == scheduled.intersection(boundaries))
    ordered = []
    for i, d in enumerate(days):
        if d in missing:
            ordinal = (d - EPOCH).days + 1
            ordered.append({"day": str(d), "one_based": ordinal, "remainder": ordinal % 101,
                            "both_neighbor_prints": edges[i]})
    return {"day_one": str(EPOCH), "period_days": 101,
            "scheduled": len(days), "observed": len(observed), "missing": ordered,
            "unexpected": len(observed - scheduled), "calendar_multiples": len(boundaries),
            "weekends_skipped": sum(d.weekday() >= 5 and d not in scheduled for d in boundaries),
            "weekend_closures": [str(d) for d in boundaries if d.weekday() >= 5 and d not in scheduled],
            "weekday_closures": [str(d) for d in boundaries if d.weekday() < 5 and d not in scheduled],
            "scheduled_multiples": len(flags), "missing_on_cycle": len(flags & missing),
            "observed_on_cycle": sorted(map(str, observed & flags)),
            "off_cycle_scheduled": len(scheduled - flags),
            "off_cycle_missing": sorted(map(str, missing - flags))}


def valid_day(p):
    if not (p & 1 and p >> 74 and p.bit_count() >= 72):
        return False
    intervals = p & (1 | (p << 1))
    return bool(intervals & (intervals >> 1) & (intervals >> 2) &
                (intervals >> 3) & (intervals >> 4) & (intervals >> 5))


def windows(days, ordinary, endpoints, series):
    """Emit the count within exactly 60 live dates. No previous-available joins."""
    age = reg_age = gap = previous = pairs = inputs = whole = usable = 0
    for i, d in enumerate(days):
        obs = series.get(d, EMPTY)
        seen = bool(obs.seen or obs.odd)
        if seen and gap >= 20:
            age = reg_age = previous = pairs = inputs = whole = usable = 0
        if not age and not seen:
            continue
        gap = 0 if seen else gap + 1
        close = bool(obs.positive & endpoints[d][1])
        paired = bool(previous and close)
        # Today's daily input is possible only with a fresh pair and prior
        # support. A market reference and positive variation remain unverified.
        current = paired and age >= 126 and pairs.bit_count() >= 110
        inputs = ((inputs << 1) | current) & ((1 << 60) - 1)
        pairs = ((pairs << 1) | paired) & ((1 << 126) - 1)
        age += 1
        previous = close
        if d not in ordinary:
            continue
        prior_liquidity = reg_age >= 60 and whole.bit_count() >= 54
        good = valid_day(obs.slots())
        whole = ((whole << 1) | (obs.slots("valid") == FULL)) & ((1 << 60) - 1)
        usable = ((usable << 1) | good) & ((1 << 60) - 1)
        reg_age += 1
        # Require a full 60-step opportunity window after 126 preceding
        # steps even in the less stringent arms. Keep today's pair mandatory.
        ready = age >= 186 and current
        joint = ready and prior_liquidity and good and reg_age >= 126 and usable.bit_count() >= 54
        yield i, inputs.bit_count(), ready, joint


def summarize(series, dates):
    counts = [series[i] for i in dates]
    return {"dates_ge60": sum(n >= 60 for n in counts),
            "pct_ge60": round(100 * sum(n >= 60 for n in counts) / len(counts), 2),
            "median_labels": median(counts), "label_dates": sum(counts),
            "zero_dates": counts.count(0)}


def market_obstructions(days, indices, missing):
    # No estimates for absent rows. Count dates where market absences alone
    # make a threshold impossible, ignoring every security-specific condition.
    blocked = {i for i in range(1, len(days)) if days[i-1] in missing or days[i] in missing}
    obstructed = {n: sum(i in blocked or
                         sum(j in blocked for j in range(i - 59, i + 1)) > 60 - n
                         for i in indices if i >= 185) for n in CUTS}
    return len(blocked), obstructed


def analyze():
    days, ordinary = calendar()
    endpoints = {}
    for d in days:
        mask = window_mask(SPECIAL[d]) if d in SPECIAL else NORMAL
        endpoints[d] = (mask & -mask, 1 << (mask.bit_length() - 1))
    indices = [i for i, d in enumerate(days) if d in ordinary]
    histograms = {name: {n: Counter() for n in CUTS} for name in ("daily_only", "joint")}
    seen, raw_days, edges = set(), set(), Counter()
    retained = checked = 0
    for series, unfiltered in mask_records():
        checked += 1
        retained += bool(series)
        seen.update(series)
        raw_days.update(unfiltered)
        for i in range(1, len(days) - 1):
            if days[i] not in series:
                before, after = days[i-1], days[i+1]
                if (series.get(before, EMPTY).positive & endpoints[before][1]
                        and series.get(after, EMPTY).positive & endpoints[after][0]):
                    edges[i] += 1
        for i, available, ready, joint in windows(days, ordinary, endpoints, series):
            if ready:
                for n in CUTS:
                    if available >= n:
                        histograms["daily_only"][n][i] += 1
                        if joint:
                            histograms["joint"][n][i] += 1
    require(seen == raw_days)
    cycle = verify_cycle(days, raw_days, edges)
    missing = set(days) - raw_days
    blocked, obstructed = market_obstructions(days, indices, missing)
    on_cycle = {d for d in missing if ((d - EPOCH).days + 1) % 101 == 0}
    _, periodic = market_obstructions(days, indices, on_cycle)
    _, other = market_obstructions(days, indices, missing - on_cycle)
    require(not cycle["unexpected"])
    for i in indices:
        for hist in histograms.values():
            require(hist[60][i] <= hist[58][i] <= hist[54][i])
        require(all(histograms["daily_only"][n][i] >= histograms["joint"][n][i] for n in CUTS))
    return {"period": [str(START), str(END)], "calendar": cycle, "regular_steps": len(indices),
            "development_files_verified": checked, "date_union_matches_masks": True,
            "labels_with_masks": retained, "adjacent_market_pair_dates_lost": blocked,
            "after_warmup_regular_steps": sum(i >= 185 for i in indices),
            "blocked_by_market_absences_alone_after_warmup": obstructed,
            "blocked_by_cycle_dates_alone": periodic, "blocked_by_other_dates_alone": other,
            "coverage": {name: {n: summarize(values, indices) for n, values in table.items()}
                         for name, table in histograms.items()},
            "method": ("60 scheduled live sessions through today after 126 preceding sessions. "
                       "A potential input requires adjacent positive-volume final prints and "
                       "110 of 126 prior pairs. Today must qualify. Joint retains C1B intraday "
                       "and prior grid checks. No external index or INR ranking applied."),
            "verified_eligibility": None}


if __name__ == "__main__":
    try:
        if len(sys.argv) != 1:
            raise BoundaryError()
        report = analyze()
    except Exception as exc:
        sys.exit(f"C1C stopped ({type(exc).__name__}). Check the approved development mask cache.")
    print(json.dumps(report, indent=2))
