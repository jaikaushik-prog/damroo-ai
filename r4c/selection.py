"""Separate retrospective endpoint measurements. No fills are inferred from labels."""
from decimal import Decimal
from math import fsum

from c1b.custody import require
from c1b.observe import FIRST
from fortitude.c3c.engine import dec
from r2.clock import DAYS
from r3b.study import comparison
from .ledger import CLOCKS, FEES

ARMS = ("WG", "F", "B", "M")


def endpoint(panel, i, picks, slot):
    raw = limited = Decimal(0)
    ratios = []
    for j in picks:
        s = panel[j]
        x = dec(s.quote(i+1, slot)[0])
        z = dec(s.quote(i+6, slot)[0])
        if not x or not z or any(i < r <= i+6 for r in s.resets):
            return None
        raw += z/x-1
        if x <= dec(s.close[i])*Decimal("1.02"):
            limited += z/x-1
            ratios.append(z/x)
    net = [sum((v*(10000-fee)/(10000+fee)-1 for v in ratios), Decimal(0))
           for fee in FEES]
    return [float(v*1000) for v in (raw, limited, *net)]


def changes(picks, y):
    w, f = picks["WG"], picks["F"]
    require(len(w) == len(f))
    result = {}
    for arm in ARMS[1:]:
        b = picks[arm]
        x = comparison(w, b, y)
        result[arm] = [x["j"], x["m"], x["lost_add"], x["lost_drop"], x["slots"]]
        if x["slots"] is not None:
            d = fsum([y[j] for j in set(w)-set(b)] + [-y[j] for j in set(b)-set(w)])
            require(abs(x["slots"] - d/10) < 1e-8)
    return dict(k=len(w), same=w == f, changed=result)


def choices(panel, frames, policies, labels):
    out = {q: [] for q in policies}
    for (i, frame), lab in zip(frames.items(), labels, strict=True):
        if i+6 >= len(DAYS):
            require(lab is None)
            continue
        y = {j: value for j, value, *_ in lab["rows"]}
        for q, plans in policies.items():
            row = {}
            if i in plans:
                picks = plans[i]
                row = changes(picks, y)
                row["admit"] = frame["gate"] == "ADMIT"
                if row["admit"]:
                    for k, when in enumerate(CLOCKS):
                        row[when] = {a: endpoint(panel, i, picks[a], FIRST+k) for a in ARMS}
            out[q].append(row)
    require(all(len(rows) == 266 for rows in out.values()))
    return out
