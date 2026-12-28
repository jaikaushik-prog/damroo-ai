"""Print the report's 2022-2023 validation tables from the published C5B export.

Every figure stated twice in the export is recomputed first. W0 is the original
system, called F in the development studies. WG is the experimental challenger.
"""
from itertools import product
from math import prod
from pathlib import Path
import sys

from submission.evaluation import NA, bp, near, need, parse, pct, points, ratio, signed, table, when

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT/"examples/c5b/dashboard.json"
ARMS = ("W0", "WG", "B", "M", "MG")
NAMES = {"W0": "**W0**, original system", "WG": "WG, experiment", "B": "B, F1 only",
         "M": "M, raw momentum", "MG": "MG, momentum with gate"}
PAIRS = {"WG-W0": "WG minus W0, primary", "WG-B": "WG minus B", "WG-M": "WG minus M",
         "W0-B": "W0 minus B", "W0-M": "W0 minus M"}
COSTS = tuple(product((20, 40), (0, 5, 10)))
CLOCKS = ("09:20", "09:25")


def published(doc):
    need(doc["schema"] == "fortitude.c5b.validation.v1", "not a C5B export")
    need(doc["block"] == "validation" and doc["evidence"] == "historical_simulation", "not historical validation")
    need(doc["period"] == ["2022-01-01", "2023-12-31"], "wrong period")
    need(doc["months"] == [f"{y}-{m:02}" for y in (2022, 2023) for m in range(1, 13)], "months")


def verify(doc):
    """Return (books, comparisons) keyed by setting, after recomputing what can be."""
    need(doc["starting_nav"] == 100, "starting value")
    need(doc["coefficients"] == {"W0": [1, 1, 1, 1], "WG": [2, 2, 1, 1]}, "weights")
    p = doc["primary"]
    need((p["minimum"], p["execution"], p["fee_bp"], p["slippage_bp"], p["pair"]) ==
         (60, "09:20", 20, 0, "WG-W0"), "primary setting")
    books, pairs = {}, {}
    for b in doc["books"]:
        key = (b["minimum"], b["execution"], b["fee_bp"], b["slippage_bp"], b["arm"])
        need(key not in books, "duplicate book")
        books[key] = b
        check(b, len(doc["months"]))
    need(set(books) == set(product((60, 58), CLOCKS, (20, 40), (0, 5, 10), ARMS)), "book grid")
    for c in doc["comparisons"]:
        key = (c["minimum"], c["execution"], c["fee_bp"], c["slippage_bp"])
        need((*key, c["pair"]) not in pairs, "duplicate comparison")
        pairs[(*key, c["pair"])] = c
        a, b = (books[(*key, arm)]["net_return"] for arm in c["pair"].split("-"))
        lift = None if None in (a, b) else 100*(a-b)
        need(near(c["lift_pp"], lift, 1e-6), "difference")
        need(c["profitable_improvement"] is (None if lift is None else bool(a > 0 and lift > 0)), "improvement")
        if c["halt"]["status"] == "available":
            need(near(c["halt"]["through_pp"]+c["halt"]["after_pp"], c["lift_pp"], 1e-6), "halt split")
    need(len(pairs) == 120, "comparison grid")
    return books, pairs


def check(b, months):
    net, end, sells = b["net_return"], b["end_nav"], b["sells"]
    need(net is None if b["unresolved"] or end is None else near(net, end/100-1, 1e-8), "net return")
    if net is not None:
        need(near(100*net, b["gross"]-b["fees"]-b["slippage"], 1e-6), "costs")
    need(near(b["sell_win_rate"], b["wins"]/sells if sells else None, 1e-8), "win rate")
    need(b["max_drawdown"] is None or -1 < b["max_drawdown"] <= 0, "drawdown")
    rates, pnl = b["monthly_return"], b["monthly_pnl"]
    known = [r for r in rates if r is not None]
    need(len(rates) == len(pnl) == months and len(known) == b["measured_months"], "months")
    counts = [sum(r > 0 for r in known), known.count(0), sum(r < 0 for r in known), rates.count(None)]
    need(counts == [b[k+"_months"] for k in ("positive", "flat", "negative", "missing")], "month signs")
    need(sum(r > .01+1e-9 for r in known) <= b["target_months"] <= sum(r >= .01-1e-9 for r in known), "target")
    if None not in rates:
        nav = 100
        for r, v in zip(rates, pnl):
            need(near(v, nav*r, 1e-5), "monthly return")
            nav += v
        need(near(nav, end, 1e-5), "months do not reach the end")


def interval(x):
    return NA if x is None else f"{x[0]:+.2f} to {x[1]:+.2f} bp".replace("-", "−")


def number(x, places=2):
    return NA if x is None else f"{x:.{places}f}".replace("-", "−")


def yearly(b, months):
    out = []
    for year in ("2022", "2023"):
        rates = [r for m, r in zip(months, b["monthly_return"]) if m[:4] == year]
        out.append(None if None in rates or not rates else prod(1+r for r in rates)-1)
    return out


def main_book(books, q, arm):
    return books[q, "09:20", 20, 0, arm]


def render(doc):
    books, pairs = verify(doc)
    out = ["### Portfolio results", "",
           "Main setting: 09:20 IST, 20 bp per side, no added slippage, ATR sizing. Each portfolio starts "
           "again at 100. **60/60 is the primary rule.**", ""]
    rows = []
    for q, a in product((60, 58), ARMS):
        b = main_book(books, q, a)
        rows.append((f"{q}/60", NAMES[a], pct(b["net_return"]), pct(b["max_drawdown"]), number(b["sharpe"]),
                     pct(b["mean_exposure"]).lstrip("+"), when(b["halt"])))
    out += table(("Coverage", "Portfolio", "Net return", "Largest drawdown", "Sharpe", "Average invested",
                  "Halt"), rows)
    out += ["### Against the benchmarks", "",
            "Differences in net return. Cash at zero interest would have returned 0%.", ""]
    out += table(("Comparison", "60/60", "58/60"),
                 [(label, *(points(pairs[q, "09:20", 20, 0, p]["lift_pp"]) for q in (60, 58)))
                  for p, label in PAIRS.items()])
    out += ["### Profit by year", ""]
    out += table(("Coverage", "Portfolio", "2022", "2023"),
                 [(f"{q}/60", NAMES[a], *map(pct, yearly(main_book(books, q, a), doc["months"])))
                  for q, a in product((60, 58), ARMS)])
    out += ["### Monthly target", "", "The target was 1% a month. Months in cash count as misses.", ""]
    rows = []
    for q, a in product((60, 58), ARMS):
        b = main_book(books, q, a)
        rows.append((f"{q}/60", NAMES[a], ratio(b["target_months"], b["measured_months"]),
                     *(str(b[k+"_months"]) for k in ("positive", "negative", "flat", "missing"))))
    out += table(("Coverage", "Portfolio", "Months ≥1%", "Up", "Down", "Flat", "Not measured"), rows)
    out += ["### Risk and activity", ""]
    rows = []
    for q, a in product((60, 58), ARMS):
        b = main_book(books, q, a)
        rows.append((f"{q}/60", NAMES[a], ratio(b["wins"], b["sells"]), str(b["stop"]),
                     ratio(b["loss_breaches"], b["sells"]), signed(b["gross"], 2, ""), number(b["fees"]), str(b["stale_days"]),
                     str(b["unresolved"])))
    out += table(("Coverage", "Portfolio", "Winning sales", "Stop sales", "Sales beyond planned loss",
                  "Profit before costs", "Fees", "Closes not confirmed", "Unresolved holdings"), rows)
    out += ["Profit before costs and fees are in units per 100 of starting value.", ""]
    out += ["### Costs, timing and coverage", "", "Net return at every fee, slippage and entry time.", ""]
    for a in ("W0", "WG"):
        out += table((f"{a}: fee + slippage", *(f"{q}/60, {t}" for q in (60, 58) for t in CLOCKS)),
                     [(f"{fee} + {slip} bp", *(pct(books[q, t, fee, slip, a]["net_return"])
                       for q in (60, 58) for t in CLOCKS)) for fee, slip in COSTS])
    grid = list(product((60, 58), CLOCKS, (20, 40), (0, 5, 10)))
    rows = []
    for q in (60, 58, None):
        keys = [k for k in grid if q in (None, k[0])]

        def tally(values):
            values = list(values)
            missing = values.count(None)
            return ratio(sum(v is True for v in values), len(values))+(f", {missing} unavailable" if missing else "")
        nets = {a: [books[(*k, a)]["net_return"] for k in keys] for a in ("W0", "WG")}
        rows.append((f"{q}/60" if q else "All",
                     *(tally(None if v is None else v > 0 for v in nets[a]) for a in ("W0", "WG")),
                     tally(pairs[(*k, "WG-W0")]["positive_lift"] for k in keys),
                     tally(pairs[(*k, "WG-W0")]["profitable_improvement"] for k in keys),
                     *(ratio(sum(books[(*k, a)]["halt"] is not None for k in keys), len(keys))
                       for a in ("W0", "WG"))))
    out += table(("Settings", "W0 made money", "WG made money", "WG beat W0", "WG did both", "W0 halted",
                  "WG halted"), rows)
    out += ["These settings share one history, so they are not independent tests.", "",
            "### When the difference arose", ""]
    rows = []
    for q, p in product((60, 58), PAIRS):
        h = pairs[q, "09:20", 20, 0, p]["halt"]
        month = pairs[q, "09:20", 20, 0, p]["monthly"]
        gaps = ("No halt",)*2 if h["status"] == "not_applicable" else map(points, (h["through_pp"], h["after_pp"]))
        rows.append((f"{q}/60", p.replace("-", " minus "), when(h["trigger"]), *gaps, points(month.get("signed_pp")), month.get("month") or NA))
    out += table(("Coverage", "Pair", "First halt", "Gap at that halt", "Change afterwards",
                  "Largest single month", "Which month"), rows)
    out += ["### Statistical uncertainty", "",
            "Average difference in daily return, with two kinds of 95% interval. A range that includes zero "
            "cannot tell the two portfolios apart.", ""]
    rows = []
    for q, p in product((60, 58), PAIRS):
        d = pairs[q, "09:20", 20, 0, p]["daily"]
        rows.append((f"{q}/60", p.replace("-", " minus "), f"{d['usable']} ({d['nonzero']})", bp(d["mean_bp"]),
                     interval(d["hac"]["20"]["ci95_bp"]), interval(d["bootstrap"]["ci95_bp"])))
    out += table(("Coverage", "Pair", "Days (days that differ)", "Mean a day", "95% HAC", "95% bootstrap"), rows)
    out += ["### How much evidence there is", ""]
    rows, choices = [], []
    for q in ("60", "58"):
        c, m = doc["coverage"][q], doc["coverage"][q]["matched"]["09:20"]
        diffs = m.get("differences_bp") or {}
        rows.append((f"{q}/60", ratio(c["in_bounds"], c["in_bounds_signals"]), str(c["gates"]["ADMIT"]),
                     str(c["gates"]["DISCRETIONARY_BLOCK"]),
                     *(str(main_book(books, int(q), a)["invested_cohorts"]) for a in ("W0", "WG"))))
        means = {a: x[doc["matched_columns_bp"].index("net_20")]
                 for a, x in doc["matched_means_bp"][q]["09:20"].items()}
        for p in PAIRS:
            a, b = (means[x] for x in p.split("-"))
            need(near(diffs.get(p, {}).get("net_20"), None if None in (a, b) else a-b, 1e-6), "same-date gap")
        choices.append((f"{q}/60", ratio(m["complete"], m["complete"]+m["missing"]),
                        *(bp(means[a]) for a in ("W0", "WG", "B", "M")),
                        *(bp(diffs.get(p, {}).get("net_20")) for p in ("WG-W0", "WG-B", "WG-M"))))
    out += table(("Coverage", "Decisions with enough data", "Admitted by F5", "Blocked by F5", "W0 invested",
                  "WG invested"), rows)
    out += ["### Did it choose better stocks?", "",
            "Average five-session result on the same dates, after limits and 20 bp fees, without stops or "
            "halts. The export has no interval for these.", ""]
    out += table(("Coverage", "Complete dates", "W0", "WG", "B", "M", "WG minus W0", "WG minus B",
                  "WG minus M"), choices)
    out += [
            "### Month by month, 60/60", ""]
    out += table(("Month", *ARMS), [(m, *(pct(main_book(books, 60, a)["monthly_return"][i]) for a in ARMS))
                                   for i, m in enumerate(doc["months"])])
    return "\n".join(out)


def load():
    doc = parse(EXPORT.read_text(encoding="utf-8"))
    published(doc)
    return doc


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(render(load()), end="")
