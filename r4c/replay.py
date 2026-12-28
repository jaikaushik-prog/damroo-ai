"""Run only the development comparison. Save derived trace privately outside Git."""
import gzip
import json
import os
from pathlib import Path
import tempfile
import traceback

from c1b.custody import DOCUMENTS, direct, require
from fortitude.c3c.__main__ import REVIEWED
from fortitude.c3c.source import verify_order
from r3b.archive import Archive, digest
from .formation import freeze, load
from .ledger import books
from .selection import choices

PLAN = "b08f10afe7a76a6f17288e1c87a4a22806970b25"


def private():
    root = direct(Path(os.environ["TEMP"]) / "Fortitude-R4C-dev")
    require(not root.is_relative_to(DOCUMENTS))
    root.mkdir(exist_ok=True)
    return root


def meta(src, path):
    return [PLAN, src.meta, digest(REVIEWED), digest(path)]


def save(src, data):
    folder = direct(Path(tempfile.mkdtemp(dir=private(), prefix="run-")))
    path = folder / "trace.gz"
    with gzip.open(path, "wt", encoding="ascii") as fp:
        json.dump(data, fp, allow_nan=False, separators=(",", ":"))
    with (folder / "complete.json").open("x", encoding="ascii") as fp:
        json.dump(meta(src, path), fp)


def read():
    marker = max((direct(p) for p in private().glob("run-*/complete.json")),
                 key=lambda p: p.stat().st_mtime_ns)
    path = direct(marker.parent / "trace.gz")
    require(json.loads(marker.read_text(encoding="ascii")) == meta(Archive(), path))
    with gzip.open(path, "rt", encoding="ascii") as fp:
        return json.load(fp)


def progress(msg):
    print(msg, flush=True)


def run():
    src = Archive()
    frames, policies, original, needs = freeze()
    require(src.meta == Archive().meta and len(frames) == 267)
    progress("W0 reproduced on all formation masks. Orders frozen.")
    panel, missing = load(needs, progress)
    audit = verify_order(panel, frames.values())
    require(audit["checked_stock_rows"] == 73413 and audit["outages"] == 18)
    require(all(a <= b for a, b in zip(original, needs, strict=True)))
    audit.update(original=sum(map(len, original)), union=sum(map(len, needs)),
                 expanded=sum(a != b for a, b in zip(original, needs, strict=True)),
                 absent_days=missing)
    progress("Complete union mask and ATR keys checked")
    runs, market = books(panel, frames, policies, progress)
    require(src.meta == Archive().meta)
    rows = choices(panel, frames, policies, src.read("labels"))
    save(src, dict(audit=audit, runs=runs, market=market, rows=rows))
    progress("Ledger and endpoint checks passed. Private trace ready.")


def stop(exc):
    loc = [(x.name, x.lineno) for x in traceback.extract_tb(exc.__traceback__)
           if Path(x.filename).parent.name in ("c3c", "r3b", "r4a", "c1b", "r4c")]
    raise SystemExit(f"Stopped {type(exc).__name__} at {loc}") from None


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        stop(exc)
