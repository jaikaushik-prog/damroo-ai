"""Development only. Verify the original inputs and published tables, never export books."""
from hashlib import sha256
import json
import sys

from c1b.custody import require
from c1b.observe import FIRST as OPEN
from fortitude.c3c.engine import Book
from fortitude.c3c.report import number
from fortitude.c4a.contract import CODE, check, fingerprint, preflight, read
from r3b.factors import FIRST
from .engine import Window, development_clock
from .report import build

C4A_CODE = "566af489ecc29bc322e35d61607b623b356c68097ac029654de76c566a0329b1"
REVIEWED = "8b566c588ac9fbb3b316826acfa708503544c0b9a69c64a41980e020405245a9"


def frozen():
    preflight()
    ref = json.loads(read("examples/c4a/reference.json"))
    check(ref["code_sha256"] == fingerprint(CODE) == C4A_CODE, "c4a_drift")
    raw = read("examples/c3c/aggregate.json")
    check(sha256(raw).hexdigest() == REVIEWED, "c3c_report_drift")
    return json.loads(raw)


def same_book(b, panel, frames, plans):
    old = Book(b.arm, b.method, "09:20" if b.slot == OPEN else "09:25",
               int(b.fee*10000), int(b.slip*10000)).run(panel, frames, plans)
    # Compare daily marks, exposure, drawdown and money at C3C publication precision.
    for a, z in zip(old.history, b.history, strict=True):
        check(a == z or list(map(number, a)) == list(map(number, z)), "daily_drift")
    for key in ("cash", "fees", "slippage", "realized", "bought", "sold", "notional"):
        check(number(getattr(old, key)) == number(getattr(b, key)), "money_drift")
    require(old.held.keys() == b.held.keys() and old.halt == b.halt)
    check(all(old.c[k] == b.c[k] for k in (old.c.keys() | b.c.keys())
                 - {"no_orders", "roll_at_target"}), "count_drift")


def parity():
    expected = frozen()
    from fortitude.c3c.source import load
    window = Window("development", FIRST, development_clock())
    panel, records, policies, audit = load(lambda msg: print(msg, file=sys.stderr, flush=True))
    require(all(expected["audit"][k] == v for k, v in audit.items()))
    frames = {f["i"]: f for f in records}
    result = build(window, panel, frames, policies, {"source": "parity"}, same_book)
    for key in ("calendar", "starting_nav", "columns", "books", "comparison_columns",
                "differences", "months", "monthly", "primary_nav", "endpoint_columns", "endpoints"):
        check(result[key] == expected[key], key + "_drift")
    # The original C3C report carries one combined outage count. Reconcile
    # the two additional lists separately and compare every legacy field.
    current = result["audit"].copy()
    missing = current.pop("history_unobserved") + current.pop("target_unobserved")
    require(len(missing) == audit["outages"] and missing == sorted(set(missing)))
    for k, v in current.items():
        check(expected["audit"][k] == v, "audit_drift")
    return dict(schema="fortitude.c4b.parity.v1", source="guarded_development",
                matched=True, books=len(result["books"]), monthly_rows=len(result["monthly"]),
                live_closes=window.stop-window.lo, comparisons=len(result["differences"]),
                frozen_stock_rows=audit["checked_stock_rows"], precision=9)


def reader_parity():
    """Compare the new CSV path on the first three populated guarded streams."""
    from c1b.observe import records
    from fortitude.c3b.guarded import installation, grouped
    from fortitude.c3c.source import read_task
    from r3b.factors import DATES
    from r3b.source import read_one
    from .inputs import Tape, append_split
    frozen()
    clocks = development_clock()
    vault, jobs = installation()
    checked = atr = paths = 0
    for job in jobs:
        _, counts, masks = next(records(vault, [job]))
        require(not counts["duplicates"])
        if not masks:
            continue
        tape = Tape()
        stream = (row for _, group in grouped(job) for row in group)
        append_split(tape, clocks, stream, True, masks)
        original = read_one((vault, job))
        for key in ("seen", "whole", "positive", "close", "prices"):
            check(getattr(tape, key) == getattr(original, key), "r3b_input_drift")
        signals = {i for i in DATES if i+6 < len(clocks) and original.close[i]}
        execution = read_task((vault, job, signals))
        check(all(tape.atr[i] == value for i, value in execution.atr.items()), "atr_drift")
        check(all(tape.bars[i] == row for i, row in execution.bars.items()), "bar_drift")
        checked += 1
        atr += len(execution.atr)
        paths += len(execution.bars)
        if checked == 3:
            break
    require(checked == 3 and atr and paths)
    return dict(schema="fortitude.c4b.reader-parity.v1", source="guarded_development",
                matched=True, streams=checked, live_steps=len(clocks),
                atr_comparisons=atr, path_comparisons=paths)
