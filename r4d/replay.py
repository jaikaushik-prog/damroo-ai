"""Development only. Keep attributed cash flows and anonymous keys outside Git."""
import gzip
import json
import os
from pathlib import Path
import tempfile
import traceback

from c1b.custody import direct, require, DOCUMENTS
from fortitude.c3c.source import verify_order
from r3b.archive import Archive, digest
from r4c import formation, replay, report
from .trace import Trace, cutoff

PLAN = "3e5a8e34bf5e6fdc4d60de83ffe39722ec83bc69"
EVIDENCE = Path(report.__file__).with_name("evidence.md")


def private():
    root = direct(Path(os.environ["TEMP"]) / "Fortitude-R4D-dev")
    require(not root.is_relative_to(DOCUMENTS))
    root.mkdir(exist_ok=True)
    return root


def save(data, archive):
    folder = direct(Path(tempfile.mkdtemp(dir=private(), prefix="run-")))
    path = folder / "attribution.gz"
    with gzip.open(path, "wt", encoding="ascii") as fp:
        json.dump(data, fp, allow_nan=False, separators=(",", ":"))
    with (folder / "complete.json").open("x", encoding="ascii") as f:
        json.dump([PLAN, archive.meta, digest(EVIDENCE), digest(path)], f)


def read():
    marker = max((direct(p) for p in private().glob("run-*/complete.json")),
                 key=lambda p: p.stat().st_mtime_ns)
    path = direct(marker.parent / "attribution.gz")
    require(json.loads(marker.read_text(encoding="ascii")) ==
            [PLAN, Archive().meta, digest(EVIDENCE), digest(path)])
    with gzip.open(path, "rt", encoding="ascii") as f:
        return json.load(f)


def run():
    progress = replay.progress
    archive = Archive()
    data = replay.read()
    require(report.render(data) == EVIDENCE.read_text(encoding="utf8").strip())
    frames, policies, _, needs = formation.freeze()
    require(Archive().meta == archive.meta)
    cuts = cutoff(data)
    progress("R4C evidence reproduced. Reading original guarded union.")
    panel, absent = formation.load(needs, progress)
    audit = verify_order(panel, frames.values())
    require(all(data["audit"][k] == v for k, v in audit.items()))
    require(absent == data["audit"]["absent_days"])
    require(sum(map(len, needs)) == data["audit"]["union"])
    traces = {}
    for q in ("60", "58"):
        book = Trace(cuts).run(panel, frames, policies[q])
        traces[q] = book.finish(data["runs"][q][0]["WG"])
        progress(q + " WG matches every R4C metric, monthly row, NAV and exposure")
    save(traces, archive)
    progress("Both original books and cash-flow identities verified")


def stop(exc):
    loc = [(x.name, x.lineno) for x in traceback.extract_tb(exc.__traceback__)
           if Path(x.filename).parent.name in ("c1b", "c3c", "r3b", "r4c", "r4d")]
    raise SystemExit(f"Stopped {type(exc).__name__} at {loc}") from None


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        stop(exc)
