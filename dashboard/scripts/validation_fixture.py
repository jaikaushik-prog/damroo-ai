"""Invented reporting inputs for dashboard layout tests. No price files or trading engine."""
from itertools import product
import json
from math import sin, sqrt
from statistics import mean, stdev

from r5b import analyze
from r5b.fixture import synthetic

# Two fictional years of consecutive days. Exercise a halt, stale marks, cash
# months and mixed signs. These display fixtures do not estimate performance.
DAYS = 730
ARMS = ("W0", "B", "M", "MG", "WG")
GRID = tuple(product((60, 58), ("09:20", "09:25"), (20, 40), (0, 5, 10), ARMS))


def example(key):
    minimum, clock, fee, slip, arm = key
    i = ARMS.index(arm)
    trend = (6, 4, -5, 1, 9)[i] - (0 if minimum == 60 else (2, 1, 0, 2, 7)[i])
    cost = (fee + slip) * (0.13 + i * 0.02)
    slope = trend - cost - int(clock == "09:25") * (i - 2)
    values = []
    peak = 100
    halt = None
    for day in range(DAYS):
        level = (100 + slope * day / DAYS + 2.25 * sin(day / 38 + i / 3)
                 + 1.12 * sin(day / 15) + 0.24 * sin(day * .8 + i))
        peak = max(level, peak)
        if halt is not None:
            level = values[halt] - .15
        elif level <= .92 * peak:
            halt = day
        values.append(None if arm == "B" and day in (74, 150) else round(level, 9))
    return values, halt, False


def preview():
    fixtures = {key: example(key) for key in GRID}
    doc = synthetic(DAYS, fixtures)
    doc["columns"].extend(["max_drawdown", "sharpe", "turnover"])
    audit = doc["audit"]
    eligible = audit["scheduled"] - audit["rejected_boundary"]
    for q, panel in audit["coverage"].items():
        strict = q == "60"
        n, vetoes = (84, 9) if strict else (129, 14)
        admitted = n - vetoes - 6
        panel.update(panels=n, in_bounds=n, wg_slots=10*n, added=n+4,
                     changed_sets=n//2, reordered_only=n//3)
        panel["gates"].update(ADMIT=admitted, DISCRETIONARY_BLOCK=vetoes,
                              MISSING_CURRENT_MARKET=4, INSUFFICIENT_HISTORY=2)
        for missing, match in enumerate(panel["matched"].values(), start=1):
            match.update(complete=admitted-missing, missing=missing)
    for row, reason in zip(doc["books"], doc["reasons"], strict=True):
        minimum, clock, fee, slip, _, arm = row[:6]
        values, halt, _ = fixtures[minimum, clock, fee, slip, arm]
        daily = [b/a - 1 for a, b in zip(values, values[1:]) if None not in (a, b)]
        peak, low = 100, 0
        for v in values:
            if v is not None:
                peak = max(v, peak)
                low = min(low, v/peak - 1)
        row.extend([low, mean(daily) * sqrt(252) / stdev(daily), 5 + ARMS.index(arm)])
        index = doc["columns"].index
        # Invent support counts consistent with the gate and the active window.
        panel = audit["coverage"][str(minimum)]
        possible = (panel["in_bounds"]-4 if arm == "M" else panel["gates"]["ADMIT"])
        invested = possible * (halt or DAYS) // DAYS
        for field in ("buys", "invested_cohorts", "selected"):
            row[index(field)] = invested
        reason.update(orders=invested, decisions=dict(
            boundary=audit["rejected_boundary"], no_panel=eligible-panel["in_bounds"],
            ordered_cohorts=invested, halted=possible-invested, gated=panel["in_bounds"]-possible))
        row[index("mean_exposure")] = (.33 + .04 * ARMS.index(arm)) * ((halt or DAYS) / DAYS)
        row[index("fees")] = row[-1] * fee / 100
        row[index("slippage")] = row[-1] * slip / 100
        row[index("gross")] = round(values[-1] - 100 + row[index("fees")] + row[index("slippage")], 9)
    return dashboard_fields(doc, analyze(doc))


def dashboard_fields(doc, stats):
    """Only the C5B display fields. No paths, registry access or historical projection."""
    books = []
    for i, values in enumerate(doc["books"]):
        row = dict(zip(doc["columns"], values, strict=True))
        monthly = doc["monthly"][i]
        valid = [v for v in monthly if v is not None]
        row.update(status=doc["reasons"][i]["status"], monthly_return=monthly,
                   monthly_pnl=doc["monthly_pnl"][i], measured_months=len(valid),
                   missing_months=monthly.count(None), positive_months=sum(v > 0 for v in valid),
                   flat_months=valid.count(0), negative_months=sum(v < 0 for v in valid),
                   target_months=sum(v >= .01 for v in valid))
        books.append(row)
    inside = stats["scheduled"] - stats["rejected_boundary"]
    return dict(
        schema="fortitude.c5b.validation.v1", block="alpha", evidence="synthetic",
        period=["2001-01-01", "2002-12-31"], timezone="IST", interpretation="descriptive",
        protocol="R5A", starting_nav=100, coefficients=doc["coefficients"],
        primary=dict(minimum=60, execution="09:20", fee_bp=20, slippage_bp=0,
                     pair="WG-W0", sizing="ATR"),
        units=dict(rates="fraction", turnover="two-sided notional / starting NAV",
                   amounts="NAV units", bp="basis points", pp="percentage points",
                   pct="percent", clock="IST", costs="per executed side"),
        in_bounds=inside, max_opening_opportunities=inside,
        books=books, months=doc["months"], calendar_counts=dict(
            target_sessions=DAYS, target_unobserved_count=0),
        coverage={k: stats["coverage"][k] for k in ("60", "58")},
        uncertainty=dict(lags=[5, 20, 40], primary_lag=20, level=.95,
                         measure="paired daily mean difference in bp"),
        **{k: stats[k] for k in ("sessions", "scheduled", "rejected_boundary", "bootstrap",
                                "comparisons", "robustness", "unsupported")})


if __name__ == "__main__":
    print(json.dumps(preview(), allow_nan=False, separators=(",", ":")))
