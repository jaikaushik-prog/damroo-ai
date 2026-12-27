"""Synthetic session boundaries and frozen equal-weight references (P03 §2)."""
from dataclasses import dataclass
from math import expm1, fsum, isfinite, log, log1p

BARS = 75
EMPTY = (None,) * BARS
Value = float | None


def adjacent(previous: Value, current: Value) -> Value:
    """One scheduled pair only. Callers must advance previous even on a gap."""
    if previous is None or current is None:
        return None
    return log(current / previous)


@dataclass(frozen=True)
class Tape:
    """One completed synthetic session. Prices share a basis. None means absent."""
    close: Value = None                  # Independent daily close, INR
    opening: Value = None
    closes: tuple[Value, ...] = EMPTY   # Completed closes 1..75
    volume: tuple[Value, ...] = EMPTY
    turnover: Value = None               # Independently supplied daily INR value
    atr: Value = None                    # Predetermined C2B sizing input
    eligible: bool = True                # Identity / unit screen supplied by caller

    def __post_init__(self):
        if len(self.closes) != BARS or len(self.volume) != BARS:
            raise ValueError("supply all 75 positions, including missing markers")
        for x in (self.close, self.opening, self.atr, *self.closes):
            if x is not None and (not isfinite(x) or x <= 0):
                raise ValueError("use a positive finite price or None")
        for x in (self.turnover, *self.volume):
            if x is not None and (not isfinite(x) or x < 0):
                raise ValueError("invalid volume or traded value")
        if type(self.eligible) is not bool:
            raise ValueError("eligible must be boolean")

    def grid(self):
        prices = [p if v and v > 0 else None for p, v in zip(self.closes, self.volume)]
        opening = self.opening if prices[0] is not None else None
        bars = BARS - prices.count(None)
        ok = opening is not None and prices[-1] is not None and bars >= 72
        # A lost close also invalidates the next interval. No forward fill.
        moves = tuple(map(adjacent, [opening, *prices[:-1]], prices))
        return Grid(moves, bars, ok)


@dataclass(frozen=True)
class Grid:
    moves: tuple[Value, ...]
    bars: int
    usable: bool


def equal_weight(log_returns):
    """Mean simple return transformed back to log units on a valid sample."""
    return log1p(fsum(map(expm1, log_returns)) / len(log_returns))


def references(paths, members):
    """Build common and stock-specific vectors for the same prior basket.

    Each column is an independent observation (daily, overnight or five-minute).
    Do not use the completed-day screen when making the common clock.
    """
    members = sorted(members)
    size = len(members)
    if len(set(members)) != size or size > 100 or not set(members) <= paths.keys():
        raise ValueError("expected up to 100 distinct known prior members")
    width = len(next(iter(paths.values())))
    if not all(len(path) == width for path in paths.values()):
        raise ValueError("misaligned reference paths")
    if size < 60:
        missing = (None,) * width
        return missing, dict.fromkeys(paths, missing)

    def observed(total, count, n):
        return log1p(total / count) if 10 * count >= 9 * n else None

    common = []
    own = {s: [] for s in members}
    for j in range(width):
        values = {s: expm1(paths[s][j]) for s in members if paths[s][j] is not None}
        count = len(values)
        total = fsum(values.values())
        common.append(observed(total, count, size))
        # Keep the summation remainder when removing the member's own move.
        remainder = fsum([*values.values(), -total])
        for s in members:
            if s in values:
                reduced = fsum((total, -values[s], remainder))
                own[s].append(observed(reduced, count - 1, size - 1))
            else:
                own[s].append(observed(total, count, size - 1))
    common = tuple(common)
    return common, {s: tuple(own[s]) if s in own else common for s in paths}
