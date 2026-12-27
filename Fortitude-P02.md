# Fortitude • P02 | Data decisions after C1

**27 December 2026 · Research decision draft · Strategy implementation paused**

This is an addendum to P01 for Jai's decision log. Record sections 1–7 in the existing DECISIONS.md, preserving earlier entries. Sections 8–9 are assignments. Only the data audit and independent review are in scope. No clearance for C2, A2, a model fit, a portfolio, validation access or final evaluation. The rules below are recommendations to freeze before examining outcomes. They do not certify the local data.

## 1. What C1 establishes

The supplied summaries cover 497 CSV labels and 79,259,890 rows from 2 February 2015 through 26 August 2025. All 497 support start labels with +05:30. C1 reports zero duplicate timestamps and 18 passing synthetic tests. The benchmark was null. Benchmark matching has only been checked on fixtures. No historical strategy result is in either attachment. I checked the aggregate arithmetic. The raw files, local program and test suite were not available for independent execution.

| Aggregate check | Reconciliation | Interpretation |
|---|---|---|
| Raw rows | 79,259,890 − 17,235 = 79,242,655 | The quarantined 360ONE rows stay separate. |
| Candidate panels | 497 × 2,568 = 1,276,296 possible stock-days | 201,526 outside observed spans. Do not count those automatically as vendor outages. |
| Inside spans | 1,027,260 complete + 25,972 partial + 21,538 absent = 1,074,770 | 20,056 absences lie in runs of at least 20 sessions across 26 labels. |
| Slot arithmetic | 78,852,694 present + 139,706 missing in partial days + 75 × 21,538 absent = 80,607,750 | Exactly 75 × 1,074,770. |
| Present slots | 76,935,081 positive + 1,888,751 zero + 28,862 invalid = 78,852,694 | Raw zero and failed-price counts use different populations. |
| Unallocated to regular grid | 79,242,655 − 78,852,694 = 389,961 | Explain via mutually exclusive buckets. Do not subtract the 55,905 off-grid rows again without their intersections. |
| Full valid grids | 1,025,168 − 882,936 = 142,232 with at least one zero-volume bar | 25 are zero throughout. 82.15% all-positive coverage is an in-span number. C1 does not report the count passing the proposed 72-bar rule. |
| Common panel | 7,610 of 192,600 possible standard slots, about 3.95% | Never inner-join all 497 across the whole history. |

One early end and 161 late starts are warnings about the universe. A current list of files cannot recover omitted firms. Describe evidence as conditional on the supplied stock histories unless dated coverage of listings, former members and exits is demonstrated. Two bonus checks cannot establish the price or volume basis of the panel.

## 2. Boundaries and custody

Jai confirmed that no separate holdout was created before C1. C1 scanned the full range and reported aggregate price screens. It also checked two specific bonus windows inside the proposed reserve. Supersede P01's illustrative final dates. Use inclusive IST dates and actual exchange sessions.

| Block | Calendar envelope | Current permission |
|---|---|---|
| Development, including trailing warm-up | 2015-02-02 through 2021-12-31 | Data integrity and availability counts only. Late listings must warm up separately. |
| Validation | 2022-01-01 through 2023-12-31 | Seal now. Later evaluate the prewritten comparisons after a separate release. Log all changes. |
| Reserved evaluation in the supplied files | 2024-01-01 through 2025-08-26 | Seal now. Data quality was inspected. Performance is unexamined according to the handoff. No tuning or diagnosis on this block. |
| Strictly fresh extension, if obtainable | 2025-08-28 through 2026-11-30 | Target a separate untouched source period. Availability is unknown. A date envelope does not establish that observations exist. |

A genuinely uninspected period is still outstanding. The competition asks for some unseen data and at least two years of daily history. Use the entire approved historical study to meet the history minimum and report each split separately. Before opening validation, record whether a fresh panel can be reserved on the same definitions, with dated evidence of provenance and no prior outcome review. Prefer that block for the final unseen claim. If it is secured, keep the 2024–25 reserve as a locked secondary replication and open both only after the freeze. Never use replication results to alter the fresh test. If it is unavailable, the 2024–25 reserve supports an outcome-blind evaluation only. Disclose exactly what was seen and do not claim a pristine holdout or guaranteed compliance. Do not choose among cutoffs based on returns. 27 August 2025 was an NSE cash-market holiday.

Route mixed files once locally by the timestamp field, copying other fields opaquely to new disjoint private destinations outside the repository. No overwrite, no modification of originals. Fail closed on ambiguous dates. Record only file identifiers, split boundaries, counts, checksums and routing exceptions for custody. Retire full-sample derived caches from the research path without deleting them. Use a development-only allowlist and an end-date guard before parsing price fields. Keep the guard independent of CLI parameters and reject attempts to override the date range. Do not open or profile either sealed partition after routing. Keep all private data and absolute local paths out of shared summaries.

For later use only, carry trailing histories forward in time, restart each evaluation portfolio in cash and discard any formation row whose planned exit enters the next block. Entry at the open of t+1 and exit at the open of t+6 use five exchange-session intervals. Record unresolved exits explicitly. Freeze the universe logic, dates, source versions, code, costs, parameters, comparisons and random seeds before the final test.

## 3. Session clock and missing observations

1. Count every independently confirmed live NSE cash trading date once, including weekend and short sessions. Reconcile all dates against exchange reports and circulars, in both directions. A missing market day cannot be inferred from stock CSVs alone. Fortitude-C1-calendar.csv covers only the 24 dates C1 flagged. Empty times indicate unresolved hours. Secondary sources are leads for verification.
2. On a regular day the 75 starts are 09:15 through 15:25 IST. A 15:25 bar becomes known at 15:30. Quarantine extra 15:30 timestamps pending vendor explanation. A Saturday with ordinary hours can qualify. For a day with split trading segments, count one trading date and keep segments separate.
3. Maintain two clocks. Count all live dates for daily close-to-close returns, holding periods, cash, risk and corporate actions. Count only verified uninterrupted full-length dates for comparable intraday windows and time-of-day statistics. A regular date with a stock-specific gap still occupies its place in a rolling lookback. Maintain a ledger of short, halted or unverified market dates. Retain their genuine daily changes and reopening risk. Never compress a halt or overnight break into a five-minute return.
4. A stock bar needs a unique aligned timestamp, finite positive OHLC with low ≤ min(open,close) ≤ max(open,close) ≤ high, finite nonnegative volume and verified units. Volume must be positive for a stock price observation used in a path or a fill. Keep valid zero-volume rows as flags. Official index levels have no volume requirement. No interpolation, zero-return substitution, or last-price fills.
5. On ordinary dates require a real first and last stock print and at least 72 valid positive-volume bars for intraday day eligibility. Within an eligible day reject any return touching a missing boundary and any window containing such a return. F3 needs a fully observed shock and follow-up. F4 needs a fully observed path through same-day completion. Absence means unavailable, never a zero score. An unchanged price with a trade can be valid. Track stale runs separately.
6. Prefer consistent daily reference prices on the matching basis for daily observations. Otherwise use validated first open and final traded five-minute close as labelled proxies. Distinguish official close from the last bar close. No bridge across missing exchange dates. A verified daily record can rescue a daily observation only. If a valid daily price is unavailable for held exposure, preserve the position, flag stale valuation and suspend new risk until reconciled. A suspension, delisting, locked quote or gap cannot manufacture an exit. Only observed information at the fill timestamp can determine a simulated fill. Never reject a morning order using that day’s final count of valid bars. Block any final performance claim on unreconciled holdings.

## 4. Security identity, liquidity and eligibility

- **Scope.** NSE cash ordinary shares in the EQ series. Exclude ETFs, funds, bonds, preferred shares, non-equity series and ambiguous instruments. Use a dated instrument key with exchange, series, symbol interval and ISIN. Track changes in ISIN only with an effective-dated link. Treat a provider ticker alone as unverified. Keep verified and provisional statistics in separate columns so missing reference files do not silently become eligibility failures or approvals. Never splice merely because a filename matches. Separate confirmed identities and provisional labels in audit counts.
- **Historical eligibility.** Use only status and information available at the time. Reject prelisting observations. Respect suspensions, exits and relistings. Keep the 17,235 suspect 360ONE rows quarantined. Review the 26 long-gap labels chronologically. Never blacklist a name in its earlier years because of a later disappearance. At the first missing date that stock lacks a fresh signal. A run of 20 or more consecutive missing sessions requires renewed identity evidence at resumption and a fresh warm-up. No return spans the gap. A verified identity break resets every lookback immediately.
- **Liquidity.** Before session t, rank eligible shares using the median of daily INR traded value over the previous 60 regular sessions through t−1 with at least 54 verified days. Prefer exchange-reported traded value. Otherwise use the sum of bar close × volume only in consistent rupee and share units on complete valid 75-slot grids, allowing verified zero-volume terms to contribute zero rupees. Never replace a missing slot with zero turnover. Record the source and units. Do not mix bases across names. If neither source can be validated, report a provisional availability count separately and block formal liquidity ranking.
- **Universe.** Take up to 100 names in descending liquidity order. Break ties by the stable security key. No replacements after seeing day t. At the completed close apply current quality, history and availability masks. Require at least 60 names with all four scores for a later selection decision. Below 60, admit no new positions. Do not discard the date from the evaluation. Freeze the same mask for paired comparisons. Report a secondary coverage count on the unrestricted universe. Do not require future labels or future tradability for eligibility.
- **Timing.** Daily regression history needs 110 aligned observations in the last 126 preceding live dates and positive benchmark variation. Require 60 consecutive valid daily forecast errors for F1. For F2 require 54 of 60 regular dates, each meeting the 72-bar rule and containing at least one valid six-return window. Report actual window count, out of at most 4,200. F3 and F4 need at least 12 and 8 completed valid events, respectively, in 126 regular dates. Retain the P01 event cutoffs and same-day rules. These are future implementation requirements. C1B checks input availability only and must not compute the factors or detect return-based events.

## 5. Corporate actions and economic units

Use exchange notices, dated security records and contemporaneous daily reports. Test price and volume separately on development evidence. Compare like-for-like units, recognising that aggregate volume definitions and auction coverage can differ. Preserve original fields alongside any verified conversion.

| Situation | Decision |
|---|---|
| Split or bonus, f new shares per old share after the action | For historical observations expressed in the new units, divide pre-event prices by f and multiply pre-event share volume by f only where needed. At a 1:1 bonus f = 2. Verify traded value is invariant apart from rounding. Double adjustment is a failure. |
| Vendor units unknown or inconsistent | Do not infer units from a smooth chart. Compare against original traded prices and volumes around documented action dates. Do not use affected observations for INR turnover, share quantities, fills or capacity claims until reconciled. |
| Signals versus execution | Use split and bonus consistent price returns on information effective by the decision date. Use contemporaneous raw prices and share units for any later simulated ledger. Transform held quantities, cost basis, order levels and stops once. Keep uncredited entitlements distinct from sellable shares. |
| Cash dividends | Use price-return inputs. In a future wealth ledger book a verified entitlement once, recognise cash on payment and avoid double counting adjusted prices. If dividend evidence is unavailable, label a common price-only comparison and do not claim total return. |
| Merger, rights, demerger, suspension or unexplained discontinuity | Require dated terms. Quarantine affected new observations from the first detectable problem, restart history where continuity fails, and retain unresolved holdings with an exception record. Never erase losses retrospectively. |

C1's 909 intraday jumps and 145 opening gaps of 20% or more are screens. The 34 near common ratios do not prove an action. Never mechanically remove, cap or rescale a move solely because it is large. Require documentation or a confirmed feed error. Check for actions below 20% as well. A cross-sectional activity proxy is not an INR liquidity measure.

## 6. Market reference and attribution

**Recommended hierarchy, chosen once with development availability.** Use a synchronized five-minute Nifty 500 price index plus a compatible daily reference if available. Require a consistent IST convention, documented index identity, aligned session boundaries and complete regular grids on at least 98% of confirmed development regular dates after common source inception. This is a proposed feasibility cutoff, not a measured property of the data. Publish the exact start and any shortened history. Require sufficient history for P01 training before validation. Check for frozen broadcasts. No volume test on an index and no daily-to-intraday interpolation. If absent or inadequate, apply the internal alternative below. Do not splice references day by day or choose one using performance.

**Internal alternative.** Freeze the previous-close liquidity basket of up to 100 for day t. Require at least 60 members. For each five-minute interval use only stocks with valid returns at both endpoints. For the first interval use the verified opening price and first bar close. Compute the equal-weight arithmetic mean of valid simple returns, then take log(1 + mean) and compound for the common path. For a daily return use compatible valid adjusted close-to-close endpoints. Require at least 90% of the fixed basket, rounded up, at each interval or daily return. No substitution of absent names or forward-filling. Reference calculations must not use a whole-day eligibility flag that is only known later.

Use one common event clock and market path for market shocks, high-water marks and recovery times. For stock-level exposures and residuals exclude that stock from its own proxy before applying the 90% rule to the remaining membership. Retain the shared event times and common F3 shock denominator. For an official external index do not claim an exact leave-one-out series without historical weights. Use the internal alternative as a sensitivity check. Report constituent coverage and the sensitivity of events to large contributors.

A bad reference interval invalidates affected events. After a gap, any running-high path whose anchor can no longer be verified is unavailable for that day. No manufactured recovery across missing data. At a short or broken market session do not create an intraday variance observation by treating absent bars as zero. Later regime work must preserve elapsed session steps and distinguish missing observations from calm ones. For unavailable market features abstain from new risk, retain existing positions and preserve the exchange clock. If neither benchmark works, stop before signal work. An internal market proxy shares the supplied universe's selection bias. Report it as an internal control. A passive basket and ordinary momentum remain separate comparisons.

## 7. A1 findings and release criteria

Keep P01's primary comparison of full ranking against F1 alone on the same shortlist with identical gate, costs, size and risk rules. Distinguish exposure reduction from selection skill. In a later approved study report differences in gross exposure, beta, cash days and halt dates, plus a matched-exposure diagnostic using information known before the return interval. Realised same-day scaling is descriptive only.

- F2 needs comparable volatility and window counts. Random deletion alone cannot establish that an observed maximum is unusual. Preserve the daily best-day comparator.
- F3's numerator is A + min(0,B). Even symmetric follow-up noise gives a negative average penalty of half the mean absolute noise. Check residual volatility, beta error, stale bars and downside-beta alternatives. Keep missing events out of the median.
- F4's evidence concerns completed trips. Report completion rates and the age of the last usable event. Never complete yesterday's excursion today. Test neither, F3 only, F4 only and both on matched dates. Do not merge on correlation alone.
- Keep the filtered HMM and simple gate as candidates only. Audit past-only training support. Keep ATR sizing common, defer HAR and omit Black–Litterman in this pass. A1B findings remain to be reconciled.

**Release requires a separate decision by Jai.** Record the routing manifest, calendar reconciliation, eligible count distribution, unresolved identity and action count, usable turnover basis, benchmark feasibility, survivor limitation and final holdout status. Distinguish an unavailable check from a failed check. C1B and A1C alone do not release strategy work. The next decision is whether a data-only event coverage study is justified. Score construction, testing the return hypothesis and opening any later interval require later instructions.

**Suggested decision-log entry.** 27 Dec 2026 IST • P02 proposed after C1 and A1. C1 covered the proposed reserve before partitioning. Protect 2022 onward, use development-only input checks, select the benchmark by availability and resolve unit consistency before liquidity selection. No returns or strategy optimisation authorised. Owner Jai. Record the actual adoption time and local audit version when accepted.

## 8. Codex C1B • Same C1 chat • Send now

Read P01, this memo, the calendar CSV, the existing C1 outputs and your own C1 audit definitions. Execute the following data work only. You may write isolated data-audit helpers, fixtures, tests and new C1B audit outputs. No edits to shared decisions, research documents, C1 originals, engine, dependencies or Git state. Keep all data local. Do not fetch new price panels. Use the same approved C1 source. Do not start C2.

1. Establish access boundaries first. Confirm the C1 source range from its existing metadata. Route by date as in section 2 if mixed. Prove with a synthetic sentinel that no post-2021 OHLCV enters the development parser, derived cache or diagnostics. If routing is unsafe or storage is insufficient, leave the original intact and use a strict streaming allowlist plus a private manifest. If isolation is impossible, perform only synthetic tests and review existing aggregate metadata. No separate fresh period is currently confirmed. Do not discover it by scanning new price files.
2. Reconcile the original 389,961 timestamp difference using existing C1 artifacts and code definitions only. Produce a disjoint accounting of prelisting, ordinary grid, extra endpoint, off-grid, special, review and other rows where possible. If the necessary intersections were never saved, say so and demonstrate the exact accounting on development only. No full-history rescan for statistics.
3. On 2015–21 only, compare observed dates with a dated reference calendar where available. Public exchange calendars and notices can be consulted without sending private data. Use the calendar CSV as exception leads. Count both missing and unexpected dates. Show 75-, 72- and 70-positive-bar coverage, usable endpoints and counts of contiguous six-return and nine-return spans. Count the number of stocks per day passing identity, daily-history, liquidity and timing requirements sequentially, with monthly minimum, median and percentage of dates with at least 60. Label any upper bound. Never hard-code future exclusions.
4. Distinguish verified IDs from ticker labels. Review only gaps observable in development. Check action support, prices, volumes and INR turnover against available development references. Test the f = 2 conversion and double adjustment on fixtures. Keep detailed mappings private. Report missing evidence precisely. Do not revisit the two later bonus windows.
5. Inventory the independent index and daily reference. If possible compute synchronized availability and the 90% leave-one-out coverage mask from timestamps and validity alone. Test removing a constituent with a tiny synthetic fixture. Report the first eligible history, gaps and whether 252 and 504 input dates could be available. No market returns, event detection, factor scoring, regime fitting, forecasts, trading rules, simulation, forward labels or performance metrics.
6. Deliver outputs/C1B.md and outputs/c1b-audit.json as aggregate summaries. Include scope, exact reproducible command with placeholder paths, tests actually passed or failed, unresolved checks and recommendation. Put no raw rows, prices or private paths in these summaries. Continue all independent checks if references are missing. Stop at handoff.

## 9. Claude Code A1C • Same A1 session • After A1B finishes

Stay in plan mode, text review only. Use P01, this memo, the calendar CSV, the original aggregate C1.md and c1-audit.json and the A1/A1B discussion. No terminal commands, script execution, file changes, raw data, new Codex outputs or implementation inspection. Do not start A2 or repeat A1B.

Independently recompute the aggregate identities. Identify what the summaries cannot establish. Try to break the proposed controls with five small cases. Give the input, earliest knowable time, expected result and one failing assertion for each.

1. A future 20-session gap or a later delisting changes an earlier universe.
2. A 75-slot day has one zero-volume observation inside a shock, and a separate valid 72-bar day has a missing endpoint.
3. A 1:1 bonus has adjusted prices and unadjusted volume. Show the effect on liquidity ranking and what gets quarantined.
4. An equally weighted proxy just meets the coverage floor before removing the tested stock. Check the leave-one-out denominator and common event clock.
5. A weekend session, a circuit halt and a missing market-wide date intersect a five-session horizon or a split boundary.

Return at most 600 words. Include the three release blockers in order, the smallest defensible edits, and one accurate sentence describing prior data access to judges. Distinguish schedule evidence from verified local prints and selection bias from timestamp leakage. State any unresolved A1B disagreement briefly. Finish in chat only.

## Reference notes

The uploaded C1 summaries are the source for all local counts. The calendar CSV contains a source and evidence grade on each row. Neither the CSV nor the public sources certify the local history.

- [NSE cash-market 2025 holidays](https://nsearchives.nseindia.com/content/circulars/CMTR65587.pdf?f=0ENJ) and [NSE trading statistics and report definitions](https://nsearchives.nseindia.com/content/circulars/CMTR53595.pdf)
- [NSE security and symbol change files](https://www.nseindia.com/market-data/securities-available-for-trading) and [NSE corporate actions](https://data.nseindia.com/corporate-actions)
- [Nifty 500 description](https://nsearchives.nseindia.com/content/indices/ind_nifty_500.pdf). Historical bars are a separate availability question.
- [RELIANCE ex-date 28 October 2024](https://nsearchives.nseindia.com/content/circulars/CMPT64652.pdf) and [HDFCBANK ex-date 26 August 2025](https://nsearchives.nseindia.com/content/circulars/FAOP69840.pdf). These are derivatives adjustment notices used only for the underlying event dates and ratios. They cannot establish a cash CSV vendor's methodology.
