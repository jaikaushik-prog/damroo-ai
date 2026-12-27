"""Date-level estimands. Missing dates always consume a scheduled position."""

from math import fsum
from statistics import mean

from c1b.custody import require
from r2.clock import DAYS
from r3b.choices import NOISE
from r3b.panels import pct
from r3b.stats import avg, ols, spearman, MATURE
from r3b.study import basket, comparison

BASIC = "M B 12 13 14 F 134".split()
EVENTS = "12 123 124 F".split()
UNIQUE = "u12 uF uNew".split()
COUNTS = "count3 age3 flat3 count4 age4 flat4".split()
FACTORS = "F1 F2 F3 F4".split()
COST = "M B 12 F 134".split()
GATES = ("ADMIT","DISCRETIONARY_BLOCK")


def complete(values, keys):
    return all(values.get(k) is not None for k in keys)


def turnover(previous, returns, target):
    """Return bought, sold and simple replacement fractions of reference assets."""
    if previous is None or any(returns.get(j) is None for j in previous):
        return None
    stocks = {j:(1+returns[j]/10000)/10 for j in previous}
    wealth = (10-len(previous))/10 + fsum(stocks.values())
    if wealth<=0:
        return None
    deltas = [(0.1 if j in target else 0)-stocks.get(j,0)/wealth
              for j in set(previous)|set(target)]
    return (fsum(max(v,0) for v in deltas), fsum(max(-v,0) for v in deltas),
            len(set(target)-set(previous))/10)


def nested(cols, ids, y, models):
    keys = models[-1]
    ranks = {k:pct({j:cols[k][j] for j in ids if cols[k][j] is not None}) for k in keys}
    names = [j for j in ids if y[j] is not None and all(j in ranks[k] for k in keys)]
    fits = []
    for spec in models:
        b, status = ols([[ranks[k][j]-0.5 for j in names] for k in spec],[y[j] for j in names])
        if b is None:
            return {}, status, len(names)
        fits.append(dict(zip(spec,b)))
    return fits, "fit", len(names)


def controls(row, cols, ids, y):
    m = ["F2","M","F1"]
    v = m+["beta","vol"]
    a = v+["daily","gap","loss","windows","stale"]
    fits, status, n = nested(cols,ids,y,[["F2"],m,v,a])
    row.update(fit2=status,n2=n)
    if fits:
        for k,b in zip(("alone","mom","vol","extended"),fits):
            row["slope_"+k] = b["F2"]
    spec = [*FACTORS,"M","beta","vol"]
    fits, status, n = nested(cols,ids,y,[spec, spec+COUNTS])
    row.update(fit34=status,n34=n)
    if fits:
        for k in ("F3","F4"):
            row["base"+k],row["extra"+k] = [b[k] for b in fits]


def durability(row, cols, more, ids, y):
    ok = [j for j in ids if y[j] is not None]
    if len(ok)<10 or 5*len(ok)<4*len(ids):
        return
    target = [y[j] for j in ok]
    for k in ("F2","daily"):
        row[k+"ic"] = spearman([cols[k][j] for j in ok],target)
    if complete(row,["F2ic","dailyic"]):
        row["icdiff"] = row["F2ic"]-row["dailyic"]
    clean = [j for j in ok if more[j]["remove"] is not None]
    row["clean"] = len(clean)
    if len(clean)<10 or 5*len(clean)<4*len(ids):
        return
    target = [y[j] for j in clean]
    ics = [spearman(col,target) for col in zip(*(more[j]["remove"] for j in clean),strict=True)]
    if None not in ics and len(ics)==102:
        h,d,*random = ics
        row.update(half=h,day=d,random=mean(random),half_day=h-d,half_rnd=h-mean(random))


def exposures(row, cols, picks):
    for key in ("vol","stale",*COUNTS):
        scale = 10000 if key=="vol" else 100 if key.startswith("flat") or key=="stale" else 1
        if all(cols[key][j] is not None for k in ("12","F") for j in picks[k]):
            a,b = [scale*mean(cols[key][j] for j in picks[k]) for k in ("12","F")]
            row["a"+key],row["b"+key],row["d"+key] = a,b,b-a


def single(item, policy, y, more, before, low, rv):
    ids, picks, cols = policy["ids"],policy["picks"],item["cols"]
    result = {k:basket(a,y) for k,a in picks.items()}
    row = dict(i=item["i"],year=DAYS[item["i"]].year,gate=item["gate"],rv=rv,
               low=low,mask=len(ids),distinct=policy["distinct"],pos=policy["positive"],
               z=result,picks=picks,eligible_u="uF" in picks)
    row["fb"] = comparison(picks["F"],picks["B"],y)["per_k"]
    if complete(result,BASIC):
        row.update({k:result[k] for k in BASIC})
        row["lift"] = result["12"]-result["B"]
        row["add2"] = result["F"]-result["134"]
    if complete(result,("D","12")):
        row["daily_diff"] = result["12"]-result["D"]
    if complete(result,EVENTS):
        a,b,c,d = (result[k] for k in EVENTS)
        row.update(joint=d-a,interaction=d-b-c+a,inc3=d-c,inc4=d-b,add3=b-a,add4=c-a)
        diff = comparison(picks["F"],picks["12"],y)
        row["changes"] = diff["j"]
        row["added"] = avg(diff["added"])
        row["dropped"] = avg(diff["displaced"])
        exposures(row,cols,picks)
        if complete(result,NOISE):
            row["noise"] = [result[k]-a for k in NOISE]
            row["noise_mean"] = mean(row["noise"])
            row["vs_noise"] = d-a-row["noise_mean"]
    if complete(result,UNIQUE):
        a,b,c = [result[k] for k in UNIQUE]
        row.update(uold=b-a,unew=c-a,udiff=c-b)
    if before is not None:
        previous, prior_y = before
        row["costs"] = {k:turnover(previous[k],prior_y,picks[k]) for k in COST}
    controls(row,cols,ids,y)
    durability(row,cols,more,policy["short"],y)
    return row


def evaluate(plans, extras, labels, adverse):
    out = {"60":[],"58":[]}
    prev = dict.fromkeys(out)
    for f,more,lab,paths in zip(plans,extras,labels,adverse,strict=True):
        if lab is None:
            require(f["i"]+6>=len(DAYS))
            continue
        y = {j:v for j,v,*_ in lab["rows"]}
        for q in out:
            p = f["policies"].get(q)
            if p is None:
                out[q].append({})
                prev[q] = None
                continue
            row = single(f,p,y,more,prev[q],paths[q],lab["next_rv"])
            if "common" in f:
                row["intersection"] = comparison(f["common"]["F"],f["common"]["B"],y)["per_k"]
                row["same_mask"],row["same_picks"] = f["same_mask"],f["same_picks"]
            out[q].append(row)
            prev[q] = (p["picks"],y)
    require(all(len(v)==len(MATURE) for v in out.values()))
    for q,n,val in [("60",110,-13.399),("58",255,6.697)]:
        fb = [r["fb"] for r in out[q] if r.get("fb") is not None]
        require(len(fb)==n and abs(mean(fb)-val)<0.00051)
    return out
