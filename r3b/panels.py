"""Compute frozen-panel diagnostics separately for each scheduled cohort."""
from collections import Counter
from itertools import combinations
from statistics import mean

from .choices import midranks, NOISE
from .stats import avg, spearman, ols, MATURE
from .study import basket, comparison

NAMES = ("M", "F1", "F2", "F3", "F4", "beta", "vol")
FULL = NAMES[:5]
SHORT = ("M", "F2", "F3", "F4")


def column(rows, key):
    return [r.get(key) for r in rows]


def distribution(stats, key, scores, ids, target):
    """Spearman on labelled names. Freeze bins before accessing outcomes."""
    order = sorted(ids, key=lambda j: (scores[j], j))
    bins = [[] for _ in range(5)]
    for k, j in enumerate(order):
        bins[5*k//len(ids)].append(j)
    valid = [j for j in ids if target[j] is not None]
    if len(valid) < 10 or 5*len(valid) < 4*len(ids):
        return
    ic = spearman([scores[j] for j in valid], [target[j] for j in valid])
    if ic is None:
        stats[key+"constant"] = 1
        return
    stats[key] = ic
    means = [avg(target[j] for j in b) for b in bins]
    if None not in means:
        for i, x in enumerate(means):
            stats[key+str(i)] = x
        stats[key+"ls"] = means[-1] - means[0]


def pct(v):
    return {j: r/(2*max(1, len(v)-1)) for j, r in midranks(v).items()}


def ordered(ids, scores):
    return sorted(ids, key=lambda j: (-scores[j], j))


def match(out, key, ids, scores, y, controls=()):
    side = len(ids)//3
    if side < 5:
        return
    order = ordered(ids, scores)
    hi, lo = order[:side], order[-side:]
    both = [[y[j] for j in part if y[j] is not None] for part in (hi, lo)]
    if min(map(len, both)) >= 5:
        out[key] = mean(both[0]) - mean(both[1])
    if not controls:
        return
    eligible = {j for j in lo if all(j in c for c in controls)}
    pairs = []
    for j in hi:
        if not eligible or not all(j in c for c in controls):
            continue
        k = min(eligible, key=lambda k: (sum((c[j]-c[k])**2 for c in controls), k))
        eligible.remove(k)
        if y[j] is not None and y[k] is not None:
            pairs.append(y[j]-y[k])
    if len(pairs) >= 5:
        out[key+"matched"] = mean(pairs)


def cross(out, ids, short, rows, y, mae):
    columns = {key: {j: rows[j][k] for j in ids if rows[j][k] is not None}
               for k, key in enumerate(NAMES)}
    ranks = {key: pct(values) for key, values in columns.items()}
    for prefix, population, names in [("full", ids, FULL), ("short", short, SHORT)]:
        out[prefix+"count"] = len(population)
        out[prefix+"labels"] = sum(y[j] is not None for j in population)
        out[prefix+"lows"] = sum(mae[j] is not None for j in population)
        for name in names:
            key = prefix+name
            distribution(out, key, columns[name], population, y)
            if name in ("M", "F3"):
                distribution(out, key+"low", columns[name], population, mae)
            if name != "M" and key in out and prefix+"M" in out:
                out[key+"vs"] = out[key] - out[prefix+"M"]
        for a, b in combinations(FULL, 2):
            out[prefix+a+b+"rho"] = spearman([columns[a][j] for j in population],
                                              [columns[b][j] for j in population])
    usable = [j for j in ids if y[j] is not None and j in ranks["vol"]]
    out["reg_n"] = len(usable)
    out["reg_loss"] = len(usable) < len(ids)
    out["reg_missing_y"] = out["fulllabels"] < len(ids)
    out["reg_missing_vol"] = len(ranks["vol"]) < len(ids)
    b, status = ols([[ranks[name][j]-0.5 for j in usable] for name in NAMES],
                    [y[j] for j in usable])
    out["reg_status"] = status
    if b is not None:
        out.update({"slope"+name: value for name, value in zip(NAMES, b)})
    for name in SHORT[1:]:
        match(out, "third"+name, short, columns[name], y, (ranks["F1"], ranks["vol"]))
    groups = [[] for _ in range(5)]
    for i, j in enumerate(ordered(ids, columns["M"])):
        groups[5*i//len(ids)].append(j)
    raw = {}
    for i, group in enumerate(groups):
        match(raw, i, group, columns["F1"], y)
    out["withinraw"] = avg(raw.values())


def summarize(frame, lab, rule):
    policy = frame["policies"].get(rule)
    if not policy:
        return {}
    ids, short, picks = policy["mask"], policy["short"], policy["picks"]
    rows = {j: xs for j, _, *xs in frame["stocks"]}
    values = {j: xs for j, *xs in lab["rows"] if j in rows}
    y = {j: values[j][0] for j in ids}
    clean = {j: y[j] if values[j][3] else None for j in ids}
    mae = {j: values[j][4] for j in ids}
    out = dict(i=frame["i"], gate=frame["gate"], frozen=policy)
    out["lost"] = Counter((values[j][1], values[j][2]) for j in ids if y[j] is None)
    out["gapped"] = sum(y[j] is not None and clean[j] is None for j in ids)
    out["rv"] = lab["next_rv"]
    if frame["cutoff"] is not None and out["rv"] is not None:
        out["high"] = float(out["rv"] > frame["cutoff"])
    for arm in ("F", "B", "M"):
        out[arm] = basket(picks[arm], y)
    for a, b in [("F","B"), ("F","M"), ("B","M"), ("F","12"), ("F","123"),
                 ("F","124"), ("F","134"), ("F","rawF"), ("123","12"), ("124","12")]:
        out[a+"-"+b] = comparison(picks[a], picks[b], y)
    out["complete"] = comparison(picks["F"], picks["B"], clean)["per_k"]
    out["shared"] = all(out[k] is not None for k in ("F","B","M"))
    if picks["F"]:
        contrasts = [comparison(picks["F"], picks[arm], y)["slots"] for arm in NOISE]
        if None not in contrasts:
            out["placebo"] = mean(contrasts)
            out.update(dict(zip(NOISE, contrasts)))
        all_arms = [basket(picks[k], y) for k in ("12", "123", "124", "F")]
        if None not in all_arms:
            a, b, c, d = all_arms
            out["interaction"] = d-b-c+a
            out["joint"] = d-a
            out["inc3"] = d-c
            out["inc4"] = d-b
            out["base3"] = b-a
            out["base4"] = c-a
    cross(out, ids, short, rows, y, mae)
    return out


def evaluate(frames, labels, rule):
    out = [summarize(f, lab, rule) for f, lab in zip(frames, labels, strict=True)
           if lab is not None]
    assert len(out) == len(MATURE)
    return out
