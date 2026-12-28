"""Turn one C4C aggregate into report tables. No market data, books or approvals here.

Synthetic aggregates are accepted for testing and always labelled. A historical one
is refused unless its release is already in Jai's C4C registry and its digest matches
the runner's receipt. C4C calls the submitted equal-weight system W0; reports say F.
"""
import argparse
from datetime import date
from itertools import product
import json
from math import isclose
from pathlib import Path
import sys

from fortitude.c4b.adapter import digest
from fortitude.c4c.approvals import APPROVED
from r4a.inference import avg, delta, mean_ci, observed, returns

ROOT = Path(__file__).resolve().parents[1]
ARMS = ("W0", "B", "M", "MG", "WG")
NAMES = {"W0": "F", "B": "B", "M": "M", "WG": "WG (experiment)"}
CLOCKS, FEES, SLIPS = ("09:20", "09:25"), (20, 40), (0, 5, 10)
SALES = ("scheduled", "trim", "stop", "halt_sale")
NA = "Unavailable"


class Rejected(ValueError):
    pass


def need(ok, why):
    if not ok:
        raise Rejected(why)


def near(a, b, tol=1e-7):
    return a is None and b is None or None not in (a, b) and isclose(a, b, rel_tol=0, abs_tol=tol)


def parse(text):
    def pairs(items):
        need(len(items) == len(dict(items)), "duplicate JSON key")
        return dict(items)

    def constant(x):
        raise Rejected("non-finite number")
    return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)


def authorise(raw, receipt=None, approved=APPROVED):
    p = raw["provenance"]
    pin = parse((ROOT/"examples/c4c/checks.json").read_text(encoding="ascii"))["engine_sha256"]
    need(raw["schema"] == "fortitude.c4c.aggregate.v1", "not a C4C aggregate")
    need(p["engine_sha256"] == pin, "engine differs from the reviewed C4C engine")
    if p["source"] == "synthetic":
        need(raw["block"] in ("alpha", "beta"), "synthetic source with a historical block")
        return
    need(p["source"] == "historical" and raw["block"] in ("validation", "reserved"), "unknown source")
    need(raw["block"] in approved and approved[raw["block"]] == p["release_sha256"],
         "no owner approval for this release")
    need(receipt == digest(raw), "digest does not match the runner's receipt")


def view(raw, rename=None):
    """Books keyed by (minimum, time, fee, slippage, sizing, arm), joined to their rows."""
    out = {}
    for i, row in enumerate(raw["books"]):
        b = dict(zip(raw["columns"], row, strict=True))
        b["arm"] = (rename or {}).get(b["arm"], b["arm"])
        key = tuple(b[k] for k in ("minimum", "execution", "fee_bp", "slippage_bp", "sizing", "arm"))
        need(key not in out, "duplicate book")
        for name in ("monthly", "monthly_pnl", "reasons"):
            b[name] = raw[name][i] if name in raw else None
        b["nav"] = raw["primary_nav"].get(str(i))
        out[key] = b
    return out


def pick(books, arm, q=60, when="09:20", fee=20, slip=0):
    return books[q, when, fee, slip, "ATR", arm]


def gap(books, a, b, **setting):
    """Percentage points between two books at one setting. Missing stays missing."""
    x, y = (pick(books, k, **setting)["net_return"] for k in (a, b))
    return None if None in (x, y) else round(100*(x-y), 9)


def month_ends(calendar):
    return {day[:7]: i for i, day in enumerate(calendar)}


def check_book(b, months, calendar):
    end, net, sells = b["end_nav"], b["net_return"], b["sells"]
    need(net is None if b["unresolved"] or end is None else near(net, end/100-1, 1e-9), "net return")
    status = "unresolved" if b["unresolved"] else "partial_marks" if b["stale_days"] else "complete"
    need(b["reasons"]["status"] == status, "status")
    need(sells == sum(b[k] for k in SALES) and 0 <= b["wins"] <= sells, "sales")
    need(near(b["sell_win_rate"], b["wins"]/sells if sells else None, 1e-9), "win rate")
    need(0 <= b["loss_breaches"] <= sells and b["fees"] >= 0 and b["slippage"] >= 0, "breaches or costs")
    need(b["halt"] is None or b["halt"] in calendar, "halt date")
    need(b["max_drawdown"] is None or -1 < b["max_drawdown"] <= 0, "drawdown unit")
    if b["gross"] is not None and end is not None:
        need(near(end-100, b["gross"]-b["fees"]-b["slippage"]), "gross, fees and net")
    rates, pnl = b["monthly"], b["monthly_pnl"]
    need(len(rates) == len(pnl) == len(months), "month count")
    known = [r for r in rates if r is not None]
    need(b["measured_months"] == len(known), "measured months")
    need(sum(r > .01+1e-9 for r in known) <= b["target_months"] <= sum(r >= .01-1e-9 for r in known),
         "target months")
    mark = 100
    for rate, amount in zip(rates, pnl):
        need((rate is None) == (amount is None), "monthly gaps")
        if amount is None:
            mark = None
        elif mark is not None:
            need(near(rate, amount/mark), "monthly return")
            mark += amount
        # After a gap the level is unknown, so only later presence can be checked.
    need(mark is None or near(mark, end), "months do not reach the end")


def check_path(b, calendar):
    nav, peak, low, halt = b["nav"], 100, None, None
    need(len(nav) == len(calendar) and nav.count(None) == b["stale_days"], "daily path")
    need(near(nav[-1], b["end_nav"]), "path end")
    for day, v in zip(calendar, nav):
        if v is None:
            need(b["halt"] != day, "halt on an unconfirmed close")
            continue
        peak = max(peak, v)
        low = min(v/peak-1, 0 if low is None else low)
        if halt is None and day == b["halt"]:
            need(v/peak <= .92+1e-9, "halt above the limit")
            halt = day
        need(halt or v/peak > .92-1e-9, "missed halt")
    need(near(low, b["max_drawdown"], 1e-8), "drawdown")
    marks = [100, *(nav[i] for i in month_ends(calendar).values())]
    for rate, x, y in zip(b["monthly"], marks, marks[1:]):
        need(near(rate, None if None in (x, y) else y/x-1, 1e-9), "month end")


def verify(raw):
    """Recompute whatever the aggregate states twice. Return the joined books."""
    calendar, books = raw["calendar"], view(raw)
    need(raw["starting_nav"] == 100, "starting value")
    need(raw["coefficients"] == {"W0": [1, 1, 1, 1], "WG": [2, 2, 1, 1]}, "weights")
    need(calendar == sorted(set(calendar)) and raw["months"] == list(month_ends(calendar)), "calendar")
    need(set(books) == set(product((60, 58), CLOCKS, FEES, SLIPS, ("ATR",), ARMS)), "book grid")
    for key, b in books.items():
        check_book(b, raw["months"], calendar)
        need((b["nav"] is not None) == (key[1:4] == ("09:20", 20, 0)), "primary paths")
        if b["nav"] is not None:
            check_path(b, calendar)
    need(raw["comparison_columns"][5:] == ["WG-W0_pp", "WG-B_pp", "WG-M_pp"]
         and len(raw["differences"]) == 24, "comparison columns")
    for q, when, fee, slip, _, *stated in raw["differences"]:
        for arm, value in zip(("W0", "B", "M"), stated, strict=True):
            need(near(value, gap(books, "WG", arm, q=q, when=when, fee=fee, slip=slip)), "difference")
    for cover in raw["audit"]["coverage"].values():
        need(sum(cover["gates"].values()) == cover["in_bounds"], "gate counts")
        for m in cover["matched"].values():
            need(m["complete"]+m["missing"] == cover["gates"]["ADMIT"], "same-date counts")
    return books


def signed(x, places, unit):
    if x is None:
        return NA
    text = f"{x:+.{places}f}"
    if not float(text):
        text = text[1:]
    return text.replace("-", "−")+unit


def pct(x):
    return signed(None if x is None else 100*x, 2, "%")


def points(x):
    return signed(x, 2, " pp")


def bp(x):
    return signed(x, 2, " bp")


def ratio(a, b):
    return f"{a}/{b}"


def win(b):
    return f"{100*b['wins']/b['sells']:.1f}%" if b["sells"] else "No sales"


def breach(b):
    return ratio(b["loss_breaches"], b["sells"]) if b["sells"] else "No sales"


def when(day):
    if day is None:
        return "No halt"
    d = date.fromisoformat(day)
    return f"{d.day} {d:%b %Y}"


def headline(books):
    """Same labels and order as the table in BACKTEST-REPORT.md. A test holds them together."""
    f, g = pick(books, "W0"), pick(books, "W0", 58)
    return [
        ("F net return", pct(f["net_return"])),
        ("F minus B", points(gap(books, "W0", "B"))),
        ("F minus M", points(gap(books, "W0", "M"))),
        ("Largest drawdown", pct(f["max_drawdown"])),
        ("Win rate of sales", win(f)),
        ("Months at or above 1%", ratio(f["target_months"], f["measured_months"])),
        ("Sales beyond planned loss", breach(f)),
        ("Fees, per 100 of starting value", f"{f['fees']:.2f}"),
        ("Halt date", when(f["halt"])),
        ("F net return at 58/60", pct(g["net_return"])),
        ("F minus B at 58/60", points(gap(books, "W0", "B", q=58))),
        ("F minus M at 58/60", points(gap(books, "W0", "M", q=58))),
        ("*Experiment:* WG net return at 60/60", pct(pick(books, "WG")["net_return"])),
        ("*Experiment:* WG net return at 58/60", pct(pick(books, "WG", 58)["net_return"])),
        ("*Experiment:* WG minus F at 60/60", points(gap(books, "WG", "W0"))),
        ("*Experiment:* WG minus F at 58/60", points(gap(books, "WG", "W0", q=58))),
    ]


def years(nav, calendar):
    """Calendar-year returns from confirmed year-end closes. Name the sessions covered."""
    out, before = [], 100
    for year in dict.fromkeys(d[:4] for d in calendar):
        days = [i for i, d in enumerate(calendar) if d[:4] == year]
        end = nav[days[-1]]
        span = f"{when(calendar[days[0]])} to {when(calendar[days[-1]])}"
        out.append((year, span, None if None in (before, end) else end/before-1))
        before = end
    return out


def daily(a, b):
    """Mean paired daily difference in bp, count and 95% HAC interval over 20 sessions."""
    series = delta(returns(a["nav"]), returns(b["nav"]))
    return avg(series), len(observed(series)), mean_ci(series, 20)


def table(head, rows):
    return ["| "+" | ".join(head)+" |", "|"+"---|"*len(head)]+["| "+" | ".join(r)+" |" for r in rows]+[""]


def notes(books, calendar):
    ends = [[d for d in calendar if d[:7] == calendar[k][:7]] for k in (0, -1)]
    out = ["The first month covers {} to {} and the last {} to {}. Report either separately if it is partial.".format(
        *(when(d) for days in ends for d in (days[0], days[-1])))]
    for (q, *_, arm), b in ((k, b) for k, b in books.items() if b["nav"] is not None and k[-1] in NAMES):
        who = f"{NAMES[arm]} at {q}/60"
        if b["unresolved"]:
            out.append(f"{who} ended with {b['unresolved']} unresolved positions, so its return is unavailable.")
        if b["stale_days"]:
            out.append(f"{who} has {b['stale_days']} unconfirmed closes. Its drawdown could be understated.")
        gaps = b["monthly"].count(None)
        if gaps:
            out.append(f"{who} has {gaps} unmeasured months, left out of the 1% count.")
    return out if len(out) > 1 else out+["Every primary book is complete."]


def render(raw, books):
    synthetic = raw["provenance"]["source"] == "synthetic"
    tag = "SYNTHETIC, invented prices, not a result" if synthetic else "Historical, assumed fills and unverified prices"
    out = [f"# C4C report tables | {raw['block']}", "", f"**{tag}.** {when(raw['calendar'][0])} to "
           f"{when(raw['calendar'][-1])}. 09:20, 20 bp per side, no slippage, ATR sizing unless stated.",
           "", "## Headline", ""]
    out += table(("Primary setting, 60/60", raw["block"]), headline(books))
    out += ["## Coverage sensitivity", ""]
    out += table(("Coverage", "System", "Net", "Drawdown", "Win rate", "Months ≥1%", "Beyond planned loss",
                  "Fees", "Halt"),
                 [(f"{q}/60", NAMES[a], pct(b["net_return"]), pct(b["max_drawdown"]), win(b),
                   ratio(b["target_months"], b["measured_months"]), breach(b), f"{b['fees']:.2f}",
                   when(b["halt"])) for q in (60, 58) for a in NAMES for b in (pick(books, a, q),)])
    out += ["## F at every cost and time", ""]
    out += table(("Fee and slippage", *(f"{q}/60, {t}" for q in (60, 58) for t in CLOCKS)),
                 [(f"{fee} + {slip} bp", *(pct(pick(books, "W0", q, t, fee, slip)["net_return"])
                   for q in (60, 58) for t in CLOCKS)) for fee in FEES for slip in SLIPS])
    out += ["## Same-date choices", "", "Five-session means after limits and 20 bp fees, without stops or the "
            "halt. C4C publishes means only, so there is no interval.", ""]
    rows = []
    for q in ("60", "58"):
        m = raw["audit"]["coverage"][q]["matched"]["09:20"]
        v = {a: m["means_bp"][a][2] for a in NAMES}
        diff = [None if None in (v["W0"], v[a]) else v["W0"]-v[a] for a in ("B", "M")]
        rows.append((f"{q}/60", ratio(m["complete"], m["complete"]+m["missing"]),
                     *map(bp, v.values()), *map(bp, diff)))
    out += table(("Coverage", "Complete dates", *NAMES.values(), "F minus B", "F minus M"), rows)
    out += ["## Paired daily difference", "", "Descriptive only. The protocol's pass or fail test also needs "
            "a market series, which C4C does not publish.", ""]
    rows = []
    for q, a in product((60, 58), ("B", "M")):
        mean, n, ci = daily(pick(books, "W0", q), pick(books, a, q))
        rows.append((f"{q}/60", f"F minus {a}", str(n), bp(mean),
                     f"{bp(ci[0])} to {bp(ci[1])}" if ci else NA))
    out += table(("Coverage", "Pair", "Days", "Mean a day", "95% interval"), rows)
    out += ["## Profit by period, 60/60", ""]
    primary = [pick(books, a) for a in NAMES]
    yearly = [years(b["nav"], raw["calendar"]) for b in primary]
    out += table(("Year", "Sessions", *NAMES.values()),
                 [(y, span, *(pct(v[i][2]) for v in yearly)) for i, (y, span, _) in enumerate(yearly[0])])
    out += table(("Month", *NAMES.values()),
                 [(m, *(pct(b["monthly"][i]) for b in primary)) for i, m in enumerate(raw["months"])])
    return "\n".join(out+["## Notes", ""]+["- "+x for x in notes(books, raw["calendar"])])+"\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    parser.add_argument("aggregate", help="C4C aggregate JSON, or - for standard input")
    parser.add_argument("--receipt", help="aggregate_sha256 from the runner, needed for a historical release")
    args = parser.parse_args(argv)
    try:
        text = sys.stdin.read() if args.aggregate == "-" else Path(args.aggregate).read_text(encoding="ascii")
        raw = parse(text)
        authorise(raw, args.receipt)
        report = render(raw, verify(raw))
    except (Rejected, KeyError, TypeError, ValueError, OSError) as error:
        print(f"Refused: {error if isinstance(error, Rejected) else type(error).__name__}", file=sys.stderr)
        return 1
    sys.stdout.reconfigure(encoding="utf-8")
    print(report, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
