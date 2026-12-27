"""One-time binary date router. Only this module handles the approved mixed source."""
import argparse
import hashlib
import json
import re
import shutil
import stat
import sys
from contextlib import ExitStack
from datetime import date, datetime
from pathlib import Path

START, END = date(2015, 2, 2), date(2021, 12, 31)
BLOCKS = {
    "development": [START.isoformat(), END.isoformat()],
    "validation": ["2022-01-01", "2023-12-31"],
    "reserved": ["2024-01-01", "2025-08-26"],
}
HEADER = b"date,open,high,low,close,volume"
CLOCK = re.compile(rb"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\+05:30")
DOCUMENTS = Path(__file__).resolve().parents[1]
COUNT = 497
ROWS = 79_259_890
BYTES = 4_520_167_780  # previously observed C1 top-level manifest size
ID = re.compile(r"[A-Z0-9][A-Z0-9&-]*")


class BoundaryError(Exception):
    """No row values or local paths are attached to a failure."""


def require(condition):
    if not condition:
        raise BoundaryError()


def direct(path):
    path = Path(path).absolute()
    require(".." not in path.parts)
    for p in (*reversed(path.parents), path):
        require(not p.is_symlink() and not p.is_junction())
    return path


def stamp_of(row):
    # The approved dialect has an unquoted ISO timestamp as its first field.
    # No split, decode, cast or content-dependent decision on the payload.
    if row[25:26] != b"," or not CLOCK.fullmatch(row, 0, 25):
        raise BoundaryError()
    return datetime.fromisoformat(row[:25].decode("ascii"))


def block(day):
    if START <= day <= END:
        return "development"
    if date(2022, 1, 1) <= day <= date(2023, 12, 31):
        return "validation"
    if date(2024, 1, 1) <= day <= date(2025, 8, 26):
        return "reserved"
    raise BoundaryError()


def header_ok(line):
    require(line.removeprefix(b"\xef\xbb\xbf").rstrip(b"\r\n") == HEADER)


def route_file(job):
    source, vault = job
    ident = source.stem.upper()
    require(ID.fullmatch(ident))
    checks = {k: hashlib.sha256() for k in ("source", *BLOCKS)}
    counts = dict.fromkeys(BLOCKS, 0)
    with ExitStack() as stack:
        src = stack.enter_context(source.open("rb"))
        initial = source.stat()
        head = src.readline()
        header_ok(head)
        checks["source"].update(head)
        targets = {}
        for k in BLOCKS:
            out = stack.enter_context((vault / k / (ident + ".csv")).open("xb"))
            targets[k] = out
            out.write(head)
            checks[k].update(head)
        for row in src:
            key = block(stamp_of(row).date())
            counts[key] += 1
            targets[key].write(row)
            checks[key].update(row)
            checks["source"].update(row)
        after = source.stat()
        require((initial.st_size, initial.st_mtime_ns) == (after.st_size, after.st_mtime_ns))
    return {"id": ident, "counts": counts, "sha256": {k: v.hexdigest() for k, v in checks.items()}}


def make_vault(vault):
    vault.mkdir(mode=0o700, exist_ok=False)
    for k in BLOCKS:
        (vault / k).mkdir(mode=0o700)


def route(source, vault):
    from concurrent.futures import ProcessPoolExecutor
    info = json.loads((DOCUMENTS / "outputs/c1-audit.json").read_text())
    require((info["calendar"]["first"], info["calendar"]["last"], info["raw"]["rows"],
             info["stocks"]) == (BLOCKS["development"][0], BLOCKS["reserved"][1], ROWS, COUNT))
    source, vault = direct(source), direct(vault)
    require(source.parent == DOCUMENTS and not vault.is_relative_to(DOCUMENTS))
    require(not vault.exists() and vault.parent.is_dir())
    require(not any(re.search("hold.?out|held.?out|unseen|reserved|validation", s, re.I)
                    for s in source.parts))
    files = sorted(p for p in source.iterdir() if p.suffix.lower() == ".csv")
    require(len(files) == COUNT and len({p.stem.upper() for p in files}) == COUNT)
    for p in files:
        require(ID.fullmatch(p.stem.upper()) and not re.search(
            "hold.?out|held.?out|unseen|reserved|validation", p.stem, re.I))
        require(not p.is_symlink() and not p.is_junction() and stat.S_ISREG(p.stat().st_mode))
    require(sum(p.stat().st_size for p in files) == BYTES)
    require(shutil.disk_usage(vault.parent).free > BYTES + 512_000_000)
    make_vault(vault)
    # A missing complete manifest always disables research, including after a crash.
    try:
        with ProcessPoolExecutor(3) as pool:
            items = list(pool.map(route_file, [(p, vault) for p in files]))
        require(sum(sum(i["counts"].values()) for i in items) == ROWS)
        with (vault / "manifest.json").open("x", encoding="ascii") as output:
            json.dump({"boundaries": BLOCKS, "files": items, "exceptions": []},
                      output, sort_keys=True, indent=2)
    except Exception:
        with (vault / "routing-exception.json").open("x") as out:
            json.dump({"exceptions": ["routing incomplete, research denied"]}, out)
        raise


def consent(vault):
    """Return a development allowlist. Never enumerate or open the other partitions."""
    vault = direct(vault)
    require(not vault.is_relative_to(DOCUMENTS))
    require(not (vault / "routing-exception.json").exists())
    manifest = direct(vault / "manifest.json")
    data = json.loads(manifest.read_text(encoding="ascii"))
    require(data["boundaries"] == BLOCKS and data["exceptions"] == [])
    entries = data["files"]
    require(len(entries) == COUNT and len({e["id"] for e in entries}) == COUNT)
    require(sum(sum(e["counts"].values()) for e in entries) == ROWS)
    files = []
    for e in entries:
        require(ID.fullmatch(e["id"]) and set(e["counts"]) == set(BLOCKS))
        path = direct(vault / "development" / (e["id"] + ".csv"))
        require(path.is_file() and path.stat().st_nlink == 1)
        files.append((path, e["counts"]["development"], e["sha256"]["development"]))
    return files, data


def guarded(stream):
    """Validate the date before exposing any payload to a development consumer."""
    header_ok(stream.readline())
    for line in stream:
        stamp = stamp_of(line)
        require(START <= stamp.date() <= END)
        yield stamp, line[26:]


def development(job):
    path, expected, digest = job
    require(path.parent.name == "development" and ID.fullmatch(path.stem))
    with path.open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == digest)
        stream.seek(0)
        count = 0
        for stamp, payload in guarded(stream):
            count += 1
            yield stamp, payload
        require(count == expected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--vault", type=Path, required=True)
    args = parser.parse_args()
    try:
        route(args.source, args.vault)
    except Exception as exc:
        sys.exit(f"Custody incomplete ({type(exc).__name__}). No research permission.")
    print("Custody complete. The research allowlist admits development only.")
