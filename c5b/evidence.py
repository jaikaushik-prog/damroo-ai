"""Package only the authenticated validation aggregate and its existing analysis."""
import csv
from io import StringIO, BytesIO
import json
import re
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from c1b.custody import direct, require
from fortitude.c4b.engine import REASONS
from fortitude.c4b.inputs import document, private
from fortitude.c4b.report import KEYS, METRICS
from r5b import analyze_authorized
from r5b.schema import ARMS, GRID, PAIRS
from submission import evaluation
from .inputs import validation
from .report import render

SETTINGS = ("minimum", "execution", "fee_bp", "slippage_bp")
PRIMARY = (60, "09:20", 20, 0)
LABELS = {"W0": "Equal factor weights", "WG": "Group-balanced weights",
          "B": "F1 only", "M": "Momentum", "MG": "Momentum with gate"}
LIMITS = [
    "Exploratory simulation on as-stored prices with assumed fills. Identity, survivorship, "
    "corporate actions, traded-value units, capacity and investability remain uncertain.",
    "C1 inspected data quality and two bonus windows before the split. "
    "No previously uninspected extension is available for this submission.",
    "WG was chosen after development analysis. Validation is descriptive. The comparison "
    "cannot establish statistical superiority.",
    "A stale closing valuation makes a path provisional. An unresolved terminal holding "
    "suppresses the final return and dependent comparisons. Missing values stay unavailable.",
    "C4C v1 omits the daily market control, dated matched spreads and daily exposures. "
    "Raw intervals cannot establish adjusted alpha or equal-exposure effects.",
]


def authenticated():
    root, grant, _, signed, review = validation()

    def saved(name):
        return private(root / (grant + "." + name))

    receipt = evaluation.parse(saved("stdout.json").read_text(encoding="ascii"))
    raw = document(saved("aggregate.json"), receipt["aggregate_sha256"])
    # Reproduce only the frozen aggregate diagnostics. No runner, tape or raw stream.
    stats = analyze_authorized(raw, receipt, block="validation", review=review, review_sha256=signed)
    require(stats == evaluation.parse(saved("r5d.json").read_text(encoding="ascii")))
    require(evaluation.render(raw, evaluation.verify(raw)) == saved("s3b.txt").read_text(encoding="utf8"))
    return root, raw, stats


def project_book(b):
    # Explicit fields prevent unreviewed additions, identifiers or daily paths escaping.
    out = {k: b[k] for k in [*KEYS, "arm", *METRICS[:-1], "gross"]}
    reasons = b["reasons"]
    out.update(status=reasons["status"], orders=reasons["orders"], exact_roll=reasons["exact_roll"],
               decisions={k: reasons["decisions"][k] for k in REASONS})
    valid = [v for v in b["monthly"] if v is not None]
    require(len(valid) == out["measured_months"])
    out.update(positive_months=sum(v > 0 for v in valid), flat_months=valid.count(0),
               negative_months=sum(v < 0 for v in valid), missing_months=b["monthly"].count(None),
               monthly_return=b["monthly"], monthly_pnl=b["monthly_pnl"])
    out["positive_rate"] = out["positive_months"]/len(valid) if valid else None
    return out


def contrast(c, books):
    """Join both denominators and signed book differences to each R5D comparison."""
    key = tuple(c[k] for k in SETTINGS)
    a, b = (books[(*key, arm)] for arm in c["pair"].split("-"))

    def delta(k):
        x, y = a[k], b[k]
        return None if x is None or y is None else round(x-y, 9)

    diff = {k: delta(k) for k in ("fees", "slippage", "turnover", "max_drawdown", "volatility",
                                  "sharpe", "buys", "sells", "loss_breaches", "stop", "target_rate",
                                  "positive_rate", "sell_win_rate")}
    counts = [{k: book[k] for k in ("arm", "positive_months", "target_months", "measured_months",
                                     "wins", "sells")} for book in (a, b)]
    return dict(c, delta=diff, counts=counts)


def project(raw, stats):
    require(raw["block"] == "validation" and raw["provenance"]["source"] == "historical")
    require(stats["block"] == "validation" and stats["calendar_audit"]["status"] == "verified")
    require(raw["months"] == [f"{y}-{m:02}" for y in (2022, 2023) for m in range(1, 13)])
    data = evaluation.view(raw)
    books = [project_book(data[(*key, "ATR", arm)]) for key in GRID for arm in ARMS]
    require(len(books) == len(data) == 120)
    pairs = {(tuple(c[k] for k in SETTINGS), c["pair"]) for c in stats["comparisons"]}
    require(len(stats["comparisons"]) == 120 and
            pairs == {(key, a+"-"+b) for key in GRID for a, b in PAIRS})
    lookup = {tuple(b[k] for k in (*SETTINGS, "arm")): b for b in books}
    inside = stats["scheduled"]-stats["rejected_boundary"]
    # A4D identifies one short signal day on the fixed validation clock.
    require(raw["calendar"].index("2023-11-12")+raw["first_index"] in raw["signals"])
    require(inside == 98)
    coverage = {q: stats["coverage"][q] for q in ("60", "58")}
    matched = {}
    for q in coverage:
        rows = raw["audit"]["coverage"][q]["matched"]
        matched[q] = {t: {a: rows[t]["means_bp"][a] for a in ("WG", "W0", "B", "M")}
                      for t in ("09:20", "09:25")}
    return dict(schema="fortitude.c5b.validation.v1", block="validation",
                period=["2022-01-01", "2023-12-31"], timezone="IST",
                evidence="historical_simulation", interpretation="descriptive",
                engine_revision="75ee3d93243b317457b5dccdf2904cf000d642c6",
                protocol="R5A", starting_nav=100,
                strategies=LABELS, coefficients={"W0": [1, 1, 1, 1], "WG": [2, 2, 1, 1]},
                primary=dict(zip(SETTINGS, PRIMARY), pair="WG-W0", sizing="ATR"),
                units=dict(rates="fraction", turnover="two-sided notional / starting NAV",
                           amounts="NAV units", bp="basis points", pp="percentage points",
                           pct="percent", clock="IST", costs="per executed side"),
                in_bounds=inside, max_opening_opportunities=inside-1,
                comparisons=[contrast(c, lookup) for c in stats["comparisons"]],
                months=raw["months"], books=books, coverage=coverage,
                **{k: stats[k] for k in ("sessions", "scheduled", "rejected_boundary",
                    "bootstrap", "robustness", "unsupported")},
                calendar_counts={k: stats["calendar_audit"][k] for k in
                    ("target_sessions", "target_unobserved_count", "history_sessions",
                     "history_unobserved_count")},
                coverage_contrast=stats["coverage"]["WG_60_minus_58"],
                matched_columns_bp=raw["matched_columns_bp"],
                matched_means_bp=matched,
                uncertainty=dict(lags=[5, 20, 40], primary_lag=20, level=.95,
                                 measure="paired daily mean difference in bp"),
                limitations=LIMITS)


def table(rows):
    stream = StringIO(newline="")
    first = rows[0]
    writer = csv.DictWriter(stream, fieldnames=list(first), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def package(doc):
    books, months = [], []
    for book in doc["books"]:
        row = {k: v for k, v in book.items() if k not in ("monthly_return", "monthly_pnl", "decisions")}
        books.append(row | {"decision_"+k: v for k, v in book["decisions"].items()})
        key = {k: book[k] for k in (*KEYS, "arm")}
        for m, rate, pnl in zip(doc["months"], book["monthly_return"], book["monthly_pnl"], strict=True):
            months.append(key | dict(month=m, net_return=rate, pnl=pnl))
    files = {"dashboard.json": json.dumps(doc, sort_keys=True, separators=(",", ":"), allow_nan=False),
             "books.csv": table(books), "monthly.csv": table(months), "report.html": render(doc)}
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, body in files.items():
            require(not re.search(r"(?i)[0-9a-f]{64}|C4C-(?:VAL|RES)-|[a-z]:[\\/]|/Users/|/home/", body))
            archive.writestr(ZipInfo(name), body.encode("utf8"), compress_type=ZIP_DEFLATED)
    return buffer.getvalue()


def export():
    root, raw, stats = authenticated()
    body = package(project(raw, stats))
    with direct(root / "C5B-review.zip").open("xb") as out:
        out.write(body)


if __name__ == "__main__":
    if len(sys.argv) != 1:
        sys.exit(2)
    try:
        export()
    except Exception as exc:
        sys.exit("Review export stopped. " + type(exc).__name__)
    print("Private C5B review archive generated. Publication pending.")
