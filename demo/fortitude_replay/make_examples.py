"""Generate three deliberately synthetic close decisions and their order receipts.

No market data input. Ranking, gate inputs and future prints are illustrative.
Run with Python 3.10+ and the standard library only.
"""
import json
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
from math import sin, cos

ROOT = Path(__file__).resolve().parent
CENT = D("0.01")


def cash(value):
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def planned_quantity(equity, close, stop_distance, median_value, bps):
    """Integer size fixed at the prior close, before any opening price is known."""
    equity, close, stop_distance, median_value, bps = (
        D(str(i)) for i in [equity, close, stop_distance, median_value, bps]
    )
    if min(equity, close, stop_distance, median_value) <= 0 or not 0 <= bps < 10000:
        raise ValueError("Invalid sizing inputs")
    limit = close * D("1.02")
    rate = bps / D(10000)
    return int(min(
        D("0.005") * equity / (stop_distance + 2 * rate * limit),
        D("0.10") * equity / limit,
        D("0.005") * median_value / limit,
        equity / (limit * (1 + rate))
    ))


class CashBook:
    """Small cash ledger for replaying already determined fills on one long ticket."""

    def __init__(self, capital, bps):
        self.opening_cash = self.balance = cash(D(str(capital)))
        self.bps = D(str(bps))
        if self.balance <= 0 or not 0 <= self.bps < 10000:
            raise ValueError("Invalid cash or charge")
        self.shares = 0
        self.fills = []

    def post(self, side, quantity, price, when, reason, *, tradable=True):
        if not tradable:
            return False  # The unfilled position remains in the book.
        if side not in ("BUY", "SELL") or type(quantity) is not int or quantity < 1:
            raise ValueError("Invalid side or quantity")
        p = D(str(price))
        if not p.is_finite() or p <= 0 or p != cash(p):
            raise ValueError("Invalid print")
        delta = quantity if side == "BUY" else -quantity
        fee = cash(p * quantity * self.bps / D(10000))
        after = self.balance - p * delta - fee
        if after < 0 or self.shares + delta < 0:
            return False
        self.balance, self.shares = after, self.shares + delta
        self.fills.append(dict(side=side, qty=quantity, price=float(p), fee=float(fee),
                               time=when, reason=reason, cashAfter=float(after)))
        return True

    def close_equity(self, mark=None):
        if not self.shares:
            return self.balance
        if mark is None:
            return None
        p = D(str(mark))
        if not p.is_finite() or p <= 0:
            raise ValueError("Invalid closing price")
        return cash(self.balance + self.shares * p)

    def report(self):
        if self.shares:
            raise ValueError("Ending exposure is unresolved")
        return {"fills":self.fills, "net":float(self.balance-self.opening_cash)}


def paths():
    # Normalized illustrative prices. Both series start at 100 and finish at 112.
    # These are sketches, not inputs to a factor estimator.
    def shape(i, j):
        if j == 0:
            return (0.201*i + 0.63*sin(i*.36) + .36*sin(i*.84) + .21*cos(i*2.7)
                    + .16*sin(1.76*i) - .55*(33 <= i <= 35))
        return (.075*i + .72*sin(i*.42) + .18*sin(1.91*i) + .41*sin(i*1.14)
                + 7.6*(i>=38) - .9*(i>=49) + .45*sin(i*.2))
    def path(j):
        a,b = shape(0,j),shape(60,j)
        return [round(100+(shape(i,j)-a)+(12-(b-a))*i/60,2) for i in range(61)]
    return [path(0),path(1)]


def fixture(number, *, sale=105, blocked=False):
    """Output contract. Other than the execution ledger, these figures are examples."""
    cap, bps = 1000000, 20
    limits = dict(equity=cap, bps=bps, nameLimit=10, complete=100, shortlist=30)
    gate = dict(rvPercentile=91 if blocked else 58, breadth=32 if blocked else 61,
                allowsEntry=not blocked)
    a, b = paths()
    symbols = [
        dict(symbol="ALTO", path=a, scores=[92,87,83,90], rank=3,
             decision="STAY OUT" if blocked else "BUY",
             why="The market rule blocks new entries." if blocked else
                 "Consistent gains and strong recovery put ALTO inside the top ten."),
        dict(symbol="BRIO", path=b, scores=[94,13,54,47], rank=19,
             decision="STAY OUT",why="The market rule blocks new entries." if blocked else
             "One burst accounts for much of the gain. BRIO ranks outside the top ten.")
    ]
    ticket = None
    if not blocked:
        qty = planned_quantity(cap, 100, 5, 18360000, bps)
        book = CashBook(cap,bps)
        if not book.post("BUY",qty,100,"T+1 · 09:15","Next open within the ₹102 limit"):
            raise ValueError("Unexpected entry rejection")
        if sale<95:
            when, why = "T+2 · 09:15", "Opening gap below the ₹95 stop"
        else:
            when, why = "T+6 · 09:15", "Scheduled exit after five sessions"
        if not book.post("SELL",qty,sale,when,why):
            raise ValueError("Unexpected exit rejection")
        ticket = dict(symbol="ALTO",quantity=qty,limit=102,stopDistance=5,
                      **book.report())
    return dict(id=f"Case {number:02d}",asof="Session T · 15:30 IST",limits=limits,gate=gate,
                symbols=symbols,ticket=ticket)


def samples():
    return dict(schema="fortitude.replay.v1",source="synthetic",cases=[
        fixture(1),fixture(2,sale=92),fixture(3,blocked=True)])


def main():
    dataset = samples()
    (ROOT/"example.json").write_text(json.dumps(dataset,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    page = (ROOT/"template.html").read_text(encoding="utf-8")
    if page.count("/*EXAMPLES*/")!=1:
        raise ValueError("Missing or repeated sample marker")
    payload = json.dumps(dataset,ensure_ascii=False).replace("<","\\u003c")
    (ROOT/"Fortitude-Replay.html").write_text(page.replace("/*EXAMPLES*/",payload),encoding="utf-8")
    print("Rebuilt the synthetic examples and offline viewer.")


if __name__=="__main__":
    main()
