"""Common panels and conditional choice effects on the original R4C schedule."""
from collections import Counter
from math import isclose
from statistics import fmean
from c1b.custody import require
from r2.clock import DAYS
from r3b.stats import MATURE
from r4a.accounting import fmt, table
from r4a.inference import avg, observed
from r4c.report import distribution, four

CLOCK = "09:20"


def cohort(frame, plans):
    """This classification uses formation information only."""
    i = frame["i"]
    if i not in plans["58"]:
        require(i not in plans["60"])
        return None
    records = {j: n for j, n, *_ in frame["stocks"]}
    masks = {q: {j for j, n in records.items() if n >= int(q)} for q in plans}
    for q, mask in masks.items():
        require((i in plans[q]) == (len(mask) >= 60))
        if len(mask) >= 60:
            require(mask == set(frame["policies"][q]["mask"]))
    require(masks["60"] <= masks["58"])
    x, y = (plans[q].get(i, {}).get("WG", ()) for q in ("60", "58"))
    a, b = (set(frame["policies"].get(q, {}).get("short", ())) for q in ("60", "58"))
    same_mask = masks["60"] == masks["58"]
    common = i in plans["60"]
    same_set = set(x) == set(y)
    # R4C stores exactly one score vector per name. Only the minimum pair count varies.
    if same_mask:
        require(a == b and x == y)
    if a == b:
        require(x == y)
    new = set(y)-set(x)
    return dict(i=i, common=common, gate=frame["gate"], n=len(masks["60"]), m=len(masks["58"]),
                same=same_mask, short=a == b, exact=x == y, equal=same_set,
                switched=len(new), new=len(new-masks["60"]), counts=Counter(records[j] for j in y))


def sample(data, frames, plans):
    rows = []
    for i, a, b in zip(MATURE, data["rows"]["60"], data["rows"]["58"], strict=True):
        r = cohort(frames[i], plans)
        require(bool(b) == bool(r) and bool(a) == (bool(r) and r["common"]))
        if r:
            for q, slot in (("60", a), ("58", b)):
                if slot:
                    require(slot["admit"] == (r["gate"] == "ADMIT"))
                    require(slot["changed"]["F"][0] ==
                            len(set(plans[q][i]["WG"])-set(plans[q][i]["F"])))
                r[q] = slot
        rows.append(r)
    require(len(rows) == 266 and sum(i+6 >= len(DAYS) for i in frames) == 1)
    return rows


def coverage(out, rows, stop):
    gates, masks, seats = [], [], []
    for when, lo, hi in (("Through", -1, stop), ("After", stop, len(DAYS)), ("All", -1, len(DAYS))):
        stage = [r for i, r in zip(MATURE, rows) if lo < i <= hi]
        for common in (True, False):
            label = "Common" if common else "Extra"
            group = [r for r in stage if r and r["common"] == common]
            counts = Counter(r["gate"] for r in group)
            gates.append([when, len(stage), stage.count(None), label, len(group),
                          *[counts[s] for s in ("MISSING_CURRENT_MARKET", "INSUFFICIENT_HISTORY",
                                                "DISCRETIONARY_BLOCK", "ADMIT")]])
            for arm in ("Panel", "Admit"):
                g = [r for r in group if arm == "Panel" or r["gate"] == "ADMIT"]
                if not g:
                    continue
                if common:
                    masks.append([when, arm, len(g), sum(r["same"] for r in g),
                                  sum(r["short"] for r in g), sum(r["exact"] for r in g),
                                  sum(r["equal"] and not r["exact"] for r in g),
                                  sum(not r["equal"] for r in g), sum(r["switched"] for r in g),
                                  sum(r["new"] for r in g), sum(r["switched"]-r["new"] for r in g)])
                seats.append([when, label, arm, len(g), fmt(fmean(r["n"] for r in g), 1),
                              fmt(fmean(r["m"] for r in g), 1),
                              *[sum(r["counts"][n] for r in g) for n in (60, 59, 58)]])
    table(out, "Scheduled panels and simple gate",
          "Phase|Slots|Neither|Panel|Dates|Missing current|Short history|Veto|Admit", gates,
          "Phase uses formation close relative to the 58/60 halt. Slots and neither repeat for each panel group. "
          "Extra means only 58/60 has at least 60 eligible names. An admit after a halt is an opportunity only.")
    table(out, "Membership and WG decisions on common dates",
          "Phase|Stage|n|Same mask|Same shortlist|Same order|Order only|Different sets|Added slots|Newly eligible|Already eligible",
          masks, "Same order, order only and different sets partition dates. The last two columns split "
          "58/60 additions to the strict selections by whether the added name passed 60/60.")
    table(out, "Eligibility and histories of the 58/60 selections",
          "Phase|Panel|Stage|n|Mean count 60|Mean count 58|Full pairs|59 pairs|58 pairs", seats,
          "Mean counts use the unranked four-score intersection before the 60-name minimum. "
          "The last three columns count selected name-date slots by daily history.")


def measure(row, q, kind):
    r = row[q]
    if not r:
        return None
    if kind == "Open lift":
        return r["changed"]["F"][-1]
    if not four(r, CLOCK):
        return None
    wg = r[CLOCK]["WG"]
    if kind == "Net lift":
        return wg[2]-r[CLOCK]["F"][2]
    return wg[{"Gross": 0, "Limit": 1, "Net": 2}[kind]]


def pooled(left, right):
    """Exact difference of two means, including unmatched support on either side."""
    pairs = [(x, y) for x, y in zip(left, right, strict=True) if x is not None and y is not None]
    a, b = (fmean(col) for col in zip(*pairs))
    x, y = avg(left), avg(right)
    require(isclose(x-y, (a-b)+(x-a)+(b-y), abs_tol=1e-9))
    return [len(observed(left)), len(observed(right)), len(pairs), fmt(x), fmt(y),
            fmt(x-y), fmt(a-b), fmt(x-a), fmt(b-y)]


GROUPS = (
    ("Common", lambda r: r["common"]),
    ("Same mask", lambda r: r["same"]),
    ("Wider mask", lambda r: r["common"] and not r["same"]),
    ("Same WG set", lambda r: r["common"] and r["equal"]),
    ("Changed WG set", lambda r: r["common"] and not r["equal"]),
    ("Extra", lambda r: not r["common"]),
)


def choice_tables(out, rows, stop):
    decomposition, stats, outcomes, periods = [], [], [], []
    for kind in ("Gross", "Limit", "Net", "Open lift", "Net lift"):
        x, y = [[measure(r, q, kind) if r else None for r in rows] for q in ("60", "58")]
        decomposition.append([kind, *pooled(x, y)])
        for group, keep in GROUPS:
            select = [bool(r) and keep(r) and b is not None and (not r["common"] or a is not None)
                      for r, a, b in zip(rows, x, y)]
            a, b, diff = ([v if ok else None for v, ok in zip(series, select)]
                          for series in (x, y, [u-v if u is not None and v is not None else None
                                               for u, v in zip(x, y)]))
            outcomes.append([kind, group, sum(select), fmt(avg(a)), fmt(avg(b)), fmt(avg(diff))])
            if group in ("Common", "Extra", "Same mask", "Wider mask"):
                if kind in ("Open lift", "Net lift"):
                    for q, series in (("60", a), ("58", b)):
                        if observed(series):
                            stats.append([kind, group, q, *distribution(series)])
                if kind == "Net" and group in ("Common", "Extra"):
                    stats.append([kind, group, "60 minus 58" if group == "Common" else "58",
                                  *distribution(diff if group == "Common" else b)])
                    for phase, pred in (("Through", lambda i: i <= stop), ("After", lambda i: i > stop)):
                        z = [v for i, v in zip(MATURE, b) if pred(i)]
                        w = [v for i, v in zip(MATURE, a) if pred(i)]
                        periods.append([group, phase, len(observed(z)), fmt(avg(w)), fmt(avg(z))])
    table(out, "Difference in pooled means",
          "Measure|Strict n|Sens n|Paired n|Strict|Sens|Total gap|Paired gap|Strict mix|Sens mix",
          decomposition, "Subtract sensitivity from strict. Last three effects sum to the total before rounding. "
          "Strict mix is its overall minus paired mean. Sens mix is its paired minus overall mean.")
    table(out, "Stock choices on common and additional dates",
          "Measure|Group|Dates|Strict|Sens|Difference", outcomes,
          "All figures in bp per ten slots. Gross, Limit and Net are WG endpoints. Open lift is pre-gate "
          "WG minus W0 using changed opening labels. Net lift uses complete admitted R4C endpoints. "
          "Pair before subsetting common panels. Mask and pick partitions overlap.")
    table(out, "WG admitted net endpoints by formation phase", "Panel|Phase|n|Strict bp|Sens bp",
          periods, "Some five-session outcomes finish after the phase boundary. These are separate from realized P&L.")
    extra = [(r["i"], measure(r, "58", "Net")) for r in rows if r and not r["common"]
             and measure(r, "58", "Net") is not None]
    extreme = max(extra, key=lambda pair: abs(pair[1]))[0]
    when = "after" if extreme > stop else "at or before"
    out.extend([f"The largest absolute additional WG endpoint was formed {when} the 58/60 halt.", ""])
    table(out, "Choice uncertainty and influence",
          "Measure|Group|Policy|n|Mean|Median|Positive|HAC 95%|Block 95%|Extreme|Ex extreme|Ex year min|Ex year max",
          stats, "Dates retain their 266 original slots. Four-lag HAC, paired four-cohort moving blocks, "
          "2,000 replicates, seed 17. Under 20 observations report descriptive values only. "
          "Extreme is the signed largest absolute value. Year checks omit each represented signal year.")
