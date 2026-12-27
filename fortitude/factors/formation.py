"""F1 and F2. Windows are elapsed slots, including explicit gaps."""
from collections import deque
from dataclasses import dataclass
from math import fsum, isfinite, sqrt

from .returns import BARS, Value


@dataclass(frozen=True)
class Fit:
    count: int
    slope: Value = None
    intercept: Value = None
    reason: str | None = None


def fit_beta(prior) -> Fit:
    """OLS on (stock, market) log returns strictly before the scored date."""
    if len(prior) > 126:
        raise ValueError("pass only the previous 126 live slots")
    pairs = [(r, m) for r, m in prior if r is not None and m is not None]
    n = len(pairs)
    if len(prior) < 126 or n < 110:
        return Fit(n, reason="beta_warmup" if len(prior) < 126 else "too_few_pairs")
    stock, market = zip(*pairs)
    if min(market) == max(market):
        return Fit(n, reason="zero_market_variance")
    mx, my = fsum(market) / n, fsum(stock) / n
    ss = fsum((m - mx) ** 2 for m in market)
    if not ss or not isfinite(ss):
        return Fit(n, reason="invalid_market_variance")
    slope = fsum((r - my) * (m - mx) for r, m in pairs) / ss
    return Fit(n, slope, my - slope * mx)


def residual(stock, market, beta):
    if stock is None or market is None or beta is None:
        return None
    return stock - beta * market


@dataclass(frozen=True)
class Contribution:
    date: str
    stock: Value
    market: Value
    fit: Fit
    adjusted: Value


class Momentum:
    def __init__(self):
        self.prior = deque(maxlen=126)
        self.window = deque(maxlen=60)

    def advance(self, date, stock, market):
        fit = fit_beta(self.prior)
        point = Contribution(date, stock, market, fit, residual(stock, market, fit.slope))
        self.window.append(point)
        self.prior.append((stock, market))
        return point

    def scores(self, minimum=60):
        if minimum not in (60, 58, 54):
            raise ValueError("unsupported AS8 policy")
        observed = [p for p in self.window if p.adjusted is not None]
        raw = [p.stock for p in self.window if p.stock is not None]
        reason = None
        if len(self.window) < 60 or self.window[0].fit.reason == "beta_warmup":
            reason = "formation_warmup"
        elif self.window[-1].adjusted is None:
            reason = self.window[-1].fit.reason or "missing_current_pair"
        elif len(observed) < minimum:
            reason = "too_few_matched_dates"
        return dict(minimum=minimum, observed=len(observed), reason=reason,
                    dates=[p.date for p in observed],
                    raw60=fsum(raw) if len(raw) == 60 else None,
                    momentum=fsum(p.stock for p in observed) if not reason else None,
                    f1=fsum(p.adjusted for p in observed) if not reason else None)


@dataclass(frozen=True)
class Burst:
    date: str
    intervals: int
    candidates: int
    squares: float
    maximum: Value
    minimum: Value
    start: int | None                   # Zero-based starting boundary
    reason: str | None = None


def burst(date, moves, usable=True) -> Burst:
    """One day's residual log intervals. Overnight is never part of this vector."""
    if len(moves) != BARS:
        raise ValueError("expected 75 intraday slots")
    valid = [u for u in moves if u is not None]
    windows = []
    if usable:
        for k in range(BARS - 5):
            run = moves[k:k + 6]
            if None not in run:
                windows.append((fsum(run), k))
    if not windows:
        return Burst(date, len(valid), 0, 0.0, None, None, None,
                     "no_valid_window" if usable else "stock_day_screen")
    maximum, start = max(windows, key=lambda w: w[0])
    return Burst(date, len(valid), len(windows), fsum(u * u for u in valid),
                 maximum, min(windows)[0], start)


@dataclass(frozen=True)
class Risk:
    days: int
    candidates: int
    intervals: int
    squares: float
    scale: Value
    positive: Value
    negative: Value
    date: str | None
    start: int | None
    f2: Value
    reason: str | None


def risk(days, *, complete_only=False) -> Risk:
    """P03 risk uses every valid interval on candidate days, divided by days."""
    if len(days) > 60:
        raise ValueError("pass only the last 60 regular slots")
    valid = [d for d in days if d.candidates and (not complete_only or d.intervals == BARS)]
    n = len(valid)
    squares = fsum(d.squares for d in valid)
    winner = max(valid, key=lambda d: d.maximum, default=None)
    jump = max(0.0, winner.maximum) if winner else None
    loss = min(0.0, min(d.minimum for d in valid)) if valid else None
    reason = ("risk_warmup" if len(days) < 60 else
              "too_few_usable_days" if n < 54 else None)
    scale = None if reason else sqrt(squares / n)
    if scale is not None and not (isfinite(scale) and scale > 0):
        reason = "zero_risk" if scale == 0 else "invalid_risk"
    return Risk(n, sum(d.candidates for d in valid), sum(d.intervals for d in valid),
                squares, scale, jump, loss, winner.date if jump else None,
                winner.start if jump else None, None if reason else -jump / scale, reason)


def deletion_example(formation, concentration, *, same_basis):
    """Only for an independently reconciled daily/interval decomposition."""
    if (same_basis and formation["f1"] is not None and concentration.f2 is not None
            and concentration.date in formation["dates"]):
        return formation["f1"] - concentration.positive
    return None
