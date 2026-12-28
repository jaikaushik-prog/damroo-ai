"""Owner-pinned, one-target chronology. No partition discovery or path arguments."""
from datetime import date
from hashlib import sha256
import os
from pathlib import Path
import platform
import re

from c1b import custody
from c1b.custody import direct, require
from fortitude.c4a.__main__ import encode
from fortitude.c4a.contract import BASE, CODE, ROOT, check, fingerprint
from .approvals import APPROVED
from .engine import Window, development_clock
from .formation import form
from .inputs import append_split, calendar, development_history, document, private, split_rows
from .parity import frozen
from .report import build

MODULES = ["fortitude/c4b/" + name + ".py" for name in
           ("__init__", "__main__", "adapter", "engine", "fixture", "formation",
            "inputs", "parity", "report")]
SEGMENTS = {"validation": ("validation",), "reserved": ("validation", "reserved"),
            "alpha": ("alpha",), "beta": ("alpha", "beta")}
INVENTED = {"alpha", "beta"}


def engine_files():
    """Bind import-time package code without changing C4A's historical pins."""
    files = set(BASE + CODE + MODULES + ["config/c4a.json", "examples/c4a/reference.json"])
    for name in tuple(files):
        if name.endswith(".py"):
            for package in Path(name).parents:
                init = package / "__init__.py"
                if package != Path(".") and (ROOT / init).is_file():
                    files.add(init.as_posix())
    return sorted(files)


def preflight():
    check(hasattr(Path, "is_junction"), "python_path_guards")
    frozen()
    require(set(APPROVED) <= {"validation", "reserved"})
    require(all(re.fullmatch("[0-9a-f]{64}", x) for x in APPROVED.values()))
    return dict(schema="fortitude.c4b.preflight.v1", python=platform.python_version(),
                engine_sha256=fingerprint(engine_files()),
                approved=sorted(APPROVED))


def digest(value):
    return sha256(encode(value).encode("ascii")).hexdigest()


def session_rows(sessions):
    return [[s.day.isoformat(), list(s.slots), s.resolved] for s in sessions]


def validate_record(record, target, info):
    check(set(record) == {"schema", "owner", "target", "prefix_sha256", "id",
                          "engine_sha256", "python", "history", "parts"}, "record_fields")
    require(record["schema"] == "fortitude.c4b.release.v1" and record["target"] == target)
    require(record["owner"] == ("fixture" if target in INVENTED else "Jai"))
    require(re.fullmatch(r"[A-Za-z0-9-]{1,64}", record["id"]))
    require(re.fullmatch("[0-9a-f]{64}", record["prefix_sha256"]))
    check(record["engine_sha256"] == info["engine_sha256"]
          and record["python"] == info["python"], "release_version")
    prior = "formation" if target in INVENTED else "development"
    check(record["history"] == [prior, *SEGMENTS[target][:-1]], "history")
    check([p["name"] for p in record["parts"]] == list(SEGMENTS[target]), "partitions")
    for part in record["parts"]:
        require(set(part) == {"name", "manifest", "calendar"})
        require(all(re.fullmatch("[0-9a-f]{64}", part[k]) for k in ("manifest", "calendar")))


def approved_parts(root, record, keys, bounds, routing):
    parts = []
    require(keys and len(keys) == len(set(keys)) and all(custody.ID.fullmatch(k) for k in keys))
    for spec in record["parts"]:
        name = spec["name"]
        data = document(root / (name+".manifest.json"), spec["manifest"])
        clock = calendar(document(root / (name+".calendar.json"), spec["calendar"]), bounds[name])
        check([row[0] for row in data] == keys, "manifest_order")
        for key, n, sha in data:
            require(type(n) is int and n >= 0 and re.fullmatch("[0-9a-f]{64}", sha))
        if routing is not None:
            approved = [[r["id"], r["counts"][name], r["sha256"][name]]
                        for r in routing["files"]]
            check(data == approved, "routing_mismatch")
        parts.append((name, clock, data))
    return parts


def consume(target, vault, parts, bounds, prefix, panel):
    """All descriptors are verified before opening the first target stream."""
    require(tuple(x[0] for x in parts) == SEGMENTS[target])
    sessions = prefix + tuple(clock for _, clocks, _ in parts for clock in clocks)
    block = Window(target, len(sessions)-len(parts[-1][1]), sessions)
    if target in INVENTED:
        require(sessions[-1].day.year < 2015 and vault.name == "invented")
        require(all(hi.year < 2015 for _, hi in bounds.values()))
    else:
        require(target in APPROVED and
                vault == direct(Path(os.environ["TEMP"]) / "Fortitude-P02-C1B"))
        require(all(list(map(str, bounds[k])) == custody.BLOCKS[k] for k in SEGMENTS[target]))
    for name, clocks, manifest in parts:
        require(all(bounds[name][0] <= clock.day <= bounds[name][1] for clock in clocks))
        for tape, (key, n, sha) in zip(panel, manifest, strict=True):
            require(custody.ID.fullmatch(key))
            path = private(vault / name / (key+".csv"))
            with path.open("rb") as f:
                rows = split_rows(f, n, sha, bounds[name])
                append_split(tape, clocks, rows, name == target)
    return block, panel


def projection(jobs, clocks):
    from c1c.diagnose import PIN
    return digest(dict(calendar=session_rows(clocks), masks=PIN,
                       files=[[path.stem, n, sha] for path, n, sha in jobs]))


def begin(root, target, pin, info):
    """Check the exact approved record before claiming the one-shot receipt."""
    require(target in INVENTED or APPROVED.get(target) == pin)
    require(re.fullmatch("[0-9a-f]{64}", pin))
    record = document(root / "release.json", pin)
    validate_record(record, target, info)
    # Consume the approval before the first market read. A crash needs owner review.
    with (root / (pin+".started")).open("x", encoding="ascii") as receipt:
        receipt.write(encode(dict(target=target, digest=pin, runtime=info["python"])))
    return record


def historical(target):
    """No authorization can come from a file in the vault or a runtime option."""
    require(target in ("validation", "reserved") and target in APPROVED)
    info = preflight()
    pin = APPROVED[target]
    root = direct(Path(os.environ["TEMP"]) / "Fortitude-C4B" / target)
    require(not root.is_relative_to(custody.DOCUMENTS))
    record = begin(root, target, pin, info)
    from fortitude.c3b.guarded import installation
    vault, jobs = installation()
    again, routing = custody.consent(vault)
    require(again == jobs)
    prefix = development_clock()
    check(projection(jobs, prefix) == record["prefix_sha256"], "history_drift")
    bounds = {k: tuple(map(date.fromisoformat, custody.BLOCKS[k])) for k in SEGMENTS[target]}
    keys = [job[0].stem for job in jobs]
    parts = approved_parts(root, record, keys, bounds, routing)
    panel = development_history(vault, jobs, prefix)
    block, panel = consume(target, vault, parts, bounds, prefix, panel)
    frames, policies = form(block, panel)
    result = build(block, panel, frames, policies, dict(
        source="historical", release_sha256=pin, engine_sha256=info["engine_sha256"],
        history=record["history"], python=info["python"]))
    with (root / (pin+".aggregate.json")).open("x", encoding="ascii") as out:
        out.write(encode(result))
    return dict(schema="fortitude.c4b.receipt.v1", block=target,
                release_sha256=pin, aggregate_sha256=digest(result), books=len(result["books"]))
