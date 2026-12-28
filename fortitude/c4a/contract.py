"""Closed C4A plan and absolute exchange-session clock. No vault discovery."""
from bisect import bisect_left
from dataclasses import dataclass
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import sys

from c1b.observe import FIRST
from fortitude.c3c.choices import settings

ROOT = Path(__file__).resolve().parents[2]
PIN = "75fb31c86d7b3b8e899aa5d55af6d531e7fabfc1d8fcfa0c9cf1414b964288d4"
BASE = """
c1b/custody.py c1b/observe.py c1b/coverage.py c1b/sessions.py c1b/units.py c1c/diagnose.py
r2/clock.py r2/support.py r3a/features.py r3a/policy.py r3a/hmm.py r3b/archive.py
r3b/source.py r3b/choices.py r3b/factors.py fortitude/factors/engine.py
fortitude/factors/events.py fortitude/factors/formation.py fortitude/factors/returns.py
fortitude/decisions.py fortitude/ledger.py fortitude/c3b/common.py fortitude/c3b/guarded.py
fortitude/c3c/choices.py fortitude/c3c/engine.py fortitude/c3c/source.py
fortitude/c3c/report.py config/c3b.json config/c3c.json examples/c3c/PROTOCOL.md
examples/c3a/fixture.py
""".split()
CODE = ["fortitude/c4a/" + name + ".py" for name in
        ("__init__", "__main__", "contract", "formation", "ledger", "report")]
ORDINARY = tuple(range(FIRST, FIRST+75))


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path):
    # Canonical LF makes the pin independent of checkout line endings.
    return (ROOT / path).read_text(encoding="utf8").encode()


def fingerprint(files):
    return sha256(b"".join(p.encode() + b"\0" + sha256(read(p)).digest()
                            for p in sorted(files))).hexdigest()


def preflight():
    check(sys.version_info >= (3, 11), "python_version")
    raw = read("config/c4a.json")
    check(sha256(raw).hexdigest() == PIN, "configuration_drift")
    cfg = json.loads(raw)
    check(fingerprint(BASE) == cfg["baseline_sha256"], "baseline_drift")
    grid = settings()
    check(grid["schema"] == cfg["protocol"] and grid["timezone"] == cfg["timezone"]
          and cfg["historical_release"] is False, "protocol_mismatch")
    return cfg, grid


@dataclass(frozen=True)
class Session:
    day: date
    slots: tuple = ORDINARY
    resolved: bool = True

    def __post_init__(self):
        check(type(self.day) is date and type(self.resolved) is bool and self.slots
              and all(type(k) is int and FIRST <= k < 288 for k in self.slots)
              and tuple(sorted(set(self.slots))) == self.slots, "session_grid")

    @property
    def regular(self):
        return self.resolved and self.slots == ORDINARY

    @property
    def trading(self):
        return self.slots if self.resolved else ()


@dataclass(frozen=True)
class Block:
    name: str
    lo: int
    sessions: tuple[Session, ...]   # global origin through this block, never a later partition

    def __post_init__(self):
        check(type(self.lo) is int and 0 < self.lo < self.stop, "block_bounds")
        check(self.name in ("alpha", "beta") and self.sessions[-1].day.year < 2015,
              "synthetic_only")
        check(all(a.day < b.day for a, b in zip(self.sessions, self.sessions[1:])),
              "calendar_order")

    @property
    def stop(self):
        return len(self.sessions)

    @property
    def signals(self):
        # R2.start(126) on this prefix. A regular outage still consumes a slot.
        reg = [i for i, s in enumerate(self.sessions) if s.regular]
        if len(reg) <= 60:
            return ()
        first_event = bisect_left(reg, reg[60]+126) + 60
        if first_event+125 >= len(reg):
            return ()
        floor = reg[first_event+125]
        return tuple(i for i in range(max(self.lo-1, floor), self.stop) if i % 5 == 4)

    def owns(self, t):
        """Entry and scheduled exit must both be in this half-open block."""
        return self.lo <= t+1 and t+6 < self.stop


def fixture_block(cfg, name):
    check(name in ("alpha", "beta"), "synthetic_only")
    lo, stop = cfg["blocks"][name]
    origin = date.fromisoformat(cfg["origin"])
    sessions = tuple(Session(origin + timedelta(days=i+2*(i//5)),
                             ORDINARY[:12] if i == 44 else ORDINARY)
                     for i in range(stop))
    return Block(name, lo, sessions)
