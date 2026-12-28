"""Attribution from the primary books only. No reranking or hypothetical fills."""
from collections import Counter
from math import fsum

from c1b.custody import require
from r2.clock import DAYS
from r3b.factors import FIRST
from r4a.accounting import fmt, pct, table
from r4a.inference import avg
from .trace import cutoff


def gross_net(flow, marks, start, end):
    """Net contribution by original signal and security over (start, end]."""
    gross, fees, buys, sells = (Counter() for _ in range(4))
    exits, counts = Counter(), Counter()
    for t, s, j, kind, amount, fee, realized, over in flow:
        if not start < t <= end:
            continue
        key = (s, j)
        gross[key] += amount
        fees[key] += fee
        counts[kind] += 1
        if kind == "buy":
            buys[key] -= amount
        elif kind not in ("carry_in", "carry_out"):
            sells[key] += amount
            exits[kind] += realized
            exits["shortfall"] += over
    for t, sign in ((start, -1), (end, 1)):
        if t < FIRST:
            continue
        for s, j, value, unrealized in marks[str(t)]:
            gross[s, j] += sign*value
            exits["unrealized"] += sign*unrealized
    net = {k: v-fees[k] for k, v in gross.items()}
    closed = fsum(exits[k] for k in ("stop", "scheduled", "trim", "halt_sale", "unrealized"))
    require(abs(fsum(net.values())-closed) < 1e-8)
    return net, gross, fees, buys, sells, exits, counts


def concentration(net, level):
    by = Counter()
    for k, value in net.items():
        by[k[level]] += value
    total = fsum(by.values())
    losses = sorted(-v for v in by.values() if v < 0)
    pool = fsum(losses)
    answer = [len(by), len(losses), fmt(total, 3), fmt(pool, 3)]
    for n in (1, 3):
        if len(losses) < n:
            answer.extend(["NA", "NA"])
        else:
            loss = fsum(losses[-n:])
            answer.extend([pct(loss/pool), fmt(total+loss, 3)])
    return answer


def principal(data, q):
    return data["runs"][q][0]["WG"]


def nav(book, day):
    return 100 if day < FIRST else book["nav"][day-FIRST]


def reconcile(data, traces, cuts):
    """Compare cash flows with pooled sale P&L per security and confirmed cutoff."""
    checks = 0
    for q, trace in traces.items():
        b = principal(data, q)
        for t in cuts:
            pooled, actual = Counter(), Counter()
            for day, _, j, _, _, _, realized, _ in trace["flow"]:
                if day <= t:
                    pooled[j] += realized
            require(trace["marks"][str(t)] is not None)
            for _, j, _, unrealized in trace["marks"][str(t)]:
                pooled[j] += unrealized
            net = gross_net(trace["flow"], trace["marks"], FIRST-1, t)[0]
            for (_, j), value in net.items():
                actual[j] += value
            require(all(abs(actual[j]-pooled[j]) < 1e-9 for j in actual.keys() | pooled.keys()))
            require(abs(fsum(actual.values()) - (nav(b, t)-100)) < 1e-9)
            checks += len(actual)
        require(abs(fsum(v[5] for v in trace["flow"])-b["m"]["fees"]) < 1e-8)
        require(abs(fsum(v[6] for v in trace["flow"])-b["nav"][-1]+100) < 1e-8)
    return checks


def breakdown(plans, key):
    s, j = key
    if s not in plans["60"]:
        return "Extra"
    a, b = (set(plans[q][s]["WG"]) for q in ("60", "58"))
    if a == b:
        return "Same set"
    return "Shared on switches" if j in a & b else "Distinct on switches"


def records(trace, lo, hi):
    return [v for v in trace["flow"] if lo < v[0] <= hi]


def action_counts(trace, lo, hi, allowed):
    return Counter((t, s, j, reason) for t, s, j, reason, *_ in records(trace, lo, hi)
                   if s in allowed and reason not in ("carry_in", "carry_out"))


def before(out, data, traces, plans):
    peak, halt, flat = cutoff(data)
    groups, reasons, risk, matched, influence, participation = [], [], [], [], [], []
    for q in ("60", "58"):
        trace, book = traces[q], principal(data, q)
        for t, label in ((halt, "58 trigger"), (flat, "58 flat")):
            confirmed = [(v, k+FIRST) for k, v in enumerate(book["nav"][:t-FIRST+1]) if v is not None]
            top, date = max(confirmed)
            level = nav(book, t)
            risk.append([q, label, str(DAYS[t]), str(DAYS[date]), fmt(top, 4), fmt(.92*top, 4),
                         fmt(level, 4), fmt(level-.92*top, 4), pct(level/top-1)])
        c = Counter(trace["stats"][str(halt)])
        participation.append([q, *[c[s] for s in ("ordered_cohorts", "invested_cohorts", "orders", "buys",
                            "rolls", "missing_entry", "over_limit", "unfunded", "no_slot",
                            "forced_cancel", "no_atr", "pending_skip", "missing_held_bars", "blocked_exit_days")]])
        for title, lo in (("Start", FIRST-1), ("Peak", peak)):
            if trace["marks"][str(halt)] is None or lo >= FIRST and trace["marks"][str(lo)] is None:
                continue
            net, gross, fees, purchases, sales, realized, counts = gross_net(
                trace["flow"], trace["marks"], lo, halt)
            require(abs(fsum(net.values())-nav(book, halt)+nav(book, lo)) < 1e-8)
            require(all(j in plans[q][s]["WG"] for s, j in net))
            reason_row = [q, title]
            for kind in ("stop", "scheduled", "trim", "halt_sale"):
                reason_row.extend([counts[kind], fmt(realized[kind], 3)])
            reasons.append(reason_row + [fmt(realized["unrealized"], 3), fmt(realized["shortfall"], 3)])
            for category in ("All", "Same set", "Shared on switches", "Distinct on switches", "Extra"):
                keys = [k for k in net if category == "All" or breakdown(plans, k) == category]
                if not keys:
                    continue
                groups.append([q, title, category, len({s for s, j in keys}), len(keys),
                               *[fmt(fsum(metric[k] for k in keys), 4)
                                 for metric in (purchases, sales, gross, fees, net)]])
                if category in ("All", "Extra"):
                    for level, field in enumerate(("Cohort", "Security")):
                        influence.append([q, title, category, field,
                                          *concentration({k: net[k] for k in keys}, level)])
    common = set(plans["60"]) & set(plans["58"])
    for title, lo in (("Start", FIRST-1), ("Peak", peak)):
        x, y = (action_counts(traces[q], lo, halt, common) for q in ("60", "58"))
        for side in ("buy", "stop", "scheduled", "trim", "halt_sale"):
            matched.append([title, side, *[sum(v for key, v in r.items() if key[-1] == side)
                                          for r in (x & y, x-y, y-x)]])
    table(out, "Confirmed risk state",
          "Policy|Cut|Date|Last peak date|Peak|92% line|NAV|Room|Drawdown %", risk,
          "The same two dates apply to both books. Room is confirmed NAV less the original halt line.")
    table(out, "Cumulative activity through the trigger",
          "Policy|Ordered cohorts|Invested|Orders|Buys|Rolls|Missing|Limit|Funding|Slot|Forced|No ATR|Pending|Missing held bars|Blocked exit days",
          participation, "Counts come from the actual ledgers. A top-up can also be a roll.")
    table(out, "Cohort attribution through the trigger",
          "Policy|From|Group|Signals|Name-signals|Buys|Sales|Gross|Fees|Net", groups,
          "Peak means the last confirmed peak of 58/60 before the trigger. All is the total, followed "
          "by its nonempty parts. Buys and sales are actual notional. Gross includes the change in marked "
          "inventory and values carried units at the actual roll print on both sides. No fee for a transfer.")
    table(out, "Realized and marked P&L through the trigger",
          "Policy|From|Stops|Net|Scheduled|Net|Trims|Net|Halt sales|Net|Unrealized change|Stop shortfall",
          reasons, "Pooled realized P&L already includes allocated charges. Stop shortfall is inside P&L. "
          "This is a second view of the same loss.")
    table(out, "Common formation fills through the trigger",
          "From|Reason|Matched|Only strict|Only sensitivity", matched,
          "Match by execution session, signal, anonymous key and reason. Quantities can differ. "
          "Exclude the bookkeeping transfer on rolls.")
    table(out, "Concentration of losses through the trigger",
          "Policy|From|Group|Unit|Units|Losing|Net|Negative pool|Top 1 %|Net ex 1|Top 3 %|Net ex 3",
          influence, "Aggregate by signal or by anonymous security first. Shares use the absolute sum "
          "of losing units within each row. Exclusions subtract booked contributions without changing "
          "any trade or risk state. NA if fewer than the stated number lost.")


def threshold(out, data, traces, plans):
    _, stop, _ = cutoff(data)
    rows, owners = [], []
    for q in ("60", "58"):
        b, tr = principal(data, q), traces[q]
        prior, level = nav(b, stop-1), nav(b, stop)
        top = max(v for v in b["nav"][:stop+1-FIRST] if v is not None)
        held = {(s, j) for s, j, *_ in tr["marks"][str(stop)]}
        owners.append(held)
        stops = [v for v in tr["flow"] if v[0] == stop and v[3] == "stop"]
        rows.append([q, fmt(prior, 4), fmt(prior-.92*top, 4), fmt(level-prior, 4),
                     fmt(level, 4), fmt(level-.92*top, 4), len(stops), len(held)])
    common = set(plans["60"]) & set(plans["58"])
    require(owners[0] == owners[1] and all(s in common for s, _ in owners[0]))
    table(out, "Decision close that triggered the halt",
          "Policy|Previous NAV|Previous room|Change|Close NAV|Room|Stop sales|Held names", rows,
          "Both books ended this session with the same signal and security keys. Room is measured "
          "against 92% of the confirmed peak. One unit of NAV equals one percentage point of starting capital.")
    tr = traces["58"]
    extra = sorted(s for s in tr["entered"] if s < stop and s not in common)
    require(len(extra) == 2)
    events = [v for v in tr["flow"] if v[1] in extra]
    require(max(v[0] for v in events) < stop)
    selected = [set(plans["58"][s]["WG"]) for s in extra]
    out.extend([f"The two extra investments shared {len(selected[0] & selected[1])} selected names. "
                f"Their last attributed sale or transfer was {stop-max(v[0] for v in events)} live steps "
                "before the trigger. A transfer can keep units invested under a common renewal.", ""])


def timeline(out, data, traces):
    peak, halt, flat = cutoff(data)
    rows = []
    for label, lo, hi in (("Start to trigger", FIRST-1, halt), ("Trigger to flat", halt, flat),
                          ("Flat to end", flat, len(DAYS)-1), ("Total", FIRST-1, len(DAYS)-1)):
        contributions = []
        for q in ("60", "58"):
            b = principal(data, q)
            change = nav(b, hi)-nav(b, lo)
            events = records(traces[q], lo, hi)
            fees = fsum(f[5] for f in events)
            net = fsum(f[4]-f[5] for f in events)
            for i, sign in ((lo, -1), (hi, 1)):
                if FIRST <= i < len(DAYS)-1:
                    net += sign*fsum(r[2] for r in traces[q]["marks"][str(i)])
            require(abs(net-change) < 1e-8)
            exposure = avg(b["exposure"][lo+1-FIRST:hi+1-FIRST])
            n = sum(lo < s+1 <= hi for s in traces[q]["entered"])
            contributions.append((change+fees, fees, change, exposure, n))
        a, b = contributions
        rows.append([label, hi-lo, *[fmt(v, 4) for v in a[:3]], pct(a[3]), a[4],
                     *[fmt(v, 4) for v in b[:3]], pct(b[3]), b[4], fmt(a[2]-b[2], 4)])
    table(out, "Wealth difference on the actual paths",
          "Period|Steps|60 gross|Fees|Net|Exp %|Invested|58 gross|Fees|Net|Exp %|Invested|Gap",
          rows, "NAV units on initial 100. Exp is average confirmed close exposure. Count invested groups by "
          "entry session. Gap is the change in the strict lead. The total includes the three preceding periods.")
