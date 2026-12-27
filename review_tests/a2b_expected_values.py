"""Expected-value arithmetic for the A2B v2 ledger cases.

Recomputes every cash, charge and NAV figure quoted in the eight-case
extension of A2B-ledger.md using Decimal. This checks the written
expectations only. It applies no order-processing logic and is not a
reference simulator.

Run from the project root:  python review_tests/a2b_expected_values.py
"""
import sys
from decimal import ROUND_FLOOR, ROUND_HALF_UP, Decimal as D

C = D("0.002")          # 20 bp per executed side
PAISA = D("0.01")
START = D(1_000_000)    # Rs 10 lakh
UNBOUNDED = D(10) ** 9  # traded value large enough not to bind


def charge(notional):
    return (notional * C).quantize(PAISA, ROUND_HALF_UP)


def size(equity, close, atr, traded_value):
    limit = (D("1.02") * close).quantize(PAISA)
    risk = D("0.005") * equity / (2 * atr + 2 * C * limit)
    cap = D("0.10") * equity / limit
    liquidity = D("0.005") * traded_value / limit
    return limit, int(min(risk, cap, liquidity).to_integral_value(ROUND_FLOOR))


def buy(cash, qty, price):
    notional = qty * price
    return cash - notional - charge(notional)


def sell(cash, qty, price):
    notional = qty * price
    return cash + notional - charge(notional)


def halted(nav, peak):
    return nav * 100 <= peak * 92  # 8% closing drawdown, exact in paise


def checks():
    c = []
    # T1 next open
    limit, n = size(START, D(500), D(10), D(50_000_000))
    cash = buy(START, n, D(505))
    c += [("T1 limit", limit, D("510.00")), ("T1 qty", n, 196),
          ("T1 charge", charge(n * D(505)), D("197.96")),
          ("T1 cash", cash, D("900822.04")),
          ("T1 close NAV", cash + n * D(508), D("1000390.04")),
          ("T1 open at limit cash", buy(START, n, D(510)), D("899840.08"))]
    # T2 gap through stop
    limit, n = size(START, D(1000), D(25), UNBOUNDED)
    cash = buy(START, n, D(1000))
    gap = sell(cash, n, D(930))
    c += [("T2 qty", n, 92), ("T2 cash after entry", cash, D("907816.00")),
          ("T2 exit charge", charge(n * D(930)), D("171.12")),
          ("T2 cash", gap, D("993204.88")), ("T2 loss", START - gap, D("6795.12")),
          ("T2 touch cash", sell(cash, n, D(950)), D("995041.20"))]
    # T3 blocked exit
    limit, n = size(START, D(300), D("7.5"), UNBOUNDED)
    cash = buy(START, n, D(300))
    c += [("T3 qty", n, 308), ("T3 cash after entry", cash, D("907415.20")),
          ("T3 exit charge", charge(n * D(260)), D("160.16")),
          ("T3 cash", sell(cash, n, D(260)), D("987335.04")),
          ("T3 phantom cash (wrong)", sell(cash, n, D(259)), D("987027.66")),
          ("T3 stale estimate", cash + n * D(290), D("996735.20"))]
    # T4 funding after costs
    limit, n = size(START, D(100), D(2), UNBOUNDED)
    each = n * D(102) + charge(n * D(102))
    left = START - 9 * each
    c += [("T4 qty", n, 980), ("T4 each incl charge", each, D("100159.92")),
          ("T4 cash", left, D("98560.72")), ("T4 tenth unfunded", left < each, True),
          ("T4 cash if costs ignored (wrong)", START - 10 * each, D("-1599.20")),
          ("T4 forbidden resize", int((left / (D(102) * (1 + C))).to_integral_value(ROUND_FLOOR)), 964)]
    # T5 missing mark
    limit, n = size(START, D(1000), D(40), UNBOUNDED)
    cash = buy(START, n, D(1000))
    c += [("T5 qty", n, 59), ("T5 cash after entry", cash, D("940882.00")),
          ("T5 stale estimate", cash + n * D(1020), D("1001062.00")),
          ("T5 cash", sell(cash, n, D(980)), D("998586.36"))]
    # T6 closing halt
    nav = lambda p: D(80000) + 9400 * p
    c += [("T6 D4 NAV", nav(D("89.50")), D("921300.00")),
          ("T6 D4 halted", halted(nav(D("89.50")), START), False),
          ("T6 D4 intraday NAV (ignored)", nav(D("88.50")), D("911900.00")),
          ("T6 D5 NAV", nav(D("89.30")), D("919420.00")),
          ("T6 D5 halted", halted(nav(D("89.30")), START), True),
          ("T6 boundary halts", halted(D(920000), START), True),
          # Ten separate fills, each rounded: 940 x 88.60 x 0.002 = 166.568 -> 166.57.
          # (The first version priced one 9,400-share fill: 1,665.68 / 911,174.32.)
          ("T6 per-fill charge", charge(940 * D("88.60")), D("166.57")),
          ("T6 charges", 10 * charge(940 * D("88.60")), D("1665.70"))]
    cash = D(80000)
    for _ in range(10):
        cash = sell(cash, 940, D("88.60"))
    c += [("T6 cash", cash, D("911174.30"))]
    # T7 same-open exits then entries
    cash = D(20000)
    for _ in range(8):  # E1, E2, E4-E9, one fill each
        cash = sell(cash, 900, D(105))
    cash = sell(cash, 900, D(104))
    per_buy = 966 * D("97.50") + charge(966 * D("97.50"))
    c += [("T7 D5 NAV", D(20000) + 9000 * D("104.80"), D("963200.00")),
          ("T7 cash after exits", cash, D("867900.80")),
          ("T7 each buy incl charge", per_buy, D("94373.37")),
          ("T7 cash", cash - 9 * per_buy, D("18540.47")),
          ("T7 S0 first buy unfunded", D(20000) < per_buy, True),
          ("T7 sell-and-rebuy extra (wrong)", 2 * charge(900 * D(105)), D("378.00")),
          ("T7 day charges", 8 * charge(900 * D(105)) + charge(900 * D(104))
           + 9 * charge(966 * D("97.50")), D("3394.53"))]
    # T8 stop touch after the T1 entry
    c += [("T8 M7 cash", sell(D("900822.04"), 196, D(485)), D("995691.92"))]
    return c


def main():
    failed = [(name, got, want) for name, got, want in checks() if got != want]
    for name, got, want in failed:
        print(f"FAIL {name}: got {got}, expected {want}")
    total = len(checks())
    print(f"{total - len(failed)}/{total} expected-value checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
