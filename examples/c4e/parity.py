"""Guarded development feature parity only. No labels, positions or target access."""
import json
import os
import subprocess
import sys
from time import perf_counter

from c1b.custody import require
from fortitude.c3b.guarded import installation
from fortitude.c3c.choices import admitted, settings, verify
from fortitude.c4a.contract import check
from fortitude.c4b.engine import Window, development_clock
from fortitude.c4b.formation import form
from fortitude.c4b.inputs import development_history
from fortitude.c4b.report import unobserved_sessions
from fortitude.c4c.adapter import preflight
from fortitude.c4c.core import RULES, extend
from r3b.archive import Archive, VERSION, digest
from r3b.factors import FIRST
from r4c.checks import rational


def peak_mib():
    """OS high-water mark for this Python process, excluding the querying shell."""
    if sys.platform == "win32":
        command = f"(Get-Process -Id {os.getpid()}).PeakWorkingSet64"
        value = subprocess.check_output(
            ["powershell.exe", "-NoProfile", "-Command", command],
            creationflags=subprocess.CREATE_NO_WINDOW, stderr=subprocess.DEVNULL)
        return round(int(value)/2**20, 1)
    import resource
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(peak/(2**20 if sys.platform == "darwin" else 1024), 1)


def compare(window, frames, plans, reference, ids):
    """Translate manifest indices only at the comparison boundary."""
    check(tuple(frames) == window.signals == tuple(f["i"] for f in reference), "clock")
    require(set(plans) == set(RULES))
    for q in RULES:
        check(tuple(plans[q]) == tuple(f["i"] for f in reference if q in f["policies"]),
              "eligibility")
    rows = 0
    for f in reference:
        actual = frames[f["i"]]
        check(actual["pool"] == f["pool"], "pool")
        check(actual["gate"] == f["gate"], "gate")
        observed = [[ids[j], *row] for j, *row in actual["stocks"]]
        check(observed == f["stocks"], "ordered_stock_rows")
        rows += len(observed)

    policies = extend(frames, plans)
    passive = set()
    for f in reference:
        i = f["i"]
        for q, original in f["policies"].items():
            scores = {j: v for j, n, *v in f["stocks"] if n >= int(q)}
            # C3C's exact C2B cross-check covers archived selections and O1.
            wanted = verify(scores, original)
            if q not in passive and window.owns(i) and admitted("BH10", f["gate"]):
                wanted["BH10"] = tuple(original["mask"][:10])
                passive.add(q)
            mapped = {arm: tuple(ids[j] for j in picks) for arm, picks in plans[q][i].items()}
            check(mapped == wanted, "c4b_selection")
            four = {arm: wanted[arm] for arm in ("F", "B", "M", "MG")}
            four["WG"] = rational(scores, original["short"], (2, 2, 1, 1))
            actual = {arm: tuple(ids[j] for j in picks)
                      for arm, picks in policies[q][i].items()}
            check(actual == four, "c4c_selection")
    return dict(rows=rows, gates=len(frames), pools=len(frames),
                panels={q: len(plans[q]) for q in RULES},
                c4b_lists=sum(len(p) for q in plans.values() for p in q.values()),
                c4c_lists=sum(len(p) for q in policies.values() for p in q.values()))


def run():
    info = preflight()
    archive = Archive()
    require(archive.meta["version"] == VERSION == settings()["archive"])
    require(digest(archive.file("decisions")) == archive.meta["decisions"])
    vault, jobs = installation()
    sessions = development_clock()
    window = Window("development", FIRST, sessions)
    require(len(window.signals) == 267 and str(sessions[-1].day) == "2021-12-31")
    require(all(path.parent == vault/"development" for path, _, _ in jobs))
    start = perf_counter()
    panel = development_history(vault, jobs, sessions)
    read = perf_counter()
    require(not any(s.bars for s in panel))
    indices = [j for j, s in enumerate(panel) if any(s.seen)]
    require(len(indices) == 446)
    ids = {j: index for index, j in enumerate(indices)}
    outages = unobserved_sessions(window, panel, {"source": "parity"})
    require(sum(map(len, outages.values())) == 18)
    print("Guarded development history verified", file=sys.stderr, flush=True)
    frames, plans = form(window, panel)
    formed = perf_counter()
    high = peak_mib()
    result = compare(window, frames, plans, archive.read("decisions")["frames"], ids)
    require(result["rows"] == 73413 and result["panels"] == {"60": 117, "58": 263})
    require(archive.meta == Archive().meta and preflight() == info)
    return dict(schema="fortitude.c4e.development.v1", **result,
                engine_sha256=info["engine_sha256"], python=info["python"],
                history_seconds=round(read-start, 1), formation_seconds=round(formed-read, 1),
                total_seconds=round(perf_counter()-start, 1), formation_peak_mib=high,
                peak_mib=peak_mib())


if __name__ == "__main__":
    if len(sys.argv) != 1:
        sys.exit(2)
    try:
        print(json.dumps(run(), sort_keys=True))
    except Exception as exc:
        label = str(exc) if type(exc) is ValueError and str(exc).isidentifier() else "failed"
        sys.exit(f"Development parity stopped ({type(exc).__name__}, {label})")
