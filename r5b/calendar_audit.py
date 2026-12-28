"""C4E record absence on the original clock. No date is removed or filled."""
from datetime import date

FIELDS = ("history_unobserved", "target_unobserved")
REVIEW_SCHEMA = "fortitude.r5d.calendar.v1"


def require(ok):
    if not ok:
        raise ValueError("inconsistent C4E calendar evidence")


def dates(values):
    """Validate as received. Sorting or deduplicating would conceal a defect."""
    require(type(values) is list)
    previous = ""
    for day in values:
        require(type(day) is str and day > previous and date.fromisoformat(day).isoformat() == day)
        previous = day
    return values


def check_evidence(doc, *, history=None):
    """Only legacy synthetic inputs may lack both record-presence masks."""
    audit, days, first = doc["audit"], dates(doc["calendar"]), doc["first_index"]
    require(days and type(first) is int and first >= 0)
    if history is None:
        require(doc["provenance"]["source"] == "synthetic")
        if (all(k not in audit for k in FIELDS)
                or all(k in audit and audit[k] is None for k in FIELDS)):
            return {"status": "unavailable", "reason": "no_record_presence_masks"}
    require(all(k in audit for k in FIELDS))
    before, inside = (dates(audit[k]) for k in FIELDS)
    require(len(before) <= first and all(day < days[0] for day in before))
    require(set(inside) <= set(days))
    if history is not None:
        require(set(before) <= set(history))
    return dict(status="synthetic" if history is None else "verified",
                history_sessions=first, target_sessions=len(days),
                history_unobserved_count=len(before), target_unobserved_count=len(inside))


def verify_clock(doc, review, envelopes):
    """Compare to the independent record after both documents have been authenticated."""
    require(set(review) == {"schema", "block", "release_sha256", "history", "target", *FIELDS})
    require(review["schema"] == REVIEW_SCHEMA and review["block"] == doc["block"])
    require(review["release_sha256"] == doc["provenance"]["release_sha256"])
    history, target = dates(review["history"]), dates(review["target"])
    first = doc["first_index"]
    require(history and target and history[-1] < target[0])
    require(len(history) == first and target == doc["calendar"])
    # The reserved prefix also contains all preceding validation feature sessions.
    parts = [envelopes[name] for name in doc["provenance"]["history"]]
    counts = [sum(start <= d <= end for d in history) for start, end in parts]
    require(all(counts) and sum(counts) == first)
    result = check_evidence(doc, history=history)
    for field in FIELDS:
        require(dates(review[field]) == doc["audit"][field])

    # Both real targets follow warm-up. Even an outage consumes its live index.
    signals = [i for i in range(first-1, first+len(target)) if i % 5 == 4]
    require(doc["signals"] == signals)
    return result
