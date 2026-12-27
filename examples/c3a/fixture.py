"""Deterministic C3A close snapshot on an invented calendar. No input files."""
import argparse
from datetime import date, timedelta
import json
from math import exp

from fortitude.factors import Engine, Gates, Tape

NAMES = tuple(f"SIM{i:03}" for i in range(62))
CALENDAR = tuple(((date(2000, 1, 3) + timedelta(days=i + 2 * (i // 5))).isoformat(),
                  i != 44) for i in range(380))


def session(i, regular, previous):
    """Use a rotating three-interval decline, recovery and idiosyncratic drift."""
    if i == 92:
        return {}  # Scheduled outage, kept on the clock.
    shock = 3 * ((i // 4) % 20) if i % 4 == 3 else -20
    market = (0.0015, -0.002, 0.0008, -0.0001, 0.0023, -0.0012)[i % 6]
    quotes = {}
    for j, key in enumerate(NAMES):
        if (i, j) in {(365, 60), (379, 61)}:
            continue
        start = previous.get(key, 80.0 + j)
        price = opening = start * exp(market + (j - 30) * 0.000015)
        closes = []
        volume = [1000.0] * 75
        for k in range(75):
            move = -0.0025 if shock <= k < shock + 3 else (
                0.0027 if shock + 3 <= k < shock + 6 else 0.0)
            price *= exp(move + ((k + j * 3 + i) % 11 - 5) * 0.000018)
            closes.append(price)
        close = closes[-1] = round(price, 2)
        previous[key] = close
        if i == 370 and j == 0:
            volume[10] = 0.0
        quotes[key] = Tape(close, opening, tuple(closes), tuple(volume),
                           20_000_000 + 100 * j + i, 2.5) if regular else Tape(close, atr=2.5)
    return quotes


def example():
    engine = Engine(CALENDAR, NAMES)
    previous = {}
    for i, (day, regular) in enumerate(CALENDAR):
        engine.advance(day, session(i, regular, previous))
    return engine


def smoke(snapshot):
    """Stop at the existing C2B freeze / decide interface."""
    from fortitude.decisions import freeze

    panel = snapshot["panel"]
    frozen = freeze(panel["date"], panel, snapshot["marks"], False)
    decisions = {}
    for arm in ("M", "B", "F", "R"):
        decision, orders = frozen.decide(arm)
        decisions[arm] = dict(reason=decision["reason"], selected=decision["selected"],
                              instructions=len(orders))
    return dict(schema="fortitude.c3a.smoke.v1", source="synthetic", date=panel["date"],
                mask=len(frozen.values), excluded=frozen.audit["excluded"],
                policy=snapshot["policy"], decisions=decisions,
                regular=snapshot["support"]["regular"], rebalance=snapshot["support"]["rebalance"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--market", choices=("available", "missing"), required=True)
    parser.add_argument("--f5", choices=("admit", "block"))
    parser.add_argument("--simple", choices=("admit", "block"))
    parser.add_argument("--minimum", type=int, choices=(60, 58), default=60)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--panel-only", action="store_true")
    mode.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    available = args.market == "available"
    if any((gate is not None) != available for gate in (args.f5, args.simple)):
        parser.error("provide both admission decisions exactly when market is available")
    gates = Gates(available, args.f5 == "admit" if available else None,
                  args.simple == "admit" if available else None)
    snapshot = example().snapshot(gates, minimum=args.minimum)
    result = smoke(snapshot) if args.smoke else snapshot["panel"] if args.panel_only else snapshot
    print(json.dumps(result, sort_keys=True, allow_nan=False, default=str))


if __name__ == "__main__":
    main()
