"""Completed-session factor snapshots. No data readers, gate model or ledger."""
from collections import deque
from dataclasses import asdict, dataclass
from datetime import date as iso_date
from decimal import Decimal, ROUND_HALF_UP
from math import fsum
from statistics import median

from .events import ShockClock, defence, event_score, excursion, log_levels, recovery
from .formation import Momentum, burst, residual, risk
from .returns import EMPTY, Tape, adjacent, references

ABSENT = Tape()


def prior_basket(trailing):
    """Use only the 60 *previous* regular dates, including any missing dates."""
    values = {}
    for key, slots in trailing.items():
        if len(slots) != 60:
            continue
        valid = [x for x in slots if x is not None]
        if len(valid) >= 54:
            values[key] = median(valid)
    order = sorted(values, key=lambda key: (-values[key], key))
    return set(order[:100]), values


def joint(names3, names4):
    common = len(names3 & names4)
    return {"f3": len(names3), "f4": len(names4), "both": common, "passes": common >= 60}


def feasibility(outcomes):
    """Caller supplies the full structural denominator, including failures."""
    n = len(outcomes)
    successes = sum(outcomes)
    return dict(dates=n, successes=successes, share=successes / n if n else None,
                passes=5 * successes >= 4 * n if n else None)


def _money(x):
    if x is None:
        return None
    return str(Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


@dataclass(frozen=True)
class Gates:
    market_available: bool
    f5: bool | None
    simple: bool | None

    def __post_init__(self):
        if type(self.market_available) is not bool:
            raise ValueError("market_available must be explicit")
        for value in (self.f5, self.simple):
            if type(value) is not bool and (self.market_available or value is not None):
                raise ValueError("supply both admission decisions or mark the market unavailable")


class _History:
    def __init__(self):
        self.close = None
        self.absent = 0
        self.traded = deque(maxlen=60)
        self.daily = Momentum()
        self.bursts = deque(maxlen=60)
        self.events = deque(maxlen=126)
        self.latest = {}

    def advance(self, day, tape, grid, path, reference, shock, trip):
        r, gap, *moves = path
        market, market_gap, *benchmark = reference
        point = self.daily.advance(day, r, market)
        beta = point.fit.slope
        self.close = tape.close
        self.absent = self.absent + 1 if tape.close is None and tape.opening is None else 0
        self.latest = dict(point=asdict(point), overnight=gap, market_gap=market_gap,
                           overnight_residual=residual(gap, market_gap, beta))
        if grid is None:
            return
        u = tuple(residual(x, m, beta) for x, m in zip(moves, benchmark))
        prior = risk(self.bursts)
        h = defence(shock, u, prior.scale, grid.usable)
        trip_score = recovery(trip, u, grid.usable)
        self.events.append((day, h, trip_score, beta, shock, trip))
        today = burst(day, u, grid.usable)
        self.bursts.append(today)
        self.traded.append(tape.turnover if tape.eligible else None)
        error = None
        if r is not None and gap is not None and None not in moves:
            error = r - fsum([gap, *moves])
        self.latest.update(bars=grid.bars, day_ok=grid.usable, reconciliation_error=error,
                           daily_reference=market, valid_reference_intervals=75 - benchmark.count(None),
                           burst=asdict(today), prior_scale=prior.scale, prior_reason=prior.reason,
                           defence=asdict(h), recovery=asdict(trip_score))

    def participation(self, position, minimum):
        return event_score([row[position].value for row in self.events], minimum)

    def snapshot(self, key, tape, prior, value, policy, regular, *, compact=False):
        formation = self.daily.scores(policy)
        scale = risk(self.bursts)
        f3 = self.participation(1, 12)
        f4 = self.participation(2, 8)
        inputs = dict(momentum=formation["momentum"], f1=formation["f1"], f2=scale.f2,
                      f3=f3["value"], f4=f4["value"], signal_close=_money(tape.close),
                      atr=_money(tape.atr), traded_value=_money(value))
        reasons = {}
        if not prior:
            reasons["prior"] = "outside_prior_basket"
        if not tape.eligible:
            reasons["identity"] = "external_screen"
        if not regular or not self.latest["day_ok"]:
            reasons["grid"] = "stock_day_screen" if regular else "non_regular_session"
        missing = [k for k, v in inputs.items() if v is None]
        details = dict(momentum=formation["reason"], f1=formation["reason"],
                       f2=scale.reason, f3=f3["reason"], f4=f4["reason"])
        reasons.update({k: details.get(k) or "missing_input" for k in missing})
        row = dict(id=key, prior=prior, eligible=tape.eligible and regular and self.latest["day_ok"],
                   missing=missing, **inputs)
        if compact:
            return row, reasons
        records = [dict(date=d, beta=beta, shock=asdict(shock), trip=asdict(trip),
                        f3=asdict(h), f4=asdict(trip_score))
                   for d, h, trip_score, beta, shock, trip in self.events
                   if h.value is not None or trip_score.value is not None]
        audit = dict(today=self.latest, formation=formation, diagnostic54=self.daily.scores(54),
                     f2=asdict(scale), complete_grids=asdict(risk(self.bursts, complete_only=True)),
                     f3=f3, f4=f4, observations=records, reasons=reasons)
        return row, audit


class Engine:
    """One pass over an explicit synthetic live calendar. Advance on outages too."""

    def __init__(self, calendar, names, *, external=False):
        self.calendar = tuple(calendar)
        self.names = tuple(sorted(names))
        if not self.names or len(set(self.names)) != len(self.names):
            raise ValueError("distinct synthetic identifiers required")
        dates = [d for d, regular in self.calendar]
        if (dates != sorted(set(dates)) or
                any(type(flag) is not bool or iso_date.fromisoformat(d).isoformat() != d
                    for d, flag in self.calendar)):
            raise ValueError("expected increasing ISO dates with regular flags")
        self.index = 0
        self.regular = self.live_after_basket = self.risk_slots = self.event_slots = 0
        self.clock = ShockClock()
        self.external = external
        self.external_close = None
        self.histories = {s: _History() for s in self.names}
        self.support = []

    def advance(self, day, quotes, *, index_tape=None, resets=()):
        if self.index >= len(self.calendar) or self.calendar[self.index][0] != day:
            raise ValueError("advance exactly one scheduled live step, even on outages")
        if not quotes.keys() <= self.histories.keys():
            raise ValueError("unknown synthetic stock")
        if self.external != (index_tape is not None):
            raise ValueError("keep one reference source, using an empty Tape on index outages")
        regular = self.calendar[self.index][1]
        # Dated identity breaks invalidate all previous observations for that key.
        for key in resets:
            if key not in self.histories:
                raise ValueError("unknown reset key")
            self.histories[key] = _History()
        self.prior, self.values = prior_basket({s: h.traded for s, h in self.histories.items()})
        self.quotes = {s: quotes.get(s, ABSENT) for s in self.names}
        grids, paths = {}, {}
        for s, tape in self.quotes.items():
            h = self.histories[s]
            if h.absent >= 20 and (tape.close is not None or tape.opening is not None):
                h = self.histories[s] = _History()
            grid = grids[s] = tape.grid() if regular else None
            paths[s] = (adjacent(h.close, tape.close), adjacent(h.close, tape.opening),
                        *(grid.moves if regular else EMPTY))
        if self.external:
            # Index observations have no trade-volume requirement.
            prices = (index_tape.opening, *index_tape.closes)
            moves = tuple(map(adjacent, prices, prices[1:])) if regular else EMPTY
            common = (adjacent(self.external_close, index_tape.close),
                      adjacent(self.external_close, index_tape.opening), *moves)
            self.external_close = index_tape.close
            refs = dict.fromkeys(self.names, common)
        else:
            common, refs = references(paths, self.prior)

        self.common_intervals = common[2:] if regular else None
        self.market = dict(daily=common[0], overnight=common[1], reference=(
            "external" if self.external else "internal_equal_weight"))
        shock = trip = None
        if regular:
            shock, moves, cuts = self.clock.advance(common[2:])
            # An independent index level can be observed again after a gap.
            # The synthetic internal basket cannot recover a lost compounding link.
            levels = ([adjacent(index_tape.opening, p) for p in prices] if self.external
                      else log_levels(common[2:]))
            trip = excursion(levels)
            self.market.update(shock=asdict(shock), trip=asdict(trip),
                               slots=[dict(move=move, **asdict(q)) for move, q in zip(moves, cuts)])
        for s, h in self.histories.items():
            h.advance(day, self.quotes[s], grids[s], paths[s], refs[s], shock, trip)
        self._advance_clocks(day, regular)
        self.index += 1

    def _advance_clocks(self, day, regular):
        # Structural opportunity, independent of observed success (R2 clock).
        if regular:
            if self.risk_slots >= 60:
                self.event_slots += 1
            if self.live_after_basket >= 126:
                self.risk_slots += 1
        if self.regular >= 60:
            self.live_after_basket += 1
        if regular:
            self.regular += 1
        if self.event_slots >= 126:
            names3 = set()
            names4 = set()
            if regular:
                for s in self.prior:
                    h = self.histories[s]
                    if h.participation(1, 12)["value"] is not None:
                        names3.add(s)
                    if h.participation(2, 8)["value"] is not None:
                        names4.add(s)
            all_scores = 0
            for s in names3 & names4:
                h = self.histories[s]
                if h.daily.scores()["f1"] is not None and risk(h.bursts).f2 is not None:
                    all_scores += 1
            self.support.append(dict(date=day, regular=regular, rebalance=self.index % 5 == 4,
                                     four_strict=all_scores, **joint(names3, names4)))

    def panel_v2(self, gates, *, minimum=60):
        """C3B consumes R3A Gates directly, including a supported vector with a null rule."""
        from r3a.policy import Gates as MarketGates

        if not self.index or minimum not in (60, 58) or not isinstance(gates, MarketGates):
            raise ValueError("expected completed session, AS8 policy and R3A gates")
        day, regular = self.calendar[self.index - 1]
        rows = [h.snapshot(s, self.quotes[s], s in self.prior, self.values.get(s),
                           minimum, regular, compact=True)[0] for s, h in self.histories.items()]
        return dict(schema="fortitude.c2b.panel.v2", date=day, stocks=rows, **gates.panel_flags())

    def snapshot(self, gates: Gates, *, minimum=60):
        if minimum not in (60, 58):
            raise ValueError("54/60 is diagnostic only")
        if not self.index:
            raise ValueError("no completed session")
        day, regular = self.calendar[self.index - 1]
        rows, audit, marks = [], {}, {}
        for s, h in self.histories.items():
            row, audit[s] = h.snapshot(s, self.quotes[s], s in self.prior,
                                       self.values.get(s), minimum, regular)
            rows.append(row)
            if row["signal_close"] is not None:
                marks[s] = row["signal_close"]
        panel = dict(date=day, stocks=rows, **asdict(gates))
        counts = {k: feasibility([d["passes"] for d in self.support if d[k]])
                  for k in ("regular", "rebalance")}
        return dict(schema="fortitude.c3a.snapshot.v1", source="synthetic",
                    policy=minimum, panel=panel, marks=marks, market=self.market,
                    eligible=sum(r["eligible"] and r["prior"] and not r["missing"] for r in rows),
                    diagnostics=audit,
                    support=dict(dates=list(self.support), **counts))
