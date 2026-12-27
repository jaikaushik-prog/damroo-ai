"""Common market clocks, exact synthetic boundaries and stock participation."""
from collections import deque
from dataclasses import dataclass
from decimal import Context, Decimal, Inexact, InvalidOperation, Overflow, localcontext
from math import isfinite
from statistics import median

from .returns import BARS, Value

STARTS = tuple(range(0, BARS - 8, 3))
FLOOR = Decimal("-0.0020")
# Fail on inexact arithmetic for synthetic decimal moves. Never round a cutoff.
REFERENCE = Context(prec=80, traps=[Inexact, InvalidOperation, Overflow])


def decimal(x):
    value = Decimal(str(x))
    if not value.is_finite():
        raise ValueError("use finite market moves or None")
    return value


@dataclass(frozen=True)
class Event:
    status: str
    a: int | None = None
    b: int | None = None
    c: int | None = None
    slot: int | None = None


@dataclass(frozen=True)
class Cutoff:
    count: int
    index: Decimal | None = None
    q05: Decimal | None = None
    threshold: Decimal | None = None


def cutoff(prior):
    """Linear fifth percentile on a fixed same-slot history, strictly lagged."""
    if len(prior) > 126:
        raise ValueError("pass only the previous 126 regular slots")
    valid = sorted(decimal(x) for x in prior if x is not None)
    n = len(valid)
    if len(prior) < 126 or n < 100:
        return Cutoff(n)
    with localcontext(REFERENCE):
        h = Decimal(n - 1) / 20
        k = int(h)
        q = valid[k] + (h - k) * (valid[k + 1] - valid[k])
        return Cutoff(n, h, q, min(FLOOR, q))


def first_shock(moves, thresholds, path):
    """AS3. Slot numbers and boundary offsets both start at zero."""
    if len(path) != BARS or len(moves) != len(STARTS) or len(thresholds) != len(STARTS):
        raise ValueError("expected 23 slots and a full grid with gaps in place")
    for j, start in enumerate(STARTS):
        if moves[j] is None:
            return Event("ambiguous_missing_move", slot=j)
        move = decimal(moves[j])
        if move > FLOOR:
            continue
        if thresholds[j] is None:
            return Event("ambiguous_missing_threshold", slot=j)
        if move <= decimal(thresholds[j]):
            if None in path[start + 3:start + 9]:
                return Event("missing_followup", start, start + 3, slot=j)
            return Event("completed", start, start + 3, start + 9, j)
    return Event("no_event")


class ShockClock:
    def __init__(self):
        self.history = [deque(maxlen=126) for _ in STARTS]

    def advance(self, path):
        if len(path) != BARS:
            raise ValueError("regular market grid must have 75 slots")
        with localcontext(REFERENCE):
            moves = []
            for start in STARTS:
                part = path[start:start + 3]
                moves.append(None if None in part else sum(map(decimal, part)))
        cutoffs = [cutoff(past) for past in self.history]
        event = (first_shock(moves, [q.threshold for q in cutoffs], path)
                 if len(self.history[0]) == 126 else Event("warmup"))
        # Include later valid slots in future calibrations, even on shock days.
        for history, move in zip(self.history, moves):
            history.append(move)
        return event, moves, cutoffs


def log_levels(moves):
    """Compound from the open. A missing move breaks the derived level chain."""
    levels = [Decimal(0)]
    with localcontext(REFERENCE):
        for x in moves:
            prev = levels[-1]
            levels.append(None if x is None or prev is None else prev + decimal(x))
    return levels


def excursion(levels):
    """AS5–AS6. Accept miniature complete sessions and independently observed levels."""
    if not levels or len(levels) > BARS + 1:
        raise ValueError("expected open and at most 75 completed closes")
    a, b, high = 0, None, None
    gap = False
    with localcontext(REFERENCE):
        for k, level in enumerate(levels):
            if level is None:
                if b is None:
                    return Event("search_unavailable")
                gap = True
                continue
            value = decimal(level)
            if b is None:
                if high is None or value >= high:
                    a, high = k, value
                elif value - high <= Decimal("-0.0040"):
                    b = k
            elif value - high >= Decimal("-0.0005"):
                if gap:
                    return Event("first_passage_unknown", a, b)
                return Event("completed", a, b, k)
    if b is None:
        return Event("no_decline")
    return Event("completion_unknown" if gap else "incomplete", a, b)


@dataclass(frozen=True)
class Response:
    reason: str | None
    value: Value = None
    first: Value = None
    second: Value = None
    prior_scale: Value = None
    immediate_only: Value = None


def _legs(event, residuals, usable):
    if event.status != "completed":
        return None, None, event.status
    if not usable:
        return None, None, "stock_day_screen"
    a, b, c = event.a, event.b, event.c
    if len(residuals) < c or None in residuals[a:c]:
        return None, None, "missing_aligned_path"
    # D11 also applies to the stock's two event sums. Keep the normalization
    # and published score numeric after the exact checkpoint comparison.
    with localcontext(REFERENCE):
        return sum(map(decimal, residuals[a:b])), sum(map(decimal, residuals[b:c])), None


def defence(event, residuals, prior_scale, usable=True):
    a, b, reason = _legs(event, residuals, usable)
    if reason:
        return Response(reason)
    if prior_scale is None or not isfinite(prior_scale) or prior_scale <= 0:
        return Response("prior_risk_unavailable", first=float(a), second=float(b))
    with localcontext(REFERENCE):
        weaker = min(a, a + b)
    return Response(None, float(weaker) / prior_scale, float(a), float(b),
                    prior_scale, float(a) / prior_scale)


def recovery(event, residuals, usable=True):
    down, up, reason = _legs(event, residuals, usable)
    if reason:
        return Response(reason)
    with localcontext(REFERENCE):
        return Response(None, float(down + up), float(down), float(up))


def event_score(observations, minimum):
    """One value or None per regular date, including dates without an event."""
    if len(observations) > 126:
        raise ValueError("pass only the last 126 regular slots")
    good = [(i, x) for i, x in enumerate(observations) if x is not None]
    reason = ("event_warmup" if len(observations) < 126 else
              "too_few_events" if len(good) < minimum else None)
    return dict(count=len(good), reason=reason,
                age=len(observations) - 1 - good[-1][0] if good else None,
                value=None if reason else median(x for _, x in good))
