"""Reproduce the two C1B aggregate artifacts from the isolated development allowlist."""
import argparse
from collections import Counter, defaultdict
import io
import json
from pathlib import Path
import re
import sys
import unittest

from . import coverage, observe, sessions, units
from .custody import BLOCKS, DOCUMENTS, START, END, consent, direct, require


def fixtures():
    suite = unittest.defaultTestLoader.discover(str(DOCUMENTS / "c1b"), pattern="test_*.py",
                                                 top_level_dir=str(DOCUMENTS))
    result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
    require(result.wasSuccessful() and not result.skipped and result.testsRun >= 20)
    return {"synthetic_passed": result.testsRun, "failures": len(result.failures),
            "errors": len(result.errors), "skipped": len(result.skipped)}


def private_review(vault, issues):
    records = [{"label": s, "first_absence": str(start), "resumed": str(d) if d else None,
                "live_steps": n, "renewal": "unverified"}
               for s, start, d, n in sorted(issues, key=lambda x: (x[1], x[0]))]
    path = direct(vault / "development-gap-review.json")
    content = json.dumps(records, sort_keys=True, indent=2)
    if path.exists():
        require(path.read_text(encoding="ascii") == content)
    else:
        with path.open("x", encoding="ascii") as output:
            output.write(content)


def reconcile(report):
    cal, seq = report["calendar"], report["sequential"]
    daily = seq["rows"]
    grid = report["regular_quality"]
    q75, q72, q70 = (report["positive_thresholds"][str(n)] for n in (75, 72, 70))
    proxy = report["pool_experiment"]["counts"]
    checks = {
        "custody_total": sum(report["custody"]["route_counts"].values()) == 79_259_890,
        "dev_read_count": report["development"]["rows"] == report["custody"]["route_counts"]["development"],
        "clock_in_range": all(str(START) <= r["date"] <= str(END) for r in daily),
        "one_daily_step": len({r["date"] for r in daily}) == len(daily) == cal["daily_steps"],
        "expected": cal["expected"] == cal["matched"] + cal["missing_count"],
        "observed": cal["observed"] == cal["matched"] + cal["unexpected_count"],
        "calendar_regular": cal["regular_steps"] == sum(d["regular"] for d in daily),
        "monthly": sum(m["dates"] for m in seq["monthly"].values()) == cal["regular_steps"],
        "monthly_all": sum(m["dates"] for m in seq["monthly_live_steps"].values()) == len(daily),
        "threshold_order": q75["with_endpoints"] <= q72["with_endpoints"] <= q70["with_endpoints"]
                           <= grid["both"] <= grid["seen"],
        "complete_windows": q75["six"] == 70 * q75["with_endpoints"]
                            and q75["nine"] == 67 * q75["with_endpoints"],
        "window_limit": all(not d["windows_last60"] or 0 <= d["windows_last60"][0]
                            <= d["windows_last60"][-1] <= 4200 for d in daily),
        "monotone_funnel": all(a == sorted(a, reverse=True) and a[-1] <= 100
                               for a in (d["sequential_upper"] for d in daily if d["regular"])),
        "reference_bounds": proxy["loo_with_stock"] <= proxy["loo_pass"] <= proxy["loo_possible"]
                            and proxy["every_subset_size_k_passes"] <= proxy["common_pass"]
                            <= proxy["some_subset_size_k_could_pass"],
        "no_formal_release": not report["units"]["inr_ranking_permitted"]
                             and seq["verified"] is None and report["benchmark"]["synchronization"] is None,
    }
    require(all(checks.values()))
    return checks


def research(vault):
    jobs, manifest = consent(vault)
    c1 = json.loads((DOCUMENTS / "outputs/c1-audit.json").read_text(encoding="ascii"))
    accounting = sessions.c1_bridge(c1)
    panel, raw = defaultdict(dict), Counter()
    retained = 0
    for label, counts, days in observe.records(vault, jobs):
        raw.update(counts)
        retained += bool(days)
        for day, obs in days.items():
            panel[day][label] = obs
    live, regular, clocks, calendar = sessions.inspect(panel, raw, c1)
    metrics, issues = coverage.investigate(panel, live, regular, clocks)
    private_review(vault, issues)
    reference_names = sum(bool(re.search(r"NIFTY|CNX|BENCHMARK|SENSEX|INDEX", p.stem))
                          for p, _, _ in jobs)
    report = {
        "scope": "P02 section 8 only. Development diagnostics, no later OHLCV parsing or performance study.",
        "commands": {
            "replay_existing_vault": r'.\.venv\Scripts\python.exe -m c1b.run --vault "<EXISTING_PRIVATE_VAULT>" --out "outputs/<NEW_SUBDIR>"',
            "synthetic": r'.\.venv\Scripts\python.exe -m unittest discover -s c1b -t . -v',
            "custody_already_completed": "See C1B.md for one-time setup. Do not reroute this source.",
        },
        "custody": {
            "boundaries_ist_inclusive": BLOCKS, "file_count": len(jobs),
            "route_counts": {k: sum(item["counts"][k] for item in manifest["files"]) for k in BLOCKS},
            "routing_exceptions": len(manifest["exceptions"]),
            "policy": "Exclusive binary copies outside project. SHA-256 manifest. Only the development partition is allowlisted. No sealed reads after routing.",
            "reserve": "C1 previously checked aggregate quality and two bonus windows. Outcome-blind per handoff, not pristine.",
            "fresh_extension": "Unconfirmed. Not searched.",
        },
        "c1_reconciliation": accounting, "calendar": calendar,
        "development": {key: raw[key] for key in ("rows", "prelisting", "duplicates", "invalid",
                                                   "valid_zero", "moving_zero", "fractional_volume")},
        "identity": {
            "retained_labels": retained, "files_without_retained_development_rows": len(jobs)-retained,
            "dated_keys_verified": 0, "unresolved_labels": retained, "verified_eligibility": None,
            "notes": "No approved as-of NSE EQ series, ISIN, status and membership history. No ticker splice or inference of prior exclusion from future disappearance.",
            "first_date_labels": len(panel[min(panel)]), "last_date_labels": len(panel[max(panel)]),
            "review": "Private chronological ledger of development gaps only. Re-start all histories at resumption. Provisional counts assume renewal. No verified renewal.",
        },
        "units": units.evidence(jobs, panel, regular),
        "benchmark": {
            "inventory": "Approved top-level C1 sources only. No independent intraday or matching daily reference designated.",
            "index_like_names": reference_names, "synchronization": None, "index_inception": None,
            "daily_reference": None, "coverage_98pct": None, "frozen_broadcast_check": None,
            "formal_top100": None, "formal_history_252_504": None, "positive_variation": None,
            "internal": "No ranking. All prior turnover-grid candidates with a prior final print, minimum 60. Conditional masks only.",
        },
        **metrics,
        "readiness": "BLOCKED. Close the calendar, identity, turnover and market-reference gaps before any further study. Jai must authorize any next stage.",
    }
    report["tests"] = {**fixtures(), "aggregate_checks": reconcile(report)}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--vault", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    from .render import markdown
    try:
        folder = direct(args.out)
        require(folder.is_relative_to(DOCUMENTS / "outputs"))
        folder.mkdir(parents=True, exist_ok=True)
        paths = (folder / "C1B.md", folder / "c1b-audit.json")
        require(all(not p.exists() and not p.is_symlink() for p in paths))
        data = research(args.vault)
        output = [markdown(data), json.dumps(data, indent=2, ensure_ascii=False) + "\n"]
        for path, content in zip(paths, output):
            require(str(DOCUMENTS) not in content and str(args.vault.absolute()) not in content)
            with path.open("x", encoding="utf-8", newline="\n") as f:
                f.write(content)
    except Exception as exc:
        sys.exit(f"C1B stopped ({type(exc).__name__}). Check custody, tests and new output directory.")
    print("C1B aggregate files created. No research release.")


if __name__ == "__main__":
    main()
