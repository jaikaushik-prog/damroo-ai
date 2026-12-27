"""Fill only the diagnostic columns absent from the verified R3B archive."""
from collections import Counter, deque
from math import fsum
from random import Random
from statistics import median
import gzip
import json
import os
from pathlib import Path
import tempfile

from c1b.coverage import intervals
from c1b.custody import direct, require, DOCUMENTS
from c1b.observe import FULL
from fortitude.factors import events as ev
from fortitude.factors.formation import burst, risk
from r2.clock import LIVE, REG_SET, DAYS
from r2.support import daily_reference, panel_reference, stock_day
from r3b.archive import Archive, digest
from r3b.factors import Stock, DATES, residuals

PLAN = "a2c90a24aeaaf70cb90c61e77d9253a6b9e6faca"


def deletion(history, i, j):
    """Identical additive basis for the three P01 deletions."""
    valid = [x for x in history if x is not None]
    if len(valid) < 54:
        return None
    strength = fsum(x[0] for x in valid)
    best_day = max(0., max(x[0] for x in valid))
    best_run = max(0., max(max(x[1]) for x in valid))
    rng = Random(f"R3C:17:{i}:{j}")
    draws = []
    for _ in range(100):
        d, k = divmod(rng.randrange(70*len(valid)), 70)
        draws.append(strength - valid[d][1][k])
    return [strength-best_run, strength-best_day, *draws]


def unchanged(data, i, ks):
    p, a = data.prices, 76*i
    return sum(p[a+k] == p[a+k+1] for k in ks)


def status3(event):
    return event.status == "no_event"


def event_info(events, now):
    return (len(events), now-events[-1][0],
            sum(x[1] for x in events)/sum(x[2] for x in events))


class Track:
    def __init__(self):
        self.s = Stock()
        self.gaps = deque(maxlen=60)
        self.clean = deque(maxlen=60)
        self.activity = deque(maxlen=60)
        self.obs = [deque(), deque()]

    def live(self, data, i, raw, pair):
        if data.seen[i] and self.s.h.gap >= 20:
            self.__init__()
        return self.s.advance(data.seen[i], data.close[i], raw, pair)

    def regular(self, d, i, r, beta, member, mask, ref, opening, shock, trip):
        s = self.s
        good = stock_day(d.positive[i])
        xs = (residuals(d.prices, 76*i, mask, beta, member, ref)
              if good and beta is not None else [None]*75)
        prior = risk(s.days).scale if good and shock.status == "completed" else None
        values = (ev.defence(shock, xs, prior, good).value,
                  ev.recovery(trip, xs, good).value)
        s.shocks.append(values[0])
        s.trips.append(values[1])
        for q, event, value in zip(self.obs, (shock, trip), values):
            while q and q[0][0] <= r-126:
                q.popleft()
            if value is not None:
                q.append((r, unchanged(d, i, range(event.a, event.c)), event.c-event.a,
                          value, status3(shock)))
        day = burst(i, xs, good and beta is not None)
        s.days.append(day)
        s.h.advance_regular(d.whole[i], good, bool(day.candidates), day.squares > 0)
        gap = opening[1]-beta*opening[0] if opening and beta is not None else None
        self.gaps.append(gap)
        self.activity.append(unchanged(d, i, (k for k,x in enumerate(xs) if x is not None))
                             if day.candidates else 0)
        complete = None
        if day.candidates and day.intervals == 75 and gap is not None:
            runs = tuple(fsum(xs[k:k+6]) for k in range(70))
            complete = (fsum([gap, *xs]), runs)
        self.clean.append(complete)

    def columns(self, i, r, row, need_draws):
        j, n, raw, f1, f2, f3, f4, beta, vol = row
        daily = [p for p in self.s.daily if p is not None]
        size = risk(self.s.days)
        require(n == len(daily) and raw == fsum(p[0] for p in daily)
                and f1 == fsum(p[1] for p in daily) and f2 == size.f2)
        require(f3 == median(x[3] for x in self.obs[0])
                and f4 == median(x[3] for x in self.obs[1]))
        gaps = [g for g in self.gaps if g is not None]
        unique = [x[3] for x in self.obs[1] if x[4]]
        return dict(daily=-max(0., max(p[1] for p in daily))/size.scale,
                    gap=max(0., max(gaps))/size.scale if len(gaps)>=54 else None,
                    loss=-size.negative/size.scale, windows=size.candidates,
                    stale=sum(self.activity)/size.intervals,
                    three=event_info(self.obs[0], r), four=event_info(self.obs[1], r),
                    unique=median(unique) if len(unique)>=8 else None,
                    remove=deletion(self.clean, i, j) if need_draws else None)


def overlap(a, b):
    return max(0, min(a.c, b.c)-max(a.a, b.a))


def enrich(frames, panel):
    tracks = [Track() for _ in panel]
    clock, totals, out = ev.ShockClock(), Counter(), []
    by_i = {f["i"]: f for f in frames}
    r = -1
    for i in LIVE:
        members = {j for j, t in enumerate(tracks) if t.s.h.member()}
        raw = [d.close[i]/d.close[i-1]-1 if i and d.close[i] and d.close[i-1]
               else None for d in panel]
        pairs = daily_reference(members, raw)[1]
        regular = i in REG_SET
        if regular:
            r += 1
            gap = [d.opening[i]/d.close[i-1]-1 if i and d.opening[i] and d.close[i-1]
                   else None for d in panel]
            opens = daily_reference(members, gap)[1]
            masks = [intervals(d.positive[i]) for d in panel]
            ref = panel_reference(panel, members, masks, 76*i)
            shock = clock.advance(ref[0])[0]
            trip = ev.excursion(ev.log_levels(ref[0]))
            totals["shocks"] += shock.status == "completed"
            if trip.status == "completed":
                totals["trips"] += 1
                if shock.status == "completed":
                    totals["both"] += 1
                    width = overlap(shock, trip)
                    totals["overlap"] += width>0
                    totals["intervals"] += width
                else:
                    totals["non" if status3(shock) else "unknown"] += 1
        for j, (d,t) in enumerate(zip(panel, tracks)):
            if not t.s.h.age and not d.seen[i]:
                continue
            beta = t.live(d, i, raw[j], pairs[j])
            if regular:
                member = j in members
                t.regular(d, i, r, beta, member, masks[j] & (ref[2] if member else ref[1]),
                          ref, opens[j], shock, trip)
        if i in by_i:
            f = by_i[i]
            require(len(members)==f["pool"] and (regular or not f["stocks"]))
            want = {j for p in f["policies"].values() for j in p["short"]}
            cols = {}
            for row in f["stocks"]:
                j = row[0]
                require(j in members)
                cols[j] = tracks[j].columns(i, r, row, j in want)
            out.append(cols)
            totals["checked"] += len(cols)
        if i and i%400==0:
            print("Reconstructed through live step", i, flush=True)
    require((totals["checked"], totals["shocks"], totals["trips"])==(73413,771,423))
    return out, dict(totals)


def grid_loss(panel, picks, i):
    """Synchronized observed basket open/close boundaries. No bar-low summing."""
    if not picks or i+6 >= len(DAYS) or not all(k in REG_SET for k in range(i+1,i+6)):
        return None
    stocks = [panel[j] for j in picks]
    if any(not d.opening[i+6] or any(d.positive[k]!=FULL for k in range(i+1,i+6))
           for d in stocks):
        return None
    bases = [d.opening[i+1] for d in stocks]
    values = [fsum(d.opening[i+6]/x-1 for d,x in zip(stocks,bases))]
    for k in range(76*(i+1),76*(i+6)):
        values.append(fsum(d.prices[k]/x-1 for d,x in zip(stocks,bases)))
    return 1000*min(values)


def private_root():
    root = direct(Path(os.environ["TEMP"]) / "Fortitude-R3C-dev")
    require(not root.is_relative_to(DOCUMENTS))
    root.mkdir(exist_ok=True)
    return root


def archive():
    a = Archive()
    f = a.read("decisions")["frames"]
    require(tuple(v["i"] for v in f)==DATES and len(f)==267)
    require(sum(len(v["policies"]) for v in f)==380)
    return a, f


def build():
    from r3b.source import load
    a, frames = archive()
    panel = load()
    print("Guarded development observations verified", flush=True)
    extras, totals = enrich(frames, panel)
    adverse = [{q:grid_loss(panel,p["picks"]["F"],f["i"])
                for q,p in f["policies"].items()} for f in frames]
    folder = direct(Path(tempfile.mkdtemp(prefix="run-",dir=private_root())))
    path = folder/"columns.gz"
    with gzip.open(path,"xt",encoding="ascii",compresslevel=2) as out:
        json.dump([extras,totals,adverse],out,allow_nan=False,separators=(",",":"))
    with (folder/"done.json").open("x",encoding="ascii") as out:
        json.dump(dict(plan=PLAN,source=a.meta,columns=digest(path)),out)
    print("Verified frozen scores", totals["checked"])


def read(a):
    marks = [direct(p) for p in private_root().glob("run-*/done.json")]
    mark = max(marks,key=lambda p:p.stat().st_mtime_ns)
    meta = json.loads(mark.read_text(encoding="ascii"))
    path = direct(mark.parent/"columns.gz")
    require(meta==dict(plan=PLAN,source=a.meta,columns=digest(path)))
    with gzip.open(path,"rt",encoding="ascii") as f:
        extras,totals,adverse = json.load(f)
    return [{int(k):v for k,v in d.items()} for d in extras], totals, adverse


if __name__ == "__main__":
    try:
        build()
    except Exception as err:
        import traceback
        line = [f.lineno for f in traceback.extract_tb(err.__traceback__)
                if Path(f.filename).name == "replay.py"]
        raise SystemExit(f"Guarded replay stopped ({type(err).__name__}) on lines {line}") from None
