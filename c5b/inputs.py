"""Metadata bindings shared by the two independent, non-executing C5B commands."""
import json
import os
from pathlib import Path

from c1b import custody
from c1b.custody import direct, require
from fortitude.c4b import adapter as base
from fortitude.c4b.inputs import document
from fortitude.c4c import adapter


def validation():
    info = adapter.preflight()
    require(info["approved"] == ["validation"] and not base.APPROVED)
    pins = base.ROOT / "examples/c4c/checks.json"
    expected = json.loads(pins.read_text(encoding="ascii"))
    require(all(info[key] == expected[key] for key in
                ("engine_sha256", "c4b_sha256", "r4c_sha256", "python")))
    root = direct(Path(os.environ["TEMP"]) / "Fortitude-C4C" / "validation")
    require(not root.is_relative_to(custody.DOCUMENTS))
    require(not any((p / ".git").exists() for p in (root, *root.parents)))
    grant = adapter.APPROVED["validation"]
    release = document(root / "release.json", grant)
    require(release["schema"] == "fortitude.c4c.release.v1"
            and release["engine_sha256"] == info["engine_sha256"])
    base.validate_record(release["inputs"], "validation",
                         dict(engine_sha256=info["c4b_sha256"], python=info["python"]))
    signed = os.environ["FORTITUDE_R5D_REVIEW_SHA256"]
    review = document(root / "C4F-calendar-review.json", signed)
    require(review["schema"] == "fortitude.r5d.calendar.v1"
            and review["release_sha256"] == grant and review["block"] == "validation")
    return root, grant, release, signed, review
