"""Matched opportunities and unaltered policy comparisons on the original grid."""
from math import fsum
from statistics import mean, median

from c1b.custody import require
from fortitude.c3c.report import CALENDAR
from r2.clock import DAYS
from .accounting import fmt,pct,ci,table,month_pnl,split
from .inference import observed,avg,mean_ci


def join(rows,k):
    result = {t:[] for t in ("all","admit","open","close","limit","fee")}
    for r in rows:
        admitted = r.get("gate")=="ADMIT"
        result["all"].append(r.get("vs"+k))
        result["admit"].append(r.get("vs"+k) if admitted else None)
        spread = [None]*4
        if admitted:
            a,b = r["F"],r[k]
            if all(x[t] is not None for x in (a,b) for t in ("open","close")):
                spread = [a["open"]-b["open"],*[x-y for x,y in zip(a["close"],b["close"])]]
        for t,x in zip(("open","close","limit","fee"),spread):
            result[t].append(x)
    return result


def bridge(out,data):
    rows,changes = [],[]
    for q,series in data["opportunities"].items():
        for key in ("B","M","O3"):
            v = join(series,key)
            n = lambda s: len(observed(v[s]))
            mu = lambda s: avg(v[s])
            rows.append([q,"F−"+key,n("all"),fmt(mu("all")),n("admit"),fmt(mu("admit")),
                         n("open"),*[fmt(mu(s)) for s in ("open","close","limit","fee")],
                         ci(mean_ci(v["fee"],4))])
            changes.append([q,"F−"+key,*[fmt(mu(a)-mu(b)) for a,b in (
                ("close","open"),("limit","close"),("fee","limit"))]])
    table(out,"Paired choice comparison","Rule|Pair|All n|Open|Admit n|Open|Matched n|Open|Close|Limit|Both fees|HAC 95%",rows,
          "Five-session bp per ten equal slots. First two samples use R3B shared-name cancellation "
          "before and after conditioning on a simple admit. The last four estimates use one fixed set "
          "of admitted dates with both entire baskets measurable at both clocks. Close uses 09:20 IST, "
          "limit leaves rejected slots in cash and both fees uses 20 bp each side. The last interval "
          "uses four lags over 266 scheduled positions. These comparisons ignore sizing, stops, funding, netting and halts.")
    table(out,"Matched spread changes in bp","Rule|Pair|Open to close|Apply limit|Apply fees",changes,
          "These are adjacent differences within the last four columns only. A positive value helps F. "
          "They cannot be added to daily or terminal portfolio returns.")


def partition(a,b):
    if not a and not b:
        return "Neither"
    if not a:
        return "58 extra"
    if not b:
        return "60 extra"
    if a["changed"]:
        return "Changed names"
    return "Same names" if a["same_order"] else "Only order changed"


def worst(group):
    if not group:
        return ["NA"]*4
    s = sum(group)
    peak = max(group,key=abs)
    return [fmt(mean(group)),fmt(median(group)),fmt(peak),
            fmt((s-peak)/(len(group)-1)) if len(group)>1 else "NA"]


def omission(out,data):
    a,b = [data["opportunities"][q] for q in ("60","58")]
    sets = list(zip(a,b,strict=True))
    require(all(x["gate"]==y["gate"] for x,y in sets if x and y))
    groups = [("All common",lambda x,y:bool(x and y)),
              ("Identical mask",lambda x,y:bool(x and y and x["same_mask"])),
              ("Changed mask",lambda x,y:bool(x and y and not x["same_mask"])),
              *[(s,lambda x,y,s=s:partition(x,y)==s) for s in
                ("Same names","Only order changed","Changed names","60 extra","58 extra")]]
    rows = []
    for name,cut in groups:
        sel = [(x,y) for x,y in sets if cut(x,y)]
        eligible = [(x,y) for x,y in sel if (x or y)["gate"]=="ADMIT"]
        moved = [x["changed"] for x,y in eligible if x and y]
        rows.append([name,len(sel),len(eligible),sum(moved) if moved else "—"])
    table(out,"O3 populations","Group|Mature panels|Simple admits|Replaced slots on admits",rows,
          "O3 removes F3 and ranks F1, F2 and F4. Mask rows and selection rows each partition the common dates. "
          "Replacements count names in one ten-slot set absent in the other. Order can affect funding.")
    supports = []
    for name,cut in [groups[0],*groups[3:]]:
        admitted = [p for p in sets if cut(*p) and (p[0] or p[1])["gate"]=="ADMIT"]
        pairs = [p for p in admitted if all(not r or r["O3"]["close"] is not None for r in p)]
        for j,q in enumerate(("60","58")):
            valid = [p[j] for p in pairs if p[j]]
            if not valid:
                continue
            v = [r["O3"]["close"][2] for r in valid]
            supports.append([name,q,len(v),*worst(v)])
    table(out,"O3 equal-slot endpoint influence","Admits|Rule|Paired n|Mean bp|Median|Largest signed magnitude|Mean excluding it",supports,
          "Net 09:20 endpoints before portfolio overrides. Common dates require both policies. Extra dates use their own available outcomes.")
    groups2 = ["Same names","Only order changed","Changed names","60 extra","58 extra"]
    booked,diag = [],[]
    for label,mode in (("P","primary"),("D","diagnostic")):
        for k,q in enumerate(("60","58")):
            book = data[mode][q]["O3"]
            by = book["cohorts"]
            total = 0
            for g in groups2:
                sample = [p[k] for p in sets if partition(*p)==g and p[k] and p[k]["gate"]=="ADMIT"]
                if not sample:
                    continue
                keys = [str(r["i"]) for r in sample]
                pnl = [by[j] for j in keys if j in by]
                late = sum(book["halt"] is not None and DAYS[int(j)]>=CALENDAR[book["halt"]] for j in keys)
                booked.append([label,q,g,len(keys),late,len(pnl),fmt(fsum(pnl))])
                total += fsum(pnl)
            require(abs(total-(book["nav"][-1]-100))<1e-8)
            for what,values in (("Month",month_pnl(book)),("Cohort",by)):
                vals = list(values.values())
                peaks = sorted(vals,key=abs,reverse=True)
                diag.append([label,q,what,len(vals),fmt(fsum(vals)),fmt(max(vals)),fmt(min(vals)),
                             fmt(fsum(peaks[1:])),fmt(fsum(peaks[3:]))])
    table(out,"O3 realized net by selection group","Mode|Rule|Group|Admits|Halted|Invested|Net NAV",booked,
          "Halted includes decisions on or after the trigger. Investment is purchase or roll. Pooled realized sale "
          "P&L is assigned to the last scheduled cohort. A carried position can import basis from another group.")
    table(out,"O3 concentration","Mode|Rule|Unit|n|Net|Best|Worst|Ex largest absolute|Ex top 3 absolute",diag,
          "Arithmetic influence on the fixed path. Removing contributions leaves later orders and halts unchanged.")
    phase = []
    for x,y in (("60","58"),):
        for tag,r in zip(("Through first","Between","After both"),
                         split(data["primary"][x]["O3"],data["primary"][y]["O3"])):
            phase.append([tag,*r])
    table(out,"O3 halt timing","Phase|Days|ΔNAV 60|ΔNAV 58|Gap|Exp 60 %|Exp 58 %",phase,
          "Same calendar. An unhalted book runs through the last observation.")


def concentrations(out,data):
    rows = []
    for q in ("60","58"):
        for k in ("F","O3"):
            book = data["primary"][q][k]
            series = month_pnl(book)
            lows = sorted(series.items(),key=lambda item:item[1])[:3]
            highs = sorted(series.items(),key=lambda item:-item[1])[:3]
            def display(pairs,sign):
                return ", ".join(t+" ("+fmt(v)+")" for t,v in pairs if v*sign>0) or "—"
            rows.append([q,k,display(lows,-1),display(highs,1)])
    table(out,"Extreme calendar months","Rule|Arm|Loss months (NAV)|Gain months (NAV)",rows,
          "Up to three of each sign. Month-end changes in initial NAV units are additive. Monthly percentage returns compound.")
