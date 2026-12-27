"""Aggregate diagnostics with the original scheduled slots throughout."""
from statistics import mean, median
from r3b.choices import NOISE
from r3b.stats import avg, interval, boot
from r3b.tables import table, fmt, ci
from .measures import BASIC, GATES, COUNTS
from .risk import gate_arrays, gate_lift, rotations, cost_pair, parity


def col(rows,key):
    return [r.get(key) for r in rows]


def valid(series):
    return [v for v in series if v is not None]


def summarize(name,series,d=2):
    xs = valid(series)
    if not xs:
        return [name,0,*["NA"]*5]
    return [name,len(xs),fmt(mean(xs),d),fmt(median(xs),d),
            fmt(100*sum(x>0 for x in xs)/len(xs),1),ci(interval(series),d),ci(boot(series),d)]


def contrasts(out,rows,fields,d=2):
    table(out,"Contrast|n|Mean|Median|Positive %|HAC 95%|Block 95%",
          [summarize(name,col(rows,key),d) for name,key in fields])


def yearly(out,rows):
    results = []
    for k in ("lift","add2","fb"):
        live = [r for r in rows if r.get(k) is not None]
        peak = max(live,key=lambda r:abs(r[k]))
        for year in range(2016,2022):
            group = [r[k] for r in live if r["year"]==year]
            rest = [r[k] for r in live if r["year"]!=year]
            results.append([k,year,len(group),fmt(avg(group)),fmt(sum(group)/len(live)),fmt(avg(rest))])
        out.extend([f"The largest absolute {k} difference occurred in {peak['year']} "
                    f"({fmt(peak[k])} bp signed). Mean excluding that single date "
                    f"{fmt(mean(r[k] for r in live if r is not peak))} bp.",""])
    table(out,"Series|Year|n|Mean|Contribution to overall mean|Leaving year out",results)


def durability(out,rows):
    out.extend(["### Common decisions before F5","",
                "One complete intersection for all seven arms. B is F1 and numerals "
                "denote the equally weighted votes. M uses its own positive screen. "
                "Lift is 12 minus B. Add2 is F minus 134. The original fb comparison "
                "uses the R3B measurable difference set.",""])
    results = []
    for k in BASIC:
        xs = valid(col(rows,k))
        series = [r[k]-r["B"] if k in r else None for r in rows]
        results.append([k,len(xs),fmt(mean(xs)),fmt(median(xs)),fmt(avg(series)),
                        ci(interval(series)),ci(boot(series))])
    table(out,"Arm|n|Mean|Median|Versus B|HAC 95% vs B|Block 95% vs B",results)
    contrasts(out,rows,[("12 − B","lift"),("F − 134","add2"),("Original F − B","fb"),
                        ("12 − F1 with daily score","daily_diff")])
    yearly(out,rows)
    out.extend(["### F2 durability","",
                "The IC comparisons use the F1 shortlist. Daily concentration uses the "
                "same risk denominator as F2. Deletion ICs use a separate reconstructed "
                "additive clock. Random denotes the mean IC over 100 removals per date.",""])
    contrasts(out, rows, [("F2 IC","F2ic"),("Daily IC","dailyic"),("F2 − daily IC","icdiff"),
                          ("Delete best half hour","half"),("Delete best day","day"),
                          ("Delete random window","random"),("Half − day IC","half_day"),
                          ("Half − random IC","half_rnd")],5)
    out.extend(["F2 slopes below are bp per full centered rank range. Each step "
                "retains the previous controls. Activity uses valid six-return window "
                "count and the share of unchanged aligned stock intervals. Extended also "
                "adds the scaled daily, gap and negative-window extremes.",""])
    contrasts(out, rows,[("F2 alone","slope_alone"),("+ M and F1","slope_mom"),
                         ("+ beta and volatility","slope_vol"),("+ extremes and activity","slope_extended")])


def events(out,rows):
    out.extend(["### Event votes and omission","",
                "Interactions use complete 12, 123, 124 and F on common dates. Noise "
                "requires all 20 replacements of the two event votes. F versus 12 "
                "exposures use the event comparison dates where both arms are observed.",""])
    contrasts(out,rows,[("123 − 12","add3"),("124 − 12","add4"),("F − 124","inc3"),
                        ("F − 123","inc4"),("F − 12","joint"),("F − 123 − 124 + 12","interaction"),
                        ("Mean noise − 12","noise_mean"),("F − mean noise","vs_noise")])
    seed_means = [mean(s) for s in zip(*valid(col(rows,"noise")))]
    out.extend([f"Across {len(seed_means)} seeds the noise-minus-12 means ranged from "
                f"{fmt(min(seed_means))} to {fmt(max(seed_means))} bp. Median "
                f"{fmt(median(seed_means))}. F beat {sum(avg(col(rows,'vs_noise'))+avg(col(rows,'noise_mean'))>x for x in seed_means)} "
                "seeds on the same dates.","",
                f"F replaced {sum(valid(col(rows,'changes')))} slots relative to 12. "
                f"Mean changes per date {fmt(avg(col(rows,'changes')))}. On changed dates "
                f"the equal-date means per added and displaced slot were {fmt(avg(col(rows,'added')))} "
                f"and {fmt(avg(col(rows,'dropped')))} bp.",""])
    data = []
    for name in ("vol","stale",*COUNTS):
        series = col(rows,"d"+name)
        data.append([name,len(valid(series)),fmt(avg(col(rows,"a"+name)),3),
                     fmt(avg(col(rows,"b"+name)),3),fmt(avg(series),3),ci(interval(series),3)])
    table(out,"Feature|n|12|F|F − 12|HAC 95%",data)
    out.extend(["Vol is trailing daily log SD in bp. Stale and flat are percentages "
                "of unchanged stock intervals in F2 days and in valid F3 or F4 events "
                "respectively. Count is valid events, age is regular steps since latest.","",
                "Base slopes include all four votes, raw momentum, beta and volatility. "
                "Extra adds the six event count, age and flat columns on the same rows.",""])
    contrasts(out,rows,[(k,k) for k in ("baseF3","extraF3","baseF4","extraF4")])
    reg = []
    for k in ("2","34"):
        fit = [r for r in rows if r.get("fit"+k)=="fit"]
        reg.append([k,len(fit),sum(r["n"+k] for r in fit),
                    *[sum(r.get("fit"+k)==s for r in rows) for s in ("short","singular")]])
    table(out,"Model family|Fit dates|Rows on fit dates|Too few rows|Singular",reg)
    ok = [r for r in rows if r]
    out.extend([f"At least eight verified non-shock trips remained on {sum(r['distinct'] for r in ok)} "
                f"of {sum(r['mask'] for r in ok)} eligible name–dates. "
                f"{sum(r['eligible_u'] for r in ok)}/{len(ok)} mature panels retained 60 names. "
                "Rebuild the same screen on these surviving names for all three arms.",""])
    contrasts(out,rows,[("Original F − 12","uold"),("Restricted F − 12","unew"),
                        ("Restricted F − original F","udiff")])


def gate(out,rows):
    out.extend(["### Simple F5 economics","",
                "Supported F picks only. Paths require every regular five-minute boundary "
                "and exit open. Next RV uses its own observed next regular dates × 10⁶.",""])
    flags,y = gate_arrays(rows)
    supports,detail = [],[]
    for g,label in ((1,"Admit"),(0,"Veto")):
        group = [r for r,h in zip(rows,flags) if g==h]
        xs = valid([r["z"]["F"] for r in group])
        lows = valid(col(group,"low"))
        rv = valid(col(group,"rv"))
        negative,positive = [v for v in xs if v<0],[v for v in xs if v>0]
        supports.append([label,len(group),len(xs),fmt(avg(xs)),len(negative),
                         fmt(100*len(negative)/len(xs),1),len(positive),len(lows),
                         fmt(min(lows,default=None)),len(rv),fmt(1e6*avg(rv)) if rv else "NA"])
        if not g:
            detail = [f"Veto hit rate {len(negative)}/{len(xs)}. Mean avoided loss "
                      f"{fmt(avg(negative))} bp. Mean missed gain {fmt(avg(positive))} bp. "
                      "Missing outcomes excluded from both counts.",""]
    table(out,"Signal|Plans|F n|Mean F|Down n|Down %|Up n|Path n|Worst grid|RV n|Mean RV",supports)
    out.extend(detail)
    observed = [g is not None and x is not None for g,x in zip(flags,y)]
    w = mean(g for g,b in zip(flags,observed) if b)
    data = []
    for label,weights in [("Ungated",[1]*len(y)),("Simple",flags),("Matched",[w]*len(y))]:
        xs = [g*v for g,v,b in zip(weights,y,observed) if b]
        lows = [g*r["low"] for g,r,b in zip(weights,rows,observed) if b and r["low"] is not None]
        data.append([label,len(xs),fmt(100*mean(g for g,b in zip(weights,observed) if b),1),
                     fmt(avg(xs)),fmt(100*sum(x<0 for x in xs)/len(xs),1),
                     len(lows),fmt(min(lows,default=None))])
    table(out,"Arm|n|Invested %|Mean|Down %|Path n|Worst grid",data)
    d = [(g-1)*v if b else None for g,v,b in zip(flags,y,observed)]
    n,mu,hac,block = gate_lift(flags,y)
    table(out,"Simple versus|n|Mean|HAC 95%|Block 95%",
          [["Ungated",len(valid(d)),fmt(avg(d)),ci(interval(d)),ci(boot(d))],
           ["Matched",n,fmt(mu),ci(hac),ci(block)]])
    shifts = rotations(flags,y)
    if shifts:
        counts,values = zip(*shifts)
        out.extend([f"Of {len(y)-1} nonzero circular shifts, {len(counts)} qualified. "
                    f"Shared observed dates ranged from {min(counts)} to {max(counts)}, "
                    f"median {median(counts)}. Actual matched lift exceeded the shifted one "
                    f"on {sum(x>0 for x in values)}/{len(values)} intersections. "
                    f"Actual minus shifted bp ranged from {fmt(min(values))} to "
                    f"{fmt(max(values))}, median {fmt(median(values))}. "
                    "Dependent intersections and sparse vetoes preclude a timing claim.",""])
    else:
        out.extend(["No calendar shift met the intersection rules.",""])


def costs(out,rows):
    out.extend(["### Adjacent target turnover","",
                "Weights in percent. Repl is the undrifted fraction of new slots. "
                "Sides = buys + sales. Cost drag is incremental to the comparator. "
                "Negative drag is a relative saving. Residual is gross less drag. "
                "Parity is the common nonnegative per-side cost in bp where residual would vanish.",""])
    amounts,spreads,uncertainty = [],[],[]
    for a,b in [("F","B"),("F","M"),("12","B"),("F","134"),("F","12")]:
        pair = a+" − "+b
        cases = cost_pair(rows,a,b)
        v = {k:avg(col(cases,k)) for k in next(r for r in cases if r)}
        n = len(valid(col(cases,"gross")))
        amounts.append([pair,n,*[fmt(100*v[k]) for k in
                                 ("buy","sell","repl","basebuy","basesell","baserepl")],
                        fmt(100*v["diff"])])
        spreads.append([pair,n,*[fmt(v[k]) for k in ("gross","drag20","net20","drag40","net40")],
                        fmt(parity(v["gross"],v["diff"]))])
        for k in ("gross","net20","net40"):
            series = col(cases,k)
            label = k.replace("net","residual")
            uncertainty.append([pair,label,ci(interval(series)),ci(boot(series))])
    table(out,"Pair|n|Buy A|Sell A|Repl A|Buy B|Sell B|Repl B|Δ sides",amounts)
    table(out,"Pair|n|Gross|Drag20|Residual20|Drag40|Residual40|Parity",spreads)
    table(out,"Pair|Series|HAC 95%|Block 95%",uncertainty)
    planned = [r for r in rows if r]
    out.extend([f"Among {len(planned)} mature plans, "
                f"{sum('costs' not in r for r in planned)} had no immediately preceding plan. "
                "Additional losses require compatible labels on both sides of the rebalance.",""])


def selection(out,series):
    out.extend(["## Coverage decomposition","",
                "The eligible mask and both F and B sets are compared by identity. "
                "Intersection reranks both policies on the same names. Rows below overlap. "
                "X is current market evidence. A common date requires two measurable F−B spreads.",""])
    pairs = list(zip(series["60"],series["58"],strict=True))
    def both(a,b):
        return a.get("fb") is not None and b.get("fb") is not None
    cuts = [("Both",both),("Same mask",lambda a,b:both(a,b) and a["same_mask"]),
            ("Different masks",lambda a,b:both(a,b) and not a["same_mask"]),
            ("Same F and B sets",lambda a,b:both(a,b) and a["same_picks"]),
            ("Different picks",lambda a,b:both(a,b) and not a["same_picks"]),
            ("60 only",lambda a,b:a.get("fb") is not None and not both(a,b)),
            ("58 only",lambda a,b:b.get("fb") is not None and not both(a,b))]
    result = []
    for label,test in cuts:
        sub = [(a,b) for a,b in pairs if test(a,b)]
        result.append([label,len(sub),*[fmt(avg(r[i].get("fb") for r in sub)) for i in (0,1)],
                       fmt(avg(a.get("intersection") for a,b in sub))])
    table(out,"Measurable group|Dates|60|58|Rerank common names",result)
    delta = [b["fb"]-a["fb"] if both(a,b) else None for a,b in pairs]
    table(out,"Matched change|n|Mean|Median|Positive %|HAC 95%|Block 95%",
          [summarize("58 − 60 on common dates",delta)])
    subsets = [("60",0,lambda a,b:True),("58",1,lambda a,b:True),
               ("58 common",1,both),("58 extra",1,lambda a,b:not both(a,b))]
    data = []
    for label,k,test in subsets:
        group = [p[k] for p in pairs if test(*p) and p[k].get("fb") is not None]
        def cell(s):
            return f"{len(s)} / {fmt(avg(s))}"
        data.append([label,cell(col(group,"fb")),
                     cell([r["fb"] for r in group if r["gate"]!="MISSING_CURRENT_MARKET"]),
                     cell([r["fb"] for r in group if r["gate"]=="MISSING_CURRENT_MARKET"]),
                     cell([r["fb"] for r in group if r["gate"] in GATES])])
    table(out,"Dates / mean bp|All|X|X missing|Simple supported",data)
    yearly_rows = []
    denom = len(valid(col(series["58"],"fb")))
    for year in range(2016,2022):
        vals = [[b["fb"] for a,b in pairs if b.get("fb") is not None and b["year"]==year
                 and both(a,b)==flag] for flag in (True,False)]
        yearly_rows.append([year,*[v for group in vals for v in
                                   (len(group),fmt(avg(group)),fmt(sum(group)/denom))]])
    table(out,"58 year|Common n|Mean|Contribution|Extra n|Mean|Contribution",yearly_rows)


def render(series, totals):
    out = ["# R3C · Aggregate exploratory evidence","",
           "[Frozen plan](PROTOCOL.md) · [Interpretation](../Fortitude-R3C.md)","",
           "All choice outcomes and contrasts use five-session as-stored simple bp. "
           "ICs are unitless. Each measurable signal has equal weight. Intervals use "
           "four-lag cohort HAC and 2,000 paired moving-block draws of 20 live steps, "
           "seed 17. NA indicates unavailable. Sparse veto samples limit inference.","",
           "### Reconciliation across the full development history",""]
    table(out,"Score rows|F3|F4|Same day|Days with interval overlap|Overlapping intervals|F4 verified no F3|F4 unresolved F3",
          [[totals.get(k,0) for k in ("checked","shocks","trips","both","overlap","intervals","non","unknown")]])
    selection(out,series)
    for q,rows in series.items():
        out.extend([f"## {q}/60",""])
        durability(out,rows)
        events(out,rows)
        gate(out,rows)
        costs(out,rows)
    return "\n".join(out).strip()
