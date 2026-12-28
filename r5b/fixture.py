"""Small, invented reporting fixture. No trading logic or input file dependencies."""
from datetime import date, timedelta
from itertools import product
import json


def synthetic(length=76, overrides=None):
    """Generate C4C-shaped tables. Overrides map a book key to (NAV, halt index, unresolved)."""
    days = [(date(2001, 1, 1)+timedelta(days=i)).isoformat() for i in range(length)]
    ends = {d[:7]: i for i, d in enumerate(days)}
    signals = list(range(399, 400+length, 5))
    rejected = [i for i in signals if i+6 >= 400+length]
    n = len(signals)-len(rejected)
    clocks = ("09:20", "09:25")
    candidates = ("W0", "B", "M", "MG", "WG")
    labels = ["minimum", "execution", "fee_bp", "slippage_bp", "sizing"]
    doc = dict(schema="fortitude.c4c.aggregate.v1", block="alpha", first_index=400,
               scope="Invented diagnostics test only.",
               provenance=dict(source="synthetic", history=["formation"], python="3.13.14",
                               release_sha256="0"*64, engine_sha256="1"*64),
               coefficients={"W0": [1]*4, "WG": [2, 2, 1, 1]}, starting_nav=100,
               calendar=days, months=list(ends), signals=signals, rejected=rejected,
               books=[], monthly=[], monthly_pnl=[], reasons=[], primary_nav={},
               matched_columns_bp=["gross", "limit", "net_20", "net_40"],
               comparison_columns=labels+["WG-W0_pp", "WG-B_pp", "WG-M_pp"],
               halt_columns=labels+["vs", "net_pp", "trigger", "first", "through_pp", "after_pp"],
               differences=[], halt_splits=[],
               audit=dict(scheduled=len(signals), rejected_boundary=len(rejected), coverage={}))
    for q in (60, 58):
        admits = max(0, n-int(q == 60))
        doc["audit"]["coverage"][str(q)] = dict(
            panels=admits, in_bounds=admits, gates=dict(ADMIT=admits, DISCRETIONARY_BLOCK=0,
                MISSING_CURRENT_MARKET=0, INSUFFICIENT_HISTORY=0),
            wg_slots=10*admits, added=admits, changed_sets=admits, reordered_only=0,
            matched={t: dict(complete=admits, missing=0, means_bp={
                arm: [j+1, j, j-2, j-4] if admits else [None]*4
                for j, arm in enumerate(candidates) if arm != "MG"}) for t in clocks})
    for q, clock, fee, slip in product((60, 58), clocks, (20, 40), (0, 5, 10)):
        key = (q, clock, fee, slip)
        base = [*key, "ATR"]
        paths = {}
        for arm in candidates:
            # Purposefully make WG lose on the sensitivity and some stress settings.
            slope = dict(WG=3 if q == 60 else -3, B=1, W0=-1, M=2, MG=0)[arm]
            slope -= (fee-20)/5 + slip/2 + (clock == "09:25")
            path = [round(100 + slope*i/length + (i%7)*.01, 9) for i in range(length)]
            nav, halt, unresolved = (overrides or {}).get((*key, arm), (path, None, False))
            paths[arm] = nav, halt, unresolved
            status = "unresolved" if unresolved else "partial_marks" if None in nav else "complete"
            pnl = None if unresolved else nav[-1]-100
            invested = doc["audit"]["coverage"][str(q)]["in_bounds"]
            row = dict(zip(labels, base))
            row.update(arm=arm, end_nav=nav[-1], net_return=None if unresolved else round(pnl/100, 9),
                       mean_exposure=.5, daily_pairs=sum(None not in p for p in zip(nav, nav[1:])),
                       stale_days=nav.count(None), unresolved=int(unresolved),
                       halt=None if halt is None else days[halt], fees=.1, slippage=.01,
                       selected=invested, invested_cohorts=invested, buys=invested, no_atr=0,
                       pending_skip=0, trim=0, forced_cancel=0, over_limit=0, missing_entry=0,
                       unfunded=0, no_slot=0, gross=None if unresolved else round(pnl+.11, 9))
            if (clock, fee, slip) == ("09:20", 20, 0):
                doc["primary_nav"][str(len(doc["books"]))] = list(nav)
            doc["columns"] = list(row)
            doc["books"].append(list(row.values()))
            doc["reasons"].append(dict(status=status, orders=invested, exact_roll=0,
                decisions=dict(boundary=len(rejected), ordered_cohorts=invested, no_panel=n-invested)))
            marks = [100] + [nav[k] for k in ends.values()]
            doc["monthly"].append([None if None in (x, y) else round(y/x-1, 9)
                                   for x, y in zip(marks, marks[1:])])
            doc["monthly_pnl"].append([None if None in (x, y) else round(y-x, 9)
                                       for x, y in zip(marks, marks[1:])])
        wg, x, uw = paths["WG"]
        diffs = []
        for arm in ("W0", "B", "M"):
            other, y, uo = paths[arm]
            j = min((v for v in (x, y) if v is not None), default=None)
            who = "neither" if j is None else "tied" if x == y else "WG" if x == j else "other"
            lead = None if uw or uo else round(wg[-1]-other[-1], 9)
            through = after = None
            if j is not None and lead is not None and None not in (wg[j], other[j]):
                through = round(wg[j]-other[j], 9)
                after = round(lead-through, 9)
            diffs.append(lead)
            doc["halt_splits"].append(base+[arm, lead, None if j is None else days[j], who,
                                             through, after])
        doc["differences"].append(base+diffs)
    return doc


if __name__ == "__main__":
    print(json.dumps(synthetic(), allow_nan=False))
