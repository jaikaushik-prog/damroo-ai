"""Matched choices, fixed-path influence and calendar-respecting paired uncertainty."""
from functools import lru_cache
from math import fsum
from random import Random
from statistics import fmean, median

from c1b.custody import require
from fortitude.c3c.report import CALENDAR, ENDPOINTS
from r2.clock import DAYS
from r3b.stats import MATURE
from r4a.accounting import aligned, ci, fmt, month_pnl, pct, table
from r4a.inference import adjusted, avg, mean_ci, observed, quantiles, returns
from .ledger import CLOCKS, FEES, GRID
from .selection import ARMS

LABEL = {"F": "W0", "WG": "WG", "B": "B", "M": "M"}
YEARS = tuple(DAYS[i].year for i in MATURE)


@lru_cache(maxsize=1)
def blocks(n):
    """Sample the paired difference, with unavailable slots kept at their grid offsets."""
    rng = Random(17)
    out = []
    for _ in range(2000):
        starts = [rng.randrange(n-3) for _ in range(0, n, 4)]
        out.append([k for i in starts for k in range(i, i+4)][:n])
    return out


def distribution(series):
    require(len(series) == len(MATURE))
    valid = observed(series)
    if not valid:
        return [0] + ["NA"]*9
    boot = []
    if len(valid) >= 20:
        for draw in blocks(len(series)):
            xs = [series[j] for j in draw if series[j] is not None]
            if xs:
                boot.append(fmean(xs))
    worst = max(valid, key=abs)
    drop = (fsum(valid)-worst)/(len(valid)-1) if len(valid) > 1 else None
    groups = {y for y, v in zip(YEARS, series) if v is not None}
    loo = [avg(v for t, v in zip(YEARS, series) if t != y) for y in groups]
    return [len(valid), fmt(fmean(valid)), fmt(median(valid)), sum(x > 0 for x in valid),
            ci(mean_ci(series, 4)), ci(quantiles(boot)), fmt(worst), fmt(drop),
            fmt(min(loo)) if len(groups) > 1 else "NA", fmt(max(loo)) if len(groups) > 1 else "NA"]


def four(row, when):
    return row.get("admit") and all(row[when][a] is not None for a in ARMS)


def endpoints(rows, when, arm, field):
    return [r[when]["WG"][field] - r[when][arm][field] if four(r, when) else None
            for r in rows]


def choices(out, rows):
    names, open_d, baskets, net_d, years = [], [], [], [], []
    columns = "n|Mean|Median|Positive|HAC 95%|Block 95%|Extreme|Ex extreme|LOYO min|LOYO max"
    for label, keep in (("Pre-gate", bool), ("Admitted", lambda r: r.get("admit"))):
        good = [r for r in rows if keep(r)]
        for a in ARMS[1:]:
            changes = [r["changed"][a] for r in good]
            plus, minus, add_na, drop_na, values = zip(*changes)
            k = sum(r["k"] for r in good)
            same = sum(p == m == 0 for p, m in zip(plus, minus))
            reordered = (same - sum(r["same"] for r in good)) if a == "F" else "NA"
            names.append([label, LABEL[a], len(good), k, len(good)-same, same, reordered,
                          k-sum(plus), sum(plus), sum(minus), pct(sum(plus)/k) if k else "NA",
                          sum(add_na), sum(drop_na), values.count(None)])
            spread = [r["changed"][a][-1] if keep(r) else None for r in rows]
            open_d.append([label, LABEL[a], *distribution(spread)])
    for clock in CLOCKS:
        complete = [r[clock] for r in rows if four(r, clock)]
        for a in ARMS:
            valid = sum(bool(r.get("admit")) and r[clock][a] is not None for r in rows)
            baskets.append([clock, LABEL[a], valid, len(complete),
                            *[fmt(avg(r[a][j] for r in complete)) for j in range(4)]])
        for a in ARMS[1:]:
            for j, fee in enumerate(FEES, 2):
                series = endpoints(rows, clock, a, j)
                net_d.append([clock, fee, LABEL[a], *distribution(series)])
                if clock == CLOCKS[0] and fee == FEES[0]:
                    for y in sorted(set(YEARS)):
                        part = observed(v for v, t in zip(series, YEARS) if t == y)
                        rest = avg(v for v, t in zip(series, YEARS) if t != y)
                        years.append([LABEL[a], y, len(part), fmt(avg(part)), fmt(rest)])
    table(out, "Names fixed before labels",
          "Stage|vs|Dates|WG slots|Changes|Same sets|Order only vs W0|Shared|Added|Displaced|Added %|Missing added|Missing displaced|Missing dates",
          names, "WG additions as a share of WG slots. Missing counts use the original opening labels. "
          "A name shared by both sides cancels in a switch. One boundary signal is excluded first.")
    table(out, "Open-to-open switch spread", "Stage|vs|" + columns, open_d,
          "WG added less displaced per ten slots, simple bp, unchanged sets kept at zero. "
          "Extreme is the signed observation of largest magnitude. LOYO omits each represented signal year.")
    table(out, "Complete admitted five-session choices",
          "Clock|Arm|Own valid|All four|Gross bp|Limit bp|20 bp net|40 bp net", baskets,
          "All four must have every selected entry and exit on the same date. Own valid counts are on "
          "simple admits even for M. Means use the all-four intersection. Entry-limit failures hold cash. "
          "No slippage, sizing, funding, stops, netting or permanent halt in this endpoint diagnostic.")
    table(out, "Matched WG net spread", "Clock|Fee|vs|" + columns, net_d,
          "Per ten slots in bp. Recompute the four-arm intersection each clock. "
          "Positive counts exclude ties. Missing observations keep their places in the 266-slot series.")
    table(out, "Matched WG net spread by signal year", "vs|Year|n|Mean bp|Mean without year", years,
          "09:20, 20 bp. All remaining dates receive equal weight.")


def diff(a, b):
    return None if a is None or b is None else a-b


def split(a, b):
    """Compare confirmed levels at the earlier trigger, never carried marks."""
    x, y = a["m"]["halt"], b["m"]["halt"]
    gap = diff(a["nav"][-1], b["nav"][-1])
    if not (x or y):
        return ["neither", "NA", "NA"]
    t = min(v for v in (x, y) if v)
    k = next(i for i, d in enumerate(CALENDAR) if str(d) == t)
    at = diff(a["nav"][k], b["nav"][k])
    return ["tied" if x == y else ("WG" if x == t else "other"), fmt(at), fmt(diff(gap, at))]


def influence(a, b):
    left, right = month_pnl(a), month_pnl(b)
    matched = {k: left[k]-right[k] for k in ENDPOINTS if k in left and k in right}
    gap = diff(a["nav"][-1], b["nav"][-1])
    if len(matched) != len(ENDPOINTS):
        return [len(matched)] + ["NA"]*5
    require(abs(fsum(matched.values())-gap) < 1e-8)
    top = max(matched, key=lambda k: abs(matched[k]))
    years = sorted({k[:4] for k in matched})
    rest = [gap-fsum(v for k, v in matched.items() if k.startswith(y)) for y in years]
    return [len(matched), top, fmt(matched[top]), fmt(gap-matched[top]), fmt(min(rest)), fmt(max(rest))]

def phases(arms):
    """NAV contributions use the same denominator as the terminal percentage-point gap."""
    a = arms["WG"]
    for key in ARMS[1:]:
        b = arms[key]
        dates = [d["m"]["halt"] for d in (a, b) if d["m"]["halt"]]
        if not dates:
            continue
        t = min(dates)
        k = next(i for i, d in enumerate(CALENDAR) if str(d) == t)
        row = [LABEL[key], t]
        for d in (a, b):
            at = d["nav"][k]
            row.extend([fmt(diff(at, 100)), fmt(diff(d["nav"][-1], at)),
                        pct(avg(d["exposure"][:k+1])), pct(avg(d["exposure"][k+1:]))])
        yield row


def ledgers(out, runs):
    grid, audit, gaps, impacts, month = [], [], [], [], []
    for (when, fee, slip), arms in zip(GRID, runs, strict=True):
        tag = [when, fee, slip]
        a = arms["WG"]
        for key in ARMS:
            d = arms[key]
            m = d["m"]
            active = [x for x in d["months"] if x is not None]
            grid.append([*tag, LABEL[key], fmt(d["gross"], 3), fmt(m["fees"], 3),
                         fmt(m["slippage"], 3), pct(m["net_return"]), fmt(m["turnover"]),
                         pct(m["max_drawdown"]), pct(m["mean_exposure"]), pct(m["volatility"]),
                         fmt(m["sharpe"]), m["invested_cohorts"], m["halt"] or "none",
                         sum(v > 0 for v in active), f'{m["target_months"]}/{m["measured_months"]}'])
            if slip == 0:
                audit.append([when, fee, LABEL[key], d["orders"], m["buys"], m["trim"], d["exact"],
                              m["missing_entry"], m["over_limit"], m["forced_cancel"],
                              m["no_slot"] + m["unfunded"], m["no_atr"], m["stop"],
                              m["missing_held_bars"], m["blocked_exit_days"], m["stale_days"]])
            if key == "WG":
                continue
            g = diff(a["nav"][-1], d["nav"][-1])
            gaps.append([*tag, LABEL[key], fmt(a["gross"]-d["gross"]),
                         *[fmt(a["m"][k]-m[k], 3) for k in ("turnover", "fees", "slippage")],
                         fmt(g), *split(a, d)])
            if slip == 0:
                impacts.append([when, fee, LABEL[key], fmt(g), *influence(a, d)])
    for j, k in enumerate(ENDPOINTS):
        line = [k]
        for a in ARMS:
            d = runs[0][a]
            line.extend([fmt(month_pnl(d).get(k), 3), pct(d["months"][j])])
        month.append(line)
    table(out, "Independent ATR books",
          "Clock|Fee|Slip|Arm|Gross|Fees|Slippage|Net %|Traded ×|DD %|Exposure %|Vol %|Sharpe|Invested cohorts|Halt|Up months|≥1% / known",
          grid, "Gross is reference sales less purchases on actual quantities. Subtract executed fees and "
          "slippage in NAV units to obtain net from 100. Traded × uses both sides divided by 100. "
          "Volatility and zero-rate Sharpe use adjacent confirmed daily returns, annualized with 252. "
          "Halt is the decision close. Up months are strictly positive.")
    table(out, "Order and missingness checks at zero additional slippage",
          "Clock|Fee|Arm|Orders|Buys|Trims|Exact holds|Missing|Limit|Forced|Slot or funds|No ATR|Stops|Missing held bars|Blocked exit days|Stale days",
          audit, "The seven columns after Orders partition actual orders. Buys include top-ups. "
          "No ATR is a pre-order exclusion. Counts of unsupported held bars are position-specific.")
    table(out, "WG minus each comparator",
          "Clock|Fee|Slip|vs|Gross|Traded ×|Fees|Slippage|Net pp|First halt|Through|After",
          gaps, "Through is the WG NAV lead at the first halt close from equal starting capital. "
          "After is the remaining change in the lead to the end. Tied indicates a common trigger. "
          "The split is unavailable if neither halted or a required NAV is missing.")
    phase_rows = [[clock, fee, *r] for (clock, fee, slip), arms in zip(GRID, runs, strict=True)
                  if slip == 0 for r in phases(arms)]
    table(out, "Participation before and after the earlier trigger",
          "Clock|Fee|vs|Trigger|WG through|WG after|WG exp through %|WG exp after %|Other through|Other after|Other exp through %|Other exp after %",
          phase_rows, "Each arm's net change in NAV units through the earlier trigger close and thereafter, "
          "plus its mean confirmed closing exposure on each segment. Include common triggers. "
          "No added slippage. No split if neither arm halted.")
    table(out, "Fixed-path influence at zero additional slippage",
          "Clock|Fee|vs|Net pp|Months|Extreme month|Contribution|Ex month|Ex year min|Ex year max",
          impacts, "Subtract the largest absolute monthly change in the NAV lead or a calendar year's "
          "sum. Keep future holdings, cash, fees and halts as realized. Withhold if any month is missing.")
    table(out, "Calendar month results at 09:20 and 20 bp",
          "Month|WG P&L|WG %|W0 P&L|W0 %|B P&L|B %|M P&L|M %", month,
          "Net NAV changes and monthly returns at zero added slippage. Include the partial first month and cash months.")


def inference(out, runs, market):
    raw, adjusted_rows, shared, annual = [], [], [], []
    a = runs[0]["WG"]
    for key in ARMS[1:]:
        b = runs[0][key]
        label = LABEL[key]
        control = "M" if key == "M" else "MG"
        d, both, scaled = aligned(a, b)
        fit = adjusted(d, market, returns(runs[0][control]["nav"]))
        raw.append([label, fit["raw_n"], fmt(fit["raw"], 3), ci(fit["raw_ci"], 3),
                    fit["n"], fit["active"], fmt(fit["common"], 3)])
        if fit["rank"]:
            alpha = fit["alpha"]
            def band(lag):
                w = 1.96*fit["se"][lag]
                return ci((alpha-w, alpha+w), 3)
            adjusted_rows.append([label, control, fmt(fit["correlation"], 3),
                                  fmt(fit["bm"], 4), fmt(fit["bp"], 4), fmt(alpha, 3),
                                  band(5), band(20), band(40), ci(fit["blocks"], 3), fit["draws"]])
        else:
            adjusted_rows.append([label, control] + ["NA"]*9)
        shared.append([label, len(observed(both)), fmt(avg(both), 3), ci(mean_ci(both, 20), 3),
                       fmt(avg(scaled), 3), ci(mean_ci(scaled, 20), 3)])
        left, right = month_pnl(a), month_pnl(b)
        for year in sorted(set(t.year for t in CALENDAR)):
            months = [k for k in ENDPOINTS if k.startswith(str(year))]
            z = [left[k]-right[k] for k in months if k in left and k in right]
            contribution = fsum(z) if len(z) == len(months) else None
            annual.append([label, year, len(z), fmt(contribution, 3),
                           fmt(diff(a["nav"][-1]-b["nav"][-1], contribution), 3)])
    table(out, "WG minus comparator daily bp", "vs|Raw n|Raw mean|HAC 95%|Fit n|Nonzero|Fit sample mean",
          raw, "09:20, 20 bp, zero added slippage. Raw requires two adjacent confirmed NAVs on both sides. "
          "The regression also requires both controls. Nonzero counts days with a nonzero difference on fit support.")
    table(out, "P03 adjustment in daily bp",
          "vs|Momentum|Control corr|Market slope|Momentum slope|Intercept|HAC5|HAC20|HAC40|Paired block 95%|Valid refits",
          adjusted_rows, "Simple provisional prior-basket market plus gate-matched MG or ungated M. "
          "Two-sided 95% intervals, primary lag 20. NA if the design is singular or support insufficient.")
    table(out, "Prior exposure comparison in daily bp",
          "vs|Co-invested n|Raw|HAC 95%|Scaled|HAC 95%", shared,
          "On days with both prior exposures positive, scale each daily return down to the smaller prior "
          "exposure. Intraday fills and exits can still differ. No scaling enters order decisions.")
    table(out, "Contribution to the WG NAV lead by calendar year",
          "vs|Year|Known months|Change in lead|Lead ex year", annual,
          "Fixed-path arithmetic. A later trade after a removed loss would have had different funding.")


def render(data):
    audit = data["audit"]
    out = ["# R4C · Fixed weighting evidence", "",
           "[Protocol](PROTOCOL.md) · [Report](../Fortitude-R4C.md) · [Checks](README.md)", "",
           "Development only. Prices as stored and fills assumed. All cost and slippage settings are "
           "bp per side. W0 is original F. B selects by F1. M is ungated raw momentum. MG uses the "
           "same gate as WG. No variant selection.", "",
           f'Original requests {audit["original"]} name-signal pairs, union {audit["union"]}, '
           f'expanded histories {audit["expanded"]}. There were {audit["absent_days"]} unsupported '
           "name-signal-session slots in the six-day requests, including repeated dates across windows. "
           "Quoted bars were checked against the supported masks. No bridging.", "",
           "Intervals use the dated grid, including missing slots. The choice tables use four cohort "
           "lags and four-cohort moving blocks. Daily regressions use 20-live-step blocks. Use 2,000 "
           "paired draws with seed 17. Sparse and permanent cash regimes weaken inference.", ""]
    market = [10000*v if v is not None else None for v in data["market"]]
    for q in ("60", "58"):
        out.extend([f"## {q}/60", ""])
        choices(out, data["rows"][q])
        inference(out, data["runs"][q], market)
        ledgers(out, data["runs"][q])
    return "\n".join(out).strip()
