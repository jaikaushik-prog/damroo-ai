"""Common market clock. Each span is a half-open range of interval indices."""
from collections import Counter, deque
from dataclasses import dataclass
from math import fsum

SLOTS = tuple(range(0, 67, 3))


@dataclass(frozen=True)
class Event:
    state: str
    start: int = 0
    trigger: int = 0
    end: int = 0

    @property
    def complete(self):
        return self.state == "complete"

    def observable(self, mask):
        if not self.complete:
            return False
        width = self.end - self.start
        run = (1 << width) - 1
        return (mask >> self.start) & run == run


def threshold(history):
    values = sorted(x for x in history if x is not None)
    if len(history) != 126 or len(values) < 100:
        return None
    # Linear empirical fifth percentile, with zero-based fractional index.
    k, r = divmod(len(values) - 1, 20)
    return min(-0.002, values[k] + r / 20 * (values[k + 1] - values[k]))


def shock(moves, cutoffs, path):
    for j, (move, cut) in enumerate(zip(moves, cutoffs)):
        if move is None:
            return Event("ambiguous_path")
        if move > -0.002:
            continue  # The absolute floor alone rules this out.
        if cut is None:
            return Event("ambiguous_cutoff")
        if move <= cut:
            s = SLOTS[j]
            if None in path[s + 3:s + 9]:
                return Event("missing_followup", s, s + 3)
            return Event("complete", s, s + 3, s + 9)
    return Event("no_shock")


class SlotBook:
    def __init__(self):
        self.past = [deque(maxlen=126) for _ in SLOTS]
        self.counts = [Counter() for _ in SLOTS]

    def advance(self, path):
        moves, cutoffs = [], []
        mature = len(self.past[0]) == 126
        for s, history, tally in zip(SLOTS, self.past, self.counts):
            three = path[s:s+3]
            x = None if None in three else fsum(three)
            cut = threshold(history)
            tally["observed"] += x is not None
            tally["threshold"] += cut is not None
            tally["testable"] += x is not None and cut is not None
            moves.append(x)
            cutoffs.append(cut)
            # Include all valid three-bar slots, even after an earlier shock.
            history.append(x)
        result = shock(moves, cutoffs, path) if mature else Event("warmup")
        if result.trigger:
            t = self.counts[result.start // 3]
            t["first"] += 1
            t["completed"] += result.complete
            t["earlier_unknown"] += None in cutoffs[:result.start // 3]
        return result


def excursion(path):
    level = peak = 0.0
    a = b = 0
    for k, move in enumerate(path, 1):
        if move is None:
            return Event("gap_after_trigger", a, b) if b else Event("gap_before_trigger")
        level += move
        if not b:
            if level >= peak:
                peak, a = level, k
            elif level - peak <= -0.004:
                b = k
        elif level - peak >= -0.0005:
            return Event("complete", a, b, k)
    return Event("incomplete", a, b) if b else Event("no_decline")


def overlap(a, b):
    if not (a.complete and b.complete):
        return 0
    return max(0, min(a.end, b.end) - max(a.start, b.start))
