"""Shared daily observations and frozen study settings."""
from collections import deque
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path

from ..factors import Tape

CONFIG = Path(__file__).resolve().parents[2] / "config" / "c3b.json"
PIN = "11aff9d5e82d9692efad5017a876a9188da5f717df28438c5f862b7584e007bd"


def settings():
    raw = CONFIG.read_text(encoding="utf8").encode()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("development protocol differs from the frozen configuration")
    return json.loads(raw)


class TrueRange:
    """Fourteen consecutive live ranges, each with an adjacent prior close."""
    def __init__(self):
        self.last = None
        self.history = deque(maxlen=14)

    def advance(self, high, low, close):
        span = None
        if None not in (high, low, self.last):
            span = max(high, self.last) - min(low, self.last)
        self.history.append(span)
        self.last = close
        if len(self.history) < 14 or None in self.history:
            return None
        # Preserve log-price input precision and round only at C2B serialization.
        value = sum(Decimal(str(x)) for x in self.history) / 14
        return float(value) if value > 0 else None


@dataclass(frozen=True)
class Frame:
    day: str
    quotes: dict[str, Tape]
    prints: list[dict]  # Independent execution observations. No inference from Tape.
    resets: tuple[str, ...] = ()
