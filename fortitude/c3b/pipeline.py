"""A single historical phase, one common market clock and continuous books."""
from collections import deque
from dataclasses import asdict

from r3a.features import Day, simple_history
from r3a.policy import decide

from ..decisions import ARMS, freeze_v2
from ..factors import Engine
from ..factors.engine import _money
from ..ledger import prints, require
from .common import PIN, settings
from .report import Book, contrasts


def schedule(calendar, floor, cfg):
    """Filter the original phase, never re-anchor it to the warm-up date."""
    days = [d for d, _ in calendar]
    return {i: dict(date=days[i], index=i,
                    entry=days[i + 1] if i + 1 < len(days) else None,
                    exit=days[i + 6] if i + 6 < len(days) else None)
            for i in range(cfg["phase_index"], len(days), cfg["stride"]) if i >= floor}


class Clock:
    def __init__(self, names):
        self.closes = {s: deque(maxlen=50) for s in names}
        self.rv = deque(maxlen=126)

    def step(self, engine, regular, signal):
        for s, history in self.closes.items():
            history.append(engine.quotes[s].close)
        current = Day(regular, engine.common_intervals, engine.market["daily"] is not None)
        gates = evidence = None
        if signal:
            # Compute before appending today's RV, even if membership has changed.
            market = current.market({s: list(self.closes[s]) for s in sorted(engine.prior)})
            history = simple_history(list(self.rv))
            gates = decide(market, history)
            evidence = dict(gaps=market.gaps, sample=market.sample.used, prior=market.sample.members,
                            rv_today=market.rv, rv_cutoff=history.threshold, valid_rv=history.valid,
                            breadth=market.sample.breadth, dispersion=market.sample.dispersion,
                            gates=asdict(gates), model="DEFERRED_D12")
        if regular:
            self.rv.append(market.rv if signal else current.grid_rv())
        return gates, evidence


def run(calendar, names, frames, *, source, floor, runs=None, delayed=False, trace=False,
        end_is_complete=False):
    cfg = settings()
    require(source in ("synthetic", "guarded_development"), "invalid source")
    if source == "guarded_development":
        from r2.clock import DAYS, REG_SET, start
        require(calendar == [(d.isoformat(), i in REG_SET) for i, d in enumerate(DAYS)]
                and not trace and floor == start(126), "guarded calendar required")
    require(0 <= floor < len(calendar), "invalid floor")
    schedule_rows = schedule(calendar, floor, cfg)
    require(set(cfg["arms"]) == set(ARMS), "arm registry changed")
    variants = [tuple(r) for r in cfg["runs"]]
    if runs is not None:
        require(all(r in variants for r in runs), "unregistered run")
        variants = runs
    engine = Engine(calendar, names)
    clock = Clock(names)
    books = {r: {a: Book(cfg, r[1], delayed, trace) for a in cfg["arms"]} for r in variants}
    signals = []
    for i, ((day, regular), frame) in enumerate(zip(calendar, frames, strict=True)):
        require(frame.day == day, "off-clock frame")
        for key in frame.resets:
            clock.closes[key].clear()
        engine.advance(day, frame.quotes, resets=frame.resets)
        signal = schedule_rows.get(i)
        gates, evidence = clock.step(engine, regular, signal is not None)
        if i < floor:
            continue
        marks = {s: _money(t.close) for s, t in frame.quotes.items() if t.close is not None}
        groups = prints(frame.prints)
        instructions = {}
        if signal:
            record = dict(**signal, market=evidence, coverage={})
            for q in sorted({v[0] for v in variants}):
                data = engine.panel_v2(gates, minimum=q)
                panel = freeze_v2(day, data, marks, signal["exit"] is None, gates)
                record["coverage"][str(q)] = dict(eligible=len(panel.values), reason=panel.audit["reason"])
                if trace:
                    record["coverage"][str(q)].update(panel=data, mask=panel.audit["mask"])
                instructions[q] = {a: panel.decide(a) for a in cfg["arms"]}
                require(instructions[q]["F"][1] == instructions[q]["R"][1], "F/R plan divergence")
            signals.append(record)
        for (q, bps), portfolios in books.items():
            for arm, book in portfolios.items():
                gate = evidence["gates"][ARMS[arm][2] or "ungated"] if signal else None
                available = signal is not None and record["coverage"][str(q)]["reason"] is None
                book.step(day, groups, marks, instructions[q][arm] if signal else None, gate, available)
            left, right = portfolios["F"], portfolios["R"]
            require(left.daily[-1] == right.daily[-1] and left.ledger.book == right.ledger.book
                    and left.ledger.entries == right.ledger.entries and left.ledger.exits == right.ledger.exits,
                    "F and R books diverged")
    partial = floor > 0 and calendar[floor - 1][0][:7] == calendar[floor][0][:7]
    results = []
    for (q, bps), portfolios in books.items():
        arms = {a: book.finish(partial, not end_is_complete) for a, book in portfolios.items()}
        results.append(dict(minimum=q, fee_bps=bps, arms=arms, contrasts=contrasts(arms),
                            f_equals_r=True, status="COMPLETE" if all(
                                a["valid"] for a in arms.values()) else "UNRESOLVED"))
    return dict(schema="fortitude.c3b.aggregate.v1", source=source, config_sha256=PIN,
                execution="09:20" if delayed else "09:15", start=calendar[floor][0],
                end=calendar[-1][0], live=len(calendar) - floor, signals=signals, results=results)
