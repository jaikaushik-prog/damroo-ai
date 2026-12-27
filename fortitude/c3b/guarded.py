"""Fixed C1B installation only. Stream dated masks and guarded payloads in lockstep."""
from collections import Counter, deque
from itertools import groupby
from math import isfinite
import os
from pathlib import Path

from c1b import custody, observe, units
from c1b.custody import direct, require
from c1b.sessions import window_mask
from c1c.diagnose import PIN, REVIEW, SPECIAL
from r2.clock import DAYS, REG_SET, SIGNALS, start, check_clock

from ..factors import Tape
from .common import Frame, TrueRange, settings


def installation():
    cfg = settings()
    check_clock()
    require(DAYS[0].isoformat() == cfg["start"] and DAYS[-1].isoformat() == cfg["end"])
    require(DAYS[start(126)].isoformat() == cfg["signal_floor"])
    vault = direct(Path(os.environ["TEMP"]) / "Fortitude-P02-C1B")
    jobs, _ = custody.consent(vault)
    require(len(jobs) == 497 and sum(j[1] for j in jobs) == 47_913_984)
    hashes = direct(vault / observe.VERSION / "checksums.json")
    require(observe.fingerprint(hashes) == PIN)
    return vault, jobs


def grouped(job):
    """Consume to exhaustion so the custody byte digest and row totals both apply."""
    rows = custody.development(job)
    if job[0].stem == "360ONE":
        rows = (r for r in rows if r[0].date() >= observe.LISTED)
    yield from groupby(rows, key=lambda row: row[0].date())


def observation(rows, mask, expected, regular):
    """Endpoint proxies and traded extrema. Missing slots never become zero volume."""
    first = (expected & -expected).bit_length() - 1
    last = expected.bit_length() - 1
    closes, volumes = [None] * 75, [None] * 75
    opening = final = high = low = None
    pending = expected & mask.valid
    for stamp, payload in rows:
        if stamp.second or stamp.minute % 5:
            continue
        slot = stamp.hour * 12 + stamp.minute // 5
        bit = 1 << slot
        if not pending & bit:
            continue
        pending ^= bit
        op, hi, lo, price, vol = map(float, payload.split(b","))
        require(0 < lo <= min(op, price) <= max(op, price) <= hi and isfinite(hi)
                and 0 <= vol and isfinite(vol) and bool(mask.positive & bit) == (vol > 0))
        if regular:
            closes[slot - first], volumes[slot - first] = price, vol
        if vol > 0:
            if slot == first:
                opening = op
            if slot == last:
                final = price
            high = hi if high is None else max(high, hi)
            low = lo if low is None else min(low, lo)
    require(not pending)
    full = mask.valid & expected == expected
    if not full or opening is None or final is None:
        high = low = None
    return opening, high, low, final, tuple(closes), tuple(volumes), full


class Cursor:
    def __init__(self, job, masks):
        self.groups = grouped(job)
        self.current = next(self.groups, None)
        self.masks = masks
        self.restart()
        self.gap = 0
        self.started = False

    def restart(self):
        self.tr = TrueRange()
        self.full = deque(maxlen=60)
        self.pairs = deque(maxlen=60)

    def read(self, d, expected, regular, tally):
        require(self.current is None or self.current[0] >= d)
        row = self.current if self.current and self.current[0] == d else None
        mask = self.masks.pop(d, None)
        require((row is None) == (mask is None))
        reset = bool(row and self.gap >= 20)
        if reset:
            self.restart()
        if row:
            self.started = True
            self.gap = 0
            op, hi, lo, close, prices, volumes, full = observation(row[1], mask, expected, regular)
            self.current = next(self.groups, None)
            tally["label_days"] += 1
            tally["positive_opens"] += op is not None
            tally["positive_final_closes"] += close is not None
            if d in REVIEW:
                hi = lo = None  # Hours unresolved. Keep R2's labelled close proxy only.
            tally["complete_ohlc"] += hi is not None
        else:
            self.gap += self.started
            op = hi = lo = close = None
            prices = volumes = (None,) * 75
            full = False
        prior_grids = len(self.full) == 60 and sum(self.full) >= 54
        pair = self.tr.last is not None and close is not None
        self.pairs.append(pair)
        atr = self.tr.advance(hi, lo, close)
        tally["atr14_positive"] += atr is not None
        if regular:
            self.full.append(full)
            tally["complete_grid"] += full
            tally["lag_grid_support_only"] += prior_grids
            ok = (op is not None and close is not None and mask.slots().bit_count() >= 72)
            tally["day72"] += ok
            if ok and prior_grids and atr and pair and len(self.pairs) == 60:
                for minimum in (60, 58, 54):
                    tally[f"stock_screen_{minimum}"] += sum(self.pairs) >= minimum
        if not row:
            return None, reset
        # Provider labels and unverified volume cannot authorize economic units.
        return Tape(close, op, prices, volumes, turnover=None, atr=atr, eligible=False), reset


class Development:
    """A local, aggregate-only evidence audit. No paths or dates accepted from CLI."""
    # No verified series/ISIN intervals exist in this pinned source. Never
    # manufacture one by using the CSV key or a future listing interval.
    verified_keys = frozenset()

    def __init__(self):
        self.calendar = [(d.isoformat(), i in REG_SET) for i, d in enumerate(DAYS)]
        self.counts = Counter()
        self.by_signal = Counter()
        self.outages = []
        self.resumed = set()
        self.completed = False

    def frames(self):
        vault, jobs = installation()
        cursors = {}
        domain = set(DAYS)
        for job, (name, counts, masks) in zip(jobs, observe.records(vault, jobs), strict=True):
            require(not counts["duplicates"] and masks.keys() <= domain)
            require(all(not m.positive & ~m.valid and not m.valid & ~m.seen for m in masks.values()))
            self.counts.update(counts)
            if name == "360ONE":
                require(counts["prelisting"] == 17_235 and min(masks) >= observe.LISTED)
            if not masks:
                require(job[1] == counts["prelisting"])
                require(sum(1 for _ in custody.development(job)) == job[1])
                continue
            cursors[name] = Cursor(job, masks)
        require(len(cursors) == 446)
        self.counts["retained_labels"] = len(cursors)
        self.counts["no_retained_rows"] = len(jobs) - len(cursors)
        # Re-run the fixed development control probes without using them as conversions.
        checks = {day: {s: c.masks[day] for s, c in cursors.items() if day in c.masks}
                  for day in domain if day.isoformat() in {e[1] for e in units.EVENTS}}
        # Include each control's previous regular day too.
        regular = sorted(DAYS[i] for i in REG_SET)
        for day in list(checks):
            prev = max(d for d in regular if d < day)
            checks[prev] = {s: c.masks[prev] for s, c in cursors.items() if prev in c.masks}
        evidence = units.evidence(jobs, checks, regular)
        self.probes = evidence["public_probe_counts"]
        self.actions = evidence["action_presence"]
        for i, d in enumerate(DAYS):
            expected = window_mask(SPECIAL[d]) if d in SPECIAL else observe.NORMAL
            tally, quotes, resets = Counter(), {}, []
            for key, cursor in cursors.items():
                tape, reset = cursor.read(d, expected, i in REG_SET, tally)
                if tape is not None:
                    quotes[key] = tape
                if reset:
                    resets.append(key)
                    self.resumed.add(key)
            if not quotes:
                self.outages.append(d.isoformat())
            tally["resets"] = len(resets)
            self.counts.update(tally)
            if i in SIGNALS and i >= start(126):
                for q in (60, 58, 54):
                    self.by_signal[str(q)] += tally[f"stock_screen_{q}"] >= 60
            yield Frame(d.isoformat(), quotes, [], tuple(resets))
        require(all(c.current is None and not c.masks for c in cursors.values()))
        require(len(self.outages) == 18 and self.counts["rows"] == 47_913_984)
        self.completed = True

    def summary(self):
        require(self.completed)
        return dict(counts=dict(self.counts), absent_dates=self.outages,
                    verified_keys=len(self.verified_keys), verified_inr_days=None,
                    resumed_labels=len(self.resumed), stock_screen_signals=dict(self.by_signal),
                    control_probes=self.probes, action_presence=self.actions)
