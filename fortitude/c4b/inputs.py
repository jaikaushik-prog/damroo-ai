"""One ordered stream at a time. No discovery, mixed-file routing or prefix trading."""
from datetime import date
from hashlib import file_digest, sha256
from itertools import groupby
import json
import os
import stat

from c1b import custody, observe
from c1b.custody import direct, require
from fortitude.c4a.contract import Session, check
from fortitude.c4a.formation import Series


def distinct(pairs):
    result = dict(pairs)
    check(len(result) == len(pairs), "duplicate_field")
    return result


def private(path):
    path = direct(path)
    require(not path.is_relative_to(custody.DOCUMENTS))
    info = path.stat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1)
    return path


def document(path, digest):
    data = private(path).read_bytes()
    check(sha256(data).hexdigest() == digest, "record_integrity")
    return json.loads(data.decode("utf8"), object_pairs_hook=distinct)


def calendar(rows, bounds):
    lo, hi = bounds
    result = []
    for iso, slots, resolved in rows:
        day = date.fromisoformat(iso)
        check(day.isoformat() == iso and lo <= day <= hi, "calendar_bounds")
        check(not result or day > result[-1].day, "calendar_order")
        result.append(Session(day, tuple(slots), resolved))
    check(bool(result), "empty_clock")
    return tuple(result)


def split_rows(stream, count, digest, bounds):
    """Verify the original bytes before parsing and again on exhaustion."""
    lo, hi = bounds
    info = os.fstat(stream.fileno())
    require(info.st_nlink == 1 and stat.S_ISREG(info.st_mode))
    check(file_digest(stream, "sha256").hexdigest() == digest, "stream_integrity")
    stream.seek(0)
    header = stream.readline()
    custody.header_ok(header)
    actual = sha256(header)
    n = 0
    for line in stream:
        stamp = custody.stamp_of(line)
        require(lo <= stamp.date() <= hi)
        actual.update(line)
        n += 1
        require(n <= count)
        yield stamp, line[26:]
    check(n == count and actual.hexdigest() == digest, "stream_exhaustion")


class Tape(Series):
    def __init__(self):
        super().__init__()
        self.seen = bytearray()
        self.last_seen = None

    def advance(self, clock, row, present, keep):
        i = len(self.seen)
        reset = present and self.last_seen is not None and i-self.last_seen > 20
        if present:
            self.last_seen = i
        self.seen.append(present)
        self.append(i, clock, row, keep, reset)
        # Sizing only needs every fifth close, including the possible prior signal.
        if i % 5 != 4:
            del self.atr[i]


def append_split(tape, sessions, stream, keep, masks=None):
    """Recompute support from bound bytes. Compare the existing C1B masks on history."""
    grouped = groupby(stream, key=lambda pair: pair[0].date())
    current = next(grouped, None)
    for clock in sessions:
        require(current is None or current[0] >= clock.day)
        present = current is not None and current[0] == clock.day
        if masks is not None:
            require(present == (clock.day in masks))
        row = {}
        if present:
            bars = {}
            prior = -1
            for stamp, payload in current[1]:
                second = (stamp.hour*60+stamp.minute)*60 + stamp.second
                check(second > prior, "duplicate_or_reordered")
                prior = second
                try:
                    valid = observe.decode(payload)
                except (ValueError, OverflowError):
                    valid = None
                bars[second] = valid
                k, remainder = divmod(second, 300)
                if valid and not remainder and k in clock.slots:
                    row[k] = tuple(map(float, payload.split(b",")))
            if masks is not None:
                check(observe.reduce_day(bars) == masks[clock.day], "mask_drift")
            current = next(grouped, None)
        tape.advance(clock, row, present, keep)
    check(current is None, "unscheduled_day")


def development_history(vault, jobs, sessions):
    """Use the unchanged allowlist, masks, date guard, prelisting exclusion and digest."""
    from fortitude.c3b.guarded import grouped
    result = []
    for job, (key, counts, masks) in zip(jobs, observe.records(vault, jobs), strict=True):
        require(key == job[0].stem and not counts["duplicates"])
        require(set(masks) <= {s.day for s in sessions})
        if key == "360ONE":
            require(counts["prelisting"] == 17_235 and min(masks) >= observe.LISTED)
        tape = Tape()
        stream = (pair for _, group in grouped(job) for pair in group)
        append_split(tape, sessions, stream, False, masks)
        result.append(tape)
    require(sum(any(s.seen) for s in result) == 446)
    require(sum(not any(s.seen[i] for s in result) for i in range(len(sessions))) == 18)
    return result
