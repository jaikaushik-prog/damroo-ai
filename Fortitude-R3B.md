# Fortitude R3B · First historical stock-choice diagnostics

**The primary comparison did not establish an advantage from reranking.** On 110 measurable five-session choices, F trailed the F1 baseline B by **13.40 bp** on average and raw momentum M by **21.86 bp**. The F−B 95% HAC interval was **−57.07 to +30.27 bp**. All five predeclared factor verdicts are **inconclusive**.

These are gross hypothetical comparisons of **as-stored price paths** on a provisional, unranked internal universe. Economic continuity, executable fills and net alpha remain **unavailable**. No costs, stops, cash constraints or automated trading results enter these numbers.

Frozen before outcomes in commit `0e71fac` · [Protocol](r3b/PROTOCOL.md) · [Complete evidence](r3b/evidence.md) · [Commands and archive checks](r3b/README.md)

## 1. Choice test before the market gate

F and B share the same positive F1 shortlist. F equally averages the four local ranks. B takes the strongest F1 names. M uses a separate positive raw-momentum screen on the same eligible panel. All three apply the top-30% ceiling before positivity and retain at most ten names. All F/B plans here used ten slots. The figures below are simple basis points over five live sessions.

| F1 policy | Planned | Measured | F−B mean | Median | Positive | HAC 95% | Paired block 95% |
|---|---:|---:|---:|---:|---:|---|---|
| 60/60 primary | 117 | 110 | −13.40 | −8.29 | 55/110 | [−57.07, 30.27] | [−60.46, 32.97] |
| 58/60 sensitivity | 262 | 255 | +6.70 | +23.51 | 142/255 | [−27.31, 40.70] | [−26.32, 38.93] |

| Same dates with all three baskets observable | F | B | M | F−B | F−M | B−M |
|---|---:|---:|---:|---:|---:|---:|
| 60/60, 110 dates | 72.34 | 85.74 | 94.20 | −13.40 | −21.86 | −8.46 |
| 58/60, 255 dates | 62.39 | 55.69 | 61.12 | +6.70 | +1.27 | −5.43 |

The primary endpoint is the summed added minus displaced outcomes divided by K. Shared names cancel even when missing. This explains why the separately measurable B−M comparison has one additional zero on each policy, with means −8.39 and −5.41 bp. Only the common-date table supports exact decomposition across the three arms, up to display rounding.

- **60/60** replaced 867 of 1,170 planned slots (74.10%). The 816 changes on fully measured dates included 412 foregone winners, 399 avoided losses and 380 losing additions. Average per-date spread per changed slot was −26.29 bp. There were 55 adverse switch dates.
- **58/60** replaced 1,885 of 2,620 slots (71.95%). The 1,834 measured changes included 896 foregone winners, 926 avoided losses and 864 losing additions. Average per-date spread per changed slot was +4.94 bp. There were 113 adverse switch dates.
- Neither policy had a cash or unchanged F/B decision. Both had seven incomplete F/B comparisons with 51 missing added, 51 displaced and 19 shared labels. Missing outcomes never changed the candidate set. Requiring all five held final prints for the differing names leaves −23.15 bp on 100 strict dates and +3.54 bp on 245 sensitivity dates.

## 2. Coverage and gate selection

The R2 calendar supplied 267 signals from 8 August 2016. Four failed to provide joint event support, including one nonregular signal. The last signal crossed 31 December 2021. It passed 58/60 but failed 60/60. There were 266 mature scheduled slots. The table counts formation before the boundary exclusion.

| F1 policy | Four-score name–dates | Signals with ≥60 | Also current X | Also simple history | Mature four-score signals |
|---|---:|---:|---:|---:|---:|
| 60/60 | 32,693 | 117 | 115 | 100 | 117 |
| 58/60 | 73,386 | 263 | 139 | 121 | 262 |
| 54/60 diagnostic only | 73,413 | 263 | 139 | 121 | 262 |

The measured four-score, X and simple counts match [R2](Fortitude-R2.md) under every policy. The exact decimal event clock also returned **771 completed shocks and 423 completed recoveries**. AS3 and F3-17, F4-14 and F4-15 passed synthetic checks. Under AS3 an observed move above −20 log bp clears a slot even without a percentile. A missing move or an unresolved candidate stops the search. The decimal equality fixtures respectively qualify a shock, complete a recovery and trigger a decline. Binary arithmetic missed each boundary. Agreement of historical totals does not prove every event time is identical.

**Arithmetic replay.** During R3B the shared C3A implementation extended D11 to stock response sums. The first pass used decimal common clocks and binary stock sums. A full guarded replay using the helpers at `c266d2f` applied exact decimal event sums on both sides. Of 73,413 diagnostic name–dates, 33,801 F3 and 39,248 F4 values changed by less than 3 × 10⁻¹⁶ each. Across 380 policy panels no full or shortlist rank, mask or planned choice changed. Label records and the regenerated aggregate tables matched exactly. The published results use the replay.

### Where the positive sensitivity mean occurs

The following are conditional pre-gate F−B means. The denominator is measurable comparisons in that stratum, with counts shown in parentheses. Rows overlap.

| Current evidence | 60/60 bp | 58/60 bp |
|---|---:|---:|
| Current market vector X | −17.93 (108) | −12.94 (132) |
| Simple rule available | −25.43 (93) | −19.43 (114) |
| Simple admits | −24.87 (84) | −17.18 (103) |
| Simple vetoes | −30.62 (9) | −40.50 (11) |
| Market evidence missing | +231.12 (2) | +27.77 (123) |
| X present, insufficient RV history | +28.58 (15) | +28.13 (18) |

At 58/60, the positive overall mean depends on dates the current market requirement would exclude. On the 132 dates with X the mean is negative. The 123 dates without X have a positive mean. This is a descriptive selection effect. It does not identify what repairing the inputs would have earned.


A separate **post-result descriptive check** isolates the dates shared by the policies. On the same 110 measurable dates, 58/60 averaged **−20.45 bp** against **−13.40 bp** for 60/60. On its 145 additional measurable dates, 58/60 averaged **+27.29 bp**. The sign change comes from expanding coverage. Changing the policy also changes the stock mask and ranks on a shared date.

### Simple F5 outcomes

X requires a supported daily reference, complete 75-interval RV, and dispersion and consecutive SMA50 breadth on the same ≥60 names. With X, the simple rule needs 100 valid RV observations in the preceding 126 regular slots. It vetoes only when RV exceeds the linear 80th percentile and breadth is below 40%. A missing X or insufficient history is a separate evidence gap.

| F1 policy and decision | Signals | Next RV × 10⁶, mean | Next RV above today's cutoff | Observed F mean, bp | Positive F baskets |
|---|---:|---:|---:|---:|---:|
| 60 admit | 89 | 553.55 | 15/83 (18.1%) | +82.70 | 48/84 |
| 60 veto | 11 | 591.43 | 6/11 (54.5%) | −132.52 | 4/9 |
| 58 admit | 108 | 686.45 | 19/101 (18.8%) | +66.72 | 60/103 |
| 58 veto | 13 | 989.07 | 8/13 (61.5%) | −144.10 | 5/11 |

Each next-RV denominator requires the immediately following regular grid. F needs both scheduled opens for every pick. Strict vetoes missed four rebounds averaging +389.80 bp and avoided five negative baskets averaging −550.39 bp. Sensitivity vetoes missed five averaging +325.23 bp and avoided six averaging −535.22 bp. The high-RV differences of +36.47 and +42.73 percentage points are descriptive. Both veto samples fall below the 20-cohort inference minimum.

## 3. Stock evidence and verdicts

Each cell pairs **mean Spearman IC / top-minus-bottom quintile spread in bp**. The full sample uses the joint four-score panel. The shortlist uses the positive F1 screen even for the raw comparator. There were 110 and 255 usable dates respectively in each population. The [detailed tables](r3b/evidence.md) include the five quintiles, medians, sample SD, unannualized mean/SD ICIR, positive frequencies, paired differences from momentum, uncertainties and label coverage.

| Ranking | Full 60 | Full 58 | Shortlist 60 | Shortlist 58 |
|---|---:|---:|---:|---:|
| Raw momentum | 0.0074 / −5.11 | 0.0046 / +0.24 | −0.0005 / +20.98 | −0.0095 / +15.56 |
| F1 | 0.0075 / −11.51 | 0.0081 / +0.50 | Screen | Screen |
| F2 | 0.0172 / +1.50 | 0.0098 / −2.40 | 0.0134 / −3.25 | 0.0202 / +13.99 |
| F3 | 0.0106 / +28.33 | −0.0057 / −1.97 | 0.0011 / +13.02 | −0.0046 / −1.67 |
| F4 | 0.0056 / −23.91 | 0.0206 / −0.74 | 0.0047 / −12.33 | 0.0187 / +8.36 |

The frozen verdict requires a strict four-lag HAC interval excluding zero and agreement in direction at 58/60. The individual comparisons are exploratory, with no correction for multiple testing.

- **F1 — inconclusive.** Beta adjustment barely changed mean IC relative to raw (+0.0001 and +0.0035). B−M was negative under both policies. The strict interval was [−39.65, +22.88] bp. Within raw quintiles, high versus low F1 produced +2.66 and −4.72 bp.
- **F2 — inconclusive.** Less concentration in a single positive burst showed the most consistent positive association. Strict full IC had an interval of [0.0008, 0.0335], but the predeclared strict shortlist IC interval was [−0.0070, 0.0337]. The sensitivity shortlist interval was [0.0045, 0.0358]. Adding F2 to the other three produced +24.02 and +20.50 bp. For 60/60 its HAC interval just excluded zero while the paired block interval included it [−0.70, +49.33]. Strict shortlist quintiles were uneven.
- **F3 — inconclusive.** The strict shortlist IC interval was [−0.0211, 0.0232]. For downside protection, higher minimum relative prices mean shallower excursions. F3's shortlist IC against that measure was −0.0106 on 95 dates and −0.0164 on 230. The corresponding full-panel ICs were +0.0148 and −0.0027. Neither return prediction nor downside protection is established.
- **F4 — inconclusive.** The strict shortlist IC interval was [−0.0251, 0.0345]. The full sensitivity IC was positive with an interval excluding zero, yet adding F4 to a ranking already using F1–F3 reduced mean choice outcomes in both populations.
- **F5 — inconclusive.** Vetoes preceded a higher observed frequency of elevated variance. The small number of vetoes and missed rebounds preclude a reliable estimate of the benefit.

## 4. Incremental information and redundancy

The cross-sectional regressions used an intercept, all four rank percentiles, raw momentum, lagged beta and trailing 20-pair volatility. Mean slopes give the change in bp per full percentile range. Liquidity and sector controls were unavailable on a verified point-in-time basis.

| Policy | Usable dates | Complete rows | Too few rows, dates | Singular | F1 | F2 | F3 | F4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 60/60 | 110 | 30,692 | 7 | 0 | −18.24 | +5.84 | +15.62 | −17.35 |
| 58/60 | 206 | 57,164 | 56 | 0 | −11.21 | +21.99 | +5.49 | −0.91 |

- Raw momentum and F1 had mean full-panel rank correlations of 0.920 and 0.933. This collinearity makes their separate coefficients imprecise. All four strict slope intervals include zero. At 58/60 the F2 interval was [+2.57, +41.41] bp, but requiring complete volatility controls loses many dates. Matching equal thirds without replacement can simply permute the lower group when complete. Similar matched and unmatched means give little assurance of control balance.
- Mean F3/F4 rank correlations were −0.002 and −0.022 on full panels and −0.004 and −0.038 on shortlists. Low correlation did not translate into demonstrable incremental value. Using the same F1 shortlist and all four observable sub-baskets yielded the contrasts below. The interaction measures how adding F4 changes when F3 is already present.

| Change in ranking inputs | 60/60, 110 dates | 58/60, 254 dates |
|---|---:|---:|
| Add F3 to F1+F2 | +15.16 | +6.02 |
| Add F4 to F1+F2 | +11.54 | +6.49 |
| Add F3 to F1+F2+F4 | −22.99 | −8.67 |
| Add F4 to F1+F2+F3 | −26.61 | −8.20 |
| Add both to F1+F2 | −11.44 | −2.17 |
| Interaction | −38.15 | −14.69 |

Every interval for these contrasts includes zero. Against F1 plus three persistent noise votes, F averaged −12.01 bp on 107 strict dates, beating 3 of 20 seeds. The corresponding sensitivity results were +7.33 bp on 249 dates and 16 of 20 seeds. These are comparisons with random reranking, with too few seeds for a precise tail probability.

## 5. Observation support and interpretation

The guarded C1B pass covered 2 February 2015 through 31 December 2021 IST. The R2 proxy has 446 retained labels across the period. Prior basket membership can exceed 100. The study makes no top-100 turnover claim. Factors use common market timing, stock-specific member removal, a preceding 126-live-session beta with intercept and prior risk at the shock. The F1 adjustment retains drift. Eighteen market-wide holes break 36 adjacent pairs and interrupt consecutive SMA50 windows. No missing movement was bridged or partial sum rescaled.

The decisions archive freezes masks, scores and all picks before constructing simple labels from the scheduled opens at t+1 and t+6. The following counts cover mature, eligible full-panel name–dates. Clock reviews and absent bars remain separate. No later print substitutes for an opening level.

| F1 rule | Endpoint ratios | Missing entry | Missing exit | Unresolved clock | Observed ratios missing a held close |
|---|---:|---:|---:|---:|---:|
| 60/60 | 30,692/32,693 (93.88%) | 853 | 857 | 291 | 2,874 |
| 58/60 | 70,993/73,001 (97.25%) | 856 | 860 | 292 | 2,878 |

The [C1B evidence](outputs/C1B.md) documents four development ex-dates. Four pre-bonus price comparisons were near half the contemporaneous basis, volumes near double, and zero of six exact share totals matched. This limited evidence leaves vendor adjustments, distributions and INR turnover unverified. No discontinuity was classified by size. Dated security identity, resumptions, survivor selection and a synchronized external benchmark remain unresolved. All observed endpoint ratios carry this uncertainty. A complete bar or held path cannot certify price continuity or execution.

Each date has equal weight. IC requires at least ten observed names and 80% of the fixed population. Quintiles are frozen before labels. Inference retains missing cohort distances, using Bartlett HAC with four five-session lags and one and eight as checks. The 2,000 paired moving-block draws use 20 consecutive live steps and seed 17. Small strata stay descriptive. There is no daily outcome series in this scheduled study.

**Recommendation.** Retain the frozen 60/60 result and report 58/60 separately. The evidence does not justify changing weights, dropping factors or treating missing market evidence as permission to enter. Verify the missing sessions, security and action histories, units, historical membership and benchmark before economic attribution. Execution and after-cost questions remain with C3B. No subsequent stage was started.
