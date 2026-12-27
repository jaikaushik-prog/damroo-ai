"""Audit frozen comparisons against independent exact ranks and portfolio sums."""
from math import ceil, fsum, isclose

from c1b.custody import require
from fortitude.decisions import ranks
from r2.clock import DAYS
from .archive import Archive
from .choices import RULES
from .factors import DATES
from .study import comparison


def check(frames, labels):
    require(tuple(f["i"] for f in frames) == DATES)
    panels = complete = missing = 0
    for f, lab in zip(frames, labels, strict=True):
        require((lab is None) == (f["i"] + 6 >= len(DAYS)))
        if lab is not None:
            y = {j: z for j,z,*_ in lab["rows"]}
            require(set(y) == {j for p in f["policies"].values() for j in p["mask"]})
        for rule in RULES:
            scores = {j: col for j,n,*col in f["stocks"] if n>=int(rule)}
            require((rule in f["policies"]) == (len(scores)>=60))
            if len(scores) < 60:
                continue
            p = f["policies"][rule]
            require(sorted(scores) == p["mask"])
            picks = p["picks"]
            for col, key, arm in [(0,"raw_short","M"),(1,"short","B")]:
                order = sorted(scores, key=lambda j: (-scores[j][col],j))
                top = [j for j in order[:ceil(3*len(scores)/10)] if scores[j][col]>0]
                require(p[key] == top and picks[arm] == top[:10])
            local = [ranks({j:scores[j][k] for j in p["short"]}) for k in (1,2,3,4)]
            order = sorted(p["short"],key=lambda j: (-sum(s[j] for s in local),j))
            require(order[:10]==picks["F"])
            panels += 1
            for a,b in [("F","B"),("F","M"),("B","M")]:
                left, right = set(picks[a]),set(picks[b])
                delta = p[(a+b).lower()]
                require(set(delta["added"]) == left-right and
                        set(delta["displaced"]) == right-left and
                        set(delta["shared"]) == left&right)
                if lab is None:
                    continue
                result = comparison(picks[a],picks[b],y)
                if any(y[j] is None for j in left ^ right):
                    require(result["slots"] is None)
                    missing += 1
                elif all(y[j] is not None for j in left | right):
                    independent = (fsum(y[j] for j in left)-fsum(y[j] for j in right))/10
                    require(isclose(result["slots"],independent,abs_tol=1e-9))
                    complete += 1
    return panels,complete,missing


if __name__ == "__main__":
    try:
        data = Archive()
        a,b,c = check(data.read("decisions")["frames"],data.read("labels"))
        print(f"Verified {a} panels, {b} full-union comparisons and {c} missing differences")
    except Exception as error:
        raise SystemExit(f"R3B archive check failed ({type(error).__name__})") from None
