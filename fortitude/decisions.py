"""Point-in-time synthetic selection. No access to prints, future labels or cash."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from itertools import groupby

from .ledger import fields, paise, require, symbol


FOUR = ("f1", "f2", "f3", "f4")
SCORES = ("momentum", *FOUR)
INPUTS = (*SCORES, "signal_close", "atr", "traded_value")
# (shortlist key, local rank columns, admission switch)
ARMS = {
    "M": ("momentum", ("momentum",), None),
    "B": ("f1", ("f1",), "f5"),
    "F": ("f1", FOUR, "f5"),
    "MG": ("momentum", ("momentum",), "f5"),
    "U": ("f1", FOUR, None),
    "R": ("f1", FOUR, "simple"),
    "O1": (None, FOUR[1:], "f5"),
    "O2": ("f1", ("f1", "f3", "f4"), "f5"),
    "O3": ("f1", ("f1", "f2", "f4"), "f5"),
    "O4": ("f1", ("f1", "f2", "f3"), "f5"),
    "O5": ("f1", FOUR, None),
}


def score(value):
    require(type(value) in (str, int, Decimal, float), "invalid score type")
    try:
        x = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("invalid score") from exc
    require(x.is_finite() and abs(x.adjusted()) <= 100, "invalid score")
    return Fraction(x)


def ranks(values):
    """Ascending midrank scaled to [0,1]. Exact fractions until serialization."""
    if len(values) == 1:
        return {next(iter(values)): Fraction(1, 2)}
    result = {}
    start = 0
    for _, group in groupby(sorted(values, key=values.get), key=values.get):
        ids = list(group)
        rank = Fraction(2 * start + len(ids) - 1, 2 * (len(values) - 1))
        result.update(dict.fromkeys(ids, rank))
        start += len(ids)
    return result


@dataclass
class Panel:
    audit: dict
    values: dict
    stocks: dict

    def rank(self, arm):
        screen, columns, _ = ARMS[arm]
        ids = self.audit["mask"]
        if self.audit["reason"]:
            ids = []
        if screen:
            cap = (3 * len(ids) + 9) // 10
            ordered = sorted(ids, key=lambda s: (-self.values[s][screen], s))
            ids = [s for s in ordered[:cap] if self.values[s][screen] > 0]
        local = {c: ranks({s: self.values[s][c] for s in ids}) for c in columns}
        mean = {s: sum(local[c][s] for c in columns) / len(columns) for s in ids}
        order = sorted(ids, key=lambda s: (-mean[s], s))
        return [{"id": s, "score": float(mean[s]),
                 "ranks": {c: float(local[c][s]) for c in columns}} for s in order]

    def decide(self, arm):
        _, _, gate = ARMS[arm]
        ranking = self.rank(arm)
        selected = [item["id"] for item in ranking[:10]]
        reason = self.audit["reason"]
        if not reason and not selected:
            reason = "EMPTY_SHORTLIST"
        if not reason and gate:
            if self.audit[gate] is None:
                reason = "ABSTAIN"
            elif self.audit[gate] is False:
                reason = gate.upper() + "_BLOCK"
        orders = [] if reason else [
            {"symbol": s, "priority": i, "cohort_date": self.audit["date"],
             "atr": self.stocks[s]["atr"], "traded_value": self.stocks[s]["traded_value"]}
            for i, s in enumerate(selected, 1)]
        return {"date": self.audit["date"], "ranking": ranking, "selected": selected,
                "reason": reason or "ADMIT"}, orders


def freeze(day, data, marks, boundary):
    """C2B v1 keeps the original boolean validation."""
    return _freeze(day, data, marks, boundary, False)


def freeze_v2(day, data, marks, boundary, gates):
    """Consume a C3A v2 panel and the matching R3A companion record."""
    from r3a.policy import Gates

    require(isinstance(gates, Gates) and data.get("schema") == "fortitude.c2b.panel.v2"
            and data["date"] == day, "expected matching v2 gates and panel")
    require(all(data[k] is v for k, v in gates.panel_flags().items()), "gate flags disagree")
    return _freeze(day, {k: v for k, v in data.items() if k != "schema"}, marks, boundary, True)


def _freeze(day, data, marks, boundary, nullable):
    if data is None:
        data = dict(date=day, stocks=[], market_available=False, f5=None, simple=None)
        missing_day = True
    else:
        missing_day = False
    fields(data, "date stocks market_available f5 simple")
    available = data["market_available"]
    require(type(available) is bool and isinstance(data["stocks"], list), "invalid panel")
    for gate in ("f5", "simple"):
        require(type(data[gate]) is bool or ((nullable or not available) and data[gate] is None),
                "expected predetermined gate decisions")
    stocks, values, excluded = {}, {}, {}
    prior = 0
    for row in data["stocks"]:
        fields(row, "id prior eligible missing " + " ".join(INPUTS))
        s = symbol(row["id"])
        require(s not in stocks, "duplicate security in panel")
        stocks[s] = row
        require(type(row["prior"]) is bool and type(row["eligible"]) is bool, "invalid flags")
        require(isinstance(row["missing"], list) and all(k in INPUTS for k in row["missing"]),
                "invalid missingness list")
        prior += int(row["prior"])
        reasons = set(row["missing"])
        reasons.update(k for k in INPUTS if row.get(k) is None)
        if not row["prior"]:
            reasons.add("OUTSIDE_PRIOR")
        if not row["eligible"]:
            reasons.add("INELIGIBLE")
        if marks.get(s) is None:
            reasons.add("NO_MARK")
        elif "signal_close" not in reasons:
            require(paise(marks[s]) == paise(row["signal_close"]), "conflicting signal close")
        if reasons:
            excluded[s] = sorted(reasons)
            continue
        paise(row["atr"])
        paise(row["traded_value"], zero=True)
        values[s] = {k: score(row[k]) for k in SCORES}
    require(prior <= 100, "prior basket exceeds 100")
    reason = ("BLOCK_BOUNDARY" if boundary else "MISSING_PANEL" if missing_day else
              "MARKET_UNAVAILABLE" if not available else
              "INSUFFICIENT_COVERAGE" if len(values) < 60 else None)
    return Panel({"date": day, "prior_count": prior, "mask": sorted(values),
                  "excluded": excluded, "reason": reason, "market_available": available,
                  "f5": data["f5"], "simple": data["simple"]}, values, stocks)
