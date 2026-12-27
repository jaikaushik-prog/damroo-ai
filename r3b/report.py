"""Produce reviewable aggregate evidence and mechanically apply the freeze."""
from .detail import factors, gates, omissions
from .panels import evaluate, column
from .stats import avg, hac, interval
from .tables import choice, coverage, fmt, missing, table, ci

def verdict(pair, other):
    delta, bounds = pair
    if delta is None or other is None:
        return "unavailable"
    if bounds and bounds[0] > 0 and other > 0:
        return "supportive"
    if bounds and bounds[1] < 0 and other < 0:
        return "adverse"
    return "inconclusive"


def render(frames, labels, audit):
    out = ["# R3B · Aggregate evidence on as-stored prices", "",
           "All spreads, basket outcomes and slopes are gross simple basis points over "
           "five live sessions. ICs, rank correlations and rate differences are unitless. "
           "Every mean gives each usable signal the same weight. NA means unavailable. "
           "Intervals require at least 20 usable cohorts. No economic return, execution "
           "or net-alpha claim is supported.", "",
           "[Protocol](PROTOCOL.md) · [Interpretation and limitations](../Fortitude-R3B.md)", ""]
    coverage(out,frames,labels,audit)
    endpoints, samples = [], []
    for q in ("60","58"):
        out += [f"## {q}/60 " + ("reference" if q=="60" else "sensitivity"), ""]
        rows = evaluate(frames, labels, q)
        effects = choice(out,rows)
        samples.append(effects[0][1])
        missing(out,rows)
        sensitivity = list(effects[:5])
        factors(out,rows,sensitivity)
        omissions(out,rows)
        gate = gates(out,rows)
        out += ["### HAC lag sensitivity", "",
                "Standard errors with Bartlett weights. One, four and eight "
                "cohort lags span five, twenty and forty live steps respectively.", ""]
        table(out,"Series|1 lag|4 lags|8 lags",
              [[label,*[fmt(hac(v,lag),5) for lag in (1,4,8)]] for label,v in sensitivity])
        series = [effects[4][1], *[column(rows,"shortF"+str(j)) for j in (2,3,4)]]
        endpoints.append([(avg(s),interval(s)) for s in series]+[gate])
    out += ["## Descriptive reconciliation of the policy means", "",
            "This breakdown was added after the first result. It assigns the original "
            "measurable comparisons to overlapping and additional dates without "
            "changing scores, choices, thresholds or the primary test. Even on the "
            "same date, the two policies can have different masks and choices.", ""]
    strict, relaxed = samples
    common = [(a,b) for a,b in zip(strict,relaxed) if a is not None and b is not None]
    extra = [b for a,b in zip(strict,relaxed) if b is not None and a is None]
    alone = [a for a,b in zip(strict,relaxed) if a is not None and b is None]
    table(out,"Measurable F/B dates|Count|60 mean bp|58 mean bp",
          [["Both",len(common),fmt(avg(a for a,b in common)),fmt(avg(b for a,b in common))],
           ["60 only",len(alone),fmt(avg(alone)),"NA"],
           ["58 only",len(extra),"NA",fmt(avg(extra))]])
    out += ["## Predeclared exploratory classifications", ""]
    table(out,"Input|Endpoint|Strict mean|Strict HAC 95%|Sensitivity mean|Classification",
          [[f"F{j+1}",name,fmt(a[0],5),ci(a[1],5),fmt(b[0],5),verdict(a,b[0])]
           for j,(name,a,b) in enumerate(zip(["B minus M per ten (bp)","Shortlist IC",
                "Shortlist IC","Shortlist IC","High-RV rate difference"],*endpoints))])
    return "\n".join(out).strip()
