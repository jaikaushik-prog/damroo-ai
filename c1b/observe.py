"""Development-only extraction of counts and timestamp masks. No price cache."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date
import gzip
import hashlib
import json
from math import isfinite
from pathlib import Path
import sys
from typing import NamedTuple

from .custody import consent, development, direct, require, START, END

FIRST = (9 * 60 + 15) // 5
FULL = (1 << 75) - 1
NORMAL = FULL << FIRST
EXTRA = 1 << (FIRST + 75)
LISTED = date(2019, 9, 19)
VERSION = "support-v1"


class Obs(NamedTuple):
    seen: int = 0        # one bit per five minutes since midnight
    valid: int = 0
    positive: int = 0
    odd: int = 0         # sub-grid timestamp count
    unchanged: int = 0
    run: int = 0

    def slots(self, name="positive"):
        return (getattr(self, name) >> FIRST) & FULL


EMPTY = Obs()


def decode(payload):
    op, hi, lo, close, vol = map(float, payload.split(b","))
    if (0 < lo <= min(op, close) and max(op, close) <= hi and isfinite(hi)
            and isfinite(op) and isfinite(close) and 0 <= vol and isfinite(vol)):
        return close, vol, hi == lo
    return None


def reduce_day(bars):
    seen = valid = positive = odd = unchanged = longest = run = 0
    prior = None
    for second, value in sorted(bars.items()):
        index, rem = divmod(second, 300)
        if rem:
            odd += 1
            continue
        bit = 1 << index
        seen |= bit
        if not value:
            continue
        valid |= bit
        close, volume, _ = value
        if volume > 0:
            positive |= bit
            # Adjacent traded closes on the ordinary clock only.
            if bit & NORMAL:
                if prior == (index - 1, close):
                    unchanged += 1
                    run += 1
                else:
                    run = 1
                longest = max(run, longest)
                prior = index, close
    return Obs(seen, valid, positive, odd, unchanged, longest)


def extract(job):
    symbol = job[0].stem
    counts, days = Counter(), {}
    previous, current, bars = None, None, {}
    for stamp, payload in development(job):
        day = stamp.date()
        require(previous is None or previous <= stamp)
        previous = stamp
        counts["rows"] += 1
        if symbol == "360ONE" and day < LISTED:
            counts["prelisting"] += 1
            continue
        if current != day:
            if current is not None:
                days[current.isoformat()] = reduce_day(bars)
            current, bars = day, {}
        second = (stamp.hour * 60 + stamp.minute) * 60 + stamp.second
        if second in bars:
            counts["duplicates"] += 1
            bars[second] = None  # reject all copies, including identical repeats
            continue
        try:
            value = decode(payload)
        except (ValueError, OverflowError):
            value = None
        if value is None:
            counts["invalid"] += 1
        else:
            _, vol, flat = value
            if not vol:
                counts["valid_zero"] += 1
                if not flat:
                    counts["moving_zero"] += 1
            elif not vol.is_integer():
                counts["fractional_volume"] += 1
        bars[second] = value
    if current is not None:
        days[current.isoformat()] = reduce_day(bars)
    require(sum(o.seen.bit_count() + o.odd for o in days.values())
            + counts["prelisting"] + counts["duplicates"] == counts["rows"])
    return {"id": symbol, "input_sha256": job[2], "counts": counts, "days": days}


def fingerprint(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def build(vault):
    jobs, _ = consent(vault)
    folder = direct(vault) / VERSION
    folder.mkdir(mode=0o700, exist_ok=False)
    digests = {}
    with ProcessPoolExecutor(3) as pool:
        for record in pool.map(extract, jobs):
            key = record["id"]
            file = folder / (key + ".json.gz")
            with gzip.GzipFile(filename=file, mode="xb", compresslevel=2, mtime=0) as out:
                out.write(json.dumps(record, separators=(",", ":")).encode())
            digests[key] = fingerprint(file)
    with (folder / "checksums.json").open("x") as stream:
        json.dump(digests, stream, sort_keys=True)


def records(vault, jobs):
    folder = direct(vault / VERSION)
    hashes = json.loads(direct(folder / "checksums.json").read_text())
    for path, expected, digest in jobs:
        key = path.stem
        file = direct(folder / (key + ".json.gz"))
        require(fingerprint(file) == hashes[key])
        with gzip.open(file, "rt", encoding="ascii") as stream:
            record = json.load(stream)
        require(record["id"] == key and record["input_sha256"] == digest
                and record["counts"].get("rows", 0) == expected)
        days = {date.fromisoformat(d): Obs(*values) for d, values in record["days"].items()}
        require(all(START <= day <= END for day in days))
        yield key, Counter(record["counts"]), days


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--vault", type=Path, required=True)
    args = parser.parse_args()
    try:
        build(args.vault)
    except Exception as exc:
        sys.exit(f"Support extraction stopped ({type(exc).__name__}).")
    print("Development masks ready.")
