"""Block-local aggregate export. No security rows, trades or private source paths."""
from collections import Counter
from decimal import Decimal
from itertools import product
from math import sqrt
from statistics import fmean, stdev

from fortitude.c3c.choices import GATES, admitted
from fortitude.c3c.engine import START, dec
from fortitude.c3c.report import COUNTS, comparison, growth, number
from .contract import PIN, check, fixture_block
from .formation import Fiction, form
from .ledger import BlockBook


def endpoints(book, frames, plans, panel):
    """The C3C separate ten-slot diagnostic. Filter the horizon before any quote."""
    block = book.block
    missing = rejected = 0
    measured = []
    for i, choices in plans.items():
        if not block.owns(i) or not choices[book.arm] or not admitted(book.arm, frames[i]["gate"]):
            continue
        gain, skips = Decimal(0), 0
        for j in choices[book.arm]:
            s = panel[j]
            a = dec(s.quote(i+1, book.slot)[0])*(1+book.slip)
            b = dec(s.quote(i+6, book.slot)[0])*(1-book.slip)
            if not a or not b or any(i < k <= i+6 for k in s.resets):
                missing += 1
                break
            if a > dec(s.close[i])*Decimal("1.02"):
                skips += 1
            else:
                gain += (b*(1-book.fee)/(a*(1+book.fee))-1)/10
        else:
            measured.append(gain)
            rejected += skips
    return dict(complete=len(measured), missing=missing, limit_rejects=rejected,
                mean_net=number(fmean(measured)) if measured else None)


def summarize(b, month_ends):
    nav = [row[0] for row in b.history]
    prior = [START, *nav[:-1]]
    daily = [float(y/x-1) for x, y in zip(prior, nav) if None not in (x, y)]
    sd = stdev(daily) if len(daily) > 1 else None
    marks = [START, *(nav[k] for k in month_ends)]
    monthly = [growth(y, x) for x, y in zip(marks, marks[1:])]
    dd = [x for _, _, x in b.history if x is not None]
    exposure = [x for _, x, _ in b.history if x is not None]
    unresolved = sum(not b.passive or p.stale or bool(p.pending) for p in b.held.values())
    status = "unresolved" if unresolved else "partial_marks" if None in nav else "complete"
    c = b.c
    check(c["sells"] == sum(c[k] for k in ("scheduled", "trim", "stop", "halt_sale")),
          "sale_count")
    metrics = dict(status=status, end_nav=number(nav[-1]), end_cash=number(b.cash),
                   net_return=number(growth(nav[-1], START)) if not unresolved else None,
                   end_positions=len(b.held), unresolved=unresolved,
                   broken=sum(p.broken for p in b.held.values()),
                   fees=number(b.fees), slippage=number(b.slippage),
                   turnover=number(b.notional/START), stop_shortfall=number(b.stop_shortfall),
                   max_drawdown=number(min(dd)) if dd else None,
                   mean_exposure=number(fmean(exposure)) if exposure else None,
                   volatility=number(sd*sqrt(252)) if sd is not None else None,
                   sharpe=number(fmean(daily)*sqrt(252)/sd) if sd else None,
                   daily_pairs=len(daily), stale_days=nav.count(None),
                   measured_months=sum(v is not None for v in monthly),
                   target_months=sum(v is not None and v >= Decimal("0.01") for v in monthly),
                   halt=b.block.sessions[b.halt].day.isoformat() if b.halt is not None else None,
                   sell_win_rate=number(c["wins"]/c["sells"]) if c["sells"] else None,
                   **{key: c[key] for key in COUNTS})
    return metrics, [number(v) for v in monthly]


def build(block, grid, panel, frames, policies):
    dates = [s.day.isoformat() for s in block.sessions[block.lo:]]
    month_ends = {d[:7]: k for k, d in enumerate(dates)}
    coverage = {}
    for q, plans in policies.items():
        counts = Counter(frames[i]["gate"] for i in plans if block.owns(i))
        coverage[q] = dict(panels=len(plans), in_bounds=sum(counts.values()),
                           gates={k: counts[k] for k in GATES})
    rows, monthly, paths, labels, diffs = [], [], {}, [], []
    keys = ["minimum", "execution", "fee_bp", "slippage_bp", "sizing"]
    for q, when, fee, slip, method in product(*(grid[k] for k in keys)):
        args = [q, when, fee, slip, method]
        plans = policies[str(q)]
        net, paired = {}, {}
        for arm in grid["arms"] + ([grid["context"]] if method == "EW" else []):
            b = BlockBook(block, arm, method, when, fee, slip).run(panel, frames, plans)
            metrics, months = summarize(b, month_ends.values())
            net[arm] = metrics["net_return"]
            paired[arm] = metrics, b.history
            if (when, fee, slip, method) == ("09:20", 20, 0, "ATR"):
                labels.append(dict(minimum=q, arm=arm, **endpoints(b, frames, plans, panel)))
                if arm in ("F", "M", "B", "U"):
                    paths[str(len(rows))] = [number(row[0]) for row in b.history]
            rows.append([*args, arm, *metrics.values()])
            monthly.append(months)
        check(paired["F"] == paired["R"] and paired["U"] == paired["O5"], "arm_identity")
        diffs.append([*args, *comparison(net)])
    return dict(schema="fortitude.c4a.aggregate.v1", source="synthetic",
                scope="Invented chronology only. No historical evidence.",
                protocol_sha256=PIN, block=block.name, first_index=block.lo, calendar=dates,
                starting_nav=100, signals=list(block.signals),
                rejected=[i for i in block.signals if not block.owns(i)],
                coverage=coverage, columns=keys+["arm"]+list(metrics), books=rows,
                months=list(month_ends), monthly=monthly, primary_nav=paths,
                comparison_columns=keys+["F-"+k+"_pp" for k in
                                         ("B", "M", "U", "O1", "O2", "O3", "O4", "O5")],
                differences=diffs, endpoints=labels)


def synthetic(cfg, grid, name):
    block = fixture_block(cfg, name)
    return build(block, grid, *form(block, Fiction()))
