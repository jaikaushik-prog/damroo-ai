"""C4C owns a separate authorization and receipt. C4B remains sealed independently."""
from datetime import date
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from c1b import custody
from c1b.custody import direct, require
from fortitude.c4a.__main__ import encode
from fortitude.c4a.contract import check, fingerprint, fixture_block, preflight as fixture_config
from fortitude.c4a.formation import Fiction, NAMES
from fortitude.c4b.adapter import (INVENTED, SEGMENTS, approved_parts, digest, projection,
                                   session_rows, validate_record)
from fortitude.c4b.engine import Window, development_clock
from fortitude.c4b.fixture import save, write_part
from fortitude.c4b.inputs import (Tape, append_split, development_history, document, private,
                                  split_rows)
from .approvals import APPROVED
from .core import C4B, R4C, frozen
from .report import evaluate

CODE = ["fortitude/c4c/" + name + ".py" for name in
        ("__init__", "__main__", "adapter", "core", "parity", "report")]
TARGETS = {"validation", "reserved"}


def preflight():
    info = frozen()
    require(set(APPROVED) <= TARGETS and len(APPROVED) <= 1)
    require(all(re.fullmatch("[0-9a-f]{64}", x) for x in APPROVED.values()))
    engine = digest(dict(c4b=C4B, r4c=R4C, c4c=fingerprint(CODE)))
    return dict(schema="fortitude.c4c.preflight.v1", python=info["python"],
                engine_sha256=engine, c4b_sha256=C4B, r4c_sha256=R4C,
                approved=sorted(APPROVED))


def begin(root, target, pin, info):
    require(target in INVENTED or (target in TARGETS and APPROVED.get(target) == pin))
    require(re.fullmatch("[0-9a-f]{64}", pin))
    record = document(root / "release.json", pin)
    check(set(record) == {"schema", "engine_sha256", "inputs"}
          and record["schema"] == "fortitude.c4c.release.v1"
          and record["engine_sha256"] == info["engine_sha256"], "c4c_release")
    # Keep the exact C4B input descriptor, but never request a C4B run or grant.
    validate_record(record["inputs"], target,
                    dict(engine_sha256=C4B, python=info["python"]))
    with (root / (pin+".started")).open("x", encoding="ascii") as receipt:
        receipt.write(encode(dict(target=target, digest=pin, engine=info["engine_sha256"])))
    return record["inputs"]


def load(target, root, vault, pin, record, prefix, panel, keys, bounds, routing):
    """Only the named segments may be consumed. Read each byte stream to exhaustion."""
    require(target in INVENTED or target in TARGETS)
    if target in INVENTED:
        require(vault == root / "invented" and all(y.year < 2015 for _, y in bounds.values()))
    else:
        require(target in APPROVED and APPROVED[target] == pin and routing is not None)
        require(vault == direct(Path(os.environ["TEMP"]) / "Fortitude-P02-C1B"))
        require(all(list(map(str, bounds[k])) == custody.BLOCKS[k] for k in SEGMENTS[target]))
    require(tuple(x["name"] for x in record["parts"]) == SEGMENTS[target])
    parts = approved_parts(root, record, keys, bounds, routing)
    sessions = prefix + tuple(clock for _, clocks, _ in parts for clock in clocks)
    block = Window(target, len(sessions)-len(parts[-1][1]), sessions)
    for name, clocks, manifest in parts:
        for tape, (key, n, sha) in zip(panel, manifest, strict=True):
            path = private(vault / name / (key+".csv"))
            with path.open("rb") as stream:
                rows = split_rows(stream, n, sha, bounds[name])
                append_split(tape, clocks, rows, name == target)
    return block, panel


def historical(target):
    require(target in TARGETS and target in APPROVED)
    info = preflight()
    pin = APPROVED[target]
    root = direct(Path(os.environ["TEMP"]) / "Fortitude-C4C" / target)
    require(not root.is_relative_to(custody.DOCUMENTS))
    record = begin(root, target, pin, info)
    from fortitude.c3b.guarded import installation
    vault, jobs = installation()
    again, routing = custody.consent(vault)
    require(jobs == again)
    prefix = development_clock()
    check(projection(jobs, prefix) == record["prefix_sha256"], "history_drift")
    keys = [job[0].stem for job in jobs]
    bounds = {k: tuple(map(date.fromisoformat, custody.BLOCKS[k])) for k in SEGMENTS[target]}
    panel = development_history(vault, jobs, prefix)
    block, panel = load(target, root, vault, pin, record, prefix, panel, keys, bounds, routing)
    result = evaluate(block, panel, dict(source="historical", release_sha256=pin,
                      engine_sha256=info["engine_sha256"], history=record["history"],
                      python=info["python"]))
    with (root / (pin+".aggregate.json")).open("x", encoding="ascii") as out:
        out.write(encode(result))
    return dict(schema="fortitude.c4c.receipt.v1", block=target, release_sha256=pin,
                aggregate_sha256=digest(result), books=len(result["books"]))


def example(target):
    require(target in INVENTED)
    info = preflight()
    cfg = fixture_config()[0]
    pattern = fixture_block(cfg, target)
    prefix = pattern.sessions[:cfg["blocks"]["formation"][1]]
    read = Fiction()
    panel = [Tape() for _ in NAMES]
    for i, clock in enumerate(prefix):
        _, rows = read(i, clock)
        for tape, key in zip(panel, NAMES, strict=True):
            tape.advance(clock, rows.get(key, {}), key in rows, False)
    with TemporaryDirectory(prefix="Fortitude-WG-invented-") as folder:
        root = Path(folder)
        parts, bounds = [], {}
        for name in SEGMENTS[target]:
            start, stop = cfg["blocks"][name]
            sessions = list(enumerate(pattern.sessions[start:stop], start))
            bounds[name] = sessions[0][1].day, sessions[-1][1].day
            parts.append(write_part(root, name, sessions, read))
        history = ["formation", *SEGMENTS[target][:-1]]
        inputs = dict(schema="fortitude.c4b.release.v1", owner="fixture", id="fiction",
                      prefix_sha256=digest(session_rows(prefix)), target=target,
                      history=history, engine_sha256=C4B, python=info["python"], parts=parts)
        record = dict(schema="fortitude.c4c.release.v1", engine_sha256=info["engine_sha256"],
                      inputs=inputs)
        pin = save(root / "release.json", record)
        inputs = begin(root, target, pin, info)
        require(inputs["prefix_sha256"] == digest(session_rows(prefix)))
        block, panel = load(target, root, root / "invented", pin, inputs, prefix, panel,
                            list(NAMES), bounds, None)
    return block, panel, dict(source="synthetic", release_sha256=pin,
                              engine_sha256=info["engine_sha256"], history=history,
                              python=info["python"])


def synthetic(target):
    return evaluate(*example(target))
