"""Render reviewed aggregates only. The private cache contains no price bars."""
import sys
import traceback
from pathlib import Path

from .accounting import accounting,regression
from .choices import bridge,omission,concentrations
from .replay import read


def render(data):
    out = ["# R4A · Forensic tables","",
           "[Frozen comparisons](PROTOCOL.md) · [Interpretation](../Fortitude-R4A.md) · [Reproduction](README.md)","",
           "Development only. As-stored prices, assumed executions, provisional market and membership. "
           "The complete serialized C3C output matched the published baseline. P is original, D removes "
           "only the permanent halt. Both use ATR14, 09:20, 20 bp each side and zero added slippage. "
           "NAV changes on initial 100 are percentage points. F is the complete ranking. B is F1. "
           "M is raw momentum. MG adds the simple gate to M. U uses F without the discretionary gate. "
           "O3 omits the F3 vote. NA indicates insufficient support.","",
           "## Matched decisions",""]
    bridge(out,data)
    concentrations(out,data)
    out.extend(["## O3 and the observation policies",""])
    omission(out,data)
    for q in ("60","58"):
        out.extend([f"## {q}/60",""])
        accounting(out,data,q)
        regression(out,data,q)
    return "\n".join(out).strip()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(render(read()))
    except Exception as exc:
        loc = [(x.name,x.lineno) for x in traceback.extract_tb(exc.__traceback__)
               if Path(x.filename).parent.name=="r4a"]
        raise SystemExit(f"Stopped {type(exc).__name__} at {loc}") from None
