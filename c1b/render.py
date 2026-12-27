"""Text handoff for Jai. Only aggregate values and reference links are interpolated."""


def markdown(data):
    cal = data["calendar"]
    raw = data["development"]
    gap = data["gap_review_live"]
    support = data["regular_quality"]
    seq = data["sequential"]
    hist = seq["first_60_timing_and_gaps"]
    pool = data["pool_experiment"]
    counts = pool["counts"]
    training = pool["training_input_opportunity"]
    units = data["units"]
    pre, post = (units["public_probe_counts"][k] for k in ("pre", "post"))
    checks = data["tests"]
    accounting = cal["development_c1_cross_tab"]
    q = data["positive_thresholds"]
    buckets = {"c1_ordinary": "C1 ordinary", "review_short": "Muhurat", "review_saturday": "Budget Saturdays",
               "review_other": "Other review"}
    cross = "\n".join(f"| {name} | {accounting[k]['in_band']:,} | {accounting[k]['endpoint']:,} | "
                      f"{accounting[k]['off_grid']:,} |" for k, name in buckets.items())
    windows = "\n".join(
        f"| {n} | {v['count_only']:,} | {v['with_endpoints']:,} | {v['pct_of_observed_with_endpoints']:.2f}% | "
        f"{v['six']:,} | {v['nine']:,} |" for n, v in q.items())
    labels = {"label": "Observed ticker", "history": "Prior daily support and current pair",
              "liquidity": "Prior complete-grid support", "timing": "Joint timing support",
              "capped": "Arithmetic ceiling of 100"}
    stages = "\n".join(
        f"| {labels[k]} | {v['minimum']} | {v['median']:g} | {v['dates_ge60']:,} | {v['pct_ge60']:.2f}% |"
        for k, v in seq["upper_all_regular"].items())
    sources = " · ".join(f"[{year}]({url})" for year, url in cal["annual_NSE_notices"].items())
    notices = list(units["sources"].values())
    return f"""# FORTITUDE · C1B research readiness

**Keep the research hold in place.** On {hist['available']:,} of {cal['regular_steps']:,} regular-clock dates, at least 60 labels had the provisional inputs below. Formal eligibility remains unknown. First reconcile the {cal['missing_count']} market-wide absences, obtain dated security and action records, and establish common turnover units and a market reference. Jai retains release authority.

## Custody and reconciliation

C1 inspected quality through 26 August 2025, including two later bonus windows. The reserve is outcome-blind per the handoff, **not pristine**. No separate fresh period is confirmed or sought.

The one-time timestamp router copied 497 files opaquely to new disjoint private destinations outside the project. Original CSVs and C1 outputs were preserved. The private manifest holds identifiers, boundaries, counts, SHA-256 digests and zero routing exceptions. Only the development allowlist enters research. A separate date guard runs before value decoding. The seal is procedural, without operating-system isolation from the original mixed files.

| IST dates inclusive | Routed rows | C1B access |
|---|---:|---|
| 2015-02-02 through 2021-12-31 | {raw['rows']:,} | Development only |
| 2022-01-01 through 2023-12-31 | {data['custody']['route_counts']['validation']:,} | Validation sealed |
| 2024-01-01 through 2025-08-26 | {data['custody']['route_counts']['reserved']:,} | Reserve sealed |

**C1 metadata only.** 79,259,890 rows = 17,235 prelisting + 78,852,694 ordinary slots + 389,961 other timestamps. The last group partitions into 55,905 off-grid + 116 opposite endpoints + 333,940 in-band timestamps on review dates. C1 removed off-grid keys before removing 15:30. It did not save all date intersections, so the full-range special-session split remains unknown.

**Development only.** The following disjoint counts plus {raw['prelisting']:,} quarantined prelisting timestamps and {raw['duplicates']:,} duplicate rows reconcile the development total. In-band means 09:15–15:25 by start label. All 15:30 records are quarantined.

| C1 date class | In-band | 15:30 | Off-grid |
|---|---:|---:|---:|
{cross}

## Exchange clock and input quality

The [calendar ledger](c1b-audit.json) compares {cal['expected']:,} scheduled dates against {cal['observed']:,} observed dates. **{cal['missing_count']} missing, {cal['unexpected_count']} unexpected.** Annual NSE schedules ({sources}), election notices and exceptional sessions establish a reference schedule. The linked secondary reports corroborate activity on missing dates. No independent complete tape or official daily close series was supplied. Missing dates consume elapsed steps and break close pairs.

All 16 development leads were checked. The 2020 budget Saturday has an ordinary grid and a rehosted NSE timetable. Its original remains unconfirmed. The 2015 budget Saturday stays on the daily clock only. The 2015 evening session has extra prints. The March 2020 halts and [February 2021 interruption](https://www.sebi.gov.in/sebi_data/attachdocs/feb-2021/1614256948318.pdf) remain separate from comparable windows. The latter has a local 11:40 start at the announced halt. The ledger records observed segments separately from scheduled hours. Several restart and feed issues lack definitive exchange verification.

On {support['seen']:,} observed regular stock-days, {support['open']:,} had positive opening prints, {support['last']:,} had final prints and {support['both']:,} had both. There were {raw['invalid']:,} invalid rows and {raw['valid_zero']:,} valid zero-volume rows after quarantine across all days. {support['traded_run_ge6']:,} ordinary stock-days had at least six consecutive unchanged traded closes. These runs are flags, not automatic exclusions.

| Minimum positive bars | Count alone | Both endpoints | Share of observed | Six intervals | Nine intervals |
|---|---:|---:|---:|---:|---:|
{windows}

The first interval needs the opening and closing print of the first bar. A later interval requires adjacent valid traded closes. One internal hole breaks two intervals. These counts use timestamps and validity alone. No returns, events, scores or outcomes were calculated.

## Point-in-time availability

These are **conditional upper bounds** under the specified proxy and warm-up assumptions. Verified counts are null. There are {data['identity']['retained_labels']} retained ticker labels and no independently verified dated NSE EQ keys. A filename cannot establish ISIN continuity, eligibility, delistings or omitted former constituents. The 360ONE quarantine follows the [issuer's listing statement](https://www.360.one/Content/Investors/360_ONE_WAM_Annual_Report_FY-2023-24.pdf#page=273).

{gap['closed_runs_ge20']} interruptions of at least 20 live steps ended across {gap['labels_resuming']} labels. The longest lasted {gap['maximum_closed']:,} steps. Another {gap['unresolved_open_runs_ge20']} such runs remained open. No resumption has renewed identity evidence. The private ledger records them chronologically. Histories restart at resumption, without changing earlier dates. The provisional calculation assumes eventual renewal. Excluding unverified resumptions from that point leaves {seq['without_unresolved_resumptions']['dates_ge60']} dates at or above 60.

| Sequential condition | Min | Median | Dates ≥60 | Share |
|---|---:|---:|---:|---:|
{stages}

The first date with 60 joint candidates was {hist['first']}. The longest subsequent gap was {hist['longest_gap_after_start']} regular steps. Daily support needs 110 close pairs in 126 prior live steps plus the current pair. The final nominal traded bar proxies a close. Turnover support needs 54 complete valid grids in the prior 60 regular steps, allowing valid zero-volume terms. Joint support also requires 60 consecutive potential daily inputs, 126 elapsed regular steps, today's 72-bar rule and 54 usable six-window days in 60 including today. A full lookback is required after inception or reset. No positive benchmark variation, forecast errors or event counts were tested. The ceiling selects no constituents. Daily counts and monthly distributions for both clocks are in the JSON.

## Units and independent reference

The [2018 bonus]({notices[2]}), [2021 bonus]({notices[3]}), [split]({notices[4]}) and [dividend]({notices[5]}) notices supplied four development ex-dates, independent of move size. Valid grids covered the ex-date and prior regular date in {units['action_presence']['both_grids_valid']} of four cases. Notices establish terms only.

Against [TCS section 16.2]({notices[0]}) and [Aarti's NSE disclosures]({notices[1]}), {pre['price_half_scale']}/{pre['price_tested']} pre-bonus price probes were near half and {pre['volume_double_scale']}/{pre['volume_tested']} volumes near twice the contemporaneous basis. Post-bonus raw-scale matches were {post['price_raw_scale']}/{post['price_tested']} for price and {post['volume_raw_scale']}/{post['volume_tested']} for volume. Exact share totals matched {pre['volume_exact']+post['volume_exact']} of six. Grid close × volume sums were within 5% on {pre['value_raw_scale']}/{pre['value_tested']} disclosed turnover dates. The 2% price and 5% volume/value bands are diagnostic tolerances. Closing conventions and auction coverage can differ. **INR ranking stays blocked.** Vendor-wide price, volume and distribution policies remain unresolved. No historical rescaling was applied.

No independent five-minute Nifty 500 or compatible daily reference was designated. The 98% and frozen-broadcast checks are unavailable. For a feasibility check, freeze all prior grid-supported labels with a prior final print, minimum 60. This pool has no value ranking. At each interval the ceiling of 90% is recomputed after removing the tested member. The common mask passed {counts['common_pass']:,}/{counts['intervals']:,} intervals. On {counts['common_but_some_loo_fail']} passing intervals some removals failed. {counts['loo_pass']:,}/{counts['loo_possible']:,} removal masks passed before requiring the stock itself.

With all 75 common slots, daily pair coverage and at least 60 pool members with 50 closing prints in succession, {training['available']} dates showed potential input support. The 252nd and 504th were {training['observation_252']} and {training['observation_504']}. The longest uninterrupted run was {training['longest_consecutive']}. At month starts, {pool['prior_month_starts_ge252_in_last504']} trailing 504-step windows offered at least 252 observations and {pool['prior_month_starts_with504']} offered all 504. These are counts with missing steps preserved. Formal benchmark and training feasibility remain unresolved.

## Reproduce locally

Use Python 3.13 with the standard library from the project root. Replay reads the development cache and rechecks the development disclosure probes. Use a new output directory for each replay. The existing private vault is in the user's temporary storage and needs protection from cleanup.

```powershell
$vault = Join-Path $env:TEMP 'Fortitude-P02-C1B'
.\\.venv\\Scripts\\python.exe -m unittest discover -s c1b -t . -v
.\\.venv\\Scripts\\python.exe -m c1b.run --vault "$vault" --out "outputs/c1b-replay"
```

Custody setup record for an authorized clean installation only. Completed once here. Do not repeat on the current source.

```powershell
.\\.venv\\Scripts\\python.exe -m c1b.custody --source "<APPROVED_C1_FOLDER>" --vault "<NEW_PRIVATE_VAULT_OUTSIDE_PROJECT>"
.\\.venv\\Scripts\\python.exe -m c1b.observe --vault "<NEW_PRIVATE_VAULT_OUTSIDE_PROJECT>"
.\\.venv\\Scripts\\python.exe -m c1b.run --vault "<NEW_PRIVATE_VAULT_OUTSIDE_PROJECT>" --out outputs
```

**Tests.** {checks['synthetic_passed']} synthetic tests passed with no failures or skips, including sentinel isolation through cached diagnostics, future-gap mutation, f = 2 conversion, double adjustment and constituent removal. {len(checks['aggregate_checks'])} aggregate checks passed. External checks marked unavailable remain open.

**AI-log entry for Jai.** Codex isolated C1 by date, reconciled aggregate accounting, audited development input availability and checked public controls. No strategy work or later OHLCV inspection occurred in C1B.
"""
