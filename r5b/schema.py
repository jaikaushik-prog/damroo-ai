"""Join C4C tables by labels and row indices. No file or engine dependencies."""
from datetime import date
from itertools import product
from math import fsum, isfinite
import re

ARMS = ("W0", "B", "M", "MG", "WG")
COMPARATORS = ("W0", "B", "M")
PAIRS = (("WG", "W0"), ("WG", "B"), ("WG", "M"), ("W0", "B"), ("W0", "M"))
POLICIES = (60, 58)
CLOCKS = ("09:20", "09:25")
GRID = tuple(product(POLICIES, CLOCKS, (20, 40), (0, 5, 10)))
REFERENCE = ("09:20", 20, 0)
KEYS = ("minimum", "execution", "fee_bp", "slippage_bp")
MATCHED = ("gross", "limit", "net_20", "net_40")


def require(ok, message="inconsistent C4C aggregate"):
    if not ok:
        raise ValueError(message)


def number(x):
    return type(x) in (float, int) and isfinite(x)


def count(x):
    return type(x) is int and x >= 0


def agree(a, b, tol=2e-9):
    # C4C rounds NAV and differences independently to nine decimals.
    if a is None or b is None:
        require(a is b)
    else:
        require(number(a) and number(b) and abs(a-b) <= tol)


def table(doc, fields, rows, size):
    labels = doc[fields]
    require(len(set(labels)) == len(labels) and len(doc[rows]) == size)
    for row in doc[rows]:
        record = dict(zip(labels, row, strict=True))
        key = tuple(record[k] for k in KEYS)
        require(record["sizing"] == "ATR" and key in GRID)
        require(all(count(record[k]) for k in ("minimum", "fee_bp", "slippage_bp")))
        yield key, record


def check_header(doc, authorization=None):
    require(doc["schema"] == "fortitude.c4c.aggregate.v1", "wrong schema")
    p = doc["provenance"]
    if authorization is None:
        require(p["source"] == "synthetic" and doc["block"] in ("alpha", "beta"),
                "only synthetic blocks are supported")
        require(p["history"] == (["formation"] if doc["block"] == "alpha"
                                  else ["formation", "alpha"]))
    else:
        from .guarded import verify_historical

        verify_historical(doc, *authorization)
    require(isinstance(p["python"], str) and p["python"])
    for key in ("release_sha256", "engine_sha256"):
        require(re.fullmatch("[0-9a-f]{64}", p[key]))
    require(doc["starting_nav"] == 100 and doc["coefficients"] ==
            {"W0": [1, 1, 1, 1], "WG": [2, 2, 1, 1]})
    days = doc["calendar"]
    require(days and days == sorted(set(days)))
    for day in days:
        stamp = date.fromisoformat(day)
        require(stamp.isoformat() == day, "non-canonical date")
        if authorization is None:
            require(stamp.year < 2015, "invented dates only")
    require(doc["months"] == list(dict.fromkeys(d[:7] for d in days)))
    signals, first = doc["signals"], doc["first_index"]
    require(count(first) and signals == sorted(set(signals)))
    require(all(count(i) and first-1 <= i < first+len(days) and i % 5 == 4 for i in signals))
    require(doc["rejected"] == [i for i in signals if i+6 >= first+len(days)])
    audit = doc["audit"]
    require(audit["scheduled"] == len(signals) and audit["rejected_boundary"] == len(doc["rejected"]))
    require(set(audit["coverage"]) == {"60", "58"} and sorted(doc["matched_columns_bp"]) == sorted(MATCHED))


def check_book(doc, index, row, reference):
    reason = doc["reasons"][index]
    status = reason["status"]
    require(status in ("complete", "partial_marks", "unresolved"))
    require(all(count(v) for v in reason["decisions"].values())
            and sum(reason["decisions"].values()) == len(doc["signals"]))
    outcomes = ("buys", "trim", "forced_cancel", "over_limit", "missing_entry", "unfunded", "no_slot")
    require(count(reason["orders"]) and count(reason["exact_roll"]))
    require(all(count(row[k]) for k in ("selected", "no_atr", "pending_skip", *outcomes)))
    require(reason["orders"] == row["selected"] - row["no_atr"] - row["pending_skip"])
    require(reason["orders"] == reason["exact_roll"] + sum(row[k] for k in outcomes))
    require(row["halt"] is None or row["halt"] in doc["calendar"])
    require(count(row["invested_cohorts"]) and count(row["unresolved"]))
    require(row["mean_exposure"] is None or number(row["mean_exposure"]))
    pnl = doc["monthly_pnl"][index]
    rates = doc["monthly"][index]
    require(len(pnl) == len(rates) == len(doc["months"]))
    for p, r in zip(pnl, rates):
        require((p is None and r is None) or (number(p) and number(r)))
    require(count(row["stale_days"]) and row["stale_days"] <= len(doc["calendar"]))
    require((status == "unresolved") == bool(row["unresolved"]))
    if status != "unresolved":
        require((status == "partial_marks") == bool(row["stale_days"]))
    if status == "complete":
        require(None not in pnl)
    if status == "unresolved":
        require(row["net_return"] is None and row["gross"] is None)
    else:
        require(number(row["end_nav"]) and number(row["net_return"]))
        # Unit conversion of a nine-place fractional return amplifies rounding by 100.
        agree(row["net_return"]*100, row["end_nav"]-100, 5.2e-8)
        agree(row["gross"]-row["fees"]-row["slippage"], row["end_nav"]-100, 2.1e-9)
        if None not in pnl:
            agree(fsum(pnl), row["end_nav"]-100, (1+len(pnl))*1e-9)
    nav = doc["primary_nav"].get(str(index))
    if reference:
        require(isinstance(nav, list) and len(nav) == len(doc["calendar"]))
        require(all(v is None or (number(v) and v > 0) for v in nav))
        agree(nav[-1], row["end_nav"])
        require(nav.count(None) == row["stale_days"])
        if row["halt"] is not None:
            require(nav[doc["calendar"].index(row["halt"])] is not None)
        require(sum(None not in z for z in zip(nav, nav[1:])) == row["daily_pairs"])
        marks = [100] + [v for i, v in enumerate(nav) if i+1 == len(nav) or
                         doc["calendar"][i][:7] != doc["calendar"][i+1][:7]]
        for left, right, value in zip(marks, marks[1:], pnl):
            agree(value, None if None in (left, right) else right-left)
    else:
        require(nav is None)
    return row | dict(status=status, nav=nav, pnl=pnl)


def decode(doc, *, authorization=None):
    check_header(doc, authorization)
    require(len(doc["primary_nav"]) == 10)
    require(all(len(doc[key]) == 120 for key in ("reasons", "monthly", "monthly_pnl")))
    cells = {k: {} for k in GRID}
    for i, (key, row) in enumerate(table(doc, "columns", "books", 120)):
        arm = row["arm"]
        require(arm in ARMS and arm not in cells[key], "duplicate or unknown book")
        cells[key][arm] = check_book(doc, i, row, key[1:] == REFERENCE)
    gaps = dict(table(doc, "comparison_columns", "differences", 24))
    require(set(gaps) == set(GRID))
    splits = {}
    for key, row in table(doc, "halt_columns", "halt_splits", 72):
        other = row["vs"]
        require(other in COMPARATORS and (key, other) not in splits)
        agree(row["net_pp"], gaps[key]["WG-"+other+"_pp"])
        splits[key, other] = row
    if authorization is not None:
        # No historical tables reach the statistical routines until C4E is verified.
        from .guarded import require_calendar_contract

        require_calendar_contract()
    return cells, splits
