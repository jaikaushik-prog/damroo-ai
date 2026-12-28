"""Stage a non-live C4C record from existing metadata. Never inspect target streams."""
from datetime import date
import re
import secrets
import sys

from c1b import custody
from c1b.custody import direct, require
from fortitude.c3b.guarded import installation
from fortitude.c4a.__main__ import encode
from fortitude.c4b import adapter as base
from fortitude.c4b.engine import Window, development_clock
from fortitude.c4b.inputs import calendar, document
from fortitude.c4c.adapter import preflight
from .inputs import validation


def reference():
    # These independent scripts use sibling imports when run as commands.
    sys.path.insert(0, str(base.ROOT / "review_tests"))
    try:
        import a4e_calendar as a4e
    finally:
        sys.path.pop(0)
    rows = a4e.calendar()
    require(base.digest(rows) == "b9dcfcfd3365e320ac5580bdd91b3f08ae0c96ffb347c54788149f47807d7234")
    return rows, a4e.decisions(rows)


def check_window(prefix, earlier, target, expected):
    lo = len(prefix) + len(earlier)
    w = Window("reserved", lo, prefix + earlier + target)
    require(lo == 2207 and len(target) == 412 and sum(len(s.slots) for s in target) == 30729)
    triples = [tuple(str(w.sessions[i+j].day) if i+j < w.stop else None
                     for j in (0, 1, 6)) for i in w.signals]
    require(triples == expected and len(triples) == 82 and sum(map(w.owns, w.signals)) == 81)


def candidate(release, rows, manifest, new_id, info):
    original = release["inputs"]
    require(new_id != original["id"] and original["target"] == "validation")
    part = dict(name="reserved", manifest=base.digest(manifest), calendar=base.digest(rows))
    desc = dict(original, id=new_id, history=["development", "validation"],
                target="reserved", parts=[*original["parts"], part])
    base.validate_record(desc, "reserved", dict(engine_sha256=info["c4b_sha256"], python=info["python"]))
    return dict(release, inputs=desc)


def stage():
    root, _, release, _, signed = validation()
    info = preflight()
    vault, jobs = installation()
    same, routing = custody.consent(vault)
    require(same == jobs)
    keys = [job[0].stem for job in jobs]
    prefix = development_clock()
    require(release["inputs"]["prefix_sha256"] == base.projection(jobs, prefix))
    bounds = {k: tuple(map(date.fromisoformat, custody.BLOCKS[k])) for k in ("validation", "reserved")}
    (part,) = base.approved_parts(root, release["inputs"], keys, bounds, routing)
    _, earlier, old_manifest = part
    require(signed["history"] == [str(s.day) for s in prefix])
    require(signed["target"] == [str(s.day) for s in earlier])
    rows, expected = reference()
    check_window(prefix, earlier, calendar(rows, bounds["reserved"]), expected)
    # The sole source of the proposed target inventory is the original routing receipt.
    manifest = [[r["id"], r["counts"]["reserved"], r["sha256"]["reserved"]]
                for r in routing["files"]]
    require(len(keys) == 497 and [row[0] for row in manifest] == keys)
    require(all(type(n) is int and n >= 0 and re.fullmatch("[0-9a-f]{64}", h)
                for _, n, h in manifest))
    new_id = "C4C-RES-20240101-20250826-" + secrets.token_hex(8)
    record = candidate(release, rows, manifest, new_id, info)
    dest = direct(root.parent / "C5B-reserved-draft")
    require(dest.parent == root.parent and not dest.is_relative_to(vault))
    dest.mkdir(exist_ok=False)
    # A staging directory has no runner binding. Never create a live target directory.
    files = {"validation.calendar": base.session_rows(earlier), "validation.manifest": old_manifest,
             "reserved.calendar": rows, "reserved.manifest": manifest, "release": record}
    for name, value in files.items():
        path = direct(dest / (name + ".json"))
        with path.open("xb") as stream:
            stream.write(encode(value).encode("ascii"))
        require(document(path, base.digest(value)) == value)
    parts = base.approved_parts(dest, record["inputs"], keys, bounds, routing)
    check_window(prefix, parts[0][1], parts[1][1], expected)
    # Deliberately incomplete and incompatible with a signed R5D review.
    draft = dict(schema="fortitude.c5b.preparation.v1", status="UNSIGNED",
                 release_sha256=base.digest(record), release_id=new_id,
                 history=signed["history"] + signed["target"],
                 history_unobserved=signed["history_unobserved"] + signed["target_unobserved"],
                 target=[s[0] for s in rows], target_unobserved=None,
                 review_sha256=None, operator_approval=False)
    with direct(dest / "PENDING.json").open("xb") as stream:
        stream.write(encode(draft).encode("ascii"))
    return dest


if __name__ == "__main__":
    if len(sys.argv) != 1:
        sys.exit(2)
    try:
        stage()
    except Exception as exc:
        sys.exit("Metadata preparation stopped. " + type(exc).__name__)
    print("Metadata staged outside the live release. Independent sign-off and grant pending.")
