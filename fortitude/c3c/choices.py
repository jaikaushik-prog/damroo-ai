"""Accept only the frozen R3B archive. Outcomes never enter the selection interface."""
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path

from c1b.custody import require
from r2.clock import DAYS
from r3b.archive import Archive, VERSION, digest
from fortitude.decisions import Panel, SCORES
from r3b.choices import RULES, shortlist
from r3b.factors import DATES

CONFIG = Path(__file__).resolve().parents[2] / "config" / "c3c.json"
PIN = "cb519cef760ab70295f95cdb14fa872fc8b1f1a916a2b77c149f14f813a3180e"
GATES = ("ADMIT", "DISCRETIONARY_BLOCK", "MISSING_CURRENT_MARKET", "INSUFFICIENT_HISTORY")
SOURCE = dict(M="M", MG="M", B="B", F="F", R="F", U="F",
              O2="134", O3="124", O4="123", O5="F")


def settings():
    raw = CONFIG.read_text(encoding="utf8")
    require(sha256(raw.encode()).hexdigest() == PIN)
    return json.loads(raw)


def admitted(arm, gate):
    require(gate in GATES)
    if gate == "MISSING_CURRENT_MARKET":
        return False
    return gate == "ADMIT" or arm in ("M", "U", "O5", "BH10")


def verify(scores, policy):
    """Recheck the published names, then add only the absent full-panel omission."""
    f, m = shortlist(scores, 1), shortlist(scores, 0)
    require(policy["mask"] == sorted(scores) and policy["short"] == f
            and policy["raw_short"] == m)
    frozen = policy["picks"]
    require(frozen["B"] == f[:10] and frozen["M"] == m[:10])
    # Cross-check the archived integer votes with C2B's exact fractional ranks.
    values = {j: dict(zip(SCORES, row)) for j, row in scores.items()}
    panel = Panel(dict(mask=policy["mask"], reason=None), values, {})
    out = {k: tuple(frozen[v]) for k, v in SOURCE.items()}
    for k in ("M", "B", "F", "O2", "O3", "O4"):
        require(out[k] == tuple(r["id"] for r in panel.rank(k)[:10]))
    out["O1"] = tuple(r["id"] for r in panel.rank("O1")[:10])
    return out


def choices():
    cfg = settings()
    store = Archive()
    require(store.meta["version"] == VERSION == cfg["archive"])
    require(digest(store.file("labels")) == store.meta["labels"])  # digest only
    frames = store.read("decisions")["frames"]
    require(tuple(f["i"] for f in frames) == DATES)
    policies = {q: {} for q in RULES}
    needs = [set() for _ in range(446)]
    passive = set()
    for f in frames:
        i = f["i"]
        ids = [r[0] for r in f["stocks"]]
        require(ids == sorted(set(ids)) and set(ids) <= set(range(len(needs))))
        require(f["gate"] in GATES and f["policies"].keys() <= policies.keys())
        for q in RULES:
            scores = {j: vals for j, n, *vals in f["stocks"] if n >= int(q)}
            require(all(all(map(isfinite, v[:6])) for v in scores.values()))
            require((len(scores) >= 60) == (q in f["policies"]))
            if len(scores) < 60:
                continue
            plan = f["policies"][q]
            picks = verify(scores, plan)
            policies[q][i] = picks
            if i + 6 >= len(DAYS):
                continue
            if q not in passive and admitted("BH10", f["gate"]):
                picks["BH10"] = tuple(plan["mask"][:10])
                passive.add(q)
            for names in picks.values():
                for j in names:
                    needs[j].add(i)
    require([len(policies[q]) for q in RULES] == [117, 263])
    return frames, policies, needs
