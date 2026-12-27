"""Secondary scheduled diagnostics, always conditioned on the frozen mask."""
from itertools import combinations
from statistics import mean
from .choices import NOISE
from .panels import FULL, SHORT, NAMES, column
from .stats import avg, blocks, boot, describe, hac, interval, limits
from .tables import COMMON, ci, evidence, fmt, table


def factors(out, rows, sensitivity):
    out += ["### Cross-sectional information", "",
            "ICIR uses sample SD without annualization. Delta is the paired IC less "
            "the matching raw-momentum IC. A positive low-path IC means shallower "
            "adverse excursions at higher scores. Positive frequencies are percentages.", ""]
    ic_rows, bins, diff = [], [], []
    for group, names in (("full",FULL), ("short",SHORT)):
        for name in (*names, "Mlow", "F3low"):
            key = group+name
            series = column(rows,key)
            d = describe(series)
            ratio = d["mean"]/d["sd"] if d["sd"] else None
            label = group+" "+name
            ic_rows.append([label, d["n"], sum(r.get(key+"constant",0) for r in rows),
                            fmt(d["mean"],4), fmt(d["median"],4), fmt(d["sd"],4),
                            fmt(ratio,3), fmt(d["positive"],1), ci(interval(series),4),
                            ci(boot(series),4)])
            sensitivity.append((label+" IC", series))
            if not name.endswith("low"):
                spread = column(rows,key+"ls")
                bins.append([label, describe(spread)["n"],
                             *[fmt(avg(column(rows,key+str(i)))) for i in range(5)],
                             fmt(avg(spread)), ci(interval(spread)), ci(boot(spread))])
                if name != "M":
                    diff.append(evidence(label, column(rows,key+"vs"), 4))
    table(out,"IC|Dates|Constant|Mean|Median|SD|ICIR|Positive %|HAC 95%|Block 95%",ic_rows)
    table(out,"Sorted by|Dates|Q1 low|Q2|Q3|Q4|Q5 high|Q5 − Q1|HAC 95%|Block 95%",bins)
    out += ["Paired IC differences versus raw momentum within population.", ""]
    table(out, COMMON, diff)
    out += ["### Dependence and incremental information", "",
            "Mean within-date Spearman correlations use the frozen populations before labels.", ""]
    table(out, "Pair|Full dates|Full mean|Shortlist dates|Shortlist mean",
          [[a+" / "+b, *[v for pop in ("full","short")
            for x in [column(rows,pop+a+b+"rho")]
            for v in (describe(x)["n"],fmt(avg(x),3))]]
           for a,b in combinations(FULL,2)])
    fits = [r for r in rows if r]
    out += [f"Full cross-sections {len(fits)}. Dates with a missing label "
            f"{sum(r['reg_missing_y'] for r in fits)}, missing trailing volatility "
            f"{sum(r['reg_missing_vol'] for r in fits)}, either "
            f"{sum(r['reg_loss'] for r in fits)}. Complete regression rows "
            f"{sum(r['reg_n'] for r in fits)}. Too few rows "
            f"{sum(r['reg_status']=='short' for r in fits)}, singular "
            f"{sum(r['reg_status']=='singular' for r in fits)}. "
            "Slopes are bp per full percentile range. Halve for the interquartile "
            "contrast. No verified liquidity or sector controls.", ""]
    estimates = []
    for name in NAMES:
        series = column(rows,"slope"+name)
        sensitivity.append((name+" slope",series))
        estimates.append(evidence(name,series))
    table(out,COMMON,estimates)
    out += ["High minus low thirds in bp. F1 compares within raw quintiles. "
            "F2–F4 use shortlist thirds with at least five observations per side. "
            "Matched pairs use the nearest unused low-third name by F1 and "
            "volatility ranks, requiring five observed pairs.", ""]
    table(out,COMMON,[evidence("F1 within raw",column(rows,"withinraw"))]+
          [evidence(n+" "+label,column(rows,"third"+n+suffix))
           for n in SHORT[1:] for label,suffix in [("thirds",""),("matched","matched")]])


def omissions(out, rows):
    out += ["### Gross omissions and persistent noise", "",
            "Per ten slots. The factorial design freezes the F1 shortlist and uses "
            "complete 12, 123, 124 and 1234 baskets on common dates. Digits denote "
            "the retained inputs. The interaction is 1234 − 123 − 124 + 12. "
            "Omitting F2 and the noise comparisons require the differing labels.", ""]
    effects = [(label,column(rows,key)) for label,key in
               [("F3 given 12","base3"),("F4 given 12","base4"),
                ("F3 given 124","inc3"),("F4 given 123","inc4"),
                ("Joint F3 and F4","joint"),("Interaction","interaction"),
                ("F minus mean noise","placebo")]]
    effects.append(("F minus 134",[r["F-134"]["slots"] if r and r["F-B"]["k"]
                                  else None for r in rows]))
    table(out,COMMON,[evidence(*item) for item in effects])
    means = [avg(column(rows,key)) for key in NOISE]
    good = [v for v in means if v is not None]
    if good:
        out += [f"F beat {sum(v>0 for v in good)} of {len(good)} noise arms on mean "
                f"gross choice. The F-minus-noise means ranged from {min(good):.2f} "
                f"to {max(good):.2f} bp, median {describe(good)['median']:.2f}. "
                "Only dates with all noise contrasts observable enter. "
                "Twenty seeds cannot establish a tail probability.", ""]
    behavior = []
    for arm in ("F", *NOISE):
        shares, persistence, overlap = [], [], []
        previous = None
        for r in rows:
            if not r or not r["frozen"]["picks"][arm]:
                previous = None
                continue
            policy = r["frozen"]
            chosen = policy["picks"][arm]
            pos = {j:k for k,j in enumerate(policy["short"])}
            shares.append(mean(1-pos[j]/max(1,len(pos)-1) for j in chosen))
            overlap.append(len(set(chosen)&set(policy["picks"]["B"]))/len(chosen))
            if previous:
                persistence.append(len(set(chosen)&set(previous))/len(previous))
            previous = chosen
        behavior.append([avg(shares),avg(overlap),avg(persistence)])
    table(out,"Ranking|Mean F1 shortlist position percentile|Overlap with B|Kept from preceding scheduled picks",
          [["F",*map(lambda x:fmt(x,3),behavior[0])],
           ["Mean noise",*[fmt(avg(x),3) for x in zip(*behavior[1:])]]])


def gate_diff(rows):
    """Normalized influence of a difference of rates on the original grid."""
    arms = ("DISCRETIONARY_BLOCK", "ADMIT")
    samples = [[r.get("high") if r.get("gate")==g else None for r in rows] for g in arms]
    n = [sum(v is not None for v in sample) for sample in samples]
    if not min(n):
        return None, None, None
    m = list(map(avg,samples))
    delta = m[0]-m[1]
    if min(n)<20:
        return delta,None,None
    influence = [None if a is None and b is None else
                 (sum(n)*(a-m[0])/n[0] if a is not None else -sum(n)*(b-m[1])/n[1])
                 for a,b in zip(*samples)]
    se = hac(influence)
    draws = []
    for block in blocks():
        pair = [avg(sample[i] for i in block) for sample in samples]
        if None not in pair:
            draws.append(pair[0]-pair[1])
    return delta,(delta-1.96*se,delta+1.96*se),limits(draws)


def gates(out,rows):
    out += ["### Simple F5 conditional evidence", "",
            "Rows overlap. Current X partitions into supported and short history. "
            "Supported partitions into admits and vetoes. Choices are hypothetical "
            "pre-gate results. F/B/M levels share complete baskets. D/K retains "
            "measurable differences. RV is next scheduled regular variance × 10⁶. "
            "High means above the signal's frozen simple cutoff.", ""]
    okay = ("ADMIT","DISCRETIONARY_BLOCK")
    groups = [("Current X",(*okay,"INSUFFICIENT_HISTORY")),("Simple available",okay),
              ("Admit",okay[:1]),("Veto",okay[1:]),("Market missing",("MISSING_CURRENT_MARKET",)),
              ("History short",("INSUFFICIENT_HISTORY",))]
    table_rows, spreads = [], []
    for name, keys in groups:
        sample = [r for r in rows if r.get("gate") in keys]
        common = [r for r in sample if r["shared"]]
        dy = [r["F-B"]["per_k"] if r.get("gate") in keys else None for r in rows]
        rv = [r["rv"]*1e6 for r in sample if r["rv"] is not None]
        high = [100*r["high"] for r in sample if r.get("high") is not None]
        f = [r["F"] for r in sample if r["F"] is not None]
        table_rows.append([name,len(sample),len(common),*[fmt(avg(column(common,key))) for key in "FBM"],
                           len(f),sum(y>0 for y in f),len(rv),fmt(avg(rv)),len(high),fmt(avg(high),1)])
        spreads.append(evidence(name,dy))
    table(out,"Condition|Signals|Common|F|B|M|F observed|F positive|RV n|RV mean|High n|High %",table_rows)
    table(out,COMMON,spreads)
    veto = [r["F"] for r in rows if r.get("gate")==okay[1] and r["F"] is not None]
    delta, bounds, quantiles = gate_diff(rows)
    out += [f"Missed rebounds after a veto {sum(v>0 for v in veto)}/{len(veto)} "
            f"observed F baskets, mean of positive outcomes {fmt(avg(v for v in veto if v>0))} bp. "
            f"Negative baskets {sum(v<0 for v in veto)}, mean of negative outcomes "
            f"{fmt(avg(v for v in veto if v<0))} bp. "
            f"Next-grid high-RV rate difference, veto minus admit in fractions "
            f"{fmt(delta,4)}, HAC {ci(bounds,4)}, blocks {ci(quantiles,4)}.", ""]
    return delta,bounds
