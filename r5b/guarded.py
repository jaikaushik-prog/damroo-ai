"""C4C receipt checks. Only the repository registry can grant access."""
import json
import re

from .calendar_audit import FIELDS, verify_clock
from .schema import require

BLOCKS = ("validation", "reserved")
RECEIPT = {"schema", "block", "release_sha256", "aggregate_sha256", "books"}


def verify_historical(doc, receipt, block, review, review_sha256):
    """Bind the requested block to the unmodified C4C document and stdout receipt."""
    require(block in BLOCKS and doc["block"] == block, "wrong target")
    require(doc["schema"] == "fortitude.c4c.aggregate.v1", "wrong aggregate schema")
    p = doc["provenance"]
    require(p["source"] == "historical", "historical provenance required")
    expected = ["development"] if block == "validation" else ["development", "validation"]
    require(p["history"] == expected, "wrong feature history")
    require(type(receipt) is dict and set(receipt) == RECEIPT, "full receipt required")
    require(receipt["schema"] == "fortitude.c4c.receipt.v1", "wrong receipt schema")
    require(receipt["block"] == block and receipt["release_sha256"] == p["release_sha256"],
            "receipt target or release mismatch")
    require(type(receipt["books"]) is int and receipt["books"] == len(doc["books"]) == 120,
            "wrong book count")
    for value in (receipt["aggregate_sha256"], p["engine_sha256"], p["release_sha256"], review_sha256):
        require(type(value) is str and re.fullmatch("[0-9a-f]{64}", value), "invalid digest")

    # Only the independently reviewed calendar digest comes from the operator.
    from c1b.custody import BLOCKS as envelopes
    from fortitude.c4b.adapter import digest
    from fortitude.c4c import approvals
    from submission import evaluation

    registry = approvals.APPROVED
    require(len(registry) == 1, "a single owner approval is required")
    evaluation.authorise(doc, receipt["aggregate_sha256"], approved=registry)
    start, end = envelopes[block]
    require(doc["calendar"] and all(start <= d <= end for d in doc["calendar"]),
            "calendar outside target")
    require(digest(review) == review_sha256, "calendar review digest mismatch")
    calendar = verify_clock(doc, review, envelopes)
    evaluation.verify(doc)
    return calendar


def analyze_authorized(aggregate, receipt, *, block, review=None, review_sha256=None):
    """Check the same private in-memory snapshot that will supply every statistic."""
    from .diagnostics import _analyze

    try:
        from submission.evaluation import parse

        # JSON encoding silently converts tuples to lists. Check the API types first.
        require(type(review) is dict and type(aggregate["calendar"]) is list, "calendar required")
        require(all(type(aggregate["audit"][k]) is list for k in FIELDS), "audit arrays required")
        require(all(type(review[k]) is list for k in (*FIELDS, "history", "target")), "review arrays required")
        # S3B rejects duplicate keys, including collisions on JSON conversion.
        doc, proof, clock = parse(json.dumps([aggregate, receipt, review], allow_nan=False))
        return _analyze(doc, authorization=(proof, block, clock, review_sha256))
    except (ImportError, OSError, TypeError, ValueError, KeyError, IndexError, ArithmeticError,
            AttributeError, RecursionError):
        raise ValueError("C4C authorization or verification failed") from None
