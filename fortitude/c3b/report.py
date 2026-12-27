"""Consume daily C2A buffers. Historical output contains no security-level fields."""
from collections import Counter
from datetime import date
from fractions import Fraction
from math import sqrt
from statistics import fmean, stdev

from ..ledger import Ledger, fee, money, paise, require


def cash(x):
    return paise(x, zero=True)


def metrics(daily, initial, fees, unresolved):
    # Gross is the same executed quantities with charges added back, never a re-fit.
    names = ("gross_return", "net_return", "cagr", "volatility", "sharpe",
             "max_drawdown", "winning_days", "win_rate", "mean_exposure", "turnover")
    if unresolved or not daily or any(d["nav_paise"] is None for d in daily):
        return dict.fromkeys(names)
    returns = [d["net"] for d in daily]
    final = daily[-1]["nav_paise"]
    years = ((date.fromisoformat(daily[-1]["date"]) -
              date.fromisoformat(daily[0]["date"])).days + 1) / 365.25
    sd = stdev(returns) if len(returns) > 1 else None
    wins = sum(r > 0 for r in returns)
    return dict(gross_return=(final + fees - initial) / initial, net_return=(final - initial) / initial,
                cagr=(final / initial) ** (1 / years) - 1,
                volatility=None if sd is None else sd * sqrt(252),
                sharpe=fmean(returns) / sd * sqrt(252) if sd else None,
                max_drawdown=max(d["drawdown"] for d in daily), winning_days=wins,
                win_rate=wins / len(returns), mean_exposure=fmean(d["exposure"] for d in daily),
                turnover=sum(d["turnover"] for d in daily))


def months(daily, first_partial, last_partial, unresolved):
    groups = {}
    for d in daily:
        groups.setdefault(d["date"][:7], []).append(d)
    results = []
    for period, days in groups.items():
        full = not ((first_partial and period == daily[0]["date"][:7]) or
                    (last_partial and period == daily[-1]["date"][:7]))
        first, last = days[0]["previous_paise"], days[-1]["nav_paise"]
        valid = first is not None and all(d["nav_paise"] is not None for d in days)
        if unresolved and period == daily[-1]["date"][:7]:
            valid = False
        results.append(dict(month=period, full=full, live=len(days),
                            pnl_paise=last - first if valid else None,
                            net=(last - first) / first if valid else None,
                            target=last * 100 >= 101 * first if full and valid else None))
    return results


class Book:
    """A single continuous book for one coverage, cost and arm."""
    def __init__(self, cfg, bps, delayed, trace):
        self.initial = self.previous = cfg["initial_paise"]
        self.ledger = Ledger(dict(initial_cash=money(self.initial),
                                  halt_mode=cfg["halt_mode"],
                                  same_open_proceeds=cfg["same_open_proceeds"]), {},
                             bps=bps, max_positions=cfg["max_positions"], delayed=delayed)
        self.counts = Counter()
        self.trace = [] if trace else None
        self.daily = []
        self.halts = []
        self.reasons = Counter()
        self.flow = self.notional = 0
        self.quantities = Counter()
        self.basis = {}
        self.budget = {}
        self.planned = {}

    def _event(self, event):
        action, s = event["action"], event["symbol"]
        self.reasons[action + "/" + event["reason"]] += 1
        if action == "HALT":
            self.halts.append(event["instant"][:10])
        if action in ("CANCEL", "DEFER"):
            self.counts["rejected_entries" if action == "CANCEL" else "blocked_exit_events"] += 1
        if action not in ("BUY", "SELL"):
            return 0
        qty = event["quantity"]
        gross, cost = qty * cash(event["price"]), cash(event["charge"])
        require(event["tradable"] and fee(gross, self.ledger.bps) == cost, "fill or fee mismatch")
        self.counts["trades"] += 1
        self.counts[action.lower()] += 1
        self.notional += gross
        self.flow += (gross if action == "SELL" else -gross) - cost
        if action == "BUY":
            self.basis[s] = self.basis.get(s, 0) + gross + cost
            self.budget[s] = self.planned[s]
            self.quantities[s] += qty
        else:
            before = self.quantities[s]
            require(before >= qty, "negative position")
            basis = self.basis[s] * Fraction(qty, before)
            self.basis[s] -= basis
            self.quantities[s] -= qty
            if event["reason"].startswith("STOP"):
                self.counts["stop_sales"] += 1
                self.counts["gap_through_stop"] += cash(event["overshoot"]) > 0
                self.counts["stop_risk_breaches"] += basis - gross + cost > self.budget[s]
        return gross

    def step(self, day, groups, marks, instruction, gate, eligible):
        ledger = self.ledger
        session = dict(date=day, marks=marks)
        if instruction is not None:
            decision, orders = instruction
            self.counts["scheduled"] += 1
            self.counts["eligible"] += eligible
            self.counts["rule_admits"] += decision["reason"] == "ADMIT"
            self.counts["vetoes"] += gate["decision"] == "DISCRETIONARY_BLOCK"
            self.counts["abstentions"] += gate["decision"] == "ABSTAIN"
            self.counts["missing_market"] += gate["missing_reason"] == "MISSING_CURRENT_MARKET"
            self.counts["missing_history"] += gate["missing_reason"] == "INSUFFICIENT_HISTORY"
            self.counts["fallback"] += gate["fallback"] is not None
            self.reasons["SIGNAL/" + decision["reason"]] += 1
            if orders:
                session["orders"] = orders
        fees = ledger.fees
        ledger.step(session, groups)
        close = ledger.closes.pop()
        events, ledger.events = ledger.events, []
        value = sum(self._event(e) for e in events)
        nav = None if close["stale"] else cash(close["confirmed_nav"])
        if instruction is not None:
            admitted = False
            for order in close["orders"]:
                if order["reason"] in ("ENTRY", "RETAIN", "REDUCE") and order["target"]:
                    self.planned[order["symbol"]] = Fraction(nav, 200)
                    admitted = True
                self.reasons["ORDER/" + order["reason"]] += 1
            self.counts["admitted_cohorts"] += admitted
        require(self.initial + self.flow == ledger.cash, "cash conservation")
        require(dict(+self.quantities) == close["holdings"], "quantity conservation")
        require(ledger.cash + sum(p.qty * p.mark for p in ledger.book.values()) == cash(close["nav"]),
                "equity conservation")
        self.counts["stale_days"] += nav is None
        self.daily.append(dict(date=day, nav_paise=nav, previous_paise=self.previous,
                               cash_paise=ledger.cash, holdings=len(ledger.book),
                               net=nav / self.previous - 1 if nav is not None and self.previous else None,
                               exposure=(nav - ledger.cash) / nav if nav else None,
                               drawdown=(ledger.peak - nav) / ledger.peak if nav is not None else None,
                               turnover=value / self.previous if self.previous else None,
                               charges_paise=ledger.fees - fees))
        self.previous = nav
        if self.trace is not None:
            self.trace.append(dict(date=day, decision=instruction[0] if instruction else None,
                                   gate=gate, events=events, close=close))

    def finish(self, first_partial, last_partial):
        ledger = self.ledger
        unresolved = bool(ledger.book or ledger.exits or ledger.entries)
        monthly = months(self.daily, first_partial, last_partial, unresolved)
        observed = [m["target"] for m in monthly if m["target"] is not None]
        totals = {k: self.counts[k] for k in (
            "scheduled eligible rule_admits admitted_cohorts vetoes abstentions missing_market "
            "missing_history fallback trades buy sell rejected_entries blocked_exit_events "
            "stop_sales gap_through_stop stop_risk_breaches stale_days").split()}
        result = dict(**totals, **metrics(self.daily, self.initial, ledger.fees, unresolved),
                      valid=not unresolved and not totals["stale_days"],
                      starting_paise=self.initial, ending_paise=self.previous,
                      win_denominator=len(self.daily), notional_paise=self.notional,
                      charges_paise=ledger.fees, unclosed=len(ledger.book),
                      pending_exits=len(ledger.exits), pending_buys=len(ledger.entries),
                      stale_at_end=sum(p.stale for p in ledger.book.values()),
                      halt_dates=self.halts, reasons=dict(self.reasons), monthly=monthly,
                      target_hits=sum(observed), target_months=len(observed),
                      target_share=sum(observed) / len(observed) if observed else None)
        if self.trace is not None:
            result.update(trace=self.trace, daily=self.daily)
        return result


def contrasts(arms):
    base = arms["F"]["net_return"]
    return {"F-" + a: base - arms[a]["net_return"] if base is not None and
            arms[a]["net_return"] is not None else None for a in arms if a != "F"}
