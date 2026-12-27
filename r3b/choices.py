"""Pre-gate choices. This module accepts no outcomes, open quotes or gates."""
from math import sqrt
from random import Random

from r2.clock import REG

NOISE = tuple(f"N{k}" for k in range(101, 121))
RULES = ("60", "58")
ARMS = {"F": (1, 2, 3, 4), "12": (1, 2), "123": (1, 2, 3),
        "124": (1, 2, 4), "134": (1, 3, 4)}
REG_INDEX = {i: k for k, i in enumerate(REG)}


def midranks(values):
    """Twice zero-based midrank. All local columns have the same denominator."""
    order = sorted(values, key=values.get)
    result = {}
    start = 0
    while start < len(order):
        stop = start + 1
        while stop < len(order) and values[order[stop]] == values[order[start]]:
            stop += 1
        for j in order[start:stop]:
            result[j] = start + stop - 1
        start = stop
    return result


def shortlist(scores, col):
    ordered = sorted(scores, key=lambda j: (-scores[j][col], j))
    return [j for j in ordered[:(3*len(scores)+9)//10] if scores[j][col] > 0]


def rank_columns(scores, ids, columns):
    return {k: midranks({j: scores[j][k] for j in ids}) for k in columns}


def pick(ids, ranks):
    return sorted(ids, key=lambda j: (-sum(r[j] for r in ranks), j))[:10]


def changes(a, b):
    shared = sorted(set(a) & set(b))
    return dict(shared=shared, added=sorted(set(a)-set(b)), displaced=sorted(set(b)-set(a)))


class Placebo:
    """Keyed streams advance exactly once per elapsed regular date on demand."""
    def __init__(self):
        self.states = {}

    def value(self, arm, key, k, now):
        code = arm, key, k
        if code not in self.states:
            rng = Random(f"{arm}:{key}:{k}")
            self.states[code] = (0, rng.gauss(), rng)
        prev, z, rng = self.states[code]
        assert now >= prev
        scale = sqrt(1 - 0.98**2)
        for _ in range(now - prev):
            z = 0.98*z + scale*rng.gauss()
        self.states[code] = now, z, rng
        return z


def choose(scores, now, noise):
    f, m = shortlist(scores, 1), shortlist(scores, 0)
    ranks = rank_columns(scores, f, (1, 2, 3, 4))
    picks = dict(B=f[:10], M=m[:10])
    picks["rawF"] = pick(m, list(rank_columns(scores, m, (0, 2, 3, 4)).values()))
    for arm, columns in ARMS.items():
        picks[arm] = pick(f, [ranks[k] for k in columns])
    for arm in NOISE:
        fake = [midranks({j: noise.value(arm, j, k, now) for j in f}) for k in range(3)]
        picks[arm] = pick(f, [ranks[1], *fake])
    return dict(mask=sorted(scores), short=f, raw_short=m, picks=picks,
                fb=changes(picks["F"], picks["B"]), fm=changes(picks["F"], picks["M"]),
                bm=changes(picks["B"], picks["M"]))


def freeze(frames, size):
    noise = Placebo()
    for frame in frames:
        frame["policies"] = {}
        for q in RULES:
            scores = {j: row for j, n, *row in frame["stocks"] if n >= int(q)}
            assert len(scores) <= size
            if len(scores) >= 60:
                frame["policies"][q] = choose(scores, REG_INDEX[frame["i"]], noise)
