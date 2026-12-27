# Fortitude

An NSE equities research project for the Dumroo five-factor decision challenge. We are testing whether the intraday path can distinguish stocks with similar momentum. No live orders.

## Start here

- [Launch the local Portfolio Intelligence dashboard](dashboard/README.md#run-from-a-fresh-checkout) for the five-screen synthetic rebalance demo.
- [Latest commits](https://github.com/jaikaushik-prog/damroo-ai/commits/main/) and [AI log](AI_LOG.md) record what has landed and which checks have run.
- [Task queue](TASKS.md) and [working agreement](AGENTS.md) coordinate the engineering, research and review sessions. Claude Code also reads [CLAUDE.md](CLAUDE.md).
- [Data availability findings](outputs/C1C.md) describe gaps and provisional coverage. [Research decisions](DECISIONS.md) are owned by Jai.

### Compare synthetic portfolios with C2B

The [C2B interface](examples/c2b/README.md) connects predetermined stock and market inputs to independent C2A ledgers. Run `python -B examples/c2b/fixture.py | python -B -m fortitude.c2b - --arms M,B,F --summary` to reproduce the [example comparison](examples/c2b/summary.json). All prices, scores and admission decisions in this example are fictional.

### Run the C2A synthetic simulator

From the repository root with Python 3.13, run `python -B -m fortitude.c2a examples/c2a/scenario.json` for the portfolio trace. The [CLI and trace reference](examples/c2a/README.md) includes the accounting rules, a worked example and the T6 rounding discrepancy. Use `python -B -m unittest discover -s tests -p test_c2a.py -v` for the synthetic execution tests.

### Try the synthetic replay

Open `demo/fortitude_replay/Fortitude-Replay.html` in a browser after cloning or downloading the repo. No installation, server or market files are needed. Compare the three fictional decisions, reveal the fills, and change the delayed exit price under **Exit stress**. The [replay README](demo/fortitude_replay/README.md) explains the JSON interface and test commands. These examples exercise execution arithmetic. Historical factor performance remains untested at this checkpoint.

## C1 development audit

Local diagnostics for five-minute NSE equity files. The audit reads the CSVs without changing them. It emits aggregate counts and review dates. It produces no trades, returns, adjusted bars or filled values.

### Reproduce C1 in PowerShell

Use Python 3.13 with the standard library. The current workspace has a local environment. On a fresh checkout, create it once with `py -3.13 -m venv .venv`. From the project root, set the path locally and run the audit.

```powershell
$env:FORTITUDE_DEV_DIR = Read-Host "Approved development-only CSV directory"
.\.venv\Scripts\python.exe -m fortitude.audit --dev-dir "$env:FORTITUDE_DEV_DIR" --jobs 3
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Append `--json` for every counter and the dates requiring calendar review. Add `--benchmark TICKER` only for an explicitly designated reference CSV in that directory. The default worker count is one. Each worker groups one file at a time to detect non-adjacent duplicates. The coordinator combines per-session masks and counts. Tests create disposable synthetic bars, including both label conventions.

**Input boundary.** Only designate a directory whose top-level CSVs contain exclusively approved development history. The program does no chronological splitting. It never descends into child directories. It rejects linked inputs, recognized reserved names, workbook files, duplicate tickers and unrecognized headers. A name check cannot identify reserved rows inside an otherwise ordinary CSV. Keep raw inputs and local reports out of Git.

Use one UTF-8 comma-separated file per security with exactly `date,open,high,low,close,volume` in any order. Headers are case-insensitive. Use ISO dates with a time and UTC offset. The uppercase filename stem supplies a provisional ticker, with common suffixes such as `_5min`, `.NS` and `-EQ` removed. An unexpected schema stops the run. Malformed rows are counted.

### How to interpret the output

- **Time.** The [NSE normal equity session](https://www.nseindia.com/static/market-data/market-timings) gives 75 five-minute intervals. An exact weekday grid from 09:15 through 15:25 supports start labels. A grid from 09:20 through 15:30 supports end labels. The audit converts explicit offsets to UTC+05:30 and shifts end labels back one interval for matching. Offsets alone cannot identify a named time zone. Files with naive times, conflicting full grids or no full grid stay out of alignment.
- **Integrity.** Raw counters precede quarantine and can overlap. Zero volume is counted separately. Valid rows require finite positive prices, low ≤ open and close ≤ high, and finite nonnegative volume. Equal numerical repeats occupy one slot. A conflict or invalid repeat invalidates the slot. Neither zero volume nor an invalid price qualifies for the positive-volume mask.
- **Identity.** Per the [issuer's listing statement](https://www.360.one/Content/Investors/360_ONE_WAM_Annual_Report_FY-2023-24.pdf#page=273), timestamps labeled 360ONE before 19 September 2019 are quarantined before label inference, coverage and jump checks. Other labels lack an effective-dated security master. A reappearance after 20 or more candidate sessions triggers a history review. The cause could be missing data, a suspension or ticker reuse.
- **Calendar.** A weekday needs one intact 75-slot timestamp grid without extra times from a stock or designated benchmark. Weekends and dates with no such grid go to `calendar.review_dates`. A shortened session, halt or feed outage requires separate verification. Dates absent from every input are invisible.
- **Coverage.** Within each aligned stock's first and last observed dates, a candidate session is complete with 75 distinct grid timestamps, partial with 1–74, or absent with zero. A complete grid can contain unusable observations. Partial gaps exclude whole absences. Off-grid observations and the extra opposite endpoint are counted separately. No assumption of continuous listing follows from the span.
- **Alignment.** Breadth counts stocks with a timestamp that day. Common positive slots require every aligned stock to have a valid bar with positive volume in the same interval. A designated benchmark is excluded from stock counts and may have zero volume. Its valid slots are matched to positive-volume stock slots. A null benchmark means alignment with a market index is untested.
- **Price checks.** Screen absolute moves of at least 20% between adjacent five-minute closes or between the last close and next open on adjacent observed regular dates. Both observations must be valid with positive volume. Flag opening ratios within 2% of 1.5, 2, 3, 4, 5, 10 or their reciprocals. These are review counts. A gap alone cannot identify an action.
- **Public controls.** For the 1-for-1 bonuses at [Reliance, 28 October 2024](https://nsearchives.nseindia.com/content/circulars/CMPT64652.pdf) and [HDFC Bank, 26 August 2025](https://nsearchives.nseindia.com/content/circulars/FAOP69840.pdf), compare the opening price with the prior session's last close. Count ratios within 5% of 1 or 0.5. These two examples cannot establish a vendor-wide adjustment policy.

The 20-session, price-move and ratio cutoffs are C1 diagnostics. They have no effect on eligibility or trading decisions. The session grid and first/last dates use the development sample for diagnosis only. Future research needs a dated calendar, point-in-time listings and universe membership including exits, an event ledger for adjustments, a benchmark and separate evaluation boundaries.

### Recommended storage for repeated research

Keep immutable source files with a private manifest of checksums and vendor metadata. After confirming identifiers and timestamps, write compressed Parquet by year and month, sorted by security ID and interval start within each partition. Keep source labels, quality flags, raw prices and volume, with adjustment factors and effective dates in separate tables. Use [DuckDB partition filters](https://duckdb.org/docs/current/data/partitioning/hive_partitioning) and [column selection](https://duckdb.org/docs/data/parquet/overview) to scan only needed periods and fields. Cache daily quality summaries separately. This design is a recommendation. C1 uses the supplied CSV format directly.
