"""Aggregate-only fixed comparisons. No endpoint can affect a portfolio decision."""
from collections import Counter
from statistics import fmean

from c1b.custody import require
from c1b.observe import FIRST
from fortitude.c3c.choices import GATES
from fortitude.c3c.report import number
from fortitude.c4b.formation import form
from fortitude.c4b.report import KEYS, METRICS, unobserved_sessions
from r4c.ledger import CLOCKS
from r4c.selection import ARMS as MATCHED, endpoint
from .core import ARMS, GRID, LABEL, RULES, W0, WG, extend, simulate

COMPARATORS = ("F", "B", "M")


def coverage(block, panel, frames, plans):
    active = [i for i in plans if block.owns(i)]
    counts = Counter(frames[i]["gate"] for i in active)
    admitted = [i for i in active if frames[i]["gate"] == "ADMIT"]
    changed = [len(set(plans[i]["WG"])-set(plans[i]["F"])) for i in active]
    matched = {}
    for k, clock in enumerate(CLOCKS):
        values = []
        for i in admitted:
            row = {a: endpoint(panel, i, plans[i][a], FIRST+k) for a in MATCHED}
            if all(x is not None for x in row.values()):
                values.append(row)
        matched[clock] = dict(complete=len(values), missing=len(admitted)-len(values),
                              means_bp={LABEL[a]: [
                                  number(fmean(v[a][j] for v in values)) if values else None
                                  for j in range(4)] for a in MATCHED})
    return dict(panels=len(plans), in_bounds=len(active), gates={k: counts[k] for k in GATES},
                wg_slots=sum(len(plans[i]["WG"]) for i in active), added=sum(changed),
                changed_sets=sum(x > 0 for x in changed),
                reordered_only=sum(not n and plans[i]["WG"] != plans[i]["F"]
                                   for i, n in zip(active, changed, strict=True)),
                matched=matched)


def contrast(days, wg, other):
    a, b = wg["m"], other["m"]
    x, y = a["halt"], b["halt"]
    lead = through = after = None
    trigger = min((v for v in (x, y) if v), default=None)
    who = "neither" if not trigger else "tied" if x == y else "WG" if x == trigger else "other"
    if a["net_return"] is not None and b["net_return"] is not None:
        # Initial NAV 100 makes a level difference equal to the spread in points.
        lead = wg["nav"][-1] - other["nav"][-1]
        if trigger:
            j = days.index(trigger)
            left, right = wg["nav"][j], other["nav"][j]
            if left is not None and right is not None:
                through = left-right
                after = lead-through
    return [number(lead), trigger, who, number(through), number(after)]


def aggregate(block, panel, frames, plans, runs, provenance):
    days = [str(s.day) for s in block.sessions[block.lo:]]
    months = list(dict.fromkeys(day[:7] for day in days))
    rejected = [i for i in block.signals if not block.owns(i)]
    coverage_by_q = {q: coverage(block, panel, frames, plans[q]) for q in RULES}
    books, rates, pnl, reasons, paths, differences, splits = [], [], [], [], {}, [], []
    for q in RULES:
        for (clock, fee, slip), cell in zip(GRID, runs[q], strict=True):
            key = [int(q), clock, fee, slip, "ATR"]
            for a in ARMS:
                d = cell[a]
                m = d["m"]
                require(len(d["months"]) == len(d["pnl"]) == len(months))
                if (clock, fee, slip) == ("09:20", 20, 0):
                    paths[str(len(books))] = list(map(number, d["nav"]))
                books.append([*key, LABEL[a], *(m[k] for k in METRICS[:-1]), number(d["gross"])])
                rates.append(d["months"])
                pnl.append(d["pnl"])
                reasons.append(dict(status=d["status"], orders=d["orders"], exact_roll=d["exact"],
                                    decisions=d["reasons"]))
            gaps = []
            for a in COMPARATORS:
                values = contrast(days, cell["WG"], cell[a])
                gaps.append(values[0])
                splits.append([*key, LABEL[a], *values])
            differences.append([*key, *gaps])
    require(len(books) == 120 and len(differences) == 24 and len(paths) == 10)
    return dict(schema="fortitude.c4c.aggregate.v1", provenance=provenance,
                scope="Fixed ATR comparison. Hypothetical fills. Economic continuity unverified.",
                coefficients={"W0": list(W0), "WG": list(WG)}, block=block.name, starting_nav=100,
                first_index=block.lo, calendar=days, months=months, signals=list(block.signals),
                rejected=rejected,
                audit=dict(scheduled=len(frames), rejected_boundary=len(rejected),
                           coverage=coverage_by_q, **unobserved_sessions(block, panel, provenance)),
                matched_columns_bp=["gross", "limit", "net_20", "net_40"],
                columns=KEYS+["arm"]+METRICS[:-1]+["gross"], books=books, monthly=rates,
                monthly_pnl=pnl, primary_nav=paths, reasons=reasons,
                comparison_columns=KEYS+["WG-W0_pp", "WG-B_pp", "WG-M_pp"], differences=differences,
                halt_columns=KEYS+["vs", "net_pp", "trigger", "first", "through_pp", "after_pp"],
                halt_splits=splits)


def evaluate(block, panel, provenance):
    frames, original = form(block, panel)
    plans = extend(frames, original)
    runs = simulate(block, panel, frames, plans)
    return aggregate(block, panel, frames, plans, runs, provenance)
