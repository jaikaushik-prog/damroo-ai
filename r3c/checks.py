"""Verify aggregate replay relationships independently of the reporting code."""
from math import fsum, isclose
from statistics import mean

from c1b.custody import require
from r3b.study import basket
from .measures import turnover
from .replay import archive, read


def validate(frames, labels, paths, rule):
    checks = grid = 0
    differences, joint, gate = [], [], []
    last = None
    for f, lab, g in zip(frames,labels,paths,strict=True):
        p = f["policies"].get(rule)
        if lab is None or p is None:
            last = None
            continue
        picks = p["picks"]
        y = {j:v for j,v,*_ in lab["rows"]}
        lows = {j:data[-1] for j,*data in lab["rows"]}
        h = {k:basket(picks[k],y) for k in ("B","F","12","123","124")}
        if g[rule] is not None:
            require(-10000<=g[rule]<=min(0,h["F"])+1e-7)
            require(g[rule]>=basket(picks["F"],lows)-1e-7)
            grid += 1
        if h["F"] is not None and h["B"] is not None:
            differences.append(h["F"]-h["B"])
        if all(h[k] is not None for k in ("F","12","123","124")):
            joint.append(h["F"]-h["12"])
        if f["gate"] in ("ADMIT","DISCRETIONARY_BLOCK") and h["F"] is not None:
            gate.append(-h["F"] if f["gate"]=="DISCRETIONARY_BLOCK" else 0)
        if last:
            previous, old = last
            for k in ("M","F","B","134","12"):
                if any(old[j] is None for j in previous[k]):
                    continue
                require(len(previous[k])==len(picks[k])==10)
                buy,sell,_ = turnover(previous[k],old,picks[k])
                require(isclose(buy,sell,abs_tol=1e-10) and 0<=buy<=1.00001)
                # Turnover is one minus retained capital for two fully invested arms.
                capital = 100000+fsum(old[j] for j in previous[k])
                common = set(picks[k]) & set(previous[k])
                retained = fsum(min(.1,(10000+old[j])/capital) for j in common)
                require(abs(buy-(1-retained))<1e-10)
                checks += 1
        last = (picks,y)
    return checks,grid,mean(differences),mean(joint),mean(gate)


def check():
    a,frames = archive()
    _,stats,adverse = read(a)
    require(stats["both"]+stats["unknown"]+stats["non"]==stats["trips"])
    require(stats["intervals"]==1146 and stats["both"]==253 and stats["non"]==139)
    labels = a.read("labels")
    for q in ("60","58"):
        count,n,d,j,g = validate(frames,labels,adverse,q)
        print(f"{q} verified {count} adjacent weights and {n} grid bounds. "
              f"F-B {d:.5f}, F-12 {j:.5f}, simple minus ungated {g:.5f} bp")


if __name__ == "__main__":
    try:
        check()
    except Exception as err:
        raise SystemExit(f"R3C checks stopped ({type(err).__name__})") from None
