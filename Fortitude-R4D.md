# Fortitude R4D · Why the same WG weights produced opposite results

**Two extra investments put the 58/60 book much closer to its loss limit. The permanent halt then kept it in cash while the strict book recovered.** All 11 shared admissions through the trigger had identical eligible universes, shortlists, selected names and order. On the trigger day the strict book actually lost slightly more. The difference was the loss already accumulated.

The strict book finished **+24.29%** and the sensitivity book **−9.17%**. Of their **33.47 percentage-point** gap, **3.35 points** were present at the first halt decision and **30.11 points** accrued afterward. The result is fragile to opportunity coverage and the risk rule. There is little evidence here of a collapse in WG's ability to rank stocks on the same dates.

[Protocol frozen at `3e5a8e3`](r4d/PROTOCOL.md) · [15 diagnostic tables](r4d/evidence.md) · [Reproduction](r4d/README.md) · [Original R4C experiment](Fortitude-R4C.md)

## 1. The loss that mattered occurred before the halt

Start each original book at 100. Both last touched their confirmed peak of 100 on 6 September 2016. The permanent halt line was 92. The peak-to-trigger loss and inception-to-trigger loss therefore coincide.

| 27 September 2017 | Strict 60/60 | Sensitivity 58/60 |
|---|---:|---:|
| Prior confirmed NAV | 96.1182 | 92.7132 |
| Room above the halt line | 4.1182 | 0.7132 |
| Change on the trigger day | −1.7382 | −1.6877 |
| Closing NAV | **94.3800** | **91.0255** |
| Distance from the line | +2.3800 | −0.9745 |
| Stop sales that day | 1 | 1 |
| Positions at that close | 8 | 8 |

The eight positions matched by signal and security. The sensitivity book had already absorbed losses from two additional cohorts. Their last sale or transfer to a common renewal was two live steps before the trigger. A renewal can continue to hold some of the same stocks.

### Where the early gap came from

| Actual activity through the trigger | Invested cohorts | Gross P&L | Fees | Net P&L |
|---|---:|---:|---:|---:|
| Strict, common dates | 10 | −3.8810 | 1.7390 | −5.6200 |
| Sensitivity, common dates | 10 | −3.8347 | 1.6810 | −5.5158 |
| Sensitivity, additional dates | 2 | −3.1440 | 0.3148 | **−3.4588** |
| Sensitivity, total | 12 | −6.9787 | 1.9958 | −8.9745 |

The extra cohorts cost **3.4588**. On the common dates the sensitivity book did **0.1042 better**. This offsets a small part of the loss, leaving a strict lead of **3.3545** at the trigger. Numbers use unrounded values. Viewed by accounting component, the gross gap was 3.0977 and the fee difference was 0.2568. These are two ways to partition the same gap.

Of 11 common admissions, ten generated investments in both books. Both had ten missing entry prints. On common cohorts, 80 purchases, 24 stop sales, 35 scheduled sales and 14 trims matched by session, signal, key and reason. Strict had one additional purchase. Quantities and funding could differ because the books had different NAV and carried positions. The two extra admissions raised average pre-trigger exposure from 9.49% to 11.85%.

Pooled stop exits lost 7.678 in strict and 9.397 in sensitivity, including costs. Sensitivity recorded four more stop sales. Unrealized losses at the trigger were 0.831 and 1.733 respectively. Stops, marks, fees and cohort contributions overlap. To keep earlier gains and losses with the originating signal, carried units transfer between cohorts at the observed roll reference, with no extra charge. The ledger itself is unchanged.

### One cohort mattered much more than one stock

Both additional cohorts lost money. The worse one accounted for **92.87%** of their combined loss, about **3.21 NAV units**. Removing that contribution from the fixed arithmetic leaves an extra-cohort loss of 0.247. The two cohorts shared seven of ten selections, so these were closely related exposures.

Of 11 distinct securities with an executed or carried position across the two extra cohorts, nine lost money. The largest losing security accounted for **15.71%** of the 3.579 negative pool, the three largest for **43.18%**. Removing the largest contribution leaves −2.896 net across the extra cohorts, still enough on fixed arithmetic to leave the book below 92. Removing the three largest leaves −1.913. Across the full 58/60 book the three largest losing securities represented 19.11% of its negative pool. This concentration is substantially stronger by cohort than by security. None of these subtractions simulates a different order path.

## 2. How coverage changed the opportunity set

The original 267 signals include one crossing exclusion, leaving 266 in-bound slots. Four had no eligible panel under either rule. All 117 strict panels also qualified under 58/60. There were 145 additional panels.

| Formation group | Eligible | Missing current market | Short simple history | Veto | Admitted | Admitted through trigger |
|---|---:|---:|---:|---:|---:|---:|
| Common | 117 | 2 | 15 | 11 | 89 | 11 |
| Additional under 58/60 | 145 | 121 | 3 | 2 | 19 | 2 |

The original F1 rule requires 60 aligned pairs. Its sensitivity accepts at least 58, still including today's pair. All other inputs and the ≥60-name minimum remain fixed. On **every additional panel** the archive had zero stocks passing the strict four-input intersection. The relaxed intersection averaged 277.7 names. All **190 selected slots on the 19 additional admissions** had exactly 58 pairs. Coverage opened entirely new trading dates.

This pattern is consistent with the [R3A outage analysis](Fortitude-R3A.md). A missing market-wide close can invalidate two adjacent returns. Breadth can recover after 50 consecutive closes while the pair gaps remain inside the strict 60-session window. No dates were bridged or repaired. The aggregates cannot establish the effect of repairing individual records.

Of 117 common dates, 78 had the same mask and 86 the same shortlist. On the 89 common admissions, 74 WG orders were identical, five differed in order only and ten changed one name each. Eight replacements were newly eligible and two were already eligible. **All ten changes were after the sensitivity halt.** Even among the 31 common panels through the trigger, including non-admits, the masks and orders agreed. The additional 17 admissions after the halt never became investments in the 58/60 book.

## 3. Did WG still improve selection on common dates?

**The observed improvement over equal weighting persisted on common dates, with substantial statistical uncertainty.** Keep the comparison of WG against W0 separate from comparing WG across coverage rules. Use original R4C five-session simple bp per ten slots. The completed-close sample requires every selected endpoint across WG, W0, B and M, and both policies for paired dates. This is independent of halts, stops and book sizing.

| Opportunity sample | Dates | 60 WG | 58 WG | 60 WG−W0 | 58 WG−W0 |
|---|---:|---:|---:|---:|---:|
| Common admitted, complete | 82 | 65.84 | 66.03 | **+25.61** | **+25.32** |
| Same eligible names | 45 | 55.81 | 55.81 | +32.34 | +32.34 |
| Wider sensitivity universe | 37 | 78.05 | 78.46 | +17.43 | +16.78 |
| Additional admissions | 19 | — | −41.38 | — | −15.97 |

The first row splits into the next two. The 82 dates include 72 with the same WG set. The ten changed sets averaged 32.69 versus 34.22 bp net. On the 82 dates the strict minus sensitivity gross spread was −4.31 bp. The buy limit reduced it to −0.04 bp, and fees left **−0.19 bp**, with 95% HAC [−6.65, +6.27]. The pooled 65.84 versus 45.82 bp difference of +20.02 is exactly the common-date −0.19 plus **20.21 bp from inclusion of the extra dates**.

The common-date WG−W0 lift had 95% HAC intervals [−0.32, +51.54] and [−1.43, +52.06]. Paired block intervals were [+0.01, +52.14] and [−1.05, +52.39]. Omitting each signal year left positive means of 16.99–35.44 and 16.64–34.52 bp. The two policies' WG−W0 lifts differed by 0.29 bp on common dates. Including the extra dates contributed the remaining 7.77 bp of the 8.06 bp pooled lift difference. Pre-gate opening-label switches also remained positive on the same 110 measurable dates at +18.54 and +21.67 bp. See the [tables](r4d/evidence.md) for denominators and influence checks.

The 19 extras are a small, uneven sample. The two cohorts formed before the halt averaged −184.77 bp on the fixed endpoint diagnostic. The later 17 averaged −24.51 bp. Eleven of 19 were positive. Removing the largest absolute observation changed the 19-date mean from −41.38 to +28.88 bp. That extreme occurred **after** the halt, so it cannot explain the original loss. The nine complete common opportunities through the trigger averaged −5.30 bp in both policies. Fixed endpoints can mature after the trigger and must stay separate from losses booked at that close.

## 4. Why the terminal gap became so large

| Actual period | Strict net change | Sensitivity net change | Change in strict lead |
|---|---:|---:|---:|
| Through 27 September 2017 trigger | −5.6200 | −8.9745 | +3.3545 |
| Next session through liquidation | +0.3583 | −0.1992 | +0.5574 |
| From liquidation close to end | +29.5565 | 0.0000 | +29.5565 |
| **Total from 100** | **+24.2948** | **−9.1737** | **+33.4685** |

After liquidation the strict book invested in 74 more cohorts with mean exposure of 18.74% over 1,054 live steps. Sensitivity stayed flat. About **90% of the terminal gap arose after the trigger**. This is a timing identity. It gives no estimate of what the halted portfolio would have earned if allowed to continue.

## Limits and verification

The 09:20 IST, 20 bp per side, zero additional slippage books retained the [original C3C rules](examples/c3c/PROTOCOL.md), simple F5, fixed (2, 2, 1, 1) WG coefficients, ATR sizing and permanent halt. Both primary WG replays matched every R4C metric, month, daily NAV and exposure. The 202 security-by-cutoff checks also reconciled net cash flows and remaining inventory to realized and unrealized P&L. Missing bars and stale closes remain missing. The development window was 2 February 2015 through 31 December 2021 IST.

This evidence identifies where the measured losses occurred. It cannot isolate an independent causal effect of changing the risk rule, trading only one additional cohort, excluding a security, or controlling for every difference in position size and execution. The common-date endpoint comparison does not prove a persistent edge. Economic returns, action adjustments, dated identities, survivor selection, benchmark quality and real fill capacity remain unverified. No new strategy variant or later period was used.
