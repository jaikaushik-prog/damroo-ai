# Fortitude R2 · Historical event feasibility

**GREEN for the provisional F3/F4 screen. AMBER for development backtesting.** The same 60 or more prior-basket labels had both event histories on **1,314 of 1,327 regular dates (99.02%)**. The requirement was 80%. The largest obstacle to using those histories is market breadth. Even at 58/60, only **139 of 267** scheduled closes had four stock inputs and an observable F5 vector.

This is a study of input availability from 2 February 2015 through 31 December 2021 IST. Historical eligibility, tradability and predictive value remain unknown. [Full counts by month, signal and slot](r2/counts.md) · [Frozen schedule and reproduction](r2/README.md) · [P03 revision 1.1](Fortitude-P03-Five-Factor-Protocol.md) · [Independent review](Fortitude-P03-Review.md)

## Joint support after the predetermined warm-up

Count through the decision close over the last 126 regular sessions. A3 requires 12 valid shocks. A4 requires eight valid completed excursions. The two sets are intersected by label before testing the 60-name floor. A historical participation may predate a label's inclusion in today's basket. The screen uses the prior basket and can pass despite an absent print today.

| At least 60 qualifying names | Regular dates, 1,327 | Rebalances, 267 | Regular rebalances, 266 |
|---|---:|---:|---:|
| A3 | 1,314 (99.02%) | 263 (98.50%) | 263 (98.87%) |
| A4 | 1,314 (99.02%) | 263 (98.50%) | 263 (98.87%) |
| Same names in A3 and A4 | 1,314 (99.02%) | 263 (98.50%) | 263 (98.87%) |
| Both plus current stock-day quality | 1,301 (98.04%) | 263 (98.50%) | 263 (98.87%) |
| Four stock inputs, 60/60 | 572 (43.10%) | 117 (43.82%) | 117 (43.98%) |
| Four plus F5 vector, 60/60 | 552 (41.60%) | 115 (43.07%) | 115 (43.23%) |
| Four stock inputs, 58/60 | 1,301 (98.04%) | 263 (98.50%) | 263 (98.87%) |
| Four plus F5 vector, 58/60 | 684 (51.54%) | 139 (52.06%) | 139 (52.26%) |
| Four stock inputs, 54/60 | 1,301 (98.04%) | 263 (98.50%) | 263 (98.87%) |
| Four plus F5 vector, 54/60 | 684 (51.54%) | 139 (52.06%) | 139 (52.26%) |

The first potential reference follows 60 regular sessions. Allow 126 further live steps for beta and 60 regular steps for prior risk, with the F3 slot histories running concurrently. The first structurally mature event date is 4 February 2016. The 126th date counting from there is **8 August 2016**. Every subsequent scheduled regular date stays in the denominator. Signals follow every fifth live close from **6 February 2015**. The one special signal in this window counts as unavailable. The 126-session test passed, so the 252-session historical sensitivity remained closed.

Median rolling participation was **275 for A3, 316 for A4 and 275 for both**. The prior pool fell below 60 on all 13 failing regular dates. A further 13 lacked current stock quality for 60 of the same names. Marginal pass counts alone would have missed that distinction.

## R2.1 · Completing the missing R1B intersections

The following counts include warm-up. Each cell shows **regular dates / scheduled rebalance closes** out of **1,698 / 342**. The daily policy changes F1 alone. The provisional reference and the 54-of-60 regular-day F2 rule stay fixed.

| Screen with at least 60 names | 60/60 reference | 58/60 sensitivity | 54/60 diagnostic |
|---|---:|---:|---:|
| Stock daily history | 578 / 118 | 1,430 / 289 | 1,481 / 300 |
| Stock plus C1C grid and stock-day screens | 578 / 118 | 1,430 / 289 | 1,481 / 300 |
| Above plus aligned daily market and prior beta | 578 / 118 | 1,392 / 281 | 1,441 / 291 |
| Above plus intraday alignment and positive risk | 578 / 118 | 1,392 / 281 | 1,439 / 291 |
| Intraday plus breadth and dispersion | 578 / 118 | 730 / 146 | 730 / 146 |
| Intraday plus complete market RV grid | 557 / 116 | 1,319 / 268 | 1,355 / 276 |
| Intraday plus all current F5 inputs | 557 / 116 | 701 / 143 | 701 / 143 |
| Above plus simple-rule history | 479 / 100 | 595 / 121 | 595 / 121 |

Standalone market counts were **1,620 / 327** for the prior pool, **1,602 / 326** for the daily reference, **803 / 161** for breadth, **1,474 / 300** for complete 75-interval grids and **744 / 151** for the combined vector. Breadth and dispersion use the same 60 or more prior members with 50 consecutive closes through today. The combined count requires current daily market coverage too. On these dates, the median share of prior members used for breadth and dispersion was 99.51%. Intraday alignment still removed 17, 2,242 and 3,060 label-days respectively from the aligned daily sample, even when date counts barely changed.

### Why F1 and F5 lose many of the same dates

The 18 market-wide missing regular sessions break 36 adjacent daily pairs. No pair spans a hole. After 186 live steps, 1,515 regular opportunities and 305 scheduled signals remain. The outage dates alone force the following failures. The rows overlap.

| Failure attributable to missing dates | 60/60 | 58/60 | 54/60 |
|---|---:|---:|---:|
| Current or trailing pair requirement | 937 / 187 | 85 / 15 | 34 / 4 |
| Broken 50-close breadth history | 785 / 158 | 785 / 158 | 785 / 158 |
| Broken breadth despite sufficient intraday support | 0 / 0 | 662 / 135 | 709 / 145 |

An isolated outage removes two adjacent pairs. The 58/60 rule may qualify from the second subsequent live date. Breadth still needs 50 consecutive closes. The 852 extra stock-screen dates under 58/60 shrink to 144 extra dates with all current F5 inputs before event requirements, then **132 dates and 24 scheduled signals** after warm-up and both event requirements. These are exclusion counts. Repairing the dates could also change the reference, beta and event times.

Only **19 of 83** month starts had at least 252 observable vectors in the preceding maximum of 504 live steps. None had 504. This is an upper bound on months meeting the HMM training conditions. The simple comparator requires 100 complete grids in the previous 126 regular sessions. After the joint event screen it had inputs on **479 / 100** at 60/60 and **595 / 121** at 58/60 and 54/60. No model or admission decision was evaluated.

**Recommendation.** Keep 60/60 as the reference and 58/60 as the predefined sensitivity. Require today's aligned pair and the same observed dates for both daily sums in the fixed window. Never bridge a gap, reach back for substitutes or rescale. Keep 54/60 diagnostic only. It added no joint dates beyond 58/60 despite small differences in the available names.

## R2.2 · Historical market events

| Classification | All 1,698 regular dates | 1,327 post-warm-up dates |
|---|---:|---:|
| F3 calibration warm-up | 126 | 0 |
| F3 ambiguous path / unknown cutoff | 97 / 44 | 57 / 0 |
| F3 verified no shock | 659 | 582 |
| F3 first shocks | 772 | 688 |
| Of those, missing follow-up / completed | 1 / 771 | 0 / 688 |
| F4 unobservable before trigger / no decline | 149 / 347 | 41 / 293 |
| F4 first declines | 1,202 | 993 |
| Of those, completed / verified incomplete / unobservable after trigger | 423 / 716 / 63 | 362 / 602 / 29 |
| Both triggered / both completed | 744 / 253 | 664 / 234 |
| Completed windows sharing intervals / shared five-minute intervals | 140 / 1,146 | 128 / 1,038 |

**F3.** Across 23 starts per regular session, 36,175 of 39,054 three-bar moves were observed, including warm-up. Of 36,156 slots with 126 preceding regular dates, 34,930 had at least 100 valid same-slot observations and 33,875 also had the current move. Use the first move at or below the lower of −20 log bp and the linearly interpolated prior fifth percentile. Require all six subsequent intervals. A missing path that could conceal an earlier qualifying move ends the search. No replacement is allowed.

An observed move above −20 log bp cannot qualify at any percentile. The accepted [first-event rule](Fortitude-P03-Review.md) therefore lets that slot be ruled out even if its cutoff is missing. **One** first shock followed such a slot. The stricter [A3A assumption AS3](review_tests/A3A-acceptance.md) would classify that search as ambiguous. Keep this difference visible for integration.

**F4.** Use the latest running high, freeze it at the first 40-log-bp decline, then require a subsequent close within 5 log bp of that high or higher on the same day. Missing paths made **212** searches unobservable, including the 63 after a trigger. Only intact paths through the close can establish non-recovery. Completed anchor-to-recovery times ranged from **15 to 370 minutes**, with a median of **105** and interpolated P10/P90 of **30 / 289**. Trigger-to-recovery median was **70 minutes**.

**Keep both hypotheses for development.** Of 423 completed F4 trips, 253 shared a day with a completed F3 event, 139 had verified no shock, 19 had ambiguous F3 evidence and 12 were in F3 calibration. The 1,146 shared bars compare with 6,939 F3 and 11,091 F4 bars. Only a positive-length intersection counts. On event dates, at least 60 prior members qualified for 751 F3 and 397 F4 completions. This establishes distinct observation opportunities. Redundancy of the stock responses and incremental value remain untested.

## What these counts establish

- **Source and reference.** The existing C1B development adapter checked the mask inventory, source digests, timestamps and calendar bounds. The calculation used 446 retained labels. The unranked C1B proxy uses all prior members with a prior final print and at least 54 complete valid grids in 60 regular steps. It can exceed 100 names. A resumption after 20 absent live steps starts a new history. The common return is the log of one plus the mean simple return of observed members. At least 60 members and rounded-up 90% coverage are required. Member-specific calculations remove the stock and recheck 90%. Common timing still has self-inclusion. Of 118,709 supported common intervals, 16 failed the stricter member-removal check.
- **Observed numerical support.** Rolling OLS includes an intercept, uses at least 110 aligned pairs in the previous 126 live steps and requires positive market variance. A qualifying stock day has real endpoints and at least 72 positive-volume bars. F2 needs at least 54 usable days with a complete six-interval window in 60 regular steps. A finite nonzero residual square establishes positive scale without estimating any event score. F3 requires the scale through the prior regular day and the complete nine-interval path. F4 requires the full anchor-to-recovery path. Both require their starting boundary, the frozen prior slope and aligned reference intervals. An observed zero counts. Missing evidence never counts.
- **Conditional limits.** The arithmetic checks above are included in the reported intersections. The counts bound usable decisions conditional on this fixed proxy, before identity, adjustment, execution and model checks. A different basket or index could change the events in either direction. Formal P03 coverage is **unknown**.

| Outstanding evidence | Decision it prevents |
|---|---|
| Dated EQ identities and symbol changes | Linking histories through renames, suspensions and re-listings |
| Corporate actions and adjustment conventions | Distinguishing mechanical jumps from economic movement and trusting beta and event clocks |
| Comparable INR turnover or validated historical price and volume units | Constructing the actual prior top 100 and assessing liquidity |
| Point-in-time membership, exits and delistings | Establishing population coverage and quantifying survivor selection |
| Synchronized daily and five-minute external reference | Verifying index coverage and sensitivity to internal basket membership |
| Missing session recovery, stale prints, opening evidence and marks | Confirming tradability and treatment of absent observations in a later backtest |

## Verification and scope

The [R2 synthetic suite](r2/test_r2.py) passed 22 tests. The guarded run reproduced C1C stock-only dates and label-days and C1B common-grid totals. A separate in-memory calculation compared rolling expiry counts with per-label 126-bit histories on the same event masks. All **1,514,616** membership checks agreed. This independently checks aggregation only. All 23 slot rows and 397 monthly rows reconcile to their totals. [Run commands](r2/README.md) require the already approved local development installation.

No forward returns, stock-level event scores, ranks, portfolios, prediction tests, fitted HMM, or optimization. No external data or sealed periods were opened. ICIR weighting and HAR-RV remain deferred. R2 ends here.
