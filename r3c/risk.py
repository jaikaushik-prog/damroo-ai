"""Fixed-calendar gate and target-weight comparisons. No execution state."""
from math import fsum
from statistics import mean

from r3b.stats import blocks, hac, limits
from .measures import GATES, complete


def gate_arrays(rows):
    flags = [int(r.get("gate")==GATES[0]) if r.get("gate") in GATES else None for r in rows]
    y = [r.get("z",{}).get("F") for r in rows]
    return flags,y


def matched(pairs):
    # Gate - same average exposure held continuously.
    if not pairs:
        return None
    return (fsum(g*x for g,x in pairs)/len(pairs)
            -fsum(g for g,x in pairs)*fsum(x for g,x in pairs)/len(pairs)**2)


def gate_lift(flags, values):
    paired = [(g,v) if g is not None and v is not None else None
              for g,v in zip(flags,values,strict=True)]
    cases = [x for x in paired if x is not None]
    if not cases:
        return (0,None,None,None)
    n = len(cases)
    mu,ret = map(mean,zip(*cases))
    est = matched(cases)
    if n<20:
        return n,est,None,None
    # Influence of E[GY] - E[G]E[Y], retaining the missing slots.
    scores = [(v[0]-mu)*(v[1]-ret)-est if v else None for v in paired]
    se = hac(scores)
    sims = [matched([paired[j] for j in ids if paired[j] is not None]) for ids in blocks()]
    return n,est,(est-1.96*se,est+1.96*se),limits(sims)


def rotations(flags, values):
    """Rotate every original cohort slot including nulls, compare on intersections."""
    result = []
    for k in range(1,len(flags)):
        shifted = flags[-k:]+flags[:-k]
        common = [(a,b,v) for a,b,v in zip(flags,shifted,values,strict=True)
                  if None not in (a,b,v)]
        if len(common)<20 or any(len({x[i] for x in common})<2 for i in (0,1)):
            continue
        a = matched([(x,v) for x,_,v in common])
        b = matched([(x,v) for _,x,v in common])
        result.append((len(common),a-b))
    return result


def cost_pair(rows,left,right):
    result = []
    for r in rows:
        keys = (left,right)
        if not complete(r.get("costs",{}),keys) or not complete(r.get("z",{}),keys):
            result.append({})
            continue
        buy,sell,repl = r["costs"][left]
        b,s,k = r["costs"][right]
        gap = buy+sell-b-s
        gross = r["z"][left]-r["z"][right]
        result.append(dict(buy=buy,sell=sell,repl=repl,basebuy=b,basesell=s,baserepl=k,
                           gross=gross,diff=gap,drag20=20*gap,drag40=40*gap,
                           net20=gross-20*gap,net40=gross-40*gap))
    return result


def parity(gross, gap):
    """Nonnegative per-side bp equating the two mean hypothetical outcomes."""
    if gap is None or gross is None or gap==0:
        return None
    x = gross/gap
    return x if x>=0 else None
