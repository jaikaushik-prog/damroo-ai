"""P03 §7. Inputs are aligned synthetic observations, oldest first."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from math import isfinite, log
from statistics import stdev


def number(value):
    """Interpret floats by their round-trip decimal strings. Missing stays missing."""
    if isinstance(value, Fraction):
        return value
    if type(value) not in (int, float, str, Decimal):
        return None
    try:
        x = Decimal(str(value))
    except InvalidOperation:
        return None
    return Fraction(x) if x.is_finite() else None


def realized_variance(intervals):
    """Exactly 75 regular intraday log moves. A complete flat grid is valid."""
    if intervals is None or isinstance(intervals, (str, bytes)) or len(intervals) != 75:
        return None
    rv = Fraction(0)
    for item in intervals:
        x = number(item)
        if x is None:
            return None
        rv += x * x
    return rv


def log_rv(rv):
    value = number(rv)
    if value is None or value < 0:
        return None
    return log(max(value, Fraction(1, 10**12)))


def sample_dispersion(moves):
    """Sample SD over the supplied common sample. Never drop another name here."""
    xs = [number(x) for x in moves]
    if len(xs) < 2 or None in xs:
        return None
    return stdev(xs)


@dataclass(frozen=True)
class CrossSection:
    members: int
    used: int
    breadth: Fraction | None
    dispersion: float | None

    @property
    def share(self):
        return Fraction(self.used, self.members) if self.members else None


def cross_section(closes, *, at=None):
    """One row per fixed prior member, with None for each missed live close."""
    if any(isinstance(row, (str, bytes)) for row in closes.values()):
        raise ValueError("expected aligned sequences of closes")
    if at is None:
        lengths = {len(series) for series in closes.values()}
        if len(lengths) > 1:
            raise ValueError("pad missing live closes in place")
        at = next(iter(lengths), 0) - 1
    moves, above = [], 0
    for series in closes.values():
        if at < 49 or at >= len(series):
            continue
        window = [number(x) for x in series[at-49:at+1]]
        if any(x is None or x <= 0 for x in window):
            continue
        last = window[-1]
        try:
            move = log(last / window[-2])
        except (OverflowError, ValueError):
            continue
        if not isfinite(move):
            continue
        moves.append(move)
        above += 50 * last > sum(window)
    n = len(moves)
    if n < 60:
        return CrossSection(len(closes), n, None, None)
    return CrossSection(len(closes), n, Fraction(above, n), sample_dispersion(moves))


@dataclass(frozen=True)
class Market:
    rv: Fraction | None
    sample: CrossSection
    daily_reference: bool

    @property
    def gaps(self):
        reasons = []
        if self.daily_reference is not True:
            reasons.append("DAILY_REFERENCE")
        rv = number(self.rv)
        if rv is None or rv < 0:
            reasons.append("RV_GRID")
        breadth = number(self.sample.breadth)
        if (not 60 <= self.sample.used <= self.sample.members
                or breadth is None or not 0 <= breadth <= 1):
            reasons.append("SMA50_SAMPLE")
        sd = number(self.sample.dispersion)
        if sd is None or sd < 0:
            reasons.append("DISPERSION")
        return tuple(reasons)

    @property
    def vector(self):
        if self.gaps:
            return None
        return (log_rv(self.rv), self.sample.dispersion, self.sample.breadth)


@dataclass(frozen=True)
class Day:
    regular: bool
    intervals: list | None
    daily_reference: bool

    def __post_init__(self):
        if type(self.regular) is not bool or type(self.daily_reference) is not bool:
            raise ValueError("expected regular and daily_reference flags")

    def grid_rv(self):
        return realized_variance(self.intervals) if self.regular else None

    def market(self, closes, *, at=None):
        return Market(self.grid_rv(), cross_section(closes, at=at), self.daily_reference)


@dataclass(frozen=True)
class RVHistory:
    slots: int
    valid: int
    threshold: Fraction | None


def simple_history(prior_regular):
    """AS1. Supply prior regular RV slots only. Keep holes and full warm-up."""
    if isinstance(prior_regular, (str, bytes)):
        raise ValueError("expected scheduled regular RV slots")
    window = prior_regular[-126:]
    xs = sorted(x for v in window if (x := number(v)) is not None and x >= 0)
    n = len(xs)
    if len(window) < 126 or n < 100:
        return RVHistory(len(window), n, None)
    i, r = divmod(4 * (n - 1), 5)
    q = xs[i] if not r else ((5 - r) * xs[i] + r * xs[i + 1]) / 5
    return RVHistory(126, n, q)


def evidence_at(days, closes, at):
    """Live-axis adapter. Keep a regular outage, skip a special for RV only."""
    if not 0 <= at < len(days):
        raise ValueError("invalid decision index")
    prior = []
    for j in range(at - 1, -1, -1):
        if days[j].regular:
            prior.append(days[j].grid_rv())
            if len(prior) == 126:
                break
    return days[at].market(closes, at=at), simple_history(prior[::-1])
