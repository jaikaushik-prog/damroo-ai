"""One row per scheduled date. Missing observations retain their calendar slots."""
from functools import lru_cache
from math import fsum, sqrt, isfinite
from random import Random
from statistics import mean, median, stdev

from r2.clock import DAYS
from .choices import midranks
from .factors import DATES, FIRST

MATURE = tuple(i for i in DATES if i+6 < len(DAYS))


def avg(xs):
    valid = [x for x in xs if x is not None]
    return mean(valid) if valid else None


def corr(x, y):
    if len(x) < 2:
        return None
    a, b = fsum(x)/len(x), fsum(y)/len(y)
    u, v = [z-a for z in x], [z-b for z in y]
    denom = sqrt(fsum(z*z for z in u) * fsum(z*z for z in v))
    return fsum(i*j for i, j in zip(u, v)) / denom if denom else None


def spearman(x, y):
    def ranks(z):
        d = midranks(dict(enumerate(z)))
        return [d[j] for j in range(len(z))]
    return corr(ranks(x), ranks(y))


def hac(series, lags=4):
    """Bartlett sandwich for a mean across observed dates only."""
    x = [v for v in series if v is not None]
    if len(x) < 20:
        return None
    m = mean(x)
    z = [v - m if v is not None else 0 for v in series]
    ss = fsum(v*v for v in z)
    for k in range(1, lags+1):
        ss += 2*(1 - k/(lags+1)) * fsum(a*b for a, b in zip(z, z[k:]))
    return sqrt(max(0, ss)) / len(x)


def interval(series, lags=4):
    se = hac(series, lags)
    if se is not None:
        m = avg(series)
        return m - 1.96*se, m + 1.96*se


@lru_cache(maxsize=1)
def blocks():
    """Sample actual 20-live-step blocks. Share draws including holes across arms."""
    rng = Random(17)
    length = len(DAYS) - 6 - FIRST
    idx = {i-FIRST: j for j, i in enumerate(MATURE)}
    starts = [[idx[d] for d in range(k, k+20) if d in idx]
              for k in range(length-19)]
    reps = []
    for _ in range(2000):
        row = []
        for offset in range(0, length, 20):
            k = rng.randrange(len(starts))
            cap = k + min(length-offset, 20)
            row.extend(j for j in starts[k] if MATURE[j]-FIRST < cap)
        reps.append(row)
    return reps


def limits(draws):
    values = sorted(x for x in draws if x is not None)
    if len(values) < 1900:
        return None
    def q(p):
        h = (len(values)-1)*p
        k = int(h)
        return values[k] + (h-k)*(values[k+1]-values[k])
    return q(0.025), q(0.975)


def boot(series):
    if sum(x is not None for x in series) < 20:
        return None
    assert len(series) == len(MATURE)
    means = []
    for row in blocks():
        x = [series[j] for j in row if series[j] is not None]
        if x:
            means.append(fsum(x)/len(x))
    return limits(means)


def describe(series):
    x = [v for v in series if v is not None]
    return dict(n=len(x), mean=avg(x), median=median(x) if x else None,
                sd=stdev(x) if len(x)>1 else None,
                positive=100*sum(v>0 for v in x)/len(x) if x else None)


def dot(x, y):
    return fsum(a*b for a, b in zip(x, y, strict=True))


def ols(columns, y):
    """Unweighted cross-section with intercept. Twice-orthogonalized QR."""
    n, k = len(y), len(columns)
    if n <= k+1:
        return None, "short"
    q, r = [], [[0.0]*k for _ in range(k)]
    for j, col in enumerate(columns):
        if len(col) != n:
            raise ValueError("misaligned regression")
        m = fsum(col)/n
        v = [x-m for x in col]
        for _ in range(2):
            for h, basis in enumerate(q):
                w = dot(basis, v)
                r[h][j] += w
                v = [x-w*u for x, u in zip(v, basis)]
        norm = sqrt(dot(v, v))
        if norm <= 1e-12*sqrt(n):
            return None, "singular"
        r[j][j] = norm
        q.append([x/norm for x in v])
    slopes = [0.0]*k
    for j in reversed(range(k)):
        slopes[j] = (dot(q[j], y) - dot(r[j], slopes)) / r[j][j]
    if not all(map(isfinite, slopes)):
        return None, "singular"
    return slopes, "fit"
