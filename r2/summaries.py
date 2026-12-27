"""Only aggregate counts are emitted. No source keys, prices or per-date outcomes."""
from collections import Counter, defaultdict
from statistics import median, quantiles
from c1b.custody import require
from c1c.diagnose import market_obstructions
from .clock import CUTS, DAYS, LIVE, REG, REG_SET, SIGNALS, start
from .engine import qualifies
from .events import SLOTS, overlap


def enough(mask):
    return mask.bit_count() >= 60


def support(r, q):
    v = r.stages[q]
    ok = enough(v["intra"])
    return (enough(v["raw"]), enough(v["stock"]), enough(v["beta"]),
            enough(v["daily"]), ok, ok and r.breadth, ok and r.rv,
            ok and r.vector, ok and r.simple)


def joint(r, length):
    a, b = r.rolling.get(length, (0, 0))
    both = a & b
    flags = [enough(a), enough(b), enough(both), enough(both & r.quality)]
    for q in CUTS:
        all4 = enough(both & r.stages[q]["intra"])
        flags.extend([all4, all4 and r.vector])
    return flags


def total(group, fn):
    return tuple(map(sum, zip(*(fn(r) for r in group))))


def table(lines, cols, body):
    lines.extend(["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)])
    for items in body:
        require(len(items) == len(cols))
        lines.append("| " + " | ".join(map(str, items)) + " |")
    lines.append("")


def selections(rows, first=0):
    return {
        "Regular": [rows[i] for i in REG if i >= first],
        "Rebalances": [rows[i] for i in sorted(SIGNALS) if i >= first],
        "Regular rebalances": [rows[i] for i in REG if i in SIGNALS and i >= first],
    }


def bounds(group, missing, q):
    _, forced = market_obstructions(DAYS, [r.i for r in group], missing)
    breadth = {i for i in LIVE if any(d in missing for d in DAYS[max(0, i-49):i+1])}
    after = [r for r in group if r.i >= 185]
    return (forced[q], sum(r.i in breadth for r in after),
            sum(enough(r.stages[q]["intra"]) and r.i in breadth for r in after))


def check(rows, slots):
    require(len(rows) == 1713 and len(slots) == 23)
    regular = [rows[i] for i in REG]
    # An absent market date has no observed labels. The independently pinned
    # C1C ledger supplies the outage dates. Never infer absence from a failed gate.
    from pathlib import Path
    import json
    audit = json.loads((Path(__file__).resolve().parents[1] / "outputs" /
                        "c1c-diagnosis.json").read_text(encoding="utf-8"))
    gaps = {m["day"] for m in audit["calendar"]["missing"]}
    missing = {d for d in DAYS if str(d) in gaps}
    require(len(missing) == 18 and missing <= {DAYS[i] for i in REG})
    require(all(not r.quality and not r.intervals for r in regular if DAYS[r.i] in missing))
    for q in CUTS:
        for key, section in [("raw", "daily_only"), ("stock", "joint")]:
            target = audit["coverage"][section][str(q)]
            require(sum(enough(r.stages[q][key]) for r in regular) == target["dates_ge60"])
            require(sum(r.stages[q][key].bit_count() for r in regular) == target["label_dates"])
    require(sum(enough(r.pool) for r in regular) == 1620)
    require(sum(r.intervals for r in regular) == 118709)
    require(sum(r.intervals - r.removal for r in regular) == 16)
    require(sum(r.rv for r in regular) == 1474 and sum(r.vector for r in regular) == 744)
    require(sum(s["first"] for s in slots) == sum(bool(r.f3.trigger) for r in regular))
    require(sum(s["completed"] for s in slots) == sum(r.f3.complete for r in regular))
    for r in regular:
        require(0 <= r.constituents <= r.pool.bit_count())
        require(r.breadth == (r.constituents >= 60))
        require(not r.valid3 or r.f3.complete)
        require(not r.valid4 or r.f4.complete)
        for q in CUTS:
            a = r.stages[q]
            require(not (a["intra"] & ~a["daily"] or a["daily"] & ~a["stock"]
                         or a["stock"] & ~a["raw"] or a["daily"] & ~a["beta"]))
        for key in ("raw", "stock", "daily", "beta", "intra"):
            x, y, z = (r.stages[q][key] for q in CUTS)
            require(not (x & ~y or y & ~z))
        if 252 in r.rolling:
            require(all(not x & ~y for x, y in zip(r.rolling[126], r.rolling[252])))
    require((252 in regular[-1].rolling) != qualifies(rows, 126))
    return missing


def stats(numbers):
    if not numbers:
        return ["NA"] * 5
    q = quantiles(numbers, n=10, method="inclusive") if len(numbers) > 1 else numbers * 9
    return [min(numbers), round(q[0], 1), median(numbers), round(q[-1], 1), max(numbers)]


STAGES = "Raw Stock Beta Daily Intra +Breadth +Grid +X +Simple".split()
BOTH = "A3 A4 Both +Today Four60 X60 Four58 X58 Four54 X54".split()


def event_tables(lines, group, label):
    f3 = Counter(r.f3.state for r in group)
    f4 = Counter(r.f4.state for r in group)
    shared = [r for r in group if r.f3.complete and r.f4.complete]
    lengths = [overlap(r.f3, r.f4) for r in shared]
    f3_count = sum(r.f3.complete for r in group)
    f4_count = sum(r.f4.complete for r in group)
    lines.extend(["### " + label, ""])
    table(lines, ["Search", "Total", "Warm-up", "Missing path", "Unknown cutoff", "None",
                  "Triggers", "Follow-up gap", "Complete"],
          [["F3", len(group), f3["warmup"], f3["ambiguous_path"], f3["ambiguous_cutoff"],
            f3["no_shock"], f3_count + f3["missing_followup"], f3["missing_followup"], f3_count]])
    table(lines, ["Search", "Total", "Gap before trigger", "No decline", "Triggers",
                  "Gap after trigger", "Verified incomplete", "Complete"],
          [["F4", len(group), f4["gap_before_trigger"], f4["no_decline"],
            f4_count + f4["gap_after_trigger"] + f4["incomplete"],
            f4["gap_after_trigger"], f4["incomplete"], f4_count]])
    trips = [r.f4 for r in group if r.f4.complete]
    table(lines, ["Measure", "Min", "P10", "Median", "P90", "Max"],
          [[title, *stats(values)] for title, values in [
              ("F4 anchor to recovery, min", [5*(e.end-e.start) for e in trips]),
              ("F4 trigger to recovery, min", [5*(e.end-e.trigger) for e in trips]),
              ("F3 event-day participants", [(r.valid3 & r.pool).bit_count() for r in group if r.f3.complete]),
              ("F4 event-day participants", [(r.valid4 & r.pool).bit_count() for r in group if r.f4.complete])]])
    table(lines, ["Both triggered", "Both complete", "Share intervals (dates)", "Shared bars",
                  "All F3 bars", "All F4 bars", "F3 events ≥60", "F4 events ≥60"],
          [[sum(bool(r.f3.trigger and r.f4.trigger) for r in group), len(shared),
            sum(x > 0 for x in lengths), sum(lengths), 9*f3_count,
            sum(e.end - e.start for e in trips),
            sum(enough(r.valid3 & r.pool) for r in group),
            sum(enough(r.valid4 & r.pool) for r in group)]])
    outcomes = Counter(r.f3.state for r in group if r.f4.complete)
    table(lines, ["F4 completions", "F3 complete", "F3 missing follow-up",
                  "Verified no F3 shock", "F3 ambiguous", "F3 warm-up"],
          [[f4_count, outcomes["complete"], outcomes["missing_followup"], outcomes["no_shock"],
            outcomes["ambiguous_path"] + outcomes["ambiguous_cutoff"], outcomes["warmup"]]])


def common_inputs(r):
    return (enough(r.pool), r.daily, r.breadth, r.rv, r.vector, r.simple)


COMMON = ["Pool", "Market day", "Breadth", "Grid", "X", "Simple"]


def monthly(lines, rows, lengths):
    months = defaultdict(list)
    for r in rows:
        months[DAYS[r.i].strftime("%Y-%m")].append(r)

    def pair(month, fn):
        daily = total([r for r in month if r.i in REG_SET], fn)
        signals = total([r for r in month if r.i in SIGNALS], fn)
        if not signals:
            signals = (0,) * len(daily)
        return [f"{x}/{y}" for x, y in zip(daily, signals)]

    lines.extend(["## Monthly detail", "",
                  "Each cell is a pair of counts, regular dates / scheduled rebalance closes. "
                  "Each month includes all elapsed opportunities in the indicated sample. "
                  "A nonregular signal can have a pool and daily reference. It always "
                  "fails conditions requiring regular evidence.", "",
                  "### Standalone reference and F5 inputs", ""])
    table(lines, ["Month", "Dates", *COMMON],
          [[m, *pair(g, lambda r: (1, *common_inputs(r)))] for m, g in months.items()])
    for q in CUTS:
        lines.extend([f"### Daily policy {q}/60", ""])
        table(lines, ["Month", "Dates", *STAGES],
              [[m, *pair(g, lambda r: (1, *support(r, q)))] for m, g in months.items()])
    for length in lengths:
        lines.extend([f"### Rolling event support over {length} regular dates", ""])
        table(lines, ["Month", "Dates", *BOTH],
              [[m, *pair([r for r in g if r.i >= start(length)],
                         lambda r: (1, *joint(r, length)))]
               for m, g in months.items() if g[-1].i >= start(length)])


def render(rows, slots):
    missing = check(rows, slots)
    lengths = sorted(rows[-1].rolling)
    regular = [rows[i] for i in REG]
    lines = ["# R2 · Aggregate development counts", "",
             "Generated by `python -B -m r2`. [Definitions and frozen clock](README.md). "
             "All counts are provisional. Verified historical eligibility is unknown.", "",
             "## R2.1 · Availability before event requirements", "",
             "Raw = stock daily history. Stock = C1C combined screen. Beta = aligned daily history "
             "with positive prior market variance. Daily = Stock intersected with Beta. "
             "Intra = Daily plus valid intraday reference and risk. +Breadth and +Grid each "
             "add one condition to Intra. +X adds both and daily market coverage. +Simple also "
             "requires 100 valid market grids in the preceding 126 regular steps. "
             "A count requires at least 60 labels on the same date.", ""]
    groups = selections(rows)
    table(lines, ["Schedule", "Dates", *COMMON],
          [[name, len(g), *total(g, common_inputs)] for name, g in groups.items()])
    lines.extend(["Breadth and dispersion use the same prior members. The fractions below "
                  "are percentages of the fixed pool with 50 consecutive closes. Each "
                  "qualifying regular date has equal weight.", ""])
    table(lines, ["Sample", "Min %", "P10 %", "Median %", "P90 %", "Max %"],
          [[label, *stats([round(100 * r.constituents / r.pool.bit_count(), 2)
                           for r in regular if ok(r)])]
           for label, ok in [("Breadth available", lambda r: r.breadth),
                             ("X available", lambda r: r.vector)]])
    table(lines, ["Schedule", "Dates", "Policy", *STAGES],
          [[name, len(g), q, *total(g, lambda r: support(r, q))]
           for name, g in groups.items() for q in CUTS])
    lines.extend(["### Label-days and timing losses", "",
                  "Each stage here counts label-days, before the 60-name floor. "
                  "Losses from Daily to Intra can be hidden by unchanged date counts.", ""])
    table(lines, ["Policy", "Raw", "Stock", "Beta", "Daily", "Intra", "Intra with X"],
          [[q, *[sum(r.stages[q][key].bit_count() for r in regular)
                 for key in ("raw", "stock", "beta", "daily", "intra")],
            sum(r.stages[q]["intra"].bit_count() for r in regular if r.vector)]
           for q in CUTS])
    lines.extend(["### Outage accounting", "",
                  "After 186 live steps, mandatory failures from the 18 known outages alone. "
                  "Pair and 50-close losses overlap. Intra lost to breadth counts dates with "
                  "sufficient intraday inputs but an outage in the last 50 live closes. "
                  "The number of successful repairs remains unknown.", ""])
    table(lines, ["Schedule", "Dates", "Policy", "Pair rule", "50 closes", "Intra lost to breadth"],
          [[name, len(g), q, *bounds(g, missing, q)]
           for name, g in selections(rows, 185).items() for q in CUTS])
    lines.extend(["## R2.2 · First-event searches", "",
                  "Triggers include subsequent follow-up gaps. Durations use completed excursions. "
                  "Shared intervals are the intersection of complete nine-bar F3 windows with "
                  "complete anchor-to-recovery F4 windows. Event-day participation uses the "
                  "prior pool. A missing event is never counted as a zero response.", ""])
    table(lines, ["Scheduled slots", "History-eligible slots", "Observed", "Threshold", "Testable"],
          [[len(regular)*23, (len(regular)-126)*23,
            *[sum(s[key] for s in slots) for key in ("observed", "threshold", "testable")]]])
    earlier = sum(s["earlier_unknown"] for s in slots)
    noun = "search" if earlier == 1 else "searches"
    lines.extend([f"In **{earlier}** successful first-shock {noun}, an earlier slot had "
                  "an unknown cutoff and the absolute floor alone ruled it out.", ""])
    event_tables(lines, regular, "All regular dates")
    event_tables(lines, selections(rows, start(126))["Regular"], "Primary decision window")
    lines.extend(["### Historical F3 slots", "",
                  "Observed counts complete three-bar observations over all regular dates. "
                  "Threshold counts usable cutoffs after a full 126-step history. "
                  "Testable requires both. First counts are first qualifying shocks only.", ""])
    def clock(k):
        hour, minute = divmod(555 + k*5, 60)
        return f"{hour:02}:{minute:02}"
    table(lines, ["IST", "Observed", "Threshold", "Testable", "First", "Completed"],
          [[clock(k), *[t[name] for name in ("observed", "threshold", "testable", "first", "completed")]]
           for k, t in zip(SLOTS, slots)])
    lines.extend(["## R2.3 · Simultaneous histories", "",
                  "A3 and A4 require 12 and eight participations respectively. Both requires "
                  "the same 60 prior-pool names. +Today also requires current stock-day quality. "
                  "Four adds the corresponding Intra mask to Both. X adds observable F5 inputs. "
                  "Each cell gives passing dates and a percentage of its scheduled denominator.", ""])
    for k in lengths:
        lines.extend([f"### {k} regular dates from {DAYS[start(k)]}", ""])
        samples = selections(rows, start(k))
        body = []
        for label, group in samples.items():
            for width in ([126, 252] if k == 252 else [126]):
                values = total(group, lambda r: joint(r, width))
                body.append([label, len(group), width,
                             *[f"{x} ({100*x/len(group):.2f}%)" for x in values]])
        table(lines, ["Schedule", "Dates", "Lookback", *BOTH], body)
        table(lines, ["Schedule", "Pool below 60", "Nonregular", "No qualifying stock day",
                      "Four60 + Simple", "Four58 + Simple", "Four54 + Simple"],
              [[label, sum(r.pool.bit_count() < 60 for r in sample if r.i in REG_SET),
                sum(r.i not in REG_SET for r in sample),
                sum(not r.quality for r in sample if r.i in REG_SET),
                *[sum(r.simple and joint(r, k)[j] for r in sample) for j in (4, 6, 8)]]
               for label, sample in samples.items()])
        table(lines, ["Rolling participants", "Min", "P10", "Median", "P90", "Max"],
              [[title, *stats([f(a, b).bit_count() for r in samples["Regular"]
                               for a, b in [r.rolling[k]]])]
               for title, f in [("A3", lambda a, b: a), ("A4", lambda a, b: b),
                                ("Both", lambda a, b: a & b)]])
        lines.extend(["Event criterion " + ("passed." if qualifies(rows, k) else "failed."), ""])
    lines.extend(["## Rolling market-feature history", "",
                  "Prior 504 live steps at month starts, counting only available X vectors. "
                  "No model fit or discretionary gating.", ""])
    prior = [sum(r.vector for r in rows[max(0, i-504):i]) for i in LIVE
             if not i or DAYS[i].month != DAYS[i-1].month]
    table(lines, ["Month starts", "≥252 vectors", "504 vectors"],
          [[len(prior), sum(n >= 252 for n in prior), sum(n == 504 for n in prior)]])
    monthly(lines, rows, lengths)
    return "\n".join(lines).rstrip() + "\n"
