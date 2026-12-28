"""R5A inference for paired unadjusted daily means, in basis points."""
from math import fsum, sqrt
from random import Random

LAGS = (5, 20, 40)
MIN_PAIRS = 20
BLOCK = 20
DRAWS = 2000
MIN_DRAWS = 1900
SEED = 17


def unavailable(reason):
    return {"status": "unavailable", "reason": reason}


def differences(left, right):
    # Keep the first close as an empty clock slot, as in R4C. Never cross a hole.
    result = [None]
    for i in range(1, len(left)):
        a, b, x, y = left[i-1], left[i], right[i-1], right[i]
        result.append(None if None in (a, b, x, y) else (b/a - y/x) * 10000)
    return result


def hac(scores, mean, lag):
    # Missing slots have zero influence, not zero returns. Scores already include 1/n.
    n = len(scores)
    meat = fsum(x*x for x in scores)
    for h in range(1, min(n, lag+1)):
        cross = fsum(scores[i] * scores[i-h] for i in range(h, n))
        meat += 2 * (1 - h/(lag+1)) * cross
    se = sqrt(max(0.0, meat))
    return dict(status="available", se_bp=se, ci95_bp=[mean-1.96*se, mean+1.96*se])


def starts(length):
    """Identical consecutive live slots for all arms, including missing observations."""
    if length < BLOCK:
        return ()
    rng = Random(SEED)
    return tuple(tuple(rng.randrange(length-BLOCK+1) for _ in range(0, length, BLOCK))
                 for _ in range(DRAWS))


def quantile(ordered, p):
    i, part = divmod((len(ordered)-1)*p, 1)
    j = int(i)
    return ordered[j] + part * (ordered[j+1]-ordered[j])


def bootstrap(series, draws):
    # Differences and validity masks are paired before sampling. Block sums and
    # counts give the same mean as gathering both arms at every sampled index.
    def windows(width):
        result = []
        for i in range(len(series)-BLOCK+1):
            obs = [v for v in series[i:i+width] if v is not None]
            result.append((fsum(obs), len(obs)))
        return result

    full = windows(BLOCK)
    tail = windows(len(series) % BLOCK or BLOCK)
    means = []
    for draw in draws:
        parts = [full[k] for k in draw[:-1]] + [tail[draw[-1]]]
        count = sum(n for _, n in parts)
        if count:
            means.append(fsum(v for v, _ in parts)/count)
    result = dict(valid=len(means), attempted=len(draws), ci95_bp=None)
    if len(means) < MIN_DRAWS:
        return result | unavailable("fewer_than_1900_valid_draws")
    means.sort()
    return result | dict(status="available", ci95_bp=[quantile(means, p) for p in (.025, .975)])


def paired(left, right, draws):
    series = differences(left, right)
    values = [v for v in series if v is not None]
    n = len(values)
    mean = fsum(values)/n if n else None
    summary = dict(possible=len(series)-1, usable=n, nonzero=sum(v != 0 for v in values),
                   mean_bp=mean, constant=len(set(values)) == 1)
    if n < MIN_PAIRS:
        missing = unavailable("fewer_than_20_pairs") | dict(ci95_bp=None)
        return summary | dict(status="insufficient", hac={str(k): missing for k in LAGS},
                              bootstrap=missing | dict(valid=0, attempted=0))
    scores = [(v-mean)/n if v is not None else 0.0 for v in series]
    return summary | dict(status="descriptive",
                          hac={str(k): hac(scores, mean, k) for k in LAGS},
                          bootstrap=bootstrap(series, draws))
