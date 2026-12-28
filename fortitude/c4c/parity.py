"""Fresh guarded development replay. No R4C trace read or write."""
from hashlib import sha256
import sys

from c1b.custody import require
from fortitude.c3c.report import number
from fortitude.c3c.source import verify_order
from fortitude.c4a.contract import check, read
from fortitude.c4b.engine import Window, development_clock
from fortitude.c4b.parity import frozen as baseline
from r3b.archive import Archive
from r3b.factors import FIRST
from r4a.trace import reference
from r4c import formation, ledger, report, selection
from r4c.checks import rational
from .core import GRID, WG, W0, extend, frozen, simulate


def progress(message):
    print(message, file=sys.stderr, flush=True)


def compare(old, new):
    for k in ("m", "months", "orders", "exact"):
        check(old[k] == new[k], k + "_drift")
    check(number(old["gross"]) == number(new["gross"]), "gross_drift")
    for k in ("nav", "exposure"):
        check(list(map(number, old[k])) == list(map(number, new[k])), k + "_drift")


def replay():
    frozen()
    reviewed = baseline()
    archive = Archive()
    block = Window("development", FIRST, development_clock())
    frames, original, prior, needs = formation.freeze()
    require(tuple(frames) == block.signals and len(frames) == 267)
    plans = extend(frames, original)
    panels = 0
    for q, orders in plans.items():
        for i, picks in orders.items():
            require(picks["WG"] == original[q][i]["WG"])
            short = frames[i]["policies"][q]["short"]
            scores = {j: v for j, n, *v in frames[i]["stocks"] if n >= int(q)}
            require(picks["WG"] == rational(scores, short, WG))
            require(picks["F"] == rational(scores, short, W0))
            if block.owns(i):
                require(all(i in needs[j] for ids in picks.values() for j in ids))
            panels += 1
    require(panels == 380 and all(a <= b for a, b in zip(prior, needs, strict=True)))
    progress("All W0 and WG rank panels verified")
    panel, missing = formation.load(needs, progress)
    audit = verify_order(panel, frames.values())
    require(audit["checked_stock_rows"] == 73413 and audit["outages"] == 18)
    audit.update(original=sum(map(len, prior)), union=sum(map(len, needs)),
                 expanded=sum(a != b for a, b in zip(prior, needs, strict=True)),
                 absent_days=missing)
    progress("Union and ordered observations verified")
    controls = 0

    def verify(q, clock, fee, slip, arm, data):
        nonlocal controls
        if arm == "WG":
            require(controls == 96)
        else:
            ledger.verify(reviewed, (int(q), clock, fee, slip), arm, data)
            controls += 1
        old = ledger.Checked(arm, "ATR", clock, fee, slip)
        compare(old.run(panel, frames, original[q]).result(), data)

    runs = simulate(block, panel, frames, plans, verify)
    orders = sum(d["orders"] for cells in runs.values() for cell in cells for d in cell.values())
    require(controls == 96 and orders == 21218 and archive.meta == Archive().meta)
    progress("Controls, WG and order counts verified. Rebuilding published tables")
    # Retrospective opening labels enter only this comparison after all books are final.
    rows = selection.choices(panel, frames, plans, archive.read("labels"))
    market = reference(panel, frames)[0]
    rendered = report.render(dict(audit=audit, runs=runs, market=market, rows=rows))
    expected = read("r4c/evidence.md").decode()
    check(rendered == expected.strip(), "publication_drift")
    grid = []
    for q, cells in runs.items():
        for setting, cell in zip(GRID, cells, strict=True):
            m = cell["WG"]["m"]
            grid.append([int(q), *setting, *[cell[k]["m"]["net_return"]
                         for k in ("WG", "F", "B", "M", "MG")], m["max_drawdown"], m["halt"]])
    require(len(grid) == 24)
    return dict(schema="fortitude.c4c.parity.v1", source="guarded_development",
                evidence_sha256=sha256(expected.encode()).hexdigest(),
                tables=rendered.count("### "), rank_panels=panels, live_steps=block.stop-block.lo,
                orders=orders, matched_controls=controls, matched_wg=len(grid), audit=audit,
                columns=["minimum", "execution", "fee_bp", "slippage_bp", "WG", "W0", "B",
                         "M", "MG", "WG_max_drawdown", "WG_halt"], grid=grid)
