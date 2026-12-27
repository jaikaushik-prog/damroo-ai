"""Build once in a new private archive or summarize the latest complete build."""
from pathlib import Path
import sys
import traceback

from .archive import Archive


def progress(message):
    print(message, file=sys.stderr, flush=True)


def main():
    if sys.argv[1:] == ["build"]:
        from .source import load
        from .factors import pass_one
        store = Archive(create=True)
        panel = load()
        progress("Guarded development streams checked")
        frames, audit, rv = pass_one(panel, progress)
        progress("Scoring complete")
        from .choices import freeze
        freeze(frames, len(panel))
        store.write("decisions", dict(audit=audit, frames=frames))
        progress("Archived all choices before labelling")
        from .study import observe
        labels = observe(frames, panel, rv)
        store.write("labels", labels)
        store.finish()
        del panel
    elif sys.argv[1:] in (["first"], ["report"]):
        store = Archive()
        frames = store.read("decisions")["frames"]
        labels = store.read("labels")
    else:
        sys.exit("Choose build, first or report")
    if sys.argv[1:] == ["report"]:
        from .report import render
        print(render(frames, labels, store.read("decisions")["audit"]))
    else:
        from .study import first
        print(first(frames, labels))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except Exception as err:
        # No payload, identifiers, filesystem details or offending values.
        trace = traceback.extract_tb(err.__traceback__)
        where = [(f.name, f.lineno) for f in trace if Path(f.filename).parent.name == "r3b"]
        sys.exit(f"Stopped ({type(err).__name__}) at {where}")
