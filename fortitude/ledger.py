"""C2A synthetic portfolio. All internal monetary values are integer paise."""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import re


SCENARIO = "fortitude.c2a.scenario.v1"
TRACE = "fortitude.c2a.trace.v1"
OPEN = 9 * 60 + 15
CLOSE = 15 * 60 + 30


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, allowed):
    require(isinstance(obj, dict) and obj.keys() <= set(allowed.split()), "invalid object or unknown field")


def number(x, minimum=0):
    require(type(x) is int and x >= minimum, "invalid integer")
    return x


def symbol(x):
    require(isinstance(x, str) and re.fullmatch(r"[A-Z0-9][A-Z0-9&._-]{0,31}", x), "invalid symbol")
    return x


def paise(x, *, zero=False):
    require(type(x) in (str, int, Decimal) and re.fullmatch(r"\d{1,15}(\.\d{1,2})?", str(x)),
            "expected rupees with at most two decimals")
    return number(int(Decimal(x) * 100), 0 if zero else 1)


def money(p):
    return None if p is None else f"{p // 100}.{p % 100:02d}"


def fee(gross, bps=20):
    return (gross * bps + 5000) // 10000


def sized(equity, limit, atr, traded_value, bps=20):
    # Floor each exact rational bound in A2B v2 before taking the minimum.
    risk = equity * 10000 // (200 * (2 * atr * 10000 + 2 * bps * limit))
    return min(risk, equity // (10 * limit), traded_value // (200 * limit))


@dataclass
class Position:
    qty: int
    mark: int
    stop: int | None
    due: int
    stale: bool = False


@dataclass(frozen=True)
class Exit:
    qty: int
    reason: str
    cohort: str | None


@dataclass(frozen=True)
class Ticket:
    name: str
    target: int
    priority: int
    limit: int | None
    stop: int | None
    distance: int | None
    cohort: str


@dataclass(frozen=True)
class Print:
    opening: int
    tradable: bool
    low: int


def prints(rows):
    """Partition synthetic bars by start minute. Only the stop phase uses low."""
    require(isinstance(rows, list), "prints must be an array")
    result = {OPEN: {}}
    for r in rows:
        fields(r, "symbol instant open high low close volume tradable")
        s = symbol(r["symbol"])
        t = r["instant"]
        require(isinstance(t, str) and re.fullmatch(r"\d\d:[0-5]\d", t), "expected HH:MM IST")
        minute = int(t[:2]) * 60 + int(t[3:])
        require(OPEN <= minute < CLOSE and minute % 5 == 0, "outside the five-minute grid")
        bars = result.setdefault(minute, {})
        require(s not in bars, "duplicate print")
        require(type(r["tradable"]) is bool, "tradable must be explicit true or false")
        op = paise(r["open"])
        lo, hi, last = (paise(r.get(k, r["open"])) for k in ("low", "high", "close"))
        require(lo <= min(op, last) <= max(op, last) <= hi, "inconsistent synthetic OHLC")
        number(r.get("volume", 0))
        bars[s] = Print(op, r["tradable"], lo)
    return result


def ticket(row, day, marks, equity, bps=20):
    fields(row, "symbol quantity atr traded_value limit priority cohort_date stop stop_distance")
    name = symbol(row["symbol"])
    require(row.get("cohort_date", day) == day, "cohort date differs from decision close")
    priority = number(row.get("priority", 0))
    stop = paise(row["stop"]) if "stop" in row else None
    distance = paise(row["stop_distance"]) if "stop_distance" in row else None
    require(not (stop and distance), "choose stop or stop_distance")
    limit = marks.get(name, 0) * 102 // 100 or None
    if "limit" in row:
        require(paise(row["limit"]) == limit, "limit must equal 1.02 times close, rounded down")
    if "quantity" in row:
        require(not {"atr", "traded_value"} & row.keys(), "choose quantity or sizing")
        target = number(row["quantity"])
    else:
        require(limit and not (stop or distance), "sizing requires signal mark and uses two ATRs")
        atr = paise(row["atr"])
        target = sized(equity, limit, atr, paise(row["traded_value"], zero=True), bps)
        distance = 2 * atr
    return Ticket(name, target, priority, limit, stop, distance, day)


class Ledger:
    def __init__(self, config, positions, *, bps=20, max_positions=None, delayed=False):
        self.entry_minute = OPEN + (5 if delayed else 0)
        self.index = -1
        self.day = ""
        # C2B can request cost stress and a slot cap without changing the v1 CLI.
        require(type(bps) is int and bps in (20, 40), "unsupported fee")
        self.bps = bps
        self.max_positions = max_positions
        fields(config, "initial_cash initial_peak same_open_proceeds halt_mode")
        self.reuse = config.get("same_open_proceeds", False)
        require(type(self.reuse) is bool, "same_open_proceeds must be boolean")
        require(config.get("halt_mode", "block") == "block", "only block halts are supported")
        self.cash = self.power = paise(config.get("initial_cash", 1_000_000), zero=True)
        self.book = {}
        self.exits = {}
        self.entries = []
        self.events = []
        self.closes = []
        self.halted = False
        self.fees = 0
        require(isinstance(positions, dict), "positions must be an object")
        for name, pos in positions.items():
            fields(pos, "quantity mark stop remaining_sessions")
            left = number(pos.get("remaining_sessions", 5))
            require(left <= 5, "invalid remaining_sessions")
            p = Position(number(pos["quantity"], 1), paise(pos["mark"]),
                         paise(pos["stop"]) if "stop" in pos else None, left)
            self.book[symbol(name)] = p
            if left == 0:
                self.exits[name] = Exit(p.qty, "SCHEDULED", None)
        self.quotes = {}
        initial = self.nav()
        self.peak = paise(config["initial_peak"]) if "initial_peak" in config else initial
        require(self.peak >= initial > 0, "invalid opening NAV or peak")
        self.config = {"initial_cash": money(self.cash), "initial_peak": money(self.peak),
                       "same_open_proceeds": self.reuse, "halt_mode": "block",
                       "fee_bps_per_side": self.bps, "intrabar_stop": "assumed_fill_at_stop",
                       "entry_offset": 1, "exit_offset": 6}

    def nav(self):
        return self.cash + sum(p.qty * self.quotes.get(s, p.mark) for s, p in self.book.items())

    def state(self):
        require(0 <= self.power <= self.cash, "cash or buying power invariant")
        require(all(p.qty > 0 for p in self.book.values()), "holdings invariant")
        names = sorted(self.book)
        stale = [s for s in names if self.book[s].stale]
        return {"cash": money(self.cash), "buying_power": money(self.power),
                "holdings": {s: self.book[s].qty for s in names},
                "stops": {s: money(self.book[s].stop) for s in names},
                "marks": {s: money(self.quotes.get(s, self.book[s].mark)) for s in names},
                "nav": money(self.nav()), "peak": money(self.peak), "halted": self.halted,
                "stale": bool(stale), "stale_symbols": stale, "charges_total": money(self.fees)}

    def instant(self, minute):
        return f"{self.day}T{minute // 60:02d}:{minute % 60:02d}:00+05:30"

    def emit(self, minute, action, reason, name=None, qty=0, price=None, charge=0,
             cohort=None, **extra):
        self.events.append({"instant": self.instant(minute), "action": action, "reason": reason,
                            "symbol": name, "quantity": qty, "price": money(price),
                            "charge": money(charge), "cohort_date": cohort, **extra, **self.state()})

    def sell(self, s, minute, bar, order, *, touch=False):
        p = self.book[s]
        require(bar.tradable and 0 < order.qty <= p.qty, "invalid or nontradable sale")
        price = p.stop if touch else bar.opening
        gross = order.qty * price
        cost = fee(gross, self.bps)
        self.cash += gross - cost
        if self.reuse:
            self.power += gross - cost
        self.fees += cost
        p.qty -= order.qty
        if not p.qty:
            del self.book[s]
        self.exits.pop(s, None)
        self.emit(minute, "SELL", order.reason, s, order.qty, price, cost, order.cohort,
                  overshoot=money(max(0, (p.stop or 0) - price)), assumed_intrabar=touch,
                  tradable=bar.tradable)

    def buy(self, t, qty, bar, forced):
        p = self.book.get(t.name)
        reason = None
        if t.name in forced or t.name in self.exits:
            reason = "FORCED_EXIT"
        elif not bar or not bar.tradable:
            reason = "NOT_TRADABLE"
        elif not p and self.max_positions is not None and len(self.book) >= self.max_positions:
            # Blocked exits still occupy slots.
            reason = "SLOT_LIMIT"
        elif bar.opening > t.limit:
            reason = "ABOVE_LIMIT"
        else:
            price = bar.opening
            stop = price - t.distance if t.distance else t.stop
            gross = qty * price
            if stop is not None and not 0 < stop < price:
                reason = "INVALID_STOP"
            elif self.power * 10000 < gross * (10000 + self.bps):
                reason = "INSUFFICIENT_POWER"
        if reason:
            self.emit(self.entry_minute, "CANCEL", reason, t.name, qty, cohort=t.cohort, limit=money(t.limit))
            return
        require(bar.tradable and not self.halted and qty > 0 and
                not any(h.stale for h in self.book.values()), "invalid or nontradable buy")
        cost = fee(gross, self.bps)
        self.fees += cost
        self.cash -= gross + cost
        self.power -= gross + cost
        if p:
            p.qty += qty
            p.stop = max(p.stop or 0, stop or 0) or None
        else:
            self.book[t.name] = Position(qty, price, stop, self.index + 5)
        self.emit(self.entry_minute, "BUY", "OPEN_LIMIT", t.name, qty, price, cost, t.cohort,
                  limit=money(t.limit), tradable=bar.tradable)

    def process_open(self, minute, bars):
        self.power = self.cash
        # All quotes in this group belong to this instant. No completed-bar fields.
        self.quotes.update({s: bar.opening for s, bar in bars.items() if bar.tradable})
        forced = set()
        for s in sorted(self.book):
            p, bar = self.book[s], bars.get(s)
            order = self.exits.get(s)
            if bar and p.stop and bar.opening <= p.stop and not self.halted:
                # A non-executable opening quote can trigger a pending stop, never a fill.
                if not order or order.reason != "STOP_OPEN":
                    order = self.exits[s] = Exit(p.qty, "STOP_OPEN", order.cohort if order else None)
                    forced.add(s)
            if not order:
                continue
            if minute < self.entry_minute and order.reason in ("SCHEDULED", "REDUCE"):
                continue
            if not bar or not bar.tradable:
                if minute == self.entry_minute or s in forced:
                    self.emit(minute, "DEFER", order.reason, s, order.qty, cohort=order.cohort)
                continue
            forced.add(s)
            self.sell(s, minute, bar, order)
        self.forced_today.update(forced)
        if minute == self.entry_minute:
            for t, qty in self.entries:
                self.buy(t, qty, bars.get(t.name), self.forced_today)
            self.entries.clear()

    def process_touches(self, minute, bars):
        # The low is learned only when this bar completes. Process it before
        # the next opening instant, even when both share a clock timestamp.
        for s in sorted(bars):
            p, bar = self.book.get(s), bars[s]
            if p and p.stop and bar.tradable and bar.low <= p.stop < bar.opening:
                self.forced_today.add(s)
                self.sell(s, minute + 5, bar, Exit(p.qty, "STOP_TOUCH_ASSUMED", None), touch=True)

    def plan(self, rows, marks, blocked):
        require(isinstance(rows, list), "orders must be an array")
        tickets = [ticket(row, self.day, marks, self.nav(), self.bps) for row in rows]
        require(len({t.name for t in tickets}) == len(tickets), "duplicate cohort symbol")
        frozen = []
        for t in sorted(tickets, key=lambda x: (x.priority, x.name)):
            p = self.book.get(t.name)
            delta = t.target - (p.qty if p else 0)
            reason = blocked or ("EXIT_PENDING" if t.name in self.exits else None)
            if reason:
                if delta > 0:
                    self.emit(CLOSE, "CANCEL", reason, t.name, delta, cohort=t.cohort,
                              limit=money(t.limit))
            else:
                if p and t.target:
                    # Roll the retained units without an artificial sale and repurchase.
                    p.due = self.index + 6
                if delta > 0:
                    require(t.limit is not None, "entry requires a signal closing mark")
                    self.entries.append((t, delta))
                    reason = "ENTRY"
                elif delta < 0:
                    self.exits[t.name] = Exit(-delta, "REDUCE", self.day)
                    reason = "REDUCE"
                else:
                    reason = "RETAIN" if p else "ZERO_SIZE"
            frozen.append({"symbol": t.name, "cohort_date": self.day, "priority": t.priority,
                           "target": t.target, "delta": delta, "limit": money(t.limit),
                           "stop": money(t.stop), "stop_distance": money(t.distance),
                           "reason": reason})
        for s, p in self.book.items():
            if self.halted:
                self.exits[s] = Exit(p.qty, "HALT_EXIT", self.day)
            elif p.due <= self.index + 1 and (s not in self.exits or self.exits[s].qty < p.qty):
                self.exits[s] = Exit(p.qty, "SCHEDULED", self.day)
        return frozen

    def close(self, session):
        marks = session.get("marks", {})
        require(isinstance(marks, dict), "marks must be an object")
        marks = {symbol(s): paise(m) for s, m in marks.items() if m is not None}
        # Withholding is specific to the sale instant. A later close has no entry fills.
        self.power = self.cash
        self.quotes.clear()
        for s, p in self.book.items():
            p.stale = s not in marks
            if not p.stale:
                p.mark = marks[s]
        nav = self.nav()
        stale = any(p.stale for p in self.book.values())
        if not stale:
            self.peak = max(self.peak, nav)
            if not self.halted and nav * 100 <= self.peak * 92:
                self.halted = True
                self.emit(CLOSE, "HALT", "DRAWDOWN_8")
        blocked = "HALTED" if self.halted else "STALE_MARK" if stale else None
        if stale or (self.halted and "orders" in session):
            self.emit(CLOSE, "STAY_OUT", blocked)
        orders = self.plan(session.get("orders", []), marks, blocked)
        self.closes.append({"instant": self.instant(CLOSE), **self.state(),
                            "confirmed_nav": None if stale else money(nav), "orders": orders,
                            "pending_exits": {s: {"quantity": x.qty, "reason": x.reason}
                                              for s, x in sorted(self.exits.items())}})

    def step(self, session, groups=None):
        """Advance one live date. A streaming caller may consume and clear the two buffers."""
        fields(session, "date prints marks orders")
        day = session["date"]
        require(isinstance(day, str) and date.fromisoformat(day).isoformat() == day
                and day > self.day, "expected increasing YYYY-MM-DD dates")
        self.day = day
        self.index += 1
        self.forced_today = set()
        groups = prints(session.get("prints", [])) if groups is None else groups
        if self.entry_minute != OPEN:
            # Delayed sensitivity uses the 09:20 print for scheduled exits and buys.
            # Stop and halt obligations still take precedence at the first executable instant.
            groups = {**groups, self.entry_minute: groups.get(self.entry_minute, {})}
        for minute in sorted(groups):
            bars = groups[minute]
            self.process_open(minute, bars)
            self.process_touches(minute, bars)
        self.close(session)

    def run(self, sessions):
        require(isinstance(sessions, list) and sessions, "expected a nonempty session list")
        for session in sessions:
            self.step(session)
        return {"schema": TRACE, "source": "synthetic", "config": self.config,
                "events": self.events, "closes": self.closes}


def simulate(scenario):
    fields(scenario, "schema source config positions sessions")
    require(scenario["schema"] == SCENARIO and scenario["source"] == "synthetic",
            "expected fortitude.c2a.scenario.v1 with synthetic source")
    return Ledger(scenario.get("config", {}), scenario.get("positions", {})).run(scenario["sessions"])
