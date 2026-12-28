"""Exact fixed ranks and expanded C3C requests. No labels or execution paths in ranking."""
from concurrent.futures import ProcessPoolExecutor

from c1b import observe
from c1b.custody import require
from fortitude.c3c import choices, source
from r2.clock import DAYS, check_clock
from r3b.choices import rank_columns, shortlist
from r3b.source import DATE_INDEX


def order(scores, short, weights):
    ranks = rank_columns(scores, short, (1, 2, 3, 4))
    vote = {j: sum(w * ranks[k][j] for k, w in enumerate(weights, 1)) for j in short}
    return tuple(sorted(short, key=lambda j: (-vote[j], j))[:10])


def freeze():
    check_clock()
    frozen, policies, original = choices.choices()
    frames = {f["i"]: f for f in frozen}
    rows = []
    for q, plans in policies.items():
        for i, picks in plans.items():
            f = frames[i]
            scores = {j: v for j, n, *v in f["stocks"] if n >= int(q)}
            short = shortlist(scores, 1)
            require(short == f["policies"][q]["short"])
            require(order(scores, short, (1, 1, 1, 1)) == picks["F"])
            rows.append((i, picks, scores, short))
    needs = [s.copy() for s in original]
    for i, picks, scores, short in rows:
        picks["WG"] = order(scores, short, (2, 2, 1, 1))
        require(len(picks["WG"]) == len(picks["F"]))
        if i + 6 < len(DAYS):
            for j in picks["WG"]:
                needs[j].add(i)
    return frames, policies, original, needs


def expected(masks, signals):
    """Every supported bar in each holding window plus the next traded day."""
    traded = {DATE_INDEX[d]: o.positive & source.TRADE[DATE_INDEX[d]]
              for d, o in masks.items()}
    days = {k for i in signals for k in range(i+1, i+7)}
    for i in signals:
        later = next((k for k in range(i+7, len(DAYS)) if traded.get(k)), None)
        if later is not None:
            days.add(later)
    return {k: traded[k] for k in days if traded.get(k)}


def check_paths(series, signals, required):
    require(set(series.atr) == signals and set(series.bars) == set(required))
    missing = 0
    for i, mask in required.items():
        for k in source.TIMES[i]:
            px, low = series.quote(i, k)
            require((px > 0) == (low > 0) == bool(mask >> k & 1))
    for i in signals:
        missing += sum(k not in required for k in range(i+1, i+7))
    return missing


def load(needs, progress):
    """Use the pinned development installation and the original per-stream reader."""
    vault, jobs = source.installation()
    tasks, spans = [], []
    for job, (_, _, masks) in zip(jobs, observe.records(vault, jobs), strict=True):
        signals = needs[len(spans)] if masks else None
        tasks.append((vault, job, signals))
        if masks:
            spans.append(expected(masks, signals))
    require(len(spans) == len(needs) == 446)
    panel, missing = [], 0
    with ProcessPoolExecutor(max_workers=3) as pool:
        for k, s in enumerate(pool.map(source.read_task, tasks), 1):
            if s is not None:
                j = len(panel)
                missing += check_paths(s, needs[j], spans[j])
                panel.append(s)
            if k % 100 == 0:
                progress(f"{k} guarded streams checked")
    require(len(panel) == len(spans))
    return panel, missing
