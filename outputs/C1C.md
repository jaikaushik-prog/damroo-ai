# FORTITUDE C1C | Missing sessions and repair plan

**Prioritize a source repair. Keep 60/60 as the reference rule.** All 17 scheduled dates predicted by the 101-day pattern are missing. Investigate 1 January 2016 separately. A common acquisition or export error is the leading explanation. Its precise cause remains unverified.

## Evidence from 2 February 2015 through 31 December 2021 IST

I checked the hashes of 497 isolated development copies and read their date prefixes before any C1B exclusions. The union matched the pinned development masks. I rebuilt the schedule from the C1B holiday and special-session rules without using its missing-date list. Of 1,713 scheduled dates, 1,695 were observed. Across the 18 gaps, 301–435 labels per gap had a positive-volume final print before it and an opening print on the next session. This comparison checks presence only.

Counting 1 January 2015 as day 1, there were 25 multiples of 101. Seven were weekends and [2 April 2020 was an NSE holiday](https://nsearchives.nseindia.com/content/circulars/CMTR42877.pdf). **17 of 17 scheduled multiples were absent, versus 1 of 1,696 other sessions.** The outlier was [1 January 2016](https://www.financialexpress.com/market/live-bse-sensex-nse-nifty-stock-market-today-january-1-2016/186297/lite/), day 366, remainder 63. The [date ledger](c1c-diagnosis.json) gives every ordinal, remainder and neighboring count.

**Acquisition evidence.** The available project code handles ingestion, routing and auditing. I found no original downloader, request boundaries, vendor settings, pagination logs or upstream response manifest. The local checksums establish copy integrity only. One reproducible failure mode is a 100-day half-open request from 12 April through 20 July 2015 followed by a 101-day start increment. The next request begins 22 July, skipping day 202 on 21 July. An end timestamp at midnight can have the same effect. This is a retrospective pattern. Compare request bounds, response dates and export dates to locate the loss. Check the year rollover separately.

## Input coverage sensitivity

Each row uses the same 1,698 regular dates, including warm-up and absences. Counts measure **provisional availability** among 446 labels with development masks. The daily screen alone and the combined screen reached the 60-label minimum on the same dates.

| Required daily inputs | Dates with ≥60 labels | Share | Daily label-days | Combined label-days | Dates blocked by market gaps after warm-up |
|---|---:|---:|---:|---:|---:|
| 60/60 | 578 | 34.04% | 210,159 | 164,633 | 937 |
| 58/60 | 1,430 | 84.22% | 518,611 | 396,843 | 85 |
| 54/60 | 1,481 | 87.22% | 540,424 | 406,922 | 34 |

All 60 scheduled live sessions remain in each window after 126 preceding sessions. Each potential input needs positive-volume final prints on adjacent sessions plus 110 qualifying pairs in the prior 126. Today's input is mandatory in all three cases. A gap of at least 20 sessions resets history on resumption. The combined screen retains C1B's prior 54/60 complete grids, 126 regular sessions, today's 72-bar, endpoint and six-interval checks, and 54 usable regular days in 60. Identity, INR eligibility and benchmark alignment remain unverified.

**Why the difference is large.** The 18 gaps break 36 adjacent pairs. A single isolated gap can block 61 successive live end dates under 60/60. Of 1,515 regular dates after warm-up, the periodic gaps alone rule out 931 under 60/60. The January gap rules out 61, with 55 overlapping. The remaining 578 exactly match the strict result. At 58/60, one isolated past gap fits once today's pair is valid again. The 58/60 rule adds 852 dates and 54/60 adds a further 51. Every pair still requires adjacent sessions. Neither relaxation restores lost records.

## Repair plan for later authorization

1. **Recover provenance first.** Seek archived original responses or the same provider, instrument identifiers and adjustment vintage. Test half-open boundaries with the next start equal to the prior exclusive end. Check IST conversions, limits, retries, pagination and year partitions. Log request bounds, response counts and hashes.
2. **Stage only the 18 targets.** Pilot 21 July 2015 and 1 January 2016 separately. Request individual target days and one adjacent session on each side for comparison only, all within development. Check dated NSE EQ identity, listing status, timezone, bar boundaries, units and adjustment basis. Require agreement with both existing neighbors. Quarantine conflicts or revised histories. Preserve genuine suspensions and no-trade gaps.
3. **Publish a separate, reversible overlay.** Admit only absent instrument–timestamp keys. Validate duplicate freedom, session grids, OHLCV consistency and provenance. Require unchanged base hashes and unchanged observations outside the targets. Recompute availability into a new version. If compatible five-minute records cannot be recovered, leave those slots missing.

## What exchange records could resolve

The [NSE end-of-day specification](https://archives.nseindia.com/content/press/EOD_CM_n_FAO.pdf) describes price, quantity, value and separate corporate records. A [historical cash-file schema example](https://rstudio-pubs-static.s3.amazonaws.com/352895_8784f514868543efb65e70afefb7acdd.html) includes ISIN and traded totals. File availability and field definitions across this period remain untested.

| Need | Proposed use and remaining check |
|---|---|
| Daily prices | Build a parallel full-period NSE EQ series using official `CLOSE`. Keep `LAST` and vendor final bars distinct. Reconcile closing and adjustment conventions before use. Daily files cannot reconstruct intraday bars. |
| INR turnover | Prefer exchange `TOTTRDVAL` after confirming each format's rupee multiplier and trade scope. For positive `TOTTRDQTY`, check value per share against same-basis daily lows and highs and reconcile independent totals. Keep zero distinct from missing. |
| Security history | Use date, symbol, series and ISIN where available. Require effective-dated security masters and listing, suspension, exit and identifier changes. Missing trades alone cannot establish status or remove survivor bias. |
| Actions | Use indicators and separate announcement and book-closure records as leads. Verify ex-dates, ratios, dividends and changes of identity from dated notices. Check vendor price and share adjustments to avoid adjusting twice. |

## Benchmark options

The [NSE index feed specification](https://archives.nseindia.com/content/press/Realtime_Index_Feed_Data.pdf) lists Nifty 500, 100 and 50. No synchronized local external pair was identified. Archive depth, access and completeness remain unverified.

- **Preferred** — seek a Nifty 500 price index archive with five-minute observations and compatible official daily closes. Verify index identity, IST boundaries, stale broadcasts and ≥98% complete regular grids after common inception. Full-period coverage would require 1,665 of 1,698. Avoid interpolation, switching feeds and index volume filters.
- **Internal fallback** — freeze 60–100 eligible names at the previous close using verified INR liquidity. Require 90% rounded up at each observation, recomputing after excluding the tested member while retaining the common clock. The same 18 outages affect this fallback. Identity and turnover still block verification.
- **Other external candidates** — Nifty 100 or 50 cash indices narrow market coverage. Treat them as separate proposals requiring approval and the same archive checks. Daily index levels alone cannot support intraday alignment.

## Reproduction and handoff

From the project root with the original isolated C1B development copies and pinned mask cache in place, run these offline commands. The diagnostic prints JSON and stops if the pinned inputs fail verification. Do not reroute the original history.

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s c1c -t . -v
.\.venv\Scripts\python.exe -B -m c1c.diagnose
```

All nine synthetic tests passed, including boundary skips, no gap bridging, lookback expiry, history resets and future independence. The strict result reproduced C1B. A separate full run matched the saved JSON exactly after parsing. No replacement archives, vendor responses or external benchmark observations were tested.

**AI log entry for Jai** — Codex added a read-only C1C diagnostic and tests, independently verified the development gaps, quantified three coverage rules and documented a reversible repair. C1C left the originals, earlier audits, sealed periods and shared logs untouched. It downloaded no replacement data and calculated no returns, factors or performance.
