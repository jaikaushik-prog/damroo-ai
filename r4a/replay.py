"""Mandatory exact C3C replay, then derived development-only diagnostics."""
import gzip
import json
import os
from pathlib import Path
import tempfile

from c1b.custody import direct, require, DOCUMENTS
from fortitude.c3c import report, source
from fortitude.c3c.__main__ import REVIEWED
from r3b.archive import digest

BASE = "51b166a842517283eacf32ed55214f3b6d771aa5"


def verify(result):
    actual = json.dumps(result, allow_nan=False, separators=(",", ":"))
    require(actual == REVIEWED.read_text(encoding="ascii").strip())


def private():
    folder = direct(Path(os.environ["TEMP"]) / "Fortitude-R4A-dev")
    require(not folder.is_relative_to(DOCUMENTS))
    folder.mkdir(exist_ok=True)
    return folder


def save(data):
    folder = direct(Path(tempfile.mkdtemp(dir=private(),prefix="trace-")))
    pack = folder/"derived.gz"
    with gzip.open(pack,"xt",encoding="ascii") as fp:
        json.dump(data,fp,allow_nan=False,separators=(",",":"))
    with (folder/"ready.json").open("x",encoding="ascii") as fp:
        json.dump([BASE,digest(REVIEWED),digest(pack)],fp)


def read():
    latest = max((direct(p) for p in private().glob("trace-*/ready.json")),
                 key=lambda p:p.stat().st_mtime_ns)
    pack = direct(latest.parent/"derived.gz")
    require(json.loads(latest.read_text(encoding="ascii"))==[BASE,digest(REVIEWED),digest(pack)])
    with gzip.open(pack,"rt",encoding="ascii") as fp:
        return json.load(fp)


def progress(s):
    print(s,flush=True)


def run():
    panel, frames, policies, audit = source.load(progress)
    baseline = report.build(panel,frames,policies,audit,progress)
    verify(baseline)
    progress("Full serialized C3C match including 552 books")
    from .trace import trace
    data = trace(baseline,panel,frames,policies)
    progress("Instrumented and halt-only checks passed")
    from .bridge import opportunities
    data["opportunities"] = opportunities(baseline,panel,frames,policies)
    save(data)
    progress("Derived diagnostics checked and sealed locally")


if __name__ == "__main__":
    import traceback
    try:
        run()
    except Exception as exc:
        loc = [(x.name,x.lineno) for x in traceback.extract_tb(exc.__traceback__)
               if Path(x.filename).parent.name in ("c3c","r4a")]
        raise SystemExit(f"Stopped {type(exc).__name__} at {loc}") from None
