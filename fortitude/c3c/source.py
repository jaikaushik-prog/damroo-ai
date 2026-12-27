"""Read only consented development jobs, in R3B order. Persist no bars."""
from array import array
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from math import fsum, isfinite

from c1b import custody, observe
from c1b.custody import require
from c1b.observe import FIRST, FULL, LISTED
from c1b.sessions import window_mask
from c1c.diagnose import SPECIAL, REVIEW
from fortitude.c3b.common import TrueRange
from fortitude.c3b.guarded import installation
from r2.clock import DAYS, REG_SET, LAST
from r2.support import History, daily_reference
from r3b.source import DATE_INDEX
from .choices import choices

EXPECTED = tuple(window_mask(SPECIAL[d]) if d in SPECIAL else observe.NORMAL for d in DAYS)
TRADE = tuple(0 if d in REVIEW else grid for d, grid in zip(DAYS, EXPECTED))
TIMES = tuple(tuple(k for k in range(FIRST, LAST[i]+1) if grid >> k & 1)
              for i, grid in enumerate(TRADE))


@dataclass(slots=True)
class Series:
    seen: bytearray
    full: bytearray
    close: array
    atr: dict
    bars: dict
    resets: set

    def quote(self, i, k):
        row = self.bars.get(i)
        if row is None or k > LAST[i]:
            return 0.0, 0.0
        off = 2*(k-FIRST)
        return row[off], row[off+1]  # close, low. Zero is a missing sentinel.


def read_task(task):
    vault, job, signals = task
    key, counts, masks = next(observe.records(vault, [job]))
    require(not counts["duplicates"] and masks.keys() <= DATE_INDEX.keys())
    if not masks:
        require(signals is None and sum(1 for _ in custody.development(job)) == job[1])
        return None
    require(signals is not None)
    n = len(DAYS)
    s = Series(bytearray(n), bytearray(n), array("d", [0])*n, {}, {}, set())
    atr_days = {k for i in signals for k in range(i-13, i+1)}
    paths = {k for i in signals for k in range(i+1, i+7)}
    traded, ranges, needed = [0]*n, [False]*n, [0]*n
    highs, lows = [None]*n, [None]*n
    for d, o in masks.items():
        i = DATE_INDEX[d]
        require(not o.positive & ~o.valid and not o.valid & ~o.seen)
        s.seen[i] = bool(o.seen or o.odd)
        s.full[i] = o.slots("valid") == FULL
        needed[i] = o.positive & (1 << LAST[i])
        traded[i] = o.positive & TRADE[i]
        grid = EXPECTED[i]
        if (i in atr_days and o.valid & grid == grid and needed[i]
                and traded[i] & (grid & -grid)):
            ranges[i] = True
            needed[i] |= traded[i]
    # A blocked exit, including a stop, may outlive t+6. Retain the next
    # supported day after every possible expiry, even across an outage.
    for i in signals:
        nxt = next((k for k in range(i+7, n) if traded[k]), None)
        if nxt is not None:
            paths.add(nxt)
    for i in paths:
        if traded[i]:
            s.bars[i] = array("d", [0])*(2*(LAST[i]-FIRST+1))
            needed[i] |= traded[i]
    prev = None
    for stamp, payload in custody.development(job):
        d = stamp.date()
        if d != prev:
            prev = d
            if key == "360ONE" and d < LISTED:
                pending = 0
                continue
            i = DATE_INDEX[d]
            require(d in masks)
            pending = needed[i]
            row = s.bars.get(i)
        if not pending or stamp.second or stamp.minute % 5:
            continue
        k = stamp.hour*12 + stamp.minute//5
        if not (pending >> k) & 1:
            continue
        pending ^= 1 << k
        needed[i] = pending
        _, h, l, c, v = payload.split(b",")
        lo, px = float(l), float(c)
        require(0 < lo <= px and isfinite(px) and float(v) > 0)
        if k == LAST[i]:
            s.close[i] = px
        if row is not None:
            b = 2*(k-FIRST)
            row[b], row[b+1] = px, lo
        if ranges[i]:
            hi = float(h)
            highs[i] = max(highs[i] or hi, hi)
            lows[i] = min(lows[i] or lo, lo)
    require(not any(needed))
    tr = TrueRange()
    for i in range(n):
        value = tr.advance(highs[i], lows[i], s.close[i] or None)
        if i in signals:
            require(s.close[i] > 0)
            s.atr[i] = value
    return s


def verify_order(panel, frames):
    """Archive has anonymous keys. Reproduce each stored raw score and its beta."""
    hist = [History() for _ in panel]
    aligned = [deque(maxlen=60) for _ in panel]
    by_day = {f["i"]: f for f in frames}
    checked = outages = 0
    for i in range(len(DAYS)):
        members = {j for j, h in enumerate(hist) if h.member()}
        daily = [s.close[i]/s.close[i-1]-1 if i and s.close[i] and s.close[i-1]
                 else None for s in panel]
        _, pairs = daily_reference(members, daily)
        outages += not any(s.seen[i] for s in panel)
        slopes = {}
        for j, (h, s) in enumerate(zip(hist, panel)):
            if not h.age and not s.seen[i]:
                continue
            if h.begin(s.seen[i]):
                aligned[j].clear()
                s.resets.add(i)
            beta = h.slope.prior()
            slopes[j] = beta
            pair = pairs[j]
            h.live(s.close[i], daily[j] is not None, pair, beta)
            aligned[j].append(pair[1] if pair is not None and beta is not None else None)
            if i in REG_SET:
                h.advance_regular(s.full[i], False, False, False)
        if i not in by_day:
            continue
        frame = by_day[i]
        require(frame["pool"] == len(members))
        for j, count, raw, *rest in frame["stocks"]:
            xs = [z for z in aligned[j] if z is not None]
            require(j in members and len(xs) == count and fsum(xs) == raw
                    and slopes[j] == rest[4])
            checked += 1
    require(outages == 18)
    return dict(checked_stock_rows=checked, outages=outages, retained_keys=len(panel),
                keys_with_scores=len({row[0] for f in frames for row in f["stocks"]}))


def load(progress=lambda message: None):
    frames, policies, needs = choices()
    vault, jobs = installation()
    tasks = []
    j = 0
    for job, (_, _, masks) in zip(jobs, observe.records(vault, jobs), strict=True):
        tasks.append((vault, job, needs[j] if masks else None))
        j += int(bool(masks))
    require(j == 446)
    panel = []
    with ProcessPoolExecutor(max_workers=3) as workers:
        for k, s in enumerate(workers.map(read_task, tasks), 1):
            if s is not None:
                panel.append(s)
            if k % 50 == 0:
                progress(f"Verified {k} development streams")
    require(len(panel) == j)
    audit = verify_order(panel, frames)
    progress("Development checks passed")
    return panel, frames, policies, audit
