"""R2 reader extended with separate endpoint and complete-day low storage."""
from array import array
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from math import isfinite
import os
from pathlib import Path

from c1b import custody, observe
from c1b.custody import direct, require
from c1b.observe import FIRST, FULL, LISTED, VERSION, fingerprint
from c1c.diagnose import PIN
from c1b.sessions import window_mask
from c1c.diagnose import REVIEW, SPECIAL
from r2.clock import DAYS, REG_SET, LAST, check_clock

STARTS = [(window_mask(SPECIAL[d]) & -window_mask(SPECIAL[d])).bit_length() - 1
          if d in SPECIAL else FIRST for d in DAYS]
DATE_INDEX = {d: i for i, d in enumerate(DAYS)}


@dataclass(slots=True)
class Series:
    seen: bytearray
    whole: bytearray
    positive: list
    close: array
    prices: array
    opening: array
    low: array
    opening_seen: bytearray


def read_one(task):
    """A fixed stride per live date. Zeros denote absent storage, never observations."""
    vault, job = task
    name, counts, masks = next(observe.records(vault, [job]))
    require(not counts["duplicates"] and masks.keys() <= DATE_INDEX.keys())
    if not masks:
        require(job[1] == counts["prelisting"])
        return None
    n = len(DAYS)
    data = Series(bytearray(n), bytearray(n), [0] * n,
                  array("d", [0.0]) * n, array("d", [0.0]) * (76 * n),
                  array("d", [0.0]) * n, array("d", [0.0]) * n, bytearray(n))
    final = [False] * n
    first = [False] * n
    for day, o in masks.items():
        i = DATE_INDEX[day]
        require(not o.positive & ~o.valid and not o.valid & ~o.seen)
        data.seen[i] = bool(o.seen or o.odd)
        final[i] = bool(o.positive & (1 << LAST[i]))
        data.opening_seen[i] = bool(o.seen & (1 << STARTS[i]))
        first[i] = day not in REVIEW and bool(o.positive & (1 << STARTS[i]))
        if i in REG_SET:
            data.positive[i] = o.slots()
            data.whole[i] = o.slots("valid") == FULL
    previous = None
    remaining = data.positive.copy()
    # C1B checks the development digest and bounds every timestamp before
    # exposing its payload. Decode only the needed positive-volume boundaries.
    for stamp, payload in custody.development(job):
        day = stamp.date()
        require(day in DATE_INDEX)
        if name == "360ONE" and day < LISTED:
            continue
        if day != previous:
            i = DATE_INDEX[day]
            previous = day
            require(day in masks)
        if stamp.second or stamp.minute % 5:
            continue
        slot = stamp.hour * 12 + stamp.minute // 5
        k = slot - FIRST
        bar = 0 <= k < 75 and (remaining[i] >> k) & 1
        last = slot == LAST[i] and final[i]
        opening = slot == STARTS[i] and first[i]
        if not (bar or last or opening):
            continue
        fields = payload.split(b",", 4)
        close = float(fields[3])
        require(isfinite(close) and close > 0)
        if opening:
            data.opening[i] = float(fields[0])
            require(isfinite(data.opening[i]) and data.opening[i] > 0)
        if last:
            data.close[i] = close
        if bar:
            remaining[i] ^= 1 << k
            data.prices[i * 76 + k + 1] = close
            if not k:
                data.prices[i * 76] = data.opening[i]
            if data.positive[i] == FULL:
                lo = float(fields[2])
                require(isfinite(lo) and 0 < lo <= close)
                data.low[i] = min(data.low[i] or lo, lo)
    require(list(map(bool, data.opening)) == first)
    require(not any(remaining) and list(map(bool, data.close)) == final)
    return data


def load():
    check_clock()
    vault = direct(Path(os.environ["TEMP"]) / "Fortitude-P02-C1B")
    jobs, _ = custody.consent(vault)
    require(len(jobs) == 497 and sum(j[1] for j in jobs) == 47_913_984)
    require(fingerprint(direct(vault / VERSION / "checksums.json")) == PIN)
    with ProcessPoolExecutor(max_workers=3) as workers:
        panel = [data for data in workers.map(read_one, ((vault, job) for job in jobs))
                 if data is not None]
    require(len(panel) == 446)
    return panel
