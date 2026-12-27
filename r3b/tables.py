"""Aggregate tables only. No per-stock, quote or signal-date output."""
from collections import Counter
from statistics import mean, median
from math import fsum

from r2.clock import DAYS
from .choices import NOISE
from .stats import avg, describe, interval, boot, hac, MATURE
from .panels import column


def fmt(x, digits=2):
    if x is None:
        return "NA"
    return f"{x:.{digits}f}"


def ci(bounds, digits=2):
    if bounds is None:
        return "insufficient"
    return "[" + ", ".join(fmt(v, digits) for v in bounds) + "]"


def table(out, header, rows):
    cols = header.split("|")
    out.extend(["| " + " | ".join(cols) + " |", "|" + "---|"*len(cols)])
    for row in rows:
        assert len(row) == len(cols), (len(row), len(cols))
        out.append("| " + " | ".join(map(str, row)) + " |")
    out.append("")


def evidence(key, xs, digits=2):
    v = describe(xs)
    return [key, v["n"], fmt(v["mean"], digits), fmt(v["median"], digits),
            fmt(v["positive"], 1), ci(interval(xs), digits), ci(boot(xs), digits)]


COMMON = "Series|Dates|Mean|Median|Positive %|HAC 95%|Block 95%"


def coverage(out, frames, labels, audit):
    out += ["## Formation and coverage", "",
            "Scheduled coverage includes the right boundary. Every count uses the "
            "same prior basket. F1 counts include current stock quality. F2 also "
            "requires a usable window today. The event counts require 12 and eight "
            "valid participations on their respective clocks.", ""]
    rows = []
    for k in ("A3", "A4", "both", "today", "F1_60", "F1_58", "F1_54", "F2"):
        counts = [f["counts"].get(k, 0) for f in frames]
        rows.append([k, sum(x >= 60 for x in counts), median(counts), sum(counts)])
    table(out, "Input|Signals ≥60|Median labels|Label-signals", rows)
    rows = []
    for q, expected in [(60, (117,115,100)), (58, (263,139,121)), (54, (263,139,121))]:
        sizes = [sum(row[1] >= q for row in f["stocks"]) for f in frames]
        eligible = [f for f, n in zip(frames, sizes) if n >= 60]
        got = (len(eligible), sum(f["gate"] != "MISSING_CURRENT_MARKET" for f in eligible),
               sum(f["gate"] in ("ADMIT","DISCRETIONARY_BLOCK") for f in eligible))
        rows.append([q, sum(sizes), *got, "/".join(map(str, expected)),
                     sum(f["i"]+6 >= len(DAYS) for f in eligible)])
    table(out, "F1 minimum|Four label-signals|Four ≥60|Also X|Also simple|R2 signals in order|Beyond boundary within Four", rows)
    out += [f"Across all regular dates, {audit['F3_completed']} F3 windows and "
            f"{audit['F4_completed']} F4 trips completed. There were "
            f"{audit['intervals']} supported common intervals, {audit['lost_removal']} "
            f"lost on member removal and {audit['grids']} complete RV grids. "
            "R2 reported 771, 423, 118709, 16 and 1474 respectively. "
            "Matching counts alone cannot prove identical event paths.", "",
            f"Signals crossing the development boundary {sum(l is None for l in labels)} "
            f"out of {len(frames)}. All outcome tables use {len(MATURE)} scheduled "
            "mature slots, with missing observations retained on that clock.", ""]


def choice(out, rows):
    live = [r for r in rows if r]
    plans = [r["F-B"] for r in live if r["F-B"]["k"]]
    ok = [v for v in plans if v["per_k"] is not None]
    k, j = sum(v["k"] for v in plans), sum(v["j"] for v in plans)
    def total(key):
        return sum(v[key] for v in plans)
    out += ["### Pre-gate choices", "",
            f"Of {len(rows)} mature signals, {len(rows)-len(live)} lacked joint "
            f"score support. F and B had {len(live)-len(plans)} cash decisions. "
            f"M had {sum(not r['frozen']['picks']['M'] for r in live)}. "
            f"F/B measurable {len(ok)}/{len(plans)} "
            f"({fmt(100*len(ok)/len(plans))}%). "
            f"Full F/B union observed {sum(not v['lost_same'] for v in ok)}/{len(plans)}.", "",
            f"Planned selected slots per arm {k}, shared {total('shared')}, "
            f"replaced {j} ({fmt(100*j/k)}% of slots). "
            f"Unchanged dates {sum(not v['j'] for v in plans)}. "
            f"Observable changes {sum(v['j'] for v in ok)} on fully measured switches. "
            f"Missing added / displaced / shared labels {total('lost_add')} / "
            f"{total('lost_drop')} / {total('lost_same')}.", ""]
    def metric(key, field="slots"):
        return [r[key][field] if r else None for r in rows]
    p = metric("F-B","per_k")
    effects = [("F minus B per K", p), ("F minus B per changed slot", metric("F-B","per_j")),
               ("F minus B per ten", metric("F-B")), ("F minus M per ten", metric("F-M")),
               ("B minus M per ten", metric("B-M")),
               ("F minus raw-screen four per ten", metric("F-rawF")),
               ("F minus B per K, continuous closes", column(rows,"complete"))]
    shared = lambda key: [r[key] if r and r["shared"] else None for r in rows]
    effects.extend((arm+" per ten, common complete", shared(arm)) for arm in ("F","B","M"))
    for a, b in [("F","B"), ("F","M"), ("B","M")]:
        effects.append((a+" minus "+b+", common complete",
                        [r[a]-r[b] if r and r["shared"] else None for r in rows]))
    table(out, COMMON, [evidence(*effect) for effect in effects])
    for key in ("F-M","B-M"):
        comparisons = [r[key] for r in live]
        out += [f"{key} across {len(live)} paired decisions including unused slots. "
                f"Shared / added / displaced slots "
                f"{sum(c['shared'] for c in comparisons)} / {sum(c['j'] for c in comparisons)} / "
                f"{sum(c['m'] for c in comparisons)}. Missing added / displaced labels "
                f"{sum(c['lost_add'] for c in comparisons)} / {sum(c['lost_drop'] for c in comparisons)}.", ""]
    added = [y for v in ok for y in v["added"]]
    dropped = [y for v in ok for y in v["displaced"]]
    out += [f"Adverse F/B switches {sum(v['per_k'] < 0 for v in ok)}, "
            f"flat {sum(v['per_k']==0 for v in ok)}, favorable "
            f"{sum(v['per_k']>0 for v in ok)}. "
            f"Mean added vs displaced stock outcomes {fmt(avg(added))} vs {fmt(avg(dropped))} bp. "
            f"Foregone positive names {sum(x>0 for x in dropped)} "
            f"({fmt(avg(x for x in dropped if x>0))} bp mean), "
            f"avoided negative names {sum(x<0 for x in dropped)} "
            f"({fmt(avg(x for x in dropped if x<0))} bp mean). "
            f"Negative additions {sum(x<0 for x in added)}. "
            "Counts are label-occurrences on measurable dates.", ""]
    table(out, "Signal year|F/B measured|F minus B per K|F minus M per ten|B minus M per ten",
          [[year, sum(p[i] is not None for i,d in enumerate(MATURE) if DAYS[d].year == year),
            *[fmt(avg(x for d,x in zip(MATURE,z) if DAYS[d].year == year))
              for z in (p, metric("F-M"), metric("B-M"))]]
           for year in sorted({DAYS[d].year for d in MATURE})])
    return effects


def missing(out, rows):
    out += ["### Label support", ""]
    table(out, "Population|Names over dates|Observed endpoint pairs|%|Complete adverse paths",
          [[pop, sum(column(filter(bool,rows),pop+"count")),
            sum(column(filter(bool,rows),pop+"labels")),
            fmt(100*sum(column(filter(bool,rows),pop+"labels"))/
                sum(column(filter(bool,rows),pop+"count"))),
            sum(column(filter(bool,rows),pop+"lows"))] for pop in ("full","short")])
    lost = sum((r["lost"] for r in rows if r), Counter())
    table(out, "Entry status|Exit status|Unavailable label-occurrences",
          [[a,b,n] for (a,b),n in sorted(lost.items())])
    out += [f"Observed endpoints with at least one missing held final print "
            f"{sum(r['gapped'] for r in rows if r)}. All observed ratios remain "
            "economically unresolved. Unavailable labels affect measurement only.", ""]
