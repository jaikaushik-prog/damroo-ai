"""Guarded development entry point. No date, path, evidence or strategy switches."""
import argparse
from collections import Counter
import json
import sys

from c1b.custody import require
from r2.clock import DAYS, REG_SET, SIGNALS, start

from .common import PIN, settings
from .guarded import Development
from .pipeline import run, schedule
from .report import contrasts


# C1B's pinned six-field installation has no effective-dated EQ/ISIN source,
# action ledger, verified INR turnover or executable quote feed. Empty capability
# sets mean "no supported keys", not zero actual EQ securities or no actions.
BLOCKERS = (
    "NO_DATED_EQ_ISIN_STATUS", "UNVERIFIED_ACTION_AND_PRICE_BASIS",
    "NO_VERIFIED_INR_TURNOVER_OR_SHARE_UNITS", "NO_FORMAL_PRIOR_REFERENCE",
    "NO_EXECUTABLE_OPEN_EVIDENCE", "NO_EXECUTABLE_DELAYED_EVIDENCE",
)


def blocked(audit):
    """Export null outcomes rather than manufacturing a cash-only return series."""
    cfg = settings()
    require(audit["verified_keys"] == 0 and audit["counts"]["retained_labels"] == 446)
    require(len(audit["absent_dates"]) == 18)
    floor = start(126)
    calendar = [(d.isoformat(), i in REG_SET) for i, d in enumerate(DAYS)]
    dated = schedule(calendar, floor, cfg)
    require(set(dated) == {i for i in SIGNALS if i >= floor})
    require(len(dated) == cfg["planned_signals"])
    signals = [dict(**row, reason="BLOCK_BOUNDARY" if not row["exit"] else "NO_VALID_UNIVERSE")
               for row in dated.values()]
    months = Counter(d[:7] for d, _ in calendar[floor:])
    empty = dict.fromkeys((
        "vetoes abstentions missing_market missing_history fallback trades buy sell "
        "rejected_entries blocked_exit_events ending_paise gross_return net_return cagr "
        "volatility sharpe max_drawdown winning_days win_rate mean_exposure turnover "
        "charges_paise stop_sales gap_through_stop stop_risk_breaches halt_dates unclosed "
        "pending_exits stale_at_end stale_days target_hits target_months target_share").split())
    empty.update(valid=False, starting_paise=cfg["initial_paise"], scheduled=len(dated),
                 eligible=0, admitted_cohorts=0, win_denominator=None, monthly=None,
                 status="NOT_RUN")
    results = []
    for minimum, fee in cfg["runs"]:
        arms = {a: dict(empty) for a in cfg["arms"]}
        results.append(dict(minimum=minimum, fee_bps=fee, arms=arms,
                            contrasts=contrasts(arms), f_equals_r=None,
                            status="BLOCKED_INPUTS"))
    return dict(schema="fortitude.c3b.aggregate.v1", source=cfg["source"], config_sha256=PIN,
                status="BLOCKED_INPUTS", causes=BLOCKERS, execution="09:15",
                delayed="UNSUPPORTED", start=calendar[floor][0], end=calendar[-1][0],
                live=len(calendar) - floor, calendar=calendar, live_by_month=months,
                signals=signals, results=results, audit=audit)


def execute():
    data = Development()
    if len(data.verified_keys) >= settings()["universe"]["minimum"]:
        # Only an authenticated, dated adapter can supply stable keys and
        # executable instants. Membership and eligibility still vary by date.
        return run(data.calendar, data.verified_keys, data.frames(), source="guarded_development",
                   floor=start(126), end_is_complete=True)
    # P02 stops before signals if the reference cannot be built. Still exhaust
    # all guarded readers and count observations on every retained live date.
    for (day, _), frame in zip(data.calendar, data.frames(), strict=True):
        require(day == frame.day and not frame.prints)
        require(all(not t.eligible and t.turnover is None for t in frame.quotes.values()))
    return blocked(data.summary())


def compact(out):
    """Reviewed, shareable projection of a blocked aggregate. No per-label data."""
    require(out["status"] == "BLOCKED_INPUTS")
    return dict(schema="fortitude.c3b.readiness.v1", source=out["source"],
                config_sha256=out["config_sha256"], status=out["status"], causes=out["causes"],
                live=len(out["calendar"]), regular=sum(reg for _, reg in out["calendar"]),
                post_warmup_live=out["live"], post_warmup_months=len(out["live_by_month"]),
                scheduled=len(out["signals"]), within_boundary=sum(
                    s["exit"] is not None for s in out["signals"]),
                eligible=0, admitted_cohorts=0, performance=None,
                arms=list(out["results"][0]["arms"]), runs=[
                    [r["minimum"], r["fee_bps"], r["status"]] for r in out["results"]],
                delayed=out["delayed"], audit=out["audit"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--summary", action="store_true", help="compact readiness report")
    args = parser.parse_args()
    try:
        out = execute()
        print(json.dumps(compact(out) if args.summary else out, allow_nan=False,
                         sort_keys=True, default=str, indent=2 if args.summary else None))
    except Exception as exc:
        sys.exit(f"Development stopped ({type(exc).__name__}). No performance report.")


if __name__ == "__main__":
    main()
