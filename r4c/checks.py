"""Independent development trace checks without raw prices or a second simulation."""
from fractions import Fraction
from math import fsum, prod
from statistics import fmean
import json

from c1b.custody import require
from fortitude.c3c.__main__ import REVIEWED
from fortitude.c3c.report import CALENDAR, MONTHS
from r2.clock import DAYS
from .formation import freeze
from .ledger import GRID
from .replay import read, stop


def rational(scores, short, weights):
    """Count lower and tied observations directly. Singleton ranks all equal."""
    def score(j):
        ranks = []
        for k in range(1, 5):
            v = scores[j][k]
            lower = sum(scores[p][k] < v for p in short)
            tied = sum(scores[p][k] == v for p in short)
            ranks.append(Fraction(2*lower + tied - 1, 2))
        return -sum(r*w for r, w in zip(ranks, weights, strict=True))/sum(weights), j
    return tuple(sorted(short, key=score)[:10])


def verify():
    frames, plans, original, union = freeze()
    data = read()
    baseline = json.loads(REVIEWED.read_text(encoding="ascii"))
    require(len(CALENDAR) == 1338 and len(MONTHS) == 65 and len(frames) == 267)
    audit = data["audit"]
    require(audit["original"] == sum(map(len, original)) and audit["union"] == sum(map(len, union)))
    panels = books = orders = monthly = 0
    for q in ("60", "58"):
        for i, picks in plans[q].items():
            scores = {j: v for j, n, *v in frames[i]["stocks"] if n >= int(q)}
            short = frames[i]["policies"][q]["short"]
            require(rational(scores, short, (1, 1, 1, 1)) == picks["F"])
            require(rational(scores, short, (2, 2, 1, 1)) == picks["WG"])
            if i+6 < len(DAYS):
                require(all(i in union[j] for ids in picks.values() for j in ids))
            panels += 1
        cohort = data["rows"][q]
        cov = baseline["audit"]["coverage"][q]
        live = [r for r in cohort if r]
        admit = [r for r in live if r["admit"]]
        require(len(cohort) == 266 and len(live) == cov["in_bounds"])
        require(len(admit) == cov["gates"]["ADMIT"])
        for arm in ("F", "B"):
            ref = next(v for v in baseline["endpoints"] if v[:2] == [int(q), arm])
            net = [r["09:20"][arm][2] for r in admit if r["09:20"][arm] is not None]
            require(len(net) == ref[3] and abs(fmean(net)/10000-ref[-1]) < 5.1e-10)
        for (_, fee, slip), series in zip(GRID, data["runs"][q], strict=True):
            for d in series.values():
                m = d["m"]
                n = d["orders"]
                require(n == d["exact"] + sum(m[k] for k in (
                    "buys", "trim", "over_limit", "unfunded", "missing_entry", "no_slot", "forced_cancel")))
                require(m["sells"] == sum(m[k] for k in ("trim", "scheduled", "stop", "halt_sale")))
                notional = m["turnover"]*100
                expected_fee = (notional - slip/10000*d["gross"])*fee/10000
                require(abs(expected_fee-m["fees"]) < 1e-8)
                require(abs(notional*slip/10000-m["slippage"]) < 1e-8)
                require(abs(fsum((100, d["gross"], -m["fees"], -m["slippage"]))-d["nav"][-1]) < 1e-8)
                require(len(d["months"]) == len(MONTHS))
                if None not in d["months"]:
                    require(abs(prod(1+x for x in d["months"])*100-d["nav"][-1]) < 1e-5)
                    monthly += 1
                require(len(d["nav"]) == len(CALENDAR))
                books += 1
                orders += n
    print(panels, "rank panels, four endpoints,", books, "books,", orders,
          "orders,", monthly, "complete monthly compound checks")


if __name__ == "__main__":
    try:
        verify()
    except Exception as exc:
        stop(exc)
