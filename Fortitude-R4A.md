# Fortitude R4A · Why the five-factor portfolio lost money

**The permanent halt explains why F stayed in cash. It cannot explain the loss already on the books when the halt fired.** Strict F had 91.53 left at the decision close on 24 September 2018. It finished at 91.52 from 100. Disabling only that halt raised terminal return from −8.48% to +7.78%, while F1 alone reached +23.49% and raw momentum +20.62%. The ranking remained a problem even with continued participation.

This is a **post-result exploratory diagnosis** of [C3C](Fortitude-C3C.md). The [R4A plan](r4a/PROTOCOL.md) was frozen at `c25ecfe` before new measurements. See [all attribution and inference tables](r4a/evidence.md) and [reproduction](r4a/README.md).

## 1. Reproduction and accounting

The full C3C serialized payload matched `51b166a` before diagnosis. It covers 552 books (528 active and 24 passive), 48 comparisons, 22 endpoint rows, 65 months, eight primary paths and the original audit. Guarded replay matched 73,413 stock rows with all 18 outages retained. The two policies share 1,338 live dates from 8 August 2016, 267 signals and one right-boundary exclusion. The trace rechecked 12 original books and their counterparts, including 4,358 through-trigger NAV comparisons.

The original 60/60, ATR14, 09:20 IST, 20 bp per side, zero added slippage run remains primary. F ranks all four stock factors with simple F5. B uses gated F1, M uses ungated raw momentum and U uses F's stocks without the discretionary gate. All require current market evidence.

### What adds up

Starting NAV is 100. Gross is the price result on the simulated quantities actually transacted. It retains cost-dependent sizing, funding and halts. Every traced book finished flat. With zero added slippage, sold reference notional less purchased reference notional less explicit fees equals the terminal change.

| Strict book | Gross | Fees paid | Net | Two-sided turnover × | Invested / ordered cohorts | Mean exposure |
|---|---:|---:|---:|---:|---:|---:|
| F | −4.6382 | 3.8442 | −8.4824 | 19.22 | 22/24 | 4.77% |
| B | −5.7776 | 1.6164 | −7.3940 | 8.08 | 10/11 | 1.75% |
| M | −5.8232 | 1.2341 | −7.0573 | 6.17 | 9/10 | 1.49% |
| U | +0.8557 | 6.3722 | −5.5165 | 31.86 | 40/42 | 8.80% |

For strict F, fees account arithmetically for 45.3% of the net loss. F's gross result exceeded B's by 1.14 NAV units, and its fees exceeded B's by 2.23. F traded for much longer. These differences explain the accounting gap without identifying a causal fee effect. At 58/60 F had −6.65 gross, paid 2.04 and finished −8.69. The accounting residual was below 10⁻¹⁸ in every book.

### Where the same loss appeared

| Strict F sales | Fills | Pooled realized net P&L |
|---|---:|---:|
| Individual stops | 50 | −19.49 |
| Scheduled sales | 82 | +9.37 |
| Trims | 36 | +2.07 |
| Portfolio halt | 4 | −0.43 |

These totals already include allocated purchase and sale costs. The four halt sales include losses accrued before the halt. Only about 0.01 NAV was lost after the trigger close. Of 50 stops, 27 sold below threshold for 3.2375 NAV units of adverse shortfall. That amount is inside sale P&L. A threshold touch queues a next-observed-close sale. Neither an attainable threshold fill nor the outcome without a stop is known. Eighteen realized losses exceeded their allocated budgets. Fifty-five sales occurred later than the designated slot and there were 15 blocked exit holding-days. The original 5 and 10 bp slippage settings ended at −9.06% and −9.94%. Those paths also change fills and future state.

- **Concentration.** September 2018 lost 7.90 NAV units, 48.22% of the absolute losing-month pool. Three months accounted for 80.10%. Of 22 invested cohorts, 13 lost money on a pooled-cost basis. The worst cost 4.04 units in September 2018. The three worst represented 57.05% of cohort losses. Sales are grouped by the last scheduled cohort of each position. A roll can carry earlier basis across that boundary.
- **Participation.** Of 89 strict simple admits, 65 came after the halt. Of 240 selected slots before it, 20 lacked an entry print, eight exceeded the limit and four failed funding. There were 172 buy fills and 72 rolls. A roll may also require a purchase. Rejections cannot be valued as certain missed profits.
- **Cash.** F closed flat on 1,229 dates. Its prior exposure and portfolio beta averaged 4.64% and 0.0486 on 1,311 supported daily pairs. Idle weight times the provisional market averaged +9.985 bp per observed day. This arithmetic proxy measures potential market participation at unit market beta. It sits outside realized P&L and cannot establish an investable alternative.

## 2. What the permanent halt changed

The diagnostic clears only the permanent halt after the closing test. Individual stops, limits, funding, missing prints, gates and fees remain unchanged. Each pair agreed through the trigger. Strict O3 never triggered and matched throughout.

| Policy, arm | Original net | Without halt | Without halt DD | Exposure | Ann. vol | Sharpe | Traded × | Months ≥1% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 60 F | −8.48% | +7.78% | −9.80% | 16.79% | 6.80% | 0.41 | 54.77 | 13/65 |
| 60 B | −7.39% | +23.49% | −8.69% | 14.11% | 6.17% | 0.90 | 47.12 | 13/65 |
| 60 M | −7.06% | +20.62% | −14.11% | 18.22% | 7.27% | 0.82 | 56.57 | 16/65 |
| 60 U | −5.52% | +4.65% | −16.37% | 21.95% | 7.68% | 0.30 | 69.00 | 14/65 |
| 58 F | −8.69% | +2.48% | −13.12% | 20.92% | 7.64% | 0.25 | 65.38 | 15/65 |
| 58 B | −6.94% | +17.87% | −10.64% | 17.70% | 7.13% | 0.63 | 60.83 | 13/63 |
| 58 M | −5.44% | +7.64% | −21.56% | 22.87% | 8.16% | 0.49 | 68.86 | 16/65 |
| 58 U | −5.96% | −3.91% | −20.90% | 27.31% | 8.56% | 0.08 | 79.91 | 15/65 |

Strict F changed by +16.27 percentage points and 58 F by +11.17. The original target counts were 2/65 and 0/65. Original maximum confirmed drawdowns were −8.67% and −8.88%. The larger drawdowns above are a real downside of continued risk. The halt-free simulation is a diagnostic only. One unconfirmed month-end in diagnostic 58 B removes two adjacent monthly observations. Calendar-month changes leave 15.55 NAV units unallocated across the gap. Terminal cash and the sale-based reconciliation remain complete. No return was bridged.

**Timing dominates several terminal comparisons.** F led M by 5.78 points when M halted on 9 November 2016. F lost another 7.19 relative points by its own halt. F led B by 0.38 when B halted on 27 September 2017 and lost 1.45 relative points between their triggers. F and U halted together in September 2018, already 2.97 points apart. Without the halt F finished 3.13 points above U. Different participation, turnover and reinvestment paths make the gate's standalone value uncertain.

## 3. Is F3 harmful?

O3 removes F3 and retains F1, F2 and F4. Its strict gain of 31.19% versus the sensitivity loss of 7.79% is a 38.98-point difference. Three observations matter.

1. **Policy membership changed little on common admits.** Of 89 common admits, 52 had the same eligibility mask and 37 had different masks. Only five changed O3 names by one slot each. Seven more changed order only. Across 82 common complete equal-slot opportunities, net 09:20 outcomes were +60.68 and +62.05 bp. The 19 additional sensitivity admits averaged −86.30 bp. Omitting the largest absolute outcome (−1,502.55 bp) leaves −7.62 bp. The other extra panels lacked gate support or were vetoed.
2. **The divergence came early.** Sensitivity O3 halted on 22 September 2017 before any of the five changed-name admits were invested. It invested nine same-selection and two extra cohorts, assigned −4.15 and −3.65 NAV units respectively on the pooled sale basis. Strict O3 led by 3.00 at that halt close. Another 35.98 points of gap accrued afterward. Strict exposure averaged 17.03% versus 2.41%. With the halt disabled the 58/60 outcome became +20.61%, narrowing the policy gap to 10.58 points. Earlier extra decisions changed the subsequent risk state and common-date order budgets.
3. **Influence is material.** Strict O3's strongest month added 12.16 NAV units. Removing that contribution arithmetically leaves +19.03. Its three most extreme cohorts removed by absolute size leave +15.61. Sensitivity O3's three most extreme cohorts removed that way leave +0.22. These fixed-path sums cannot predict which subsequent orders would have occurred.

**There is adverse development evidence for the marginal F3 vote, with considerable uncertainty.** F−O3 on 82 and 101 matched net decision endpoints was −20.44 and −5.87 bp, with intervals spanning zero. Strict F−O3 ended −39.67 points in the original books, including −31.00 after F's halt. With the halt disabled it was −23.41 and −18.13 points across the two policies. The strict halt-disabled adjusted intercept was negative with both intervals below zero. Its sensitivity interval spans zero. This is one post-result contrast among several.

[R3C](Fortitude-R3C.md) found 253 shared shock/recovery dates, 140 intersecting paths, and lower volatility in the selected names with both event votes. On matched original open labels, adding F3 to F1+F2 contributed +15.16 bp at 60/60 and +6.02 at 58/60. Adding it when F4 was already present contributed −22.99 and −8.67. The interactions (−38.15 and −14.69) were uncertain. Lower exposure to volatile names, changed marginal choices and overlapping events can coexist. These comparisons cannot prove that F3 is intrinsically harmful or redundant.

## 4. Intraday selection, execution and adjusted comparisons

| Spread | R3B pre-gate | On admits | Matched open | 09:20 | Plus limit | Plus fees | Matched n |
|---|---:|---:|---:|---:|---:|---:|---:|
| 60 F−B | −13.40 | −24.87 | −28.77 | −21.28 | −22.99 | −24.80 | 82 |
| 60 F−M | −21.86 | −35.43 | −40.77 | −35.52 | −32.35 | −34.61 | 82 |
| 58 F−B | +6.70 | −17.18 | −20.19 | −13.55 | −5.75 | −7.35 | 101 |
| 58 F−M | +1.27 | −21.51 | −25.57 | −18.61 | −10.39 | −12.44 | 101 |

Figures are equal-slot five-session bp. The first two columns use measurable switched names on 110/255 and 84/103 dates. The last four columns use the same complete baskets under each rule. Limits leave a failed slot in cash. Fees apply to filled sides. No execution level comes from R3B labels. The negative strict spread predates costs. The sensitivity sign reverses when conditioned on admissions. Moving the clock and applying the buy limit helped some relative comparisons but did not recover the shortfall. All four matched net HAC intervals include zero.

The strict endpoint F mean was positive (+40.23 bp) across 82 measurable admits. Equal-slot estimates include later dates after the original halt and omit incomplete endpoints. The ledger actually invested on 22 cohorts, with fractional ATR targets, netting, funding limits, stops and late exits. The spread between a five-session mean and compounded terminal wealth cannot be assigned to any one of those differences.

### P03 §11C

Daily dependent returns are F minus comparator, conditional on the provisional prior-basket simple market and the applicable net momentum control. MG supplies the control for B and O3. M supplies it for M and U. The fits retain the live calendar, cash days and missing observations.

| Strict comparison | Raw daily bp | Fit n | Intercept bp | 95% HAC | Paired block 95% |
|---|---:|---:|---:|---|---|
| F−B | −0.037 | 1,311 | −0.304 | [−1.637, +1.029] | [−1.762, +0.828] |
| F−M | +0.032 | 1,311 | −0.469 | [−1.880, +0.942] | [−2.007, +0.797] |
| F−U | −0.258 | 1,311 | −0.232 | [−1.103, +0.639] | [−1.127, +0.662] |
| F−O3 | −2.808 | 1,309 | −1.838 | [−3.781, +0.106] | [−3.587, +0.124] |
| F−B, halt disabled | −1.096 | 1,311 | −1.034 | [−2.987, +0.919] | [−3.071, +0.804] |
| F−O3, halt disabled | −1.275 | 1,309 | −1.287 | [−2.457, −0.117] | [−2.530, −0.204] |

Only 109 common original F−B days had a nonzero difference and MG moved on 47. The original paired sample contained just 46 prior-close co-invested days against B and 30 against M. The minimum-exposure-scaled means were +6.35 and +15.51 bp on these selected subsets. On 400 co-invested days without the halt they were −3.78 and −5.32. Conditional timing changes the question substantially. Raw daily means omit gaps and cannot recover compound wealth differences.

The [evidence](r4a/evidence.md) includes all controls, sensitivity results, 5/20/40-lag checks and valid counts from 2,000 paired 20-live-step block refits with seed 17. Long cash tails, nonstationary halts and missing marks make inference fragile. The primary positive-mean and positive-lower-bound requirement fails. There is no verified external market, liquidity ranking, point-in-time security identity, adjustment and distribution basis, sector control or investable execution evidence. There is no formal alpha or factor-family claim.

## 5. Ranked diagnosis and research decision

1. **Downside concentration and adverse exits drove the original loss.** September 2018 accounted for nearly half the absolute monthly losses. Stop exits absorbed 19.49 NAV units net and were only partly offset by other sales. No independent stop-removal effect was estimated.
2. **Permanent deactivation dominated the remaining participation.** Sixty-five later admitted cohorts were blocked. Removing the halt changed strict F by +16.27 points, but the comparators also recovered and drawdowns grew in important cases. This is the first risk-design decision to revisit.
3. **Selection and costs remained weak.** Strict F trailed B on matched admitted endpoints before charges. The actual ledger paid 3.84 units. Both F−B and F−M remained negative on terminal wealth without the halt.

These mechanisms overlap. They do not form a waterfall. The frozen system remains unchanged.

### Candidate experiments for later authorization

- **Bounded drawdown recovery.** Freeze a cooldown, partial re-entry schedule, persistent peak and cumulative hard loss budget. Reject if it breaches the budget, fails to improve paired net outcomes versus the permanent rule or depends on one rebound. Keep the original halt as control.
- **Retention buffer.** Freeze one rank boundary with eligibility, exits and risk sizing unchanged. Reject if genuine traded notional and fees do not fall or lost gross selection offsets all savings.
- **Group-balanced event votes.** Compare the P03 fixed group weights with equal weights on common opportunities. Reject the proposed benefit if the adjusted net comparison fails or its sign depends on one episode.

No further portfolio experiment has been run.
