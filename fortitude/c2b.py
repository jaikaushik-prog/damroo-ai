"""Fixed synthetic factor panels -> C2A books -> comparison reports."""
import argparse
from datetime import date
from decimal import Decimal
import json
from pathlib import Path
import sys

from .attribution import account, compare, selection
from .c2a import unique
from .decisions import ARMS, freeze
from .ledger import Ledger, fields, require


SCHEMA = "fortitude.c2b.scenario.v1"
REPORT = "fortitude.c2b.report.v1"


def indexed(records, calendar):
    require(isinstance(records, list), "expected dated records")
    result = {}
    for row in records:
        day = row["date"]
        require(day in calendar and day not in result, "duplicate or off-calendar date")
        result[day] = row
    return result


def schedule(scenario):
    fields(scenario, "schema source calendar block sessions panels")
    require(scenario["schema"] == SCHEMA and scenario["source"] == "synthetic",
            "expected synthetic C2B scenario")
    calendar = scenario["calendar"]
    require(isinstance(calendar, list) and calendar and
            all(isinstance(d, str) and date.fromisoformat(d).isoformat() == d for d in calendar)
            and calendar == sorted(set(calendar)), "invalid calendar")
    block = scenario["block"]
    fields(block, "start end")
    start, end = (calendar.index(block[k]) for k in ("start", "end"))
    require(start <= end, "reversed evaluation block")
    first = max(start - 1, 0)
    sessions = indexed(scenario["sessions"], set(calendar))
    panels = indexed(scenario["panels"], set(calendar))
    tape = []
    for i in range(first, end + 1):
        d = calendar[i]
        session = sessions.get(d, {"date": d})
        fields(session, "date prints marks")
        require(isinstance(session.get("marks", {}), dict), "invalid marks")
        if i < start:
            # Carry only the preceding signal. Every block starts in cash.
            session = {"date": d, "marks": session.get("marks", {})}
        tape.append(session)
    frozen = {}
    for i in range(first, end + 1, 5):
        day = calendar[i]
        panel = freeze(day, panels.get(day), tape[i - first].get("marks", {}), i + 6 > end)
        panel.audit.update(entry=calendar[i + 1] if i + 1 <= end else None,
                           exit=calendar[i + 6] if i + 6 <= end else None)
        frozen[i - first] = panel
    return calendar, start, end, tape, frozen


def run_arm(arm, tape, frozen, calendar, start, end, reuse, bps):
    sessions, decisions = list(tape), []
    for i, panel in frozen.items():
        decision, orders = panel.decide(arm)
        decisions.append(decision)
        if orders:
            sessions[i] = {**tape[i], "orders": orders}
    trace = Ledger({"same_open_proceeds": reuse}, {}, bps=bps, max_positions=10).run(sessions)
    return account(trace, decisions, calendar, start, end)


def run(scenario, arms=("M", "B", "F"), *, same_open_proceeds=False, bps=20):
    require(arms and len(set(arms)) == len(arms) and all(a in ARMS for a in arms), "invalid arms")
    calendar, start, end, tape, frozen = schedule(scenario)
    books = {a: run_arm(a, tape, frozen, calendar, start, end, same_open_proceeds, bps)
             for a in arms}
    # Outcome reads are downstream of all decisions and execution.
    choices = selection(frozen, tape)
    return {"schema": REPORT, "source": "synthetic", "block": scenario["block"],
            "config": {"initial_cash": "1000000.00", "fee_bps_per_side": bps,
                       "same_open_proceeds": same_open_proceeds, "halt_mode": "block",
                       "arms": {a: {"screen": ARMS[a][0], "gate": ARMS[a][2],
                                    "weights": {c: 1 / len(ARMS[a][1]) for c in ARMS[a][1]}}
                                for a in arms}},
            "panels": [p.audit for p in frozen.values()], "arms": books,
            "selection": choices, "comparison": compare(books)}


def summary(report):
    return {"schema": "fortitude.c2b.summary.v1", "source": "synthetic",
            "block": report["block"], "config": report["config"],
            "arms": {a: b["summary"] for a, b in report["arms"].items()},
            "selection": report["selection"]["coverage"],
            "contrasts": report["comparison"]["contrasts"]}


def main(args=None):
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("scenario", help="synthetic input JSON file or - for stdin")
    cli.add_argument("--arms", default="M,B,F", help="comma-separated arm IDs or all")
    cli.add_argument("--same-open-proceeds", action="store_true")
    cli.add_argument("--fee-bps", type=int, choices=(20, 40), default=20)
    cli.add_argument("--summary", action="store_true")
    cli.add_argument("-o", "--output", type=Path, help="new JSON path, default stdout")
    opt = cli.parse_args(args)
    try:
        raw = sys.stdin.read() if opt.scenario == "-" else Path(opt.scenario).read_text(encoding="utf-8-sig")
        scenario = json.loads(raw, parse_float=Decimal, object_pairs_hook=unique)
        arms = list(ARMS) if opt.arms == "all" else opt.arms.split(",")
        result = run(scenario, arms, same_open_proceeds=opt.same_open_proceeds, bps=opt.fee_bps)
        payload = json.dumps(summary(result) if opt.summary else result,
                             indent=2 if opt.summary else None, sort_keys=True, allow_nan=False) + "\n"
        if opt.output:
            with opt.output.open("x", encoding="utf-8", newline="\n") as f:
                f.write(payload)
        else:
            sys.stdout.write(payload)
    except FileExistsError:
        cli.error("output already exists")
    except (OSError, KeyError, TypeError, ArithmeticError, RecursionError):
        cli.error("unreadable input, missing field or invalid output")
    except ValueError as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
