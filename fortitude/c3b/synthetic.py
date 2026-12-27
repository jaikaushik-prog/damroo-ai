"""Synthetic recipe for C3B black-box checks. No file paths or historical inputs."""
from dataclasses import replace
from datetime import date, timedelta

from examples.c3a.fixture import NAMES, session
from ..factors.engine import _money
from ..ledger import fields, number, paise, require
from .common import Frame, TrueRange
from .pipeline import run

RECIPE = "fortitude.c3b.recipe.v1"
DEFAULT = dict(schema=RECIPE, source="synthetic", sessions=406, changes=[])


def parse(recipe):
    fields(recipe, "schema source sessions changes names")
    require(recipe.get("names", 61) in (61, 62), "use either 61 or 62 synthetic names")
    require(recipe["schema"] == RECIPE and recipe["source"] == "synthetic", "synthetic only")
    length = number(recipe["sessions"], 381)
    require(length <= 520, "recipe too long")
    edits = {}
    for change in recipe["changes"]:
        fields(change, "index symbol missing_close gap_slot tradable opening low outage")
        index, key = number(change["index"]), change["symbol"]
        require(index < length and (key == "*" or key in NAMES), "invalid recipe coordinates")
        for flag in ("tradable", "missing_close", "outage"):
            if flag in change:
                require(type(change[flag]) is bool, "invalid flag")
        if "gap_slot" in change:
            require(number(change["gap_slot"], 1) <= 75, "invalid slot")
        for price in ("opening", "low"):
            if price in change:
                paise(change[price])
        edits.setdefault(index, {}).setdefault(key, {}).update(change)
    calendar = [((date(2000, 1, 3) + timedelta(days=i + 2 * (i // 5))).isoformat(), i != 44)
                for i in range(length)]
    return calendar, edits


def frames(calendar, edits, names):
    prior, ranges = {}, {s: TrueRange() for s in names}
    for i, (day, regular) in enumerate(calendar):
        generated = session(i, regular, prior)
        quotes, prints = {}, []
        changes = edits.get(i, {})
        for s in names:
            change = {**changes.get("*", {}), **changes.get(s, {})}
            tape = generated.get(s)
            if not tape or change.get("outage"):
                ranges[s].advance(None, None, None)
                continue
            close = None if change.get("missing_close") else tape.close
            if not regular:
                ranges[s].advance(None, None, close)
                quotes[s] = replace(tape, close=close, atr=None)
                continue
            op = float(change.get("opening", tape.opening))
            volume = list(tape.volume)
            prices = list(tape.closes)
            if "gap_slot" in change:
                k = change["gap_slot"] - 1
                volume[k] = prices[k] = None
            low = min(op, tape.closes[0], float(change.get("low", op)))
            if None in volume:
                hi = lo = None
            else:
                # Invented full-day range, independent of the explicit fill permissions.
                hi = max(op, *prices) + 0.65
                lo = min(low, *prices) - 0.65
            atr = ranges[s].advance(hi, lo, close)
            quotes[s] = replace(tape, close=close, opening=op, closes=tuple(prices),
                                volume=tuple(volume), atr=atr)
            for instant, opening, minimum in (("09:15", op, low),
                                               ("09:20", prices[0], prices[0])):
                if opening is not None:
                    prints.append(dict(symbol=s, instant=instant, open=_money(opening),
                                       low=_money(minimum), tradable=change.get("tradable", True)))
        yield Frame(day, quotes, prints)


def example(recipe=DEFAULT, *, runs=None, trace=False, delayed=False):
    calendar, edits = parse(recipe)
    names = NAMES[:recipe.get("names", 61)]
    return run(calendar, names, frames(calendar, edits, names), source="synthetic", floor=372,
               runs=runs, trace=trace, delayed=delayed)
