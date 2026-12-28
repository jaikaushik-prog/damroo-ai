"""Rehearse the private file contract using only generated pre-2015 partitions."""
from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from c1b.custody import HEADER, require
from fortitude.c4a.__main__ import encode
from fortitude.c4a.contract import fixture_block, preflight as original
from fortitude.c4a.formation import Fiction, NAMES
from .adapter import (SEGMENTS, approved_parts, begin, consume, digest, preflight,
                      session_rows)
from .formation import form
from .inputs import Tape
from .report import build


def save(path, value):
    with path.open("xb") as out:
        out.write(encode(value).encode("ascii"))
    return digest(value)


def write_part(root, name, sessions, read):
    folder = root / "invented" / name
    folder.mkdir(parents=True)
    counts = dict.fromkeys(NAMES, 0)
    with ExitStack() as stack:
        files = {key: stack.enter_context((folder / (key+".csv")).open("xb")) for key in NAMES}
        for f in files.values():
            f.write(HEADER+b"\n")
        for i, clock in sessions:
            day, rows = read(i, clock)
            for key, bars in rows.items():
                for k, values in bars.items():
                    stamp = f"{day} {k//12:02d}:{k%12*5:02d}:00+05:30,"
                    line = stamp + ",".join(map(str, values)) + "\n"
                    files[key].write(line.encode("ascii"))
                    counts[key] += 1
    manifest = [[key, counts[key], sha256((folder / (key+".csv")).read_bytes()).hexdigest()]
                for key in NAMES]
    return dict(name=name, manifest=save(root / (name+".manifest.json"), manifest),
                calendar=save(root / (name+".calendar.json"),
                              session_rows([s for _, s in sessions])))


def example(target):
    info = preflight()
    cfg = original()[0]
    pattern = fixture_block(cfg, target)
    prefix = pattern.sessions[:cfg["blocks"]["formation"][1]]
    read = Fiction()
    panel = [Tape() for _ in NAMES]
    for i, clock in enumerate(prefix):
        _, rows = read(i, clock)
        for tape, key in zip(panel, NAMES, strict=True):
            tape.advance(clock, rows.get(key, {}), key in rows, False)
    with TemporaryDirectory(prefix="Fortitude-invented-") as folder:
        root = Path(folder)
        parts, bounds = [], {}
        for name in SEGMENTS[target]:
            start, stop = cfg["blocks"][name]
            sessions = list(enumerate(pattern.sessions[start:stop], start))
            bounds[name] = sessions[0][1].day, sessions[-1][1].day
            parts.append(write_part(root, name, sessions, read))
        history = ["formation", *SEGMENTS[target][:-1]]
        record = dict(schema="fortitude.c4b.release.v1", owner="fixture", id="fiction",
                      prefix_sha256=digest(session_rows(prefix)), target=target,
                      history=history, engine_sha256=info["engine_sha256"],
                      python=info["python"], parts=parts)
        path = root / "release.json"
        pin = save(path, record)
        record = begin(root, target, pin, info)
        require(record["prefix_sha256"] == digest(session_rows(prefix)))
        verified = approved_parts(root, record, list(NAMES), bounds, None)
        block, panel = consume(target, root / "invented", verified, bounds, prefix, panel)
    return block, panel, dict(source="synthetic", release_sha256=pin,
                              engine_sha256=info["engine_sha256"], history=history,
                              python=info["python"])


def synthetic(target):
    block, panel, provenance = example(target)
    return build(block, panel, *form(block, panel), provenance)
