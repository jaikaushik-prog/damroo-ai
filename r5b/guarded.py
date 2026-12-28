"""C4C receipt checks. Only the repository registry can grant access."""
import json
import re

from .schema import require

BLOCKS = ("validation", "reserved")
RECEIPT = {"schema", "block", "release_sha256", "aggregate_sha256", "books"}


class CalendarAuditPending(ValueError):
    """Even a matching receipt cannot currently release historical diagnostics."""


def require_calendar_contract():
    # A4C specifies observable evidence, not C4E's field names or types. No switch.
    raise CalendarAuditPending("Historical diagnostics are blocked pending C4E calendar verification.")


def absence_count(value, days, first_index):
    """A4C-2 evidence shapes, tested independently of any future field binding."""
    if value is None:
        return None
    if type(value) is int:
        require(0 <= value <= len(days), "invalid absence count")
        return value
    require(type(value) is list, "invalid absence evidence")
    indices = range(first_index, first_index+len(days))
    require(all(type(i) is int and i in indices for i in value)
            or all(type(d) is str and d in days for d in value), "invalid absence list")
    require(len(set(value)) == len(value), "duplicate absence")
    return len(value)


def verify_historical(doc, receipt, block):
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
    for value in (receipt["aggregate_sha256"], p["engine_sha256"], p["release_sha256"]):
        require(type(value) is str and re.fullmatch("[0-9a-f]{64}", value), "invalid digest")

    # Lazy imports preserve standalone synthetic use. No caller-supplied pins.
    from c1b.custody import BLOCKS as envelopes
    from fortitude.c4c import approvals
    from submission import evaluation

    registry = approvals.APPROVED
    require(len(registry) == 1, "a single owner approval is required")
    evaluation.authorise(doc, receipt["aggregate_sha256"], approved=registry)
    start, end = envelopes[block]
    require(doc["calendar"] and all(start <= d <= end for d in doc["calendar"]),
            "calendar outside target")
    evaluation.verify(doc)


def analyze_authorized(aggregate, receipt, *, block):
    """Check the same private in-memory snapshot that will supply every statistic."""
    from .diagnostics import _analyze

    try:
        from submission.evaluation import parse

        # S3B rejects duplicate keys, including collisions on JSON conversion.
        doc, proof = parse(json.dumps([aggregate, receipt], allow_nan=False))
        return _analyze(doc, authorization=(proof, block))
    except CalendarAuditPending:
        raise
    except (ImportError, OSError, TypeError, ValueError, KeyError, IndexError, ArithmeticError,
            AttributeError, RecursionError):
        raise ValueError("C4C authorization or verification failed") from None
