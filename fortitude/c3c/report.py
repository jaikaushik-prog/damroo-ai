"""Only book-level observations may leave the simulation."""
from collections import Counter
from decimal import Decimal
from itertools import product
from math import sqrt
from statistics import fmean, stdev

from c1b.custody import require
from r2.clock import DAYS
from r3b.factors import FIRST as FLOOR
from .choices import GATES, admitted, settings
from .engine import Book, START

CALENDAR = DAYS[FLOOR:]
MONTHS = tuple(dict.fromkeys(d.isoformat()[:7] for d in CALENDAR))
ENDPOINTS = {d.isoformat()[:7]: i for i, d in enumerate(CALENDAR)}
DAY_COUNT = (CALENDAR[-1]-CALENDAR[0]).days
COUNTS = (
    "selected", "no_atr", "ordered_cohorts", "invested_cohorts", "rolls",
    "buys", "sells", "wins", "scheduled", "trim", "stop", "halt_sale",
    "over_limit", "missing_entry", "unfunded", "no_slot", "forced_cancel",
    "pending_skip", "touches", "blocked_exit_days", "missing_held_bars",
    "unresolved_clock_days_held", "stale_marks", "stale_skip", "halt_skip",
    "planned_above_budget", "loss_breaches", "stop_overruns"
)


def number(x):
    return None if x is None else round(float(x), 9)


def growth(new, old):
    return None if new is None or old is None else new/old-1


def summarize(book):
    history = book.history
    require(len(history) == len(CALENDAR))
    nav = [row[0] for row in history]
    daily = [float(b/a-1) for a, b in zip(nav, nav[1:])
             if a is not None and b is not None]
    monthly = []
    before = START
    for k in ENDPOINTS.values():
        monthly.append(growth(nav[k], before))
        before = nav[k]
    supported = sum(x is not None for x in monthly)
    hit = sum(x is not None and x >= Decimal(".01") for x in monthly)
    sd = stdev(daily) if len(daily) >= 2 else None
    c = book.c
    end = nav[-1]
    net = growth(end, START)
    remaining = len(book.held)
    unresolved = sum(p.stale or bool(p.pending) or
                     (not book.passive and p.expiry < len(DAYS)) for p in book.held.values())
    metrics = dict(
        end_nav=number(end), net_return=number(net),
        cagr=None if end is None else number(float(end/START)**(365.25/DAY_COUNT)-1),
        volatility=number(sd*sqrt(252)) if sd is not None else None,
        sharpe=number(fmean(daily)*sqrt(252)/sd) if sd else None,
        max_drawdown=number(min(dd for _, _, dd in history if dd is not None)),
        mean_exposure=number(fmean(w for _, w, _ in history if w is not None)),
        turnover=number(book.notional/START), fees=number(book.fees),
        slippage=number(book.slippage), stop_shortfall=number(book.stop_shortfall),
        sell_win_rate=number(c["wins"]/c["sells"]) if c["sells"] else None,
        target_months=hit, measured_months=supported,
        target_rate=number(hit/supported) if supported else None,
        daily_pairs=len(daily), stale_days=nav.count(None),
        halt=DAYS[book.halt].isoformat() if book.halt is not None else None,
        end_cash=number(book.cash), end_positions=remaining, unresolved=unresolved,
        broken=sum(p.broken for p in book.held.values()),
        **{k: c[k] for k in COUNTS})
    require(c["sells"] == c["scheduled"]+c["trim"]+c["stop"]+c["halt_sale"])
    return metrics, [number(r) for r in monthly]


def check_passive(book, panel, policy):
    """Recreate the single entry and terminal mark directly from the frozen ten slots."""
    i, ids = next((i, p["BH10"]) for i, p in policy.items() if "BH10" in p)
    cash, positions = START, {}
    for j in ids:
        limit = Decimal(str(panel[j].close[i]))*Decimal("1.02")
        ref, _ = panel[j].quote(i+1, book.slot)
        px = Decimal(str(ref))*(1+book.slip)
        qty = Decimal(10)/limit
        debit = qty*px*(1+book.fee)
        if 0 < px <= limit and debit <= cash:
            positions[j] = qty
            cash -= debit
    require(positions.keys() == book.held.keys() and abs(book.cash-cash) < Decimal("1e-18"))
    if book.history[-1][0] is None:
        return None
    values = [units*Decimal(str(panel[j].close[-1])) for j, units in positions.items()]
    terminal = cash+sum(values)
    require(abs(terminal-book.history[-1][0]) < Decimal("1e-18"))
    return number(max(values, default=0)/terminal)


def measurable(panel, frames, policy, arm, slot, fee, slip):
    """Separate joint endpoint diagnostic. Never feeds NAV or the order book."""
    opportunities = missing = cancelled = 0
    values = []
    for i, picks in policy.items():
        if i+6 >= len(DAYS) or not picks[arm] or not admitted(arm, frames[i]["gate"]):
            continue
        opportunities += 1
        outcome = Decimal(0)
        rejects = 0
        for j in picks[arm]:
            s = panel[j]
            entry = Decimal(str(s.quote(i+1, slot)[0]))*(1+slip)
            exit_px = Decimal(str(s.quote(i+6, slot)[0]))*(1-slip)
            if not entry or not exit_px or any(i < k <= i+6 for k in s.resets):
                missing += 1
                break
            if entry > Decimal(str(s.close[i]))*Decimal("1.02"):
                rejects += 1
            else:
                outcome += (exit_px*(1-fee)/(entry*(1+fee))-1)/10
        else:
            cancelled += rejects
            values.append(outcome)
    require(opportunities == missing+len(values))
    return [opportunities, len(values), missing, cancelled,
            number(fmean(values)) if values else None]


def coverage(frames, policies):
    answer = {}
    for q, plans in policies.items():
        gates = Counter(f["gate"] for i, f in frames.items() if i in plans and i+6 < len(DAYS))
        answer[q] = dict(panels=len(plans), in_bounds=sum(gates.values()),
                         gates={k: gates[k] for k in GATES})
    return answer


def comparison(results):
    out = []
    for arm in ("B", "M", "U", "O1", "O2", "O3", "O4", "O5"):
        full, control = results["F"], results[arm]
        out.append(None if full is None or control is None else number((full-control)*100))
    return out


def build(panel, frozen, policies, audit, progress=lambda message: None):
    cfg = settings()
    frames = {f["i"]: f for f in frozen}
    books, differences, monthly, paths, endpoints = [], [], [], {}, []
    keys = ["minimum", "execution", "fee_bp", "slippage_bp", "sizing"]
    for q, when, fee, slip, method in product(*(cfg[k] for k in keys)):
        args = [q, when, fee, slip, method]
        plans = policies[str(q)]
        net, runs = {}, {}
        for arm in cfg["arms"] + (["BH10"] if method == "EW" else []):
            b = Book(arm, method, when, fee, slip).run(panel, frames, plans)
            m, months = summarize(b)
            m["passive_max_end_weight"] = check_passive(b, panel, plans) if b.passive else None
            runs[arm] = m, months, b.history
            net[arm] = m["net_return"]
            index = len(books)
            books.append([*args, arm, *m.values()])
            monthly.append(months)
            if when == "09:20" and fee == 20 and slip == 0:
                if method == "ATR" and arm in ("F", "M", "B", "U"):
                    paths[str(index)] = [number(row[0]) for row in b.history]
                if method == "ATR":
                    endpoints.append([q, arm, *measurable(
                        panel, frames, plans, arm, b.slot, b.fee, b.slip)])
        require(runs["F"] == runs["R"] and runs["U"] == runs["O5"])
        differences.append([*args, *comparison(net)])
        if len(differences) % 4 == 0:
            progress(f"{len(books)} reconciled books")
    require(len(books) == 552 and len(differences) == 48)
    return dict(schema="fortitude.c3c.aggregate.v1",
                scope="Exploratory development simulation. As-stored prices, assumed fills. "
                      "Economic adjustments and investability unverified.",
                calendar=[str(d) for d in CALENDAR], starting_nav=100,
                audit=dict(audit, scheduled=len(frames),
                           rejected_boundary=sum(i+6 >= len(DAYS) for i in frames),
                           coverage=coverage(frames, policies)),
                columns=keys+["arm"]+list(m), books=books,
                comparison_columns=keys+["F-"+a+"_pp" for a in
                                         ("B", "M", "U", "O1", "O2", "O3", "O4", "O5")],
                differences=differences, months=MONTHS, monthly=monthly,
                primary_nav=paths, endpoint_columns=["minimum", "arm", "eligible", "complete",
                                                     "missing", "limit_rejects", "mean_net"],
                endpoints=endpoints)
