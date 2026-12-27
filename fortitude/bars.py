"""Read one development CSV and reduce its observations to five-minute slots."""

import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from math import isfinite
from operator import itemgetter
from pathlib import Path
from typing import NamedTuple

HEADER = ("date", "open", "high", "low", "close", "volume")
IST = timezone(timedelta(hours=5, minutes=30))
OPEN = 9 * 60 + 15
SLOTS = 75
FULL = (1 << SLOTS) - 1
LISTED = {"360ONE": date(2019, 9, 19)}  # RESEARCH.md, issuer's listing date
# Public 1:1 bonus events, with the preceding session and ex-date. See README.
BONUS_PAIRS = {
    "RELIANCE": (date(2024, 10, 25), date(2024, 10, 28)),
    "HDFCBANK": (date(2025, 8, 25), date(2025, 8, 26)),
}
RATIOS = (1.5, 2, 3, 4, 5, 10)


class AuditError(ValueError):
    """Input errors safe to show without paths, tickers or source rows."""


class Masks(NamedTuple):
    # Bit 0 always represents the interval beginning at 09:15 after alignment.
    present: int
    valid: int
    positive: int


@dataclass
class Security:
    counts: Counter = field(default_factory=Counter)
    offsets: Counter = field(default_factory=Counter)
    quarantine_years: Counter = field(default_factory=Counter)
    label: str = "ambiguous"
    days: dict[date, Masks] = field(default_factory=dict)
    extra: set[date] = field(default_factory=set)
    # Keep only candidate counts and dates, never prices, for the calendar check.
    gaps: dict[tuple[date, date], bool] = field(default_factory=dict)
    intraday: Counter = field(default_factory=Counter)

    @property
    def aligned(self):
        return self.label in ("start", "end") and not self.offsets["naive"]


def _read_rows(path, result):
    """Group one file at a time so noncontiguous duplicates cannot escape."""
    days = defaultdict(dict)
    counts = result.counts
    previous = None
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = [s.strip().lower() for s in next(reader, [])]
        if sorted(header) != sorted(HEADER):
            raise AuditError("Expected one date/open/high/low/close/volume CSV per security.")
        columns = itemgetter(*(header.index(name) for name in HEADER))
        for row in reader:
            if not row:
                continue
            counts["rows"] += 1
            if len(row) != 6:
                counts["bad_width"] += 1
                continue
            raw, o, h, low, c, v = columns(row)
            try:
                if len(raw.strip()) < 16:
                    raise ValueError
                stamp = datetime.fromisoformat(raw.strip())
                offset = stamp.utcoffset()
                if offset is not None:
                    stamp = stamp.astimezone(IST)
            except (ValueError, OverflowError):
                counts["bad_timestamp"] += 1
                continue
            # Naive wall times are provisional only. Do not mix them with
            # confirmed timestamps when aligning stocks.
            if offset is None:
                result.offsets["naive"] += 1
                stamp = stamp.replace(tzinfo=IST)
            else:
                result.offsets[offset] += 1
            if previous is not None and stamp < previous:
                counts["out_of_order"] += 1
            previous = stamp
            try:
                bar = tuple(map(float, (o, h, low, c, v)))
                op, hi, lo, close, volume = bar
                if volume == 0:
                    counts["zero_volume"] += 1
                if not (0 < lo <= op <= hi and lo <= close <= hi and isfinite(hi)):
                    counts["bad_price"] += 1
                    if min(op, hi, lo, close) <= 0:
                        counts["nonpositive_price"] += 1
                    raise ValueError
                if not (0 <= volume and isfinite(volume)):
                    counts["bad_volume"] += 1
                    raise ValueError
                if volume == 0 and hi == lo:
                    counts["valid_flat_zero_volume"] += 1
            except ValueError:
                counts["bad_ohlcv"] += 1
                bar = None
            day = days[stamp.date()]
            clock = stamp.time()
            if clock in day:
                counts["duplicate_rows"] += 1
                if bar is not None and bar == day[clock]:
                    counts["identical_repeats"] += 1
                else:
                    # A conflict invalidates the first observation too.
                    day[clock] = None
                    counts["conflicting_or_invalid_repeats"] += 1
            else:
                day[clock] = bar
    return days


def _slots(day):
    """Preserve both candidate endpoints until file-level label inference."""
    slots = {}
    for stamp, bar in day.items():
        minutes = stamp.hour * 60 + stamp.minute - OPEN
        if not (stamp.second or stamp.microsecond or minutes % 5) and 0 <= minutes <= 5 * SLOTS:
            slots[minutes // 5] = bar
    return slots


def _large(ratio):
    return ratio <= 0.8 or ratio >= 1.2


def scan(item: tuple[str, Path]) -> Security:
    symbol, path = item
    result = Security()
    counts = result.counts
    days = _read_rows(path, result)
    listing = LISTED.get(symbol)
    sessions = {}
    bonus_pair = BONUS_PAIRS.get(symbol)
    for day in sorted(days):
        bars = days.pop(day)
        if listing and day < listing:
            counts["prelisting_timestamps"] += len(bars)
            counts["prelisting_dates"] += 1
            result.quarantine_years[day.year] += len(bars)
            continue
        slots = _slots(bars)
        sessions[day] = slots
        counts["retained_timestamps"] += len(bars)
        if len(slots) != len(bars):
            counts["off_grid"] += len(bars) - len(slots)
            result.extra.add(day)
        elif day.weekday() < 5 and len(slots) == SLOTS:
            if SLOTS not in slots:
                counts["start_grids"] += 1
            if 0 not in slots:
                counts["end_grids"] += 1
    start, end = counts["start_grids"], counts["end_grids"]
    if start or end:
        result.label = "mixed" if start and end else ("start" if start else "end")
    if not result.aligned:
        return result

    shift = int(result.label == "end")
    prior = None
    for day, slots in sessions.items():
        unexpected = 0 if shift else SLOTS
        if unexpected in slots:
            result.extra.add(day)
            counts["opposite_endpoint"] += 1
            del slots[unexpected]
        present = valid = positive = 0
        for index, bar in slots.items():
            bit = 1 << (index - shift)
            present |= bit
            if bar is None:
                continue
            valid |= bit
            if bar[4] == 0:
                continue
            positive |= bit
            prev = slots.get(index - 1)
            if prev and prev[4] and _large(bar[3] / prev[3]):
                result.intraday[day] += 1
        result.days[day] = Masks(present, valid, positive)
        first, last = slots.get(shift), slots.get(shift + SLOTS - 1)
        if prior and first and first[4]:
            prior_day, close = prior
            ratio = first[0] / close
            if bonus_pair == (prior_day, day):
                counts["bonus_pairs_checked"] += 1
                counts["bonus_near_unchanged"] += 0.95 <= ratio <= 1.05
                counts["bonus_near_half"] += 0.475 <= ratio <= 0.525
            if _large(ratio):
                result.gaps[prior_day, day] = any(
                    abs(ratio / r - 1) <= 0.02 or abs(ratio * r - 1) <= 0.02
                    for r in RATIOS
                )
        prior = (day, last[3]) if last and last[4] else None
    return result
