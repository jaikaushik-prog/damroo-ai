# Fortitude R3C · What changed the stock choices?

**R3B's inconclusive verdict stands.** F2 improved the ranking that already contained both event votes, but the same gain did not appear when adding F2 directly to F1. The simple gate helped on average in this sample and still admitted the basket with the worst observed adverse excursion. Strict F trailed B before the estimated cost differential.

This exploratory analysis follows the original development results. The [analysis plan](r3c/PROTOCOL.md) was committed at `a2c90a2` before R3C measurement. See the [full tables with intervals](r3c/evidence.md), [reproduction and checks](r3c/README.md) and [original R3B report](Fortitude-R3B.md). All outcomes are hypothetical five-session simple basis points on as-stored price paths. The labels cannot establish action-consistent returns, fills or net alpha.

## 1. Seven choices on the same dates

Each column uses only dates with all seven baskets observed. M screens on raw momentum. B selects by F1. Combinations average local ranks on B's positive top-30% shortlist. F uses all four. The right two columns subtract B within each sample.

| Choice before F5 | 60/60 mean | 58/60 mean | 60/60 vs B | 58/60 vs B |
|---|---:|---:|---:|---:|
| Measurable dates | 110 | 254 | 110 | 254 |
| M | 94.20 | 61.21 | +8.46 | +5.54 |
| B | 85.74 | 55.67 | 0 | 0 |
| F1+F2 | 83.78 | 64.38 | −1.96 | +8.71 |
| F1+F3 | 80.06 | 57.13 | −5.68 | +1.46 |
| F1+F4 | 91.89 | 70.77 | +6.15 | +15.10 |
| F | 72.34 | 62.21 | −13.40 | +6.54 |
| F without F2 | 48.32 | 41.74 | −37.42 | −13.93 |

Every four-lag HAC interval against B includes zero. The seven-way requirement loses one sensitivity date relative to R3B's 255 measurable F−B switches. Estimates below retain the support of each question.

## 2. F2 depends on the other votes

With both event votes already in the ranking, adding F2 contributed **+24.02 bp** at 60/60 and **+20.47 bp** at 58/60. The strict HAC interval was [+0.19, +47.84], but the paired block interval was [−0.70, +49.33]. The strict estimate stayed positive after excluding the largest absolute date (+20.03) and after excluding any one year (+18.12 to +30.51). The 58/60 estimate fell to +9.65 without 2021.

Against B alone, the strict contribution was **−1.96 bp** with a median of +5.24 and a HAC interval of [−38.59, +34.68]. One −645.95 bp date in 2021 changed the sign. Omitting it gave +3.95. All dates remain in the reported estimate.

| Signal year | 12−B strict | 12−B sensitivity | F−134 strict | F−134 sensitivity | F−B strict | F−B sensitivity |
|---|---:|---:|---:|---:|---:|---:|
| 2016 | +23.60 | +38.09 | +61.35 | +65.21 | +83.01 | +72.34 |
| 2017 | +70.62 | +19.19 | +12.74 | +18.12 | −3.31 | −6.92 |
| 2018 | +3.60 | −8.10 | +3.33 | −20.00 | −35.39 | −38.76 |
| 2019 | +50.44 | +38.82 | +43.20 | +16.27 | +0.85 | +8.42 |
| 2020 | −63.67 | −27.61 | +4.05 | +0.93 | −90.72 | −7.62 |
| 2021 | −51.05 | +8.78 | +35.99 | +68.13 | +20.83 | +52.13 |

Digits indicate retained votes. The first four columns use seven-way dates. F−B uses the original R3B switched-name support. The first year begins in August.

### Does the half hour supply distinctive information?

- **Controls.** On identical full-panel rows the strict F2 slope in bp per rank range moved from +8.61 alone to +9.70 controlling for raw momentum and F1, +3.56 adding beta and volatility, and +3.07 with the extremes and activity controls. The final interval was [−34.22, +40.36]. At 58/60 the sequence was +3.21, +21.97, +22.89, +19.45 with final interval [−3.54, +42.44]. The regressions covered 110 and 206 dates. Missing volatility matters. Valid windows and unchanged-price fractions measure activity imperfectly. No verified liquidity control was available.
- **Daily alternative.** The strict shortlist IC was +0.01336 for F2 and +0.02516 for the daily alternative. The paired IC difference was −0.01181 [−0.03158, +0.00796]. Sensitivity gave +0.00427 [−0.00918, +0.01773]. Using F2 beside F1 trailed using the scaled strongest daily gain by 32.40 bp on 110 strict dates and 19.92 bp on 254 sensitivity dates. Both intervals include zero.
- **Random windows.** On a separately aligned additive clock, deleting the best half hour beat deleting one random window by +0.00517 IC on 72 strict dates and +0.00246 on 143 sensitivity dates. Relative to deleting the best day, the differences were −0.00203 and −0.00210. All four intervals span zero. The 100 seeded draws per name and date share one history.

The clearest result is that F2 counteracted weakness in the F1+F3+F4 ranking. There is insufficient evidence that five-minute concentration adds value over a daily extreme.

## 3. F3 and F4 changed the portfolio together

On 110 strict and 254 sensitivity dates, adding F3 alone to F1+F2 contributed +15.16 and +6.02 bp. Adding F4 alone contributed +11.54 and +6.49. Adding **both** contributed **−11.44 and −2.17**. The four-basket interaction was −38.15 [−80.53, +4.23] and −14.69 [−43.65, +14.27]. These are differences between selected baskets. Equal voting and a top-ten cutoff make selection nonlinear.

| Distinguishing mechanism | Strict | Sensitivity |
|---|---:|---:|
| Changed slots vs F1+F2 | 588 / 1,100 | 1,364 / 2,540 |
| Mean added / displaced outcome on changed dates | 78.47 / 106.77 | 60.50 / 63.94 |
| Two noise votes minus F1+F2 | −3.73 (108) | −2.00 (251) |
| F minus mean noise ranking | −13.00 (108) | −2.56 (251) |
| Trailing daily volatility difference, bp | −15.91 (110) | −22.66 (204) |
| Unchanged F3 / F4 intervals, difference in percentage points | −3.02 / −3.50 | −2.38 / −2.90 |

F beat 4/20 and 8/20 persistent-noise rankings on dates with every placebo measurable. Both F-minus-noise intervals span zero. Diluting the first two votes can change outcomes even with irrelevant ranks. Noise alone does not explain the strict shortfall.

The event votes selected names with lower prior volatility and fewer unchanged traded intervals. Both volatility intervals excluded zero. Neither characteristic proves future protection or stale quotes. The strict differences in average valid counts were +0.86 shocks and +0.15 trips. Latest ages differed by −0.05 and +0.03 regular steps. All count and age intervals spanned zero under both policies. Controlling for both ages, counts and unchanged fractions left only 66 and 125 usable cross-sections, with 44 and 81 singular designs. The adjusted F3 and F4 slope intervals include zero.

Of 423 completed recoveries, 253 shared a date with a completed shock and 140 intersected its response window, totaling 1,146 shared intervals. Only **139** had verified no shock. The other 31 were unresolved or warming up. Requiring eight verified non-shock observations left 26,679/32,693 and 58,020/73,001 eligible name–dates. At least 60 survived on 97/117 and 208/262 mature panels. On the identical surviving names, replacing the ordinary F4 by this restricted version changed gross outcomes by +15.10 bp on 90 dates [−12.33, +42.54] and +1.42 on 200 [−17.82, +20.65]. Overlap is real. Its contribution to the shortfall remains uncertain.

## 4. F5 avoided some losses and missed substantial gains

Simple-supported, measurable F outcomes only. The hit rate is the share of observed vetoed baskets below zero. There were two unmeasurable vetoes in each policy. RV uses its own next-regular-grid denominator, in units of 10⁻⁶.

| Decision | Observed / planned | Mean F | Downside | Worst synchronized excursion (n) | Next RV (n) |
|---|---:|---:|---:|---:|---:|
| 60 admit | 84/89 | +82.70 | 36/84 | −1,127.61 (47) | 553.55 (83) |
| 60 veto | 9/11 | −132.52 | **5/9** | −861.46 (4) | 591.43 (11) |
| 58 admit | 103/108 | +66.72 | 43/103 | −1,220.68 (54) | 686.45 (101) |
| 58 veto | 11/13 | −144.10 | **6/11** | −861.46 (4) | 989.07 (13) |

Strict vetoes avoided five losses averaging −550.39 bp and missed four gains averaging +389.80. At 58/60 the corresponding six losses and five gains averaged −535.22 and +325.23 bp.

| Same supported dates | 60/60, 93 dates | 58/60, 114 dates |
|---|---:|---:|
| Ungated F mean / downside | +61.87 / 44.1% | +46.38 / 43.0% |
| Simple F mean / downside | +74.70 / 38.7% | +60.28 / 37.7% |
| Constant matched exposure mean / downside | +55.89 / 44.1% | +41.90 / 43.0% |
| Simple minus ungated | +12.82 [−12.12, +37.77] | +13.90 [−7.75, +35.56] |
| Simple minus matched | +18.81 [−5.75, +43.37] | +18.38 [−2.45, +39.21] |

Vetoes hold cash at zero. Constant exposure scales every outcome by the admitted fraction, 90.3% or 90.4%, measured ex post. Simple F left the worst measured excursion unchanged under both policies because it admitted that basket. These extrema use synchronized opens and five-minute closes on uninterrupted regular paths plus the exit open. Only four vetoed paths per policy qualified. Intrabar minima are unknown.

Of 265 nonzero full-calendar rotations, actual timing beat shifted timing on 161/206 and 209/254 qualifying intersections after matching each arm's exposure. The median shared samples were 35 and 51 dates. Rotations reuse observations, sometimes with very few vetoes and changing intersections. They provide a descriptive check only. The evidence is consistent with some benefit from sitting out risk. It does not establish reliable timing or tail protection.

## 5. Why the sign reversed

| Measurable F−B dates | n | 60/60 | 58/60 |
|---|---:|---:|---:|
| Common dates | 110 | −13.40 | −20.45 |
| Identical masks | 72 | +18.25 | +18.25 |
| Different masks | 38 | −73.36 | −93.77 |
| Same selected sets in both arms | 100 | −20.04 | −20.04 |
| Changed sets | 10 | +53.03 | −24.52 |
| Additional 58 dates | 145 | — | +27.29 |

Mask and pick partitions overlap. When reranked on exactly the same names the common-date scores produce the same −13.40 under either rule. Moving to 58/60 on common dates cost 7.05 bp. Its HAC interval includes zero [−15.44, +1.34] while the block interval excludes it [−16.64, −0.57]. Only ten dates changed the selected sets.

The 58/60 overall mean of **+6.70** comprises **−8.82** from the 110 common dates and **+15.52** from 145 extra dates using the full 255-date denominator. The 2020 and 2021 extra dates alone contributed +10.56 and +8.82 bp. Without 2021 the sensitivity mean was −3.57. Without 2020 the strict mean was +11.76. There is substantial period concentration.

Of the 145 extra dates, 121 lacked current market evidence and averaged +24.41. The other 24 averaged +41.80, including 21 simple-supported dates averaging +44.08. Across **all** 58/60 dates, however, F−B averaged −12.94 with current evidence, +27.77 without it and −19.43 with simple support. The respective strict means were −17.93, +231.12 on only two dates and −25.43. Expanding the sample creates the positive overall mean. These strata cannot identify the return to repairing the missing history.

## 6. Turnover and estimated cost differences

Previous targets drift to the next scheduled open using their observed gross ratios. We compare normalized weights to current ten-slot targets. If the previous plan or a required outcome is unavailable, that comparison stays missing. Thirteen strict plans and five sensitivity plans lacked an immediately preceding plan. The following samples additionally require both arms' outcomes.

| Pair | Dates | Gross difference | Extra cost at 20 / 40 | Residual at 20 / 40 | Common break-even bp per side |
|---|---:|---:|---:|---:|---:|
| 60 F−B | 99 | −10.80 | +0.98 / +1.96 | −11.78 / −12.76 | None |
| 60 F−M | 99 | −18.79 | +0.83 / +1.67 | −19.62 / −20.46 | None |
| 60 12−B | 99 | −10.42 | +0.82 / +1.63 | −11.24 / −12.05 | None |
| 60 F−134 | 99 | +21.09 | −0.10 / −0.21 | +21.19 / +21.29 | None |
| 58 F−B | 247 | +9.08 | +0.67 / +1.33 | +8.42 / +7.75 | 272.87 |
| 58 F−M | 247 | +5.73 | +0.65 / +1.29 | +5.08 / +4.44 | 177.46 |
| 58 12−B | 245 | +6.63 | +0.19 / +0.38 | +6.44 / +6.25 | 691.89 |
| 58 F−134 | 247 | +20.49 | +0.63 / +1.26 | +19.86 / +19.23 | 649.75 |

Strict F bought and sold 36.37% each versus B's 33.93%. At 20 bp this implies approximately 14.55 and 13.57 bp of gross drag. The sensitivity rates were 36.63% and 34.96%. At any common nonnegative cost the strict F−B estimate stays negative. It would require a 10.80 bp relative cost saving per decision just to offset the gross shortfall. The sensitivity estimate tolerates 9.08 bp of extra cost. Dividing gross difference by mean incremental bought-plus-sold weight gives the common break-even rate. Very small turnover differences make these ratios unstable. No fee estimate or capacity inference follows.

All F−B residual HAC intervals include zero. Unknown initial holdings, gaps, entry and exit feasibility, liquidity, stops and final liquidation preclude a realized trading interpretation. This diagnostic does not operate C3C's ledger.

## 7. Scope and recommendation

The guarded replay matched all 73,413 archived four-score rows. Independent checks reconciled 1,749 adjacent target weights against retained capital and bounded 175 observed basket minima by their members' individual lows and the basket exit. Those checks include observations outside the simple-supported subset. It retained 267 scheduled signals, one boundary exclusion and 266 mature slots without bridging absences. It used only 2 February 2015 through 31 December 2021 IST. The prior basket can exceed 100 names. Dated identity, survivor selection, action and distribution conventions, INR units and the market reference remain provisional. Gate and control availability create further selection. No held-out data, fitted gate or adaptive weighting entered.

Each date has equal weight. Intervals in this summary use four-cohort-lag Bartlett HAC unless identified as paired block intervals. The [tables](r3c/evidence.md) include the paired 2,000-draw, 20-live-step bootstrap with seed 17. The adjusted gap uses at least 54 valid regular observations in the trailing 60, applying the F2 day minimum to this auxiliary control. Deletions require 54 fully aligned days. Activity proxies cannot resolve liquidity. Sparse groups, many comparisons and known earlier results limit inference.

**Recommended next experiment, pending authorization.** Predeclare one direct comparison of F1 plus intraday F2 against F1 plus daily concentration using identical risk normalization, historical membership, positive shortlist, gate, ten-slot rules and execution assumptions. Require common observed cohorts. Freeze paired incremental after-cost outcomes and an uncertainty criterion before a separately authorized evaluation. Keep B as a diagnostic. Preserve the original weights and gate in the reference arm. This directly tests whether the intraday data add enough selection value to justify their requirements. The current findings do not justify promoting a replacement, dropping either event vote or claiming risk-adjusted alpha.
