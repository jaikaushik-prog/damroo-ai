"""C1. Aggregate an explicitly designated, flat development directory offline."""

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from statistics import median

from .bars import FULL, SLOTS, AuditError, Masks, Security, scan

RESERVED = re.compile(
    r"hold[-_ ]?out|held[-_ ]?out|unseen|reserved|validation|"
    r"(?:^|[_. -])(test|final|oos)(?:[_. -]|$)", re.I
)
EMPTY = Masks(0, 0, 0)


def offset_label(offset):
    if offset == "naive":
        return "naive"
    seconds = offset.total_seconds()
    hours, leftover = divmod(abs(seconds), 3600)
    minutes, rest = divmod(leftover, 60)
    label = f"{'+' if seconds >= 0 else '-'}{int(hours):02}:{int(minutes):02}"
    return label if not rest else f"{label}:{rest:09.6f}"


def development_files(folder: Path) -> dict[str, Path]:
    # Check names before touching the directory. Never follow links or recurse.
    folder = folder.absolute()
    if any(RESERVED.search(part) for part in folder.parts):
        raise AuditError("Reserved input name. Supply only a development directory.")
    if any(p.is_symlink() or p.is_junction() for p in (*reversed(folder.parents), folder)):
        raise AuditError("Use a direct development directory without links.")
    files = {}
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() not in {".csv", ".xlsx", ".xls", ".xlsb"}:
            continue
        if RESERVED.search(path.name) or path.is_symlink() or path.is_junction():
            raise AuditError("Reserved or linked input detected. Isolate development CSVs.")
        if not path.is_file() or path.suffix.lower() != ".csv":
            raise AuditError("The supplied format is CSV. Export workbooks separately.")
        symbol = re.sub(r"_(?:5m|5min)$", "", path.stem.strip().upper(), flags=re.I)
        symbol = symbol.removesuffix(".NS").removesuffix("-EQ")
        if not re.fullmatch(r"[A-Z0-9][A-Z0-9&._-]*", symbol) or symbol in files:
            raise AuditError("Ambiguous or repeated filename ticker. Use one CSV per ticker.")
        files[symbol] = path
    if not files:
        raise AuditError("No top-level development CSVs found.")
    return files


@dataclass
class Day:
    anchor: bool = False
    extra: int = 0
    members: list[int] = field(default_factory=list)
    complete: int = 0
    valid_full: int = 0
    positive_full: int = 0
    zero_full: int = 0
    timestamps: int = 0
    valid: int = 0
    positive: int = 0
    common: int = FULL
    overlap: int = 0
    jumps: int = 0

    def add(self, member, masks, extra, benchmark_mask):
        present, valid, positive = masks
        self.anchor |= present == FULL and not extra
        self.extra += extra
        if present:
            self.members.append(member)
        self.complete += present == FULL
        self.valid_full += valid == FULL
        self.positive_full += positive == FULL
        self.zero_full += valid == FULL and positive == 0
        self.timestamps += present.bit_count()
        self.valid += valid.bit_count()
        self.positive += positive.bit_count()
        self.common &= positive
        self.overlap += (positive & benchmark_mask).bit_count()


def summarize(stocks, benchmark: Security | None = None):
    """Reduce to day counts and intersections. No panel of prices or returns."""
    counts, offsets, labels, years = Counter(), Counter(), Counter(), Counter()
    calendar = defaultdict(Day)
    starts, ends, gaps, ratios = Counter(), Counter(), Counter(), Counter()
    n = 0
    for stock in stocks:
        n += 1
        counts.update(stock.counts)
        labels[stock.label] += 1
        years.update(stock.quarantine_years)
        for offset, rows in stock.offsets.items():
            offsets[offset_label(offset)] += rows
        if not stock.aligned or not stock.days:
            counts["unaligned_timestamps"] += stock.counts["retained_timestamps"]
            continue
        starts[min(stock.days)] += 1
        ends[max(stock.days)] += 1
        for day, masks in stock.days.items():
            ref = benchmark.days.get(day, EMPTY).valid if benchmark else 0
            stats = calendar[day]
            stats.add(n, masks, day in stock.extra, ref)
            stats.jumps += stock.intraday[day]
        for pair, near_ratio in stock.gaps.items():
            gaps[pair] += 1
            ratios[pair] += near_ratio

    aligned = starts.total()
    if benchmark and calendar:
        first, last = min(calendar), max(calendar)
        for day, masks in benchmark.days.items():
            if first <= day <= last and masks.present == FULL and day not in benchmark.extra:
                calendar[day].anchor = True
    days = sorted(calendar)
    # One intact weekday grid is evidence of a regular session. Without it
    # a market-wide interruption could look like hundreds of stock outages.
    regular = {d for d in days if d.weekday() < 5 and calendar[d].anchor}
    review = [d.isoformat() for d in days if d not in regular]
    metrics = Counter()
    active, breadth = 0, []
    last_seen, interruptions = {}, Counter()
    longest = 0
    previous = None
    for d in days:
        active += starts[d]
        s = calendar[d]
        if d in regular:
            # Only count an interruption after the same label reappears.
            index = len(breadth)
            for member in s.members:
                if member in last_seen:
                    gap = index - last_seen[member] - 1
                    longest = max(longest, gap)
                    if gap >= 20:
                        interruptions[member] += gap
                last_seen[member] = index
            observed = len(s.members)
            breadth.append(observed)
            metrics["in_span"] += active
            metrics["absent"] += active - observed
            metrics["complete"] += s.complete
            metrics["partial"] += observed - s.complete
            metrics["full_valid"] += s.valid_full
            metrics["full_positive"] += s.positive_full
            metrics["full_zero"] += s.zero_full
            metrics["present_slots"] += s.timestamps
            metrics["missing_slots_partial"] += observed * SLOTS - s.timestamps
            metrics["invalid_slots"] += s.timestamps - s.valid
            metrics["zero_slots"] += s.valid - s.positive
            metrics["positive_slots"] += s.positive
            metrics["extra_sessions"] += s.extra
            metrics["intraday_jumps"] += s.jumps
            if previous in regular:
                metrics["opening_jumps"] += gaps[previous, d]
                metrics["near_ratio"] += ratios[previous, d]
            if observed == aligned:
                metrics["all_observed_dates"] += 1
                metrics["common_positive_slots"] += s.common.bit_count()
            if benchmark:
                metrics["matched_positive_slots"] += s.overlap
                metrics["dates_without_benchmark"] += not benchmark.days.get(d, EMPTY).valid
        active -= ends[d]
        previous = d

    raw_keys = (
        "rows bad_width bad_timestamp bad_ohlcv bad_price nonpositive_price bad_volume zero_volume "
        "valid_flat_zero_volume duplicate_rows identical_repeats conflicting_or_invalid_repeats "
        "out_of_order prelisting_timestamps prelisting_dates retained_timestamps "
        "unaligned_timestamps start_grids end_grids off_grid opposite_endpoint"
    )
    grid_keys = (
        "in_span complete partial absent full_valid full_positive full_zero extra_sessions "
        "present_slots missing_slots_partial invalid_slots zero_slots positive_slots"
    )
    return {
        "stocks": n,
        "aligned_stocks": aligned,
        "label_files": {name: labels[name] for name in ("start", "end", "mixed", "ambiguous")},
        "offset_rows": dict(offsets),
        "raw": {k: counts[k] for k in raw_keys.split()},
        "quarantined_by_year": {str(k): v for k, v in years.items()},
        "bonus_checks": {k: counts[k] for k in (
            "bonus_pairs_checked", "bonus_near_unchanged", "bonus_near_half"
        )},
        "calendar": {
            "first": days[0].isoformat() if days else None,
            "last": days[-1].isoformat() if days else None,
            "observed_dates": len(days),
            "regular_candidates": len(regular),
            "weekends": sum(d.weekday() >= 5 for d in days),
            "review_dates": review,
            "late_starts": aligned - starts[days[0]] if days else 0,
            "early_ends": aligned - ends[days[-1]] if days else 0,
            "longest_internal_absence": longest,
            "stocks_with_20_session_gaps": len(interruptions),
            "absences_in_20_session_gaps": interruptions.total(),
        },
        "grid": {k: metrics[k] for k in grid_keys.split()},
        "alignment": {
            "observed_stocks_min_median_max": [min(breadth), median(breadth), max(breadth)] if breadth else [],
            "all_observed_dates": metrics["all_observed_dates"],
            "common_positive_slots": metrics["common_positive_slots"],
        },
        "benchmark": {
            "dates_without_benchmark": metrics["dates_without_benchmark"],
            "matched_positive_slots": metrics["matched_positive_slots"],
            "unmatched_positive_slots": metrics["positive_slots"] - metrics["matched_positive_slots"],
        } if benchmark else None,
        "jumps": {k: metrics[k] for k in ("intraday_jumps", "opening_jumps", "near_ratio")},
    }


def audit(folder: Path, benchmark=None, jobs=1):
    files = development_files(folder)
    reference = None
    if benchmark:
        key = benchmark.upper()
        if key not in files or len(files) < 2:
            raise AuditError("Supply a separate benchmark ticker present in the development directory.")
        reference = scan((key, files.pop(key)))
        if not reference.aligned:
            raise AuditError("Benchmark labels or offsets unresolved. Cannot align.")
    if jobs == 1:
        return summarize(map(scan, files.items()), reference)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=min(jobs, len(files))) as pool:
        return summarize(pool.map(scan, files.items()), reference)


def report(data):
    raw, cal, grid = data["raw"], data["calendar"], data["grid"]
    labels, align = data["label_files"], data["alignment"]
    bench, jumps = data["benchmark"], data["jumps"]
    bonus = data["bonus_checks"]
    zone_counts = ", ".join(f"{key} ({rows:,})" for key, rows in data["offset_rows"].items())
    benchmark = (
        f"{bench['matched_positive_slots']:,} matched and "
        f"{bench['unmatched_positive_slots']:,} unmatched positive-volume stock slots"
        if bench else "unverified, no benchmark designated"
    )
    return "\n".join([
        "FORTITUDE C1 | Development CSV audit",
        f"{data['stocks']} stocks | {raw['rows']:,} rows | {data['aligned_stocks']} aligned stocks",
        f"Labels by file | start {labels['start']} | end {labels['end']} | "
        f"mixed {labels['mixed']} | ambiguous {labels['ambiguous']}",
        f"UTC offsets by row {zone_counts or 'unavailable'} | exact start grids "
        f"{raw['start_grids']:,} | exact end grids {raw['end_grids']:,}",
        f"Invalid rows by width {raw['bad_width']:,}, timestamp {raw['bad_timestamp']:,}, "
        f"OHLCV {raw['bad_ohlcv']:,} | zero volume {raw['zero_volume']:,}",
        f"Duplicate rows {raw['duplicate_rows']:,} including "
        f"{raw['conflicting_or_invalid_repeats']:,} conflicting or invalid | "
        f"time reversals {raw['out_of_order']:,}",
        f"360ONE pre-listing timestamps quarantined {raw['prelisting_timestamps']:,} | "
        f"unresolved clock timestamps excluded {raw['unaligned_timestamps']:,}",
        f"Aligned coverage {cal['first']} to {cal['last']} | {cal['regular_candidates']:,} "
        f"candidate regular dates | {len(cal['review_dates'])} dates need calendar review",
        f"Later starts {cal['late_starts']} | earlier ends {cal['early_ends']} | "
        "historical universe and survivorship unverified",
        f"Stock sessions in span {grid['in_span']:,} | complete grids {grid['complete']:,} | "
        f"partial {grid['partial']:,} | absent {grid['absent']:,}",
        f"Absences in runs of 20+ candidate sessions {cal['absences_in_20_session_gaps']:,} "
        f"across {cal['stocks_with_20_session_gaps']} stocks | "
        f"longest interruption {cal['longest_internal_absence']:,}",
        f"Missing slots on partial dates {grid['missing_slots_partial']:,} | "
        f"invalid slots {grid['invalid_slots']:,} | valid zero-volume slots {grid['zero_slots']:,}",
        f"Sessions with all 75 bars valid and positive-volume {grid['full_positive']:,} | "
        f"all 75 valid with zero volume {grid['full_zero']:,}",
        f"Stocks present (min, median, max) {align['observed_stocks_min_median_max']} | "
        f"all aligned stocks present on {align['all_observed_dates']:,} dates | "
        f"{align['common_positive_slots']:,} shared positive-volume slots",
        f"Benchmark {benchmark}",
        f"Moves of at least 20% within sessions {jumps['intraday_jumps']:,} | "
        f"opening gaps {jumps['opening_jumps']:,}, including {jumps['near_ratio']:,} "
        "near common ratios.",
        f"1-for-1 bonus checks {bonus['bonus_pairs_checked']} | near unchanged "
        f"{bonus['bonus_near_unchanged']} | near half {bonus['bonus_near_half']} | "
        "overall adjustment policy unverified",
    ])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dev-dir", required=True, type=Path,
                        help="Flat CSV folder containing only approved development rows")
    parser.add_argument("--benchmark", help="Optional ticker in that folder, excluded from stocks")
    parser.add_argument("--jobs", type=int, default=1, choices=range(1, 17), metavar="N",
                        help="Concurrent files, 1 to 16 (default 1)")
    parser.add_argument("--json", action="store_true", help="Print all aggregate counters")
    args = parser.parse_args(argv)
    try:
        data = audit(args.dev_dir, args.benchmark, args.jobs)
    except AuditError as exc:
        print(f"Audit stopped. {exc}", file=sys.stderr)
        return 2
    except (OSError, UnicodeError, csv.Error):
        print("Audit stopped. Check local access, CSV quoting and UTF-8 encoding.", file=sys.stderr)
        return 2
    print(json.dumps(data, sort_keys=True, indent=2) if args.json else report(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
