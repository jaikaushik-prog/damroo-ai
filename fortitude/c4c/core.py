"""One additional ordering of the frozen shortlist. Never consume execution labels here."""
from math import isfinite

from c1b.custody import require
from fortitude.c3c.choices import GATES, settings
from fortitude.c4a.contract import check, fingerprint
from fortitude.c4b.adapter import preflight
from fortitude.c4b.engine import Portfolio, REASONS
from fortitude.c4b.report import measure
from r3b.choices import RULES, shortlist
from r4c.formation import order
from r4c.ledger import CONTROL, GRID

C4B = "51292cb2b57423bbeb6a82ab00c48a7ac9998a2596c084398b49acb1f6bf5735"
R4C = "2453791565b2dd1b697d7db44f953819b394aff3aed7561b2f658f796b34825f"
REFERENCE = """
fortitude/c3c/__main__.py r4a/__init__.py r4c/__init__.py r4c/replay.py
r4c/PROTOCOL.md r4c/formation.py r4c/ledger.py r4c/selection.py r4c/report.py
r4c/checks.py r4c/evidence.md r4a/trace.py r4a/inference.py r4a/accounting.py
r3b/study.py r3b/stats.py
""".split()
W0 = (1, 1, 1, 1)
WG = (2, 2, 1, 1)
ARMS = (*CONTROL, "WG")
LABEL = {"F": "W0", "B": "B", "M": "M", "MG": "MG", "WG": "WG"}


def frozen():
    info = preflight()
    check(info["engine_sha256"] == C4B, "c4b_drift")
    check(fingerprint(REFERENCE) == R4C, "r4c_drift")
    cfg = settings()
    require(tuple(map(str, cfg["minimum"])) == RULES and ARMS == tuple(LABEL))
    require(GRID == tuple((t, f, s) for t in cfg["execution"] for f in cfg["fee_bp"]
                          for s in cfg["slippage_bp"]))
    return info


def extend(frames, original):
    """Keep all C4B choices intact, including the order in which funding is attempted."""
    require(set(original) == set(RULES))
    out = {q: {} for q in RULES}
    for q in RULES:
        require(original[q].keys() <= frames.keys())
        for i, frame in frames.items():
            require(frame["gate"] in GATES)
            records = frame["stocks"]
            scores = {j: v for j, n, *v in records if n >= int(q)}
            require(len(records) == len({r[0] for r in records}))
            require((len(scores) >= 60) == (i in original[q]))
            if len(scores) < 60:
                continue
            require(all(len(v) >= 5 and all(map(isfinite, v[:5])) for v in scores.values()))
            picks = original[q][i]
            short = shortlist(scores, 1)
            require(order(scores, short, W0) == picks["F"])
            require(tuple(short[:10]) == picks["B"])
            require(tuple(shortlist(scores, 0)[:10]) == picks["M"] == picks["MG"])
            wg = order(scores, short, WG)
            require(len(wg) == len(picks["F"]))
            out[q][i] = {a: picks[a] for a in CONTROL} | {"WG": wg}
    return out


def simulate(block, panel, frames, policies, verify=None):
    """Run W0, B, M and MG to completion before WG. Keep each cash book independent."""
    require(tuple(frames) == block.signals)
    dates = [s.day for s in block.sessions[block.lo:]]
    ends = {d.isoformat()[:7]: k for k, d in enumerate(dates)}
    days = (dates[-1]-dates[0]).days
    runs = {q: [{} for _ in GRID] for q in RULES}
    for arm in ARMS:
        for q in RULES:
            for row, (when, fee, slip) in zip(runs[q], GRID, strict=True):
                b = Portfolio(block, arm, "ATR", when, fee, slip)
                b.run(panel, frames, policies[q])
                b.reconcile()
                m, months, pnl = measure(b, ends.values(), days)
                status = m.pop("status")
                m.pop("passive_max_end_weight")
                c = b.c
                data = dict(m=m, months=months, pnl=pnl, orders=c["orders"],
                            exact=c["roll_at_target"]-c["trim"], status=status,
                            reasons={k: c[k] for k in REASONS},
                            gross=None if m["unresolved"] else float(b.sold-b.bought),
                            nav=[float(v) if v is not None else None for v, _, _ in b.history],
                            exposure=[e for _, e, _ in b.history])
                if verify is not None:
                    verify(q, when, fee, slip, arm, data)
                row[arm] = data
    return runs
