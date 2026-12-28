"""Render only reviewed aggregate partitions from the verified original books."""
import sys

from c1b.custody import require
from r4c import formation, replay as original
from . import replay, selection
from .attribution import timeline, before, threshold, reconcile
from .trace import cutoff


def render():
    frames, plans, _, _ = formation.freeze()
    d = original.read()
    traces = replay.read()
    peak, halt, flat = cutoff(d)
    require(reconcile(d, traces, (peak, halt, flat)) == 202)
    rows = selection.sample(d, frames, plans)
    extra = [r for r in rows if r and not r["common"]]
    require(len(extra) == 145 and all(r["n"] == 0 for r in extra))
    require(all(r["counts"][58] == 10 for r in extra if r["gate"] == "ADMIT"))
    require(all(r["same"] and r["exact"] for r in rows if r and r["common"] and r["i"] <= halt))
    require(all(set(traces[q]["entered"]) <= set(plans[q]) for q in plans))
    out = ["# R4D · Diagnostic tables", "",
           "[Protocol](PROTOCOL.md) · [Report](../Fortitude-R4D.md) · [Checks](README.md)", "",
           "R4C development comparison, 09:20 IST, 20 bp per side, no added slippage. "
           "Strict means 60/60. Sensitivity means 58/60. The gate is the original simple rule. "
           "One of 267 scheduled signals crossed the boundary. The other 266 slots include missing panels. "
           "All differences are strict minus sensitivity unless labelled WG minus W0.", ""]
    selection.coverage(out, rows, halt)
    selection.choice_tables(out, rows, halt)
    timeline(out, d, traces)
    threshold(out, d, traces, plans)
    before(out, d, traces, plans)
    return "\n".join(out).strip()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(render())
    except Exception as exc:
        replay.stop(exc)
