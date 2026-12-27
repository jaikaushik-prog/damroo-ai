"""Availability only. All trailing masks advance on their scheduled steps."""
from collections import deque
from math import fsum, isfinite, log1p

from c1b.coverage import floor90, intervals, spans
from c1b.custody import require
from c1b.observe import FULL

LAST60 = (1 << 60) - 1
LAST126 = (1 << 126) - 1


class Slope:
    def __init__(self):
        self.buf = deque()
        self.n = 0
        self.x = self.y = self.xx = self.xy = 0.0

    def add(self, pair):
        if len(self.buf) == 126:
            oldest = self.buf.popleft()
            if oldest is not None:
                x, y = oldest
                self.n -= 1
                self.x -= x
                self.y -= y
                self.xx -= x * x
                self.xy -= x * y
        self.buf.append(pair)
        if pair is not None:
            x, y = pair
            self.n += 1
            self.x += x
            self.y += y
            self.xx += x * x
            self.xy += x * y

    def prior(self):
        if len(self.buf) < 126 or self.n < 110:
            return None
        var = self.xx - self.x * self.x / self.n
        cov = self.xy - self.x * self.y / self.n
        if var <= 1e-10 * max(abs(self.xx), 1e-20):
            # Recenter directly near cancellation, including a constant market.
            xy = [p for p in self.buf if p is not None]
            if len({x for x, _ in xy}) < 2:
                return None
            mx, my = (fsum(v) / self.n for v in zip(*xy))
            var = fsum((x - mx) ** 2 for x, _ in xy)
            cov = fsum((x - mx) * (y - my) for x, y in xy)
        beta = cov / var if var > 0 else None
        return beta if beta is not None and isfinite(beta) else None


class History:
    def __init__(self):
        self.age = self.regular = self.gap = self.streak = 0
        self.pairs = self.stock = self.aligned = 0
        self.whole = self.good = self.with_market = self.risk = 0
        self.slope = Slope()

    def member(self):
        return self.regular >= 60 and self.whole.bit_count() >= 54 and self.streak > 0

    def begin(self, seen):
        reset = seen and self.gap >= 20
        if reset:
            self.__init__()
        self.gap = 0 if seen else self.gap + 1
        return reset

    def live(self, close, pair, market_pair, beta):
        raw = pair and self.age >= 126 and self.pairs.bit_count() >= 110
        aligned = market_pair is not None and beta is not None
        self.stock = ((self.stock << 1) | raw) & LAST60
        self.aligned = ((self.aligned << 1) | aligned) & LAST60
        self.pairs = ((self.pairs << 1) | pair) & LAST126
        self.slope.add(market_pair)
        self.streak = self.streak + 1 if close else 0
        self.age += 1

    def advance_regular(self, whole, good, market_day, nonzero):
        self.regular += 1
        self.whole = ((self.whole << 1) | whole) & LAST60
        self.good = ((self.good << 1) | good) & LAST60
        self.with_market = ((self.with_market << 1) | market_day) & LAST60
        self.risk = ((self.risk << 1) | nonzero) & LAST60

    def has_scale(self):
        return self.regular >= 60 and self.with_market.bit_count() >= 54 and bool(self.risk)


def daily_reference(members, returns):
    # A tested nonmember has no weight to remove. A missing member cannot
    # supply its own daily pair. Require both common and removal support.
    n = len(members)
    values = [returns[j] for j in members if returns[j] is not None]
    count, total = len(values), fsum(values)
    common = n >= 60 and count >= floor90(n)
    removal = common and count - 1 >= floor90(n - 1)
    out = []
    for j, x in enumerate(returns):
        if x is None or not common or (j in members and not removal):
            out.append(None)
            continue
        mean = (total - x) / (count - 1) if j in members else total / count
        out.append((log1p(mean), log1p(x)))
    return common, out


def panel_reference(panel, members, masks, base):
    # Count each interval separately. Neither the daily stock test nor a
    # later endpoint can alter the common market at an earlier time.
    n = len(members)
    sums, counts = [0.0] * 75, [0] * 75
    path = [None] * 75
    common = removal = 0
    if n >= 60:
        # Stable input order, independent of set iteration and worker timing.
        for j in sorted(members):
            p = panel[j].prices
            mask = masks[j]
            for k in range(75):
                if (mask >> k) & 1:
                    sums[k] += p[base+k+1] / p[base+k] - 1
                    counts[k] += 1
        for k, c in enumerate(counts):
            if c >= floor90(n):
                common |= 1 << k
                path[k] = log1p(sums[k] / c)
                if c - 1 >= floor90(n - 1):
                    removal |= 1 << k
    return path, common, removal, sums, counts


def risk_witness(prices, base, valid, beta, member, ref):
    # s^2 is a sum of nonnegative terms. One nonzero square proves positivity.
    # No F2 extreme, F3 response or F4 residual sum is needed or retained.
    path, _, _, sums, counts = ref
    require(isfinite(beta) and abs(beta) < 1e145)
    while valid:
        k = (valid & -valid).bit_length() - 1
        x = prices[base+k+1] / prices[base+k] - 1
        m = log1p((sums[k] - x) / (counts[k] - 1)) if member else path[k]
        e = log1p(x) - beta * m
        require(isfinite(e))
        if e * e > 0:
            return True
        valid &= valid - 1
    return False


def stock_day(p):
    return bool(p & 1 and p >> 74 and p.bit_count() >= 72 and spans(intervals(p), 6))
