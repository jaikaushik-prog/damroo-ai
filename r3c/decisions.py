"""Formation accepts archived panels and reconstructed historical inputs only."""
from c1b.custody import require
from r3b.choices import NOISE, REG_INDEX, Placebo, midranks, pick, shortlist
from r3b.stats import MATURE


def local(ids, *values):
    return pick(ids, [midranks({j:v[j] for j in ids}) for v in values])


def arms(cols, mask):
    short = shortlist({j:[cols["F1"][j]] for j in mask}, 0)
    return short, {"B":short[:10],
                   **{k:local(short, *(cols["F"+n] for n in k))
                      for k in ("12","13","14","123","124","1234","134")}}


def features(f, more):
    rows = {}
    for j, n, raw, a, b, c, d, beta, vol in f["stocks"]:
        ex = more[j]
        rows[j] = dict(M=raw,F1=a,F2=b,F3=c,F4=d,beta=beta,vol=vol,
                       **{key:ex[key] for key in ("daily","gap","loss","windows","stale","unique")})
        for k,key in ((3,"three"),(4,"four")):
            for item,v in zip(("count","age","flat"),ex[key],strict=True):
                rows[j][item+str(k)] = v
    return {key:{j:x[key] for j,x in rows.items()} for key in next(iter(rows.values()),{})}


def freeze(frames, extras):
    """Keep archived portfolios unchanged and preselect every diagnostic arm."""
    noise = Placebo()
    decisions = []
    for f, more in zip(frames,extras,strict=True):
        i = f["i"]
        cols = features(f,more)
        item = dict(i=i, cols=cols, gate=f["gate"], policies={})
        for q,p in f["policies"].items():
            ids = p["mask"]
            short, choices = arms(cols,ids)
            require(short == p["short"] and len(ids)>=60)
            choices["F"] = choices.pop("1234")
            require(all(v == p["picks"][k] for k,v in choices.items() if k not in ("13","14")))
            picks = {**choices, **{k:p["picks"][k] for k in ("M","B","12","F","123","124","134")}}
            picks["D"] = local(short, cols["F1"],cols["daily"])
            for seed in NOISE:
                fake = [{j:noise.value(seed,j,k,REG_INDEX[i]) for j in short} for k in range(2)]
                picks[seed] = local(short,cols["F1"],cols["F2"],*fake)
            unique = [j for j in ids if cols["unique"][j] is not None]
            if len(unique)>=60:
                screen, base = arms(cols,unique)
                picks.update(u12=base["12"],uF=base["1234"],
                             uNew=local(screen,cols["F1"],cols["F2"],cols["F3"],cols["unique"]))
            item["policies"][q] = dict(ids=ids, short=short, picks=picks,
                                       distinct=len(unique), positive=len(p["short"]))
        if len(item["policies"])==2:
            x,y = [item["policies"][q] for q in ("60","58")]
            common = sorted(set(x["ids"]) & set(y["ids"]))
            if len(common)>=60:
                _, both = arms(cols,common)
                # Same score columns, so a common population implies the same votes.
                item["common"] = dict(B=both["B"],F=both["1234"])
            item["same_mask"] = x["ids"]==y["ids"]
            item["same_picks"] = all(set(x["picks"][k])==set(y["picks"][k]) for k in ("F","B"))
        decisions.append(item)
    require(tuple(v["i"] for v in decisions[:-1])==MATURE)
    return decisions
