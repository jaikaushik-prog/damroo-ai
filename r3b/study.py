"""Fixed opening labels and comparisons. Choices have already been archived."""
from bisect import bisect_right
from math import fsum
from statistics import mean, median

from c1c.diagnose import REVIEW
from r2.clock import DAYS, REG
from .choices import RULES, changes


def endpoint(series, i):
    if DAYS[i] in REVIEW:
        return "unresolved_clock"
    if series.opening[i]:
        return "observed"
    return "invalid_or_untraded" if series.opening_seen[i] else "absent"


def label(series, i):
    """All diagnostics in simple bp. No estimate of economic continuity."""
    a, b = i + 1, i + 6
    if b >= len(DAYS):
        raise ValueError("boundary")
    start, end = endpoint(series, a), endpoint(series, b)
    y = low = None
    continuous = all(series.close[a:b])
    if start == end == "observed":
        opening = series.opening[a]
        y = 10000 * (series.opening[b] / opening - 1)
        lows = series.low[a:b]
        if all(lows):
            low = 10000 * (min(min(lows), series.opening[b]) / opening - 1)
    return [y, start, end, continuous, low]


def observe(frames, panel, rv):
    labels = []
    for row in frames:
        i = row["i"]
        if i + 6 >= len(DAYS):
            labels.append(None)
            continue
        ids = sorted({j for policy in row["policies"].values() for j in policy["mask"]})
        next_regular = REG[bisect_right(REG, i)]
        labels.append(dict(rows=[[j, *label(panel[j], i)] for j in ids],
                           next_rv=rv[next_regular]))
    return labels


def comparison(left, right, values):
    delta = changes(left, right)
    plus, minus = delta["added"], delta["displaced"]
    k, j, m = len(left), len(plus), len(minus)
    out = dict(k=k, j=j, m=m, shared=len(delta["shared"]),
               lost_add=sum(values[x] is None for x in plus),
               lost_drop=sum(values[x] is None for x in minus),
               lost_same=sum(values[x] is None for x in delta["shared"]))
    out.update(per_k=None, per_j=None, slots=None)
    if not (out["lost_add"] or out["lost_drop"]):
        inserted = [values[x] for x in plus]
        rejected = [values[x] for x in minus]
        d = fsum(inserted) - fsum(rejected)
        out.update(slots=d/10, added=inserted, displaced=rejected)
        if k == len(right) and k:
            out["per_k"] = d/k
            out["per_j"] = d/j if j else None
    return out


def basket(ids, values):
    if any(values[x] is None for x in ids):
        return None
    return fsum(values[x] for x in ids) / 10


def first(frames, labels):
    lines = []
    for rule in RULES:
        plans, cash, success = 0, 0, []
        for f, lab in zip(frames, labels, strict=True):
            if rule not in f["policies"] or lab is None:
                continue
            a = f["policies"][rule]["picks"]
            if not a["F"]:
                cash += 1
                continue
            plans += 1
            row = comparison(a["F"], a["B"], {p[0]: p[1] for p in lab["rows"]})
            if row["per_k"] is not None:
                success.append(row["per_k"])
        lines.append(f"{rule} F minus B, as-stored gross bp. Plans {plans}, cash {cash}, "
                     f"measured {len(success)}, mean {mean(success):.3f}, "
                     f"median {median(success):.3f}, positive {sum(x > 0 for x in success)}")
    return "\n".join(lines)
