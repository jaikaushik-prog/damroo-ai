"""Post-decision matched opportunities, separate from any stateful ledger."""
from decimal import Decimal
from statistics import fmean

from c1b.custody import require
from c1b.observe import FIRST
from fortitude.c3c.choices import admitted
from fortitude.c3c.engine import dec
from r2.clock import DAYS
from r3b.archive import Archive
from r3b.study import basket, comparison

FEE = Decimal(".002")
ARMS = ("F","B","M","U","O3","O4")


def endpoint(panel,i,names):
    """Return bp per ten slots at the designated close, on complete paths only."""
    raw = limited = net = Decimal(0)
    for j in names:
        s = panel[j]
        x = dec(s.quote(i+1,FIRST)[0])
        z = dec(s.quote(i+6,FIRST)[0])
        if not x or not z or any(i<k<=i+6 for k in s.resets):
            return None
        raw += (z/x-1)/10
        if x <= dec(s.close[i])*Decimal("1.02"):
            limited += (z/x-1)/10
            net += (z*(1-FEE)/(x*(1+FEE))-1)/10
    return [float(x*10000) for x in (raw,limited,net)]


def opportunities(baseline,panel,frames,policies):
    labels = Archive().read("labels")
    out = {q:[] for q in policies}
    for frame,lab in zip(frames,labels,strict=True):
        i = frame["i"]
        if i+6>=len(DAYS):
            require(lab is None)
            continue
        for q,plans in policies.items():
            if i not in plans:
                out[q].append({})
                continue
            picks = plans[i]
            y = {j:b for j,b,*_ in lab["rows"]}
            row = dict(i=i,gate=frame["gate"])
            for k in ARMS:
                row[k] = dict(open=basket(picks[k],y),close=endpoint(panel,i,picks[k]))
            for k in ("B","M","O3"):
                row["vs"+k] = comparison(picks["F"],picks[k],y)["slots"]
            row["delta"] = len(set(picks["F"])-set(picks["O3"]))
            if i in policies["60"] and i in policies["58"]:
                a,b = (policies[t][i]["O3"] for t in ("60","58"))
                row["changed"] = len(set(a)-set(b))
                row["same_order"] = a==b
                x,z = (frame["policies"][t]["mask"] for t in ("60","58"))
                row["same_mask"] = x==z
            out[q].append(row)
    for q,rows in out.items():
        require(len(rows)==266)
        for arm in ARMS:
            ref = next(r for r in baseline["endpoints"] if r[:2]==[int(q),arm])
            eligible = [r for r in rows if r and admitted(arm,r["gate"])]
            xs = [r[arm]["close"][2]/10000 for r in eligible if r[arm]["close"] is not None]
            require([len(eligible),len(xs)]==ref[2:4] and abs(fmean(xs)-ref[-1])<5.1e-10)
        fb = [r["vsB"] for r in rows if r.get("vsB") is not None]
        require(len(fb)==(110 if q=="60" else 255))
        require(abs(fmean(fb)-(-13.399 if q=="60" else 6.697))<0.00051)
    return out
