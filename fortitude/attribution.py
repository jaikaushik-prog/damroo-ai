"""Reports from immutable selections and C2A traces. No order generation."""
from calendar import monthrange
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from itertools import groupby
from statistics import mean

from .ledger import OPEN, money, paise, prints, require


def cash(value):
    return paise(value, zero=True)


def signed(value):
    return ("-" if value < 0 else "") + money(abs(value))


def ratio(n, d):
    return n / d if d else None


def choice(full, base, entry, exit_):
    """Section 10. Never reselect after observing label availability."""
    k = len(full)
    require(k == len(base) == len(set(full)) == len(set(base)), "different portfolio sizes")
    added, displaced = sorted(set(full) - set(base)), sorted(set(base) - set(full))
    kept = sorted(set(full) & set(base))
    labels, failures = {}, {}
    for s in sorted(set(full) | set(base)):
        errors = []
        for name, quotes in (("entry", entry), ("exit", exit_)):
            if s not in quotes:
                errors.append("missing_" + name)
            elif not quotes[s].tradable:
                errors.append("untradable_" + name)
        if errors:
            failures[s] = errors
        else:
            labels[s] = Fraction(exit_[s].opening, entry[s].opening) - 1

    def total(names):
        return sum((labels[s] for s in names), Fraction(0)) if all(s in labels for s in names) else None

    incoming, outgoing = total(added), total(displaced)
    delta = incoming - outgoing if k and incoming is not None and outgoing is not None else None
    status = ("CASH" if not k else "INCOMPLETE" if delta is None else
              "SWITCH" if added else "NO_CHANGE")
    return {"K": k, "status": status, "added": added, "displaced": displaced, "kept": kept,
            "labels": {s: float(v) for s, v in labels.items()}, "failures": failures,
            "observable_F": len(set(full) & labels.keys()), "observable_B": len(set(base) & labels.keys()),
            "joint_complete": bool(k) and not failures,
            "changed_slots": len(added), "observed_added": len(set(added) & labels.keys()),
            "observed_displaced": len(set(displaced) & labels.keys()),
            "D": float(delta) if delta is not None else None,
            "D_over_K": float(delta / k) if delta is not None else None,
            "D_over_10": float(delta / 10) if delta is not None else None,
            "per_changed_slot": float(delta / len(added)) if delta is not None and added else None}


def selection(frozen, tape):
    rows = []
    for i, panel in frozen.items():
        info = panel.audit
        if info["reason"] == "BLOCK_BOUNDARY":
            continue
        full, base = (panel.decide(arm)[0]["selected"] for arm in ("F", "B"))
        x, y = (prints(tape[i + h].get("prints", []))[OPEN] for h in (1, 6))
        rows.append({"date": info["date"], "entry": info["entry"], "exit": info["exit"],
                     "screen": info["reason"], **choice(full, base, x, y)})
    planned = sum(r["K"] > 0 for r in rows)
    measured = sum(r["D"] is not None for r in rows)
    return {"basis": "hypothetical_gross_F_minus_B", "rows": rows,
            "coverage": {"in_block": len(rows), "cash": len(rows) - planned,
                         "planned_non_cash": planned, "measured": measured,
                         "measured_fraction": ratio(measured, planned),
                         "joint_complete": sum(r["joint_complete"] for r in rows),
                         "changed_slots": sum(r["changed_slots"] for r in rows),
                         "observable_switch_dates": sum(r["status"] == "SWITCH" for r in rows)}}


def instructions(close, decision):
    """Intent after the close. Execution outcomes remain in the event stream."""
    items, handled = [], set()
    for order in close["orders"]:
        name, delta, why = order["symbol"], order["delta"], order["reason"]
        action = {"ENTRY": "BUY", "REDUCE": "SELL", "RETAIN": "HOLD"}.get(why, "STAY_OUT")
        if action != "STAY_OUT":
            handled.add(name)
        items.append({"id": name, "action": action, "reason": why, "delta": delta})
    for s in sorted(close["holdings"].keys() - handled):
        pending = close["pending_exits"].get(s)
        items.append({"id": s, "action": "SELL" if pending else "HOLD",
                      "reason": pending["reason"] if pending else "CARRY",
                      "delta": -pending["quantity"] if pending else 0})
    block = ("HALTED" if close["halted"] else "STALE_MARK" if close["stale"] else
             decision["reason"] if decision and decision["reason"] != "ADMIT" else None)
    if block or not items:
        items.append({"id": None, "action": "STAY_OUT", "reason": block or "BETWEEN_COHORTS", "delta": 0})
    return items


def months(daily, calendar, start):
    # A same-month neighbor outside the block proves truncation. Without
    # neighboring calendar evidence edge months are conservatively partial.
    results = []
    i = start
    for month, group in groupby(daily, key=lambda d: d["date"][:7]):
        rows = list(group)
        j = i + len(rows) - 1
        first, last = date.fromisoformat(calendar[i]), date.fromisoformat(calendar[j])
        full = ((first.day == 1 or (i > 0 and calendar[i-1][:7] != month)) and
                (last.day == monthrange(last.year, last.month)[1] or
                 (j + 1 < len(calendar) and calendar[j+1][:7] != month)))
        confirmed = all(row["net_return"] is not None for row in rows)
        result = {"month": month, "full": full, "sessions": len(rows), "confirmed": confirmed,
                  "net_return": None, "pnl": None, "target_met": None}
        if confirmed:
            a, b = cash(rows[0]["previous_nav"]), cash(rows[-1]["confirmed_nav"])
            result.update(net_return=(b-a)/a, pnl=signed(b-a),
                          target_met=b*100 >= a*101 if full else None)
        results.append(result)
        i = j + 1
    return results


class Reconciliation:
    """Check reported movements independently. Never decide whether to fill."""
    def __init__(self, initial, bps):
        self.cash = initial
        self.bps = bps
        self.fees = 0
        self.holdings = Counter()
        self.cost = defaultdict(Fraction)
        self.budget = defaultdict(Fraction)

    def check(self, row):
        require(self.cash == cash(row["cash"]) and self.cash >= 0 and
                0 <= cash(row["buying_power"]) <= self.cash, "cash reconciliation failed")
        require(dict(self.holdings) == row["holdings"] and len(self.holdings) <= 10,
                "position reconciliation failed")
        nav = self.cash + sum(q * cash(row["marks"][s]) for s, q in self.holdings.items())
        require(cash(row["charges_total"]) == self.fees and cash(row["nav"]) == nav,
                "fee or NAV reconciliation failed")

    def apply(self, event, previous):
        action, s, n = event["action"], event["symbol"], event["quantity"]
        gross, breach = 0, None
        cost = cash(event["charge"])
        if action in ("BUY", "SELL"):
            require(event["tradable"] and n > 0, "nontradable or empty execution")
            gross = n * cash(event["price"])
            require(cost == (gross * self.bps + 5000) // 10000, "incorrect charge")
            self.fees += cost
            if action == "BUY":
                require(previous is not None, "entry after stale mark")
                self.cash -= gross + cost
                self.cost[s] += gross + cost
                self.budget[s] += Fraction(previous * n, 200 * (self.holdings[s] + n))
                self.holdings[s] += n
            else:
                require(n <= self.holdings[s], "oversale")
                self.cash += gross - cost
                part = Fraction(n, self.holdings[s])
                basis, budget = self.cost[s] * part, self.budget[s] * part
                loss = basis - gross + cost
                if loss > budget:
                    breach = {"id": s, "instant": event["instant"], "loss_inr": float(loss/100),
                              "budget_inr": float(budget/100), "reason": event["reason"]}
                self.cost[s] -= basis
                self.budget[s] -= budget
                self.holdings[s] -= n
                if not self.holdings[s]:
                    del self.holdings[s]
        else:
            require(cost == 0, "non-fill charge")
        self.check(event)
        return gross, breach


def account(trace, decisions, calendar, start, end):
    initial = cash(trace["config"]["initial_cash"])
    check = Reconciliation(initial, trace["config"]["fee_bps_per_side"])
    by_day = {d["date"]: d for d in decisions}
    groups = defaultdict(list)
    for event in trace["events"]:
        groups[event["instant"][:10]].append(event)
    daily, breaches = [], []
    prior = initial
    total = 0
    for close in trace["closes"]:
        d = close["instant"][:10]
        decision = by_day.get(d)
        intents = instructions(close, decision)
        if decision is not None:
            decision.update(frozen=close["orders"], actions=intents)
        if d < calendar[start]:
            continue
        gross, costs = 0, 0
        events = groups.pop(d, [])
        for event in events:
            amount, breach = check.apply(event, prior)
            gross += amount
            costs += cash(event["charge"])
            if breach:
                breaches.append(breach)
        check.check(close)
        total += gross
        nav = None if close["stale"] else cash(close["confirmed_nav"])
        movement = nav - prior if nav is not None and prior else None
        daily.append({"date": d, "actions": intents,
                      **{k: close[k] for k in ("cash", "holdings", "stops", "marks", "nav", "peak",
                                               "confirmed_nav", "stale", "stale_symbols",
                                               "pending_exits", "halted")},
                      "previous_nav": money(prior), "turnover_inr": money(gross),
                      "turnover": ratio(gross, prior), "charges": money(costs),
                      "exposure": ratio(nav - check.cash, nav) if nav is not None else None,
                      "net_return": movement / prior if movement is not None else None,
                      "drawdown": (nav - cash(close["peak"])) / cash(close["peak"]) if nav is not None else None,
                      "risk_overrides": [e["reason"] for e in events if e["action"] in
                                         ("HALT", "STAY_OUT", "DEFER") or e["reason"] in
                                         ("STOP_OPEN", "STOP_TOUCH_ASSUMED", "HALT_EXIT")]})
        prior = nav  # keep the elapsed slot even when the valuation is absent
    require(not groups and [r["date"] for r in daily] == calendar[start:end+1], "session mismatch")
    monthly = months(daily, calendar, start)
    targets = [m["target_met"] for m in monthly if m["target_met"] is not None]
    last = daily[-1]
    stale = [d["date"] for d in daily if d["stale"]]
    resolved = not (stale or last["holdings"])
    exposures = [d["exposure"] for d in daily if d["exposure"] is not None]
    summary = {"reconciled": True, "complete": resolved, "sessions": len(daily),
               "ending_confirmed_nav": last["confirmed_nav"], "ending_cash": last["cash"],
               "net_return": (prior-initial)/initial if resolved else None,
               "net_pnl": signed(prior-initial) if resolved else None,
               "charges": money(check.fees), "turnover_inr": money(total),
               "mean_confirmed_exposure": mean(exposures) if exposures else None,
               "worst_confirmed_drawdown": min((d["drawdown"] for d in daily
                                                if d["drawdown"] is not None), default=None),
               "stale_dates": stale, "unresolved_holdings": last["holdings"],
               "pending_exits": last["pending_exits"], "risk_breaches": len(breaches),
               "event_counts": dict(Counter(e["action"] for e in trace["events"])),
               "halt_date": next((d["date"] for d in daily if d["halted"]), None),
               "full_months": sum(m["full"] for m in monthly),
               "evaluated_months": len(targets), "target_hits": sum(targets),
               "target_fraction": ratio(sum(targets), len(targets))}
    return {"summary": summary, "daily": daily, "monthly": monthly, "risk_breaches": breaches,
            "cohorts": decisions, "events": trace["events"]}


def compare(books):
    pairs = [("F", "B"), ("F", "M"), ("B", "MG"), ("MG", "M"), ("F", "U"), ("F", "R")]
    pairs.extend(("F", f"O{i}") for i in range(1, 6))
    pairs = [(a, b) for a, b in pairs if a in books and b in books]
    series = {f"{a}-{b}": [] for a, b in pairs}
    daily = []
    for i, ref in enumerate(next(iter(books.values()))["daily"]):
        r = {}
        for arm, book in books.items():
            day = book["daily"][i]
            require(day["date"] == ref["date"], "misaligned comparison")
            if day["net_return"] is not None:
                r[arm] = Fraction(cash(day["confirmed_nav"]), cash(day["previous_nav"])) - 1
        spreads = {}
        for a, b in pairs:
            key = f"{a}-{b}"
            gap = r[a] - r[b] if a in r and b in r else None
            spreads[key] = float(gap) if gap is not None else None
            if gap is not None:
                series[key].append(gap)
        checked = all(a in r for a in ("M", "MG", "B", "F"))
        if checked:
            require(r["F"]-r["M"] == (r["F"]-r["B"]) + (r["B"]-r["MG"]) + (r["MG"]-r["M"]),
                    "attribution identity failed")
        daily.append({"date": ref["date"], "spreads": spreads, "identity_checked": checked})
    return {"daily": daily,
            "contrasts": {k: {"paired_days": len(v), "mean_net_bp": float(mean(v)*10000) if v else None}
                          for k, v in series.items()}}
