# R3C · Aggregate exploratory evidence

[Frozen plan](PROTOCOL.md) · [Interpretation](../Fortitude-R3C.md)

All choice outcomes and contrasts use five-session as-stored simple bp. ICs are unitless. Each measurable signal has equal weight. Intervals use four-lag cohort HAC and 2,000 paired moving-block draws of 20 live steps, seed 17. NA indicates unavailable. Sparse veto samples limit inference.

### Reconciliation across the full development history

| Score rows | F3 | F4 | Same day | Days with interval overlap | Overlapping intervals | F4 verified no F3 | F4 unresolved F3 |
|---|---|---|---|---|---|---|---|
| 73413 | 771 | 423 | 253 | 140 | 1146 | 139 | 31 |

## Coverage decomposition

The eligible mask and both F and B sets are compared by identity. Intersection reranks both policies on the same names. Rows below overlap. X is current market evidence. A common date requires two measurable F−B spreads.

| Measurable group | Dates | 60 | 58 | Rerank common names |
|---|---|---|---|---|
| Both | 110 | -13.40 | -20.45 | -13.40 |
| Same mask | 72 | 18.25 | 18.25 | 18.25 |
| Different masks | 38 | -73.36 | -93.77 | -73.36 |
| Same F and B sets | 100 | -20.04 | -20.04 | -20.04 |
| Different picks | 10 | 53.03 | -24.52 | 53.03 |
| 60 only | 0 | NA | NA | NA |
| 58 only | 145 | NA | 27.29 | NA |

| Matched change | n | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| 58 − 60 on common dates | 110 | -7.05 | 0.00 | 1.8 | [-15.44, 1.34] | [-16.64, -0.57] |

| Dates / mean bp | All | X | X missing | Simple supported |
|---|---|---|---|---|
| 60 | 110 / -13.40 | 108 / -17.93 | 2 / 231.12 | 93 / -25.43 |
| 58 | 255 / 6.70 | 132 / -12.94 | 123 / 27.77 | 114 / -19.43 |
| 58 common | 110 / -20.45 | 108 / -25.11 | 2 / 231.12 | 93 / -33.77 |
| 58 extra | 145 / 27.29 | 24 / 41.80 | 121 / 24.41 | 21 / 44.08 |

| 58 year | Common n | Mean | Contribution | Extra n | Mean | Contribution |
|---|---|---|---|---|---|---|
| 2016 | 15 | 83.01 | 4.88 | 4 | 32.32 | 0.51 |
| 2017 | 17 | -3.31 | -0.22 | 31 | -8.90 | -1.08 |
| 2018 | 17 | -35.39 | -2.36 | 30 | -40.68 | -4.79 |
| 2019 | 16 | 0.85 | 0.05 | 31 | 12.33 | 1.50 |
| 2020 | 27 | -113.03 | -11.97 | 20 | 134.68 | 10.56 |
| 2021 | 18 | 11.20 | 0.79 | 29 | 77.54 | 8.82 |

## 60/60

### Common decisions before F5

One complete intersection for all seven arms. B is F1 and numerals denote the equally weighted votes. M uses its own positive screen. Lift is 12 minus B. Add2 is F minus 134. The original fb comparison uses the R3B measurable difference set.

| Arm | n | Mean | Median | Versus B | HAC 95% vs B | Block 95% vs B |
|---|---|---|---|---|---|---|
| M | 110 | 94.20 | 79.55 | 8.46 | [-23.08, 40.01] | [-18.58, 42.09] |
| B | 110 | 85.74 | 86.94 | 0.00 | [0.00, 0.00] | [0.00, 0.00] |
| 12 | 110 | 83.78 | 73.60 | -1.96 | [-38.59, 34.68] | [-38.54, 36.13] |
| 13 | 110 | 80.06 | 91.96 | -5.68 | [-41.75, 30.40] | [-43.32, 30.74] |
| 14 | 110 | 91.89 | 80.22 | 6.15 | [-37.43, 49.74] | [-37.78, 51.07] |
| F | 110 | 72.34 | 76.73 | -13.40 | [-57.07, 30.27] | [-60.46, 32.97] |
| 134 | 110 | 48.32 | 56.16 | -37.42 | [-83.28, 8.45] | [-85.17, 10.02] |

| Contrast | n | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| 12 − B | 110 | -1.96 | 5.24 | 50.9 | [-38.59, 34.68] | [-38.54, 36.13] |
| F − 134 | 110 | 24.02 | 8.44 | 53.6 | [0.19, 47.84] | [-0.70, 49.33] |
| Original F − B | 110 | -13.40 | -8.29 | 50.0 | [-57.07, 30.27] | [-60.46, 32.97] |
| 12 − F1 with daily score | 110 | -32.40 | -25.52 | 41.8 | [-65.61, 0.81] | [-68.38, 1.66] |

The largest absolute lift difference occurred in 2021 (-645.95 bp signed). Mean excluding that single date 3.95 bp.

The largest absolute add2 difference occurred in 2020 (458.36 bp signed). Mean excluding that single date 20.03 bp.

The largest absolute fb difference occurred in 2021 (-746.73 bp signed). Mean excluding that single date -6.67 bp.

| Series | Year | n | Mean | Contribution to overall mean | Leaving year out |
|---|---|---|---|---|---|
| lift | 2016 | 15 | 23.60 | 3.22 | -5.99 |
| lift | 2017 | 17 | 70.62 | 10.91 | -15.22 |
| lift | 2018 | 17 | 3.60 | 0.56 | -2.97 |
| lift | 2019 | 16 | 50.44 | 7.34 | -10.87 |
| lift | 2020 | 27 | -63.67 | -15.63 | 18.12 |
| lift | 2021 | 18 | -51.05 | -8.35 | 7.65 |
| add2 | 2016 | 15 | 61.35 | 8.37 | 18.12 |
| add2 | 2017 | 17 | 12.74 | 1.97 | 26.08 |
| add2 | 2018 | 17 | 3.33 | 0.51 | 27.80 |
| add2 | 2019 | 16 | 43.20 | 6.28 | 20.75 |
| add2 | 2020 | 27 | 4.05 | 0.99 | 30.51 |
| add2 | 2021 | 18 | 35.99 | 5.89 | 21.67 |
| fb | 2016 | 15 | 83.01 | 11.32 | -28.62 |
| fb | 2017 | 17 | -3.31 | -0.51 | -15.24 |
| fb | 2018 | 17 | -35.39 | -5.47 | -9.38 |
| fb | 2019 | 16 | 0.85 | 0.12 | -15.82 |
| fb | 2020 | 27 | -90.72 | -22.27 | 11.76 |
| fb | 2021 | 18 | 20.83 | 3.41 | -20.10 |

### F2 durability

The IC comparisons use the F1 shortlist. Daily concentration uses the same risk denominator as F2. Deletion ICs use a separate reconstructed additive clock. Random denotes the mean IC over 100 removals per date.

| Contrast | n | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| F2 IC | 110 | 0.01336 | 0.00234 | 50.9 | [-0.00701, 0.03373] | [-0.00664, 0.03361] |
| Daily IC | 110 | 0.02516 | 0.01891 | 55.5 | [0.00361, 0.04672] | [0.00569, 0.04626] |
| F2 − daily IC | 110 | -0.01181 | -0.00192 | 50.0 | [-0.03158, 0.00796] | [-0.03218, 0.00761] |
| Delete best half hour | 72 | 0.02553 | 0.04004 | 56.9 | [-0.02451, 0.07556] | [-0.02652, 0.07233] |
| Delete best day | 72 | 0.02756 | 0.04837 | 58.3 | [-0.02304, 0.07817] | [-0.02659, 0.07503] |
| Delete random window | 72 | 0.02036 | 0.03593 | 58.3 | [-0.02931, 0.07004] | [-0.03208, 0.06664] |
| Half − day IC | 72 | -0.00203 | -0.00215 | 41.7 | [-0.00839, 0.00433] | [-0.00832, 0.00447] |
| Half − random IC | 72 | 0.00517 | -0.00033 | 48.6 | [-0.00210, 0.01244] | [-0.00225, 0.01322] |

F2 slopes below are bp per full centered rank range. Each step retains the previous controls. Activity uses valid six-return window count and the share of unchanged aligned stock intervals. Extended also adds the scaled daily, gap and negative-window extremes.

| Contrast | n | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| F2 alone | 110 | 8.61 | 11.49 | 54.5 | [-23.87, 41.08] | [-25.45, 39.17] |
| + M and F1 | 110 | 9.70 | 31.83 | 62.7 | [-21.16, 40.56] | [-25.00, 38.27] |
| + beta and volatility | 110 | 3.56 | 33.10 | 59.1 | [-25.81, 32.93] | [-28.55, 31.10] |
| + extremes and activity | 110 | 3.07 | 20.97 | 54.5 | [-34.22, 40.36] | [-39.87, 35.88] |

### Event votes and omission

Interactions use complete 12, 123, 124 and F on common dates. Noise requires all 20 replacements of the two event votes. F versus 12 exposures use the event comparison dates where both arms are observed.

| Contrast | n | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| 123 − 12 | 110 | 15.16 | 17.63 | 54.5 | [-16.71, 47.04] | [-18.60, 46.03] |
| 124 − 12 | 110 | 11.54 | 25.17 | 56.4 | [-32.77, 55.86] | [-31.72, 53.40] |
| F − 124 | 110 | -22.99 | -10.02 | 45.5 | [-52.38, 6.41] | [-52.36, 8.10] |
| F − 123 | 110 | -26.61 | -14.92 | 43.6 | [-56.36, 3.14] | [-56.21, 3.61] |
| F − 12 | 110 | -11.44 | -14.39 | 46.4 | [-45.21, 22.32] | [-45.95, 24.69] |
| F − 123 − 124 + 12 | 110 | -38.15 | -52.98 | 39.1 | [-80.53, 4.23] | [-81.70, 5.43] |
| Mean noise − 12 | 108 | -3.73 | -3.66 | 46.3 | [-29.36, 21.90] | [-27.71, 19.12] |
| F − mean noise | 108 | -13.00 | 5.58 | 51.9 | [-41.04, 15.03] | [-41.14, 15.84] |

Across 20 seeds the noise-minus-12 means ranged from -42.26 to 41.17 bp. Median -7.08. F beat 4 seeds on the same dates.

F replaced 588 slots relative to 12. Mean changes per date 5.35. On changed dates the equal-date means per added and displaced slot were 78.47 and 106.77 bp.

| Feature | n | 12 | F | F − 12 | HAC 95% |
|---|---|---|---|---|---|
| vol | 110 | 288.062 | 272.153 | -15.910 | [-29.039, -2.780] |
| stale | 110 | 15.206 | 11.667 | -3.539 | [-4.968, -2.110] |
| count3 | 110 | 58.863 | 59.726 | 0.864 | [-0.681, 2.409] |
| age3 | 110 | 1.303 | 1.256 | -0.046 | [-0.122, 0.029] |
| flat3 | 110 | 12.954 | 9.938 | -3.016 | [-4.266, -1.766] |
| count4 | 110 | 33.984 | 34.135 | 0.151 | [-0.157, 0.459] |
| age4 | 110 | 3.801 | 3.830 | 0.029 | [-0.031, 0.089] |
| flat4 | 110 | 14.985 | 11.484 | -3.501 | [-4.836, -2.166] |

Vol is trailing daily log SD in bp. Stale and flat are percentages of unchanged stock intervals in F2 days and in valid F3 or F4 events respectively. Count is valid events, age is regular steps since latest.

Base slopes include all four votes, raw momentum, beta and volatility. Extra adds the six event count, age and flat columns on the same rows.

| Contrast | n | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| baseF3 | 66 | 30.03 | 23.98 | 60.6 | [-6.92, 66.98] | [-5.55, 71.07] |
| extraF3 | 66 | 22.19 | 20.50 | 59.1 | [-19.38, 63.75] | [-15.80, 68.91] |
| baseF4 | 66 | -0.53 | -10.76 | 43.9 | [-54.35, 53.29] | [-52.93, 53.71] |
| extraF4 | 66 | 12.53 | -4.65 | 47.0 | [-32.80, 57.85] | [-29.93, 58.36] |

| Model family | Fit dates | Rows on fit dates | Too few rows | Singular |
|---|---|---|---|---|
| 2 | 110 | 30692 | 7 | 0 |
| 34 | 66 | 18193 | 7 | 44 |

At least eight verified non-shock trips remained on 26679 of 32693 eligible name–dates. 97/117 mature panels retained 60 names. Rebuild the same screen on these surviving names for all three arms.

| Contrast | n | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| Original F − 12 | 90 | -4.54 | -20.03 | 46.7 | [-45.52, 36.45] | [-45.31, 36.45] |
| Restricted F − 12 | 90 | 10.57 | -10.55 | 47.8 | [-28.41, 49.55] | [-28.27, 46.14] |
| Restricted F − original F | 90 | 15.10 | 0.00 | 47.8 | [-12.33, 42.54] | [-11.19, 43.93] |

### Simple F5 economics

Supported F picks only. Paths require every regular five-minute boundary and exit open. Next RV uses its own observed next regular dates × 10⁶.

| Signal | Plans | F n | Mean F | Down n | Down % | Up n | Path n | Worst grid | RV n | Mean RV |
|---|---|---|---|---|---|---|---|---|---|---|
| Admit | 89 | 84 | 82.70 | 36 | 42.9 | 48 | 47 | -1127.61 | 83 | 553.55 |
| Veto | 11 | 9 | -132.52 | 5 | 55.6 | 4 | 4 | -861.46 | 11 | 591.43 |

Veto hit rate 5/9. Mean avoided loss -550.39 bp. Mean missed gain 389.80 bp. Missing outcomes excluded from both counts.

| Arm | n | Invested % | Mean | Down % | Path n | Worst grid |
|---|---|---|---|---|---|---|
| Ungated | 93 | 100.0 | 61.87 | 44.1 | 51 | -1127.61 |
| Simple | 93 | 90.3 | 74.70 | 38.7 | 51 | -1127.61 |
| Matched | 93 | 90.3 | 55.89 | 44.1 | 51 | -1018.49 |

| Simple versus | n | Mean | HAC 95% | Block 95% |
|---|---|---|---|---|
| Ungated | 93 | 12.82 | [-12.12, 37.77] | [-10.77, 41.41] |
| Matched | 93 | 18.81 | [-5.75, 43.37] | [-4.60, 43.57] |

Of 265 nonzero circular shifts, 206 qualified. Shared observed dates ranged from 21 to 82, median 35.0. Actual matched lift exceeded the shifted one on 161/206 intersections. Actual minus shifted bp ranged from -46.63 to 91.29, median 21.21. Dependent intersections and sparse vetoes preclude a timing claim.

### Adjacent target turnover

Weights in percent. Repl is the undrifted fraction of new slots. Sides = buys + sales. Cost drag is incremental to the comparator. Negative drag is a relative saving. Residual is gross less drag. Parity is the common nonnegative per-side cost in bp where residual would vanish.

| Pair | n | Buy A | Sell A | Repl A | Buy B | Sell B | Repl B | Δ sides |
|---|---|---|---|---|---|---|---|---|
| F − B | 99 | 36.37 | 36.37 | 35.45 | 33.93 | 33.93 | 32.73 | 4.89 |
| F − M | 99 | 36.37 | 36.37 | 35.45 | 34.29 | 34.29 | 33.13 | 4.17 |
| 12 − B | 99 | 35.97 | 35.97 | 34.95 | 33.93 | 33.93 | 32.73 | 4.08 |
| F − 134 | 99 | 36.37 | 36.37 | 35.45 | 36.63 | 36.63 | 35.76 | -0.52 |
| F − 12 | 99 | 36.37 | 36.37 | 35.45 | 35.97 | 35.97 | 34.95 | 0.81 |

| Pair | n | Gross | Drag20 | Residual20 | Drag40 | Residual40 | Parity |
|---|---|---|---|---|---|---|---|
| F − B | 99 | -10.80 | 0.98 | -11.78 | 1.96 | -12.76 | NA |
| F − M | 99 | -18.79 | 0.83 | -19.62 | 1.67 | -20.46 | NA |
| 12 − B | 99 | -10.42 | 0.82 | -11.24 | 1.63 | -12.05 | NA |
| F − 134 | 99 | 21.09 | -0.10 | 21.19 | -0.21 | 21.29 | NA |
| F − 12 | 99 | -0.38 | 0.16 | -0.54 | 0.32 | -0.71 | NA |

| Pair | Series | HAC 95% | Block 95% |
|---|---|---|---|
| F − B | gross | [-58.58, 36.98] | [-62.03, 40.30] |
| F − B | residual20 | [-60.05, 36.49] | [-63.19, 39.70] |
| F − B | residual40 | [-61.56, 36.04] | [-64.34, 38.78] |
| F − M | gross | [-65.79, 28.21] | [-68.66, 29.73] |
| F − M | residual20 | [-66.60, 27.36] | [-69.98, 29.35] |
| F − M | residual40 | [-67.45, 26.53] | [-70.52, 28.56] |
| 12 − B | gross | [-50.76, 29.92] | [-52.85, 30.53] |
| 12 − B | residual20 | [-52.18, 29.71] | [-53.56, 30.77] |
| 12 − B | residual40 | [-53.65, 29.55] | [-55.06, 30.63] |
| F − 134 | gross | [-6.05, 48.22] | [-5.30, 49.59] |
| F − 134 | residual20 | [-6.38, 48.76] | [-5.77, 50.06] |
| F − 134 | residual40 | [-6.75, 49.34] | [-5.98, 51.03] |
| F − 12 | gross | [-35.32, 34.55] | [-34.49, 37.70] |
| F − 12 | residual20 | [-35.99, 34.90] | [-35.11, 37.95] |
| F − 12 | residual40 | [-36.70, 35.29] | [-35.86, 38.22] |

Among 117 mature plans, 13 had no immediately preceding plan. Additional losses require compatible labels on both sides of the rebalance.

## 58/60

### Common decisions before F5

One complete intersection for all seven arms. B is F1 and numerals denote the equally weighted votes. M uses its own positive screen. Lift is 12 minus B. Add2 is F minus 134. The original fb comparison uses the R3B measurable difference set.

| Arm | n | Mean | Median | Versus B | HAC 95% vs B | Block 95% vs B |
|---|---|---|---|---|---|---|
| M | 254 | 61.21 | 50.11 | 5.54 | [-12.97, 24.05] | [-11.48, 23.91] |
| B | 254 | 55.67 | 36.02 | 0.00 | [0.00, 0.00] | [0.00, 0.00] |
| 12 | 254 | 64.38 | 62.26 | 8.71 | [-16.57, 33.99] | [-16.81, 32.74] |
| 13 | 254 | 57.13 | 60.70 | 1.46 | [-24.10, 27.02] | [-23.82, 26.99] |
| 14 | 254 | 70.77 | 53.05 | 15.10 | [-17.37, 47.57] | [-16.34, 46.65] |
| F | 254 | 62.21 | 66.57 | 6.54 | [-27.57, 40.65] | [-26.61, 38.93] |
| 134 | 254 | 41.74 | 56.16 | -13.93 | [-47.96, 20.10] | [-49.03, 19.79] |

| Contrast | n | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| 12 − B | 254 | 8.71 | 7.94 | 51.6 | [-16.57, 33.99] | [-16.81, 32.74] |
| F − 134 | 254 | 20.47 | 9.00 | 53.5 | [0.52, 40.42] | [2.77, 40.62] |
| Original F − B | 255 | 6.70 | 23.51 | 55.7 | [-27.31, 40.70] | [-26.32, 38.93] |
| 12 − F1 with daily score | 254 | -19.92 | -6.84 | 48.8 | [-46.65, 6.81] | [-47.46, 3.89] |

The largest absolute lift difference occurred in 2021 (-691.15 bp signed). Mean excluding that single date 11.48 bp.

The largest absolute add2 difference occurred in 2021 (465.26 bp signed). Mean excluding that single date 18.71 bp.

The largest absolute fb difference occurred in 2021 (-767.06 bp signed). Mean excluding that single date 9.74 bp.

| Series | Year | n | Mean | Contribution to overall mean | Leaving year out |
|---|---|---|---|---|---|
| lift | 2016 | 19 | 38.09 | 2.85 | 6.33 |
| lift | 2017 | 48 | 19.19 | 3.63 | 6.27 |
| lift | 2018 | 46 | -8.10 | -1.47 | 12.43 |
| lift | 2019 | 47 | 38.82 | 7.18 | 1.87 |
| lift | 2020 | 47 | -27.61 | -5.11 | 16.96 |
| lift | 2021 | 47 | 8.78 | 1.63 | 8.69 |
| add2 | 2016 | 19 | 65.21 | 4.88 | 16.85 |
| add2 | 2017 | 48 | 18.12 | 3.42 | 21.02 |
| add2 | 2018 | 46 | -20.00 | -3.62 | 29.42 |
| add2 | 2019 | 47 | 16.27 | 3.01 | 21.42 |
| add2 | 2020 | 47 | 0.93 | 0.17 | 24.91 |
| add2 | 2021 | 47 | 68.13 | 12.61 | 9.65 |
| fb | 2016 | 19 | 72.34 | 5.39 | 1.41 |
| fb | 2017 | 48 | -6.92 | -1.30 | 9.86 |
| fb | 2018 | 47 | -38.76 | -7.14 | 16.97 |
| fb | 2019 | 47 | 8.42 | 1.55 | 6.31 |
| fb | 2020 | 47 | -7.62 | -1.40 | 9.93 |
| fb | 2021 | 47 | 52.13 | 9.61 | -3.57 |

### F2 durability

The IC comparisons use the F1 shortlist. Daily concentration uses the same risk denominator as F2. Deletion ICs use a separate reconstructed additive clock. Random denotes the mean IC over 100 removals per date.

| Contrast | n | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| F2 IC | 255 | 0.02016 | 0.01272 | 55.3 | [0.00448, 0.03585] | [0.00432, 0.03533] |
| Daily IC | 255 | 0.01589 | 0.01673 | 54.9 | [-0.00227, 0.03405] | [-0.00297, 0.03316] |
| F2 − daily IC | 255 | 0.00427 | 0.00128 | 51.4 | [-0.00918, 0.01773] | [-0.00931, 0.01688] |
| Delete best half hour | 143 | 0.01622 | 0.01737 | 55.9 | [-0.02057, 0.05302] | [-0.01782, 0.05257] |
| Delete best day | 143 | 0.01832 | 0.01410 | 55.9 | [-0.01976, 0.05640] | [-0.01695, 0.05610] |
| Delete random window | 143 | 0.01377 | 0.02034 | 53.8 | [-0.02390, 0.05144] | [-0.02184, 0.05048] |
| Half − day IC | 143 | -0.00210 | -0.00236 | 44.1 | [-0.00752, 0.00333] | [-0.00787, 0.00349] |
| Half − random IC | 143 | 0.00246 | -0.00030 | 49.7 | [-0.00402, 0.00893] | [-0.00377, 0.00946] |

F2 slopes below are bp per full centered rank range. Each step retains the previous controls. Activity uses valid six-return window count and the share of unchanged aligned stock intervals. Extended also adds the scaled daily, gap and negative-window extremes.

| Contrast | n | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| F2 alone | 206 | 3.21 | 11.49 | 54.4 | [-22.22, 28.64] | [-21.78, 27.82] |
| + M and F1 | 206 | 21.97 | 28.48 | 64.1 | [1.32, 42.62] | [1.75, 42.63] |
| + beta and volatility | 206 | 22.89 | 34.81 | 63.6 | [2.63, 43.16] | [2.84, 43.81] |
| + extremes and activity | 206 | 19.45 | 26.23 | 60.2 | [-3.54, 42.44] | [-4.94, 42.19] |

### Event votes and omission

Interactions use complete 12, 123, 124 and F on common dates. Noise requires all 20 replacements of the two event votes. F versus 12 exposures use the event comparison dates where both arms are observed.

| Contrast | n | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| 123 − 12 | 254 | 6.02 | 1.11 | 50.4 | [-11.43, 23.48] | [-12.05, 24.66] |
| 124 − 12 | 254 | 6.49 | 13.09 | 54.7 | [-22.35, 35.34] | [-20.76, 34.61] |
| F − 124 | 254 | -8.67 | 5.15 | 52.0 | [-32.18, 14.85] | [-31.78, 14.22] |
| F − 123 | 254 | -8.20 | 8.37 | 51.2 | [-29.31, 12.92] | [-27.94, 14.43] |
| F − 12 | 254 | -2.17 | 10.66 | 52.0 | [-25.95, 21.61] | [-23.88, 21.04] |
| F − 123 − 124 + 12 | 254 | -14.69 | 7.87 | 52.8 | [-43.65, 14.27] | [-43.39, 14.15] |
| Mean noise − 12 | 251 | -2.00 | -3.57 | 47.8 | [-19.14, 15.15] | [-18.13, 15.60] |
| F − mean noise | 251 | -2.56 | 11.24 | 52.2 | [-21.79, 16.67] | [-20.69, 17.08] |

Across 20 seeds the noise-minus-12 means ranged from -22.29 to 17.61 bp. Median -1.49. F beat 8 seeds on the same dates.

F replaced 1364 slots relative to 12. Mean changes per date 5.37. On changed dates the equal-date means per added and displaced slot were 60.50 and 63.94 bp.

| Feature | n | 12 | F | F − 12 | HAC 95% |
|---|---|---|---|---|---|
| vol | 204 | 274.932 | 252.275 | -22.658 | [-32.047, -13.268] |
| stale | 254 | 14.875 | 11.989 | -2.886 | [-3.951, -1.822] |
| count3 | 254 | 59.457 | 60.300 | 0.843 | [-0.002, 1.687] |
| age3 | 254 | 1.259 | 1.241 | -0.019 | [-0.098, 0.061] |
| flat3 | 254 | 12.713 | 10.333 | -2.380 | [-3.306, -1.454] |
| count4 | 254 | 33.120 | 33.168 | 0.048 | [-0.154, 0.251] |
| age4 | 254 | 4.010 | 4.036 | 0.026 | [-0.007, 0.058] |
| flat4 | 254 | 14.666 | 11.768 | -2.899 | [-3.914, -1.884] |

Vol is trailing daily log SD in bp. Stale and flat are percentages of unchanged stock intervals in F2 days and in valid F3 or F4 events respectively. Count is valid events, age is regular steps since latest.

Base slopes include all four votes, raw momentum, beta and volatility. Extra adds the six event count, age and flat columns on the same rows.

| Contrast | n | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| baseF3 | 125 | 14.85 | 9.17 | 52.8 | [-9.86, 39.55] | [-7.75, 41.44] |
| extraF3 | 125 | 11.20 | 14.79 | 53.6 | [-15.96, 38.35] | [-13.23, 40.95] |
| baseF4 | 125 | 15.22 | -6.46 | 48.8 | [-23.79, 54.22] | [-18.85, 53.75] |
| extraF4 | 125 | 26.38 | 13.99 | 52.8 | [-10.60, 63.36] | [-3.64, 65.10] |

| Model family | Fit dates | Rows on fit dates | Too few rows | Singular |
|---|---|---|---|---|
| 2 | 206 | 57164 | 56 | 0 |
| 34 | 125 | 34106 | 56 | 81 |

At least eight verified non-shock trips remained on 58020 of 73001 eligible name–dates. 208/262 mature panels retained 60 names. Rebuild the same screen on these surviving names for all three arms.

| Contrast | n | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| Original F − 12 | 200 | -1.49 | -2.53 | 50.0 | [-29.99, 27.01] | [-27.03, 27.02] |
| Restricted F − 12 | 200 | -0.07 | -2.59 | 49.5 | [-27.10, 26.96] | [-25.14, 26.98] |
| Restricted F − original F | 200 | 1.42 | -10.02 | 45.0 | [-17.82, 20.65] | [-17.09, 20.67] |

### Simple F5 economics

Supported F picks only. Paths require every regular five-minute boundary and exit open. Next RV uses its own observed next regular dates × 10⁶.

| Signal | Plans | F n | Mean F | Down n | Down % | Up n | Path n | Worst grid | RV n | Mean RV |
|---|---|---|---|---|---|---|---|---|---|---|
| Admit | 108 | 103 | 66.72 | 43 | 41.7 | 60 | 54 | -1220.68 | 101 | 686.45 |
| Veto | 13 | 11 | -144.10 | 6 | 54.5 | 5 | 4 | -861.46 | 13 | 989.07 |

Veto hit rate 6/11. Mean avoided loss -535.22 bp. Mean missed gain 325.23 bp. Missing outcomes excluded from both counts.

| Arm | n | Invested % | Mean | Down % | Path n | Worst grid |
|---|---|---|---|---|---|---|
| Ungated | 114 | 100.0 | 46.38 | 43.0 | 58 | -1220.68 |
| Simple | 114 | 90.4 | 60.28 | 37.7 | 58 | -1220.68 |
| Matched | 114 | 90.4 | 41.90 | 43.0 | 58 | -1102.90 |

| Simple versus | n | Mean | HAC 95% | Block 95% |
|---|---|---|---|---|
| Ungated | 114 | 13.90 | [-7.75, 35.56] | [-6.96, 37.97] |
| Matched | 114 | 18.38 | [-2.45, 39.21] | [-2.54, 39.49] |

Of 265 nonzero circular shifts, 254 qualified. Shared observed dates ranged from 31 to 102, median 51.0. Actual matched lift exceeded the shifted one on 209/254 intersections. Actual minus shifted bp ranged from -45.18 to 74.86, median 18.21. Dependent intersections and sparse vetoes preclude a timing claim.

### Adjacent target turnover

Weights in percent. Repl is the undrifted fraction of new slots. Sides = buys + sales. Cost drag is incremental to the comparator. Negative drag is a relative saving. Residual is gross less drag. Parity is the common nonnegative per-side cost in bp where residual would vanish.

| Pair | n | Buy A | Sell A | Repl A | Buy B | Sell B | Repl B | Δ sides |
|---|---|---|---|---|---|---|---|---|
| F − B | 247 | 36.63 | 36.63 | 35.71 | 34.96 | 34.96 | 33.85 | 3.33 |
| F − M | 247 | 36.63 | 36.63 | 35.71 | 35.02 | 35.02 | 33.89 | 3.23 |
| 12 − B | 245 | 35.56 | 35.56 | 34.53 | 35.08 | 35.08 | 33.96 | 0.96 |
| F − 134 | 247 | 36.63 | 36.63 | 35.71 | 35.05 | 35.05 | 34.17 | 3.15 |
| F − 12 | 245 | 36.71 | 36.71 | 35.80 | 35.56 | 35.56 | 34.53 | 2.31 |

| Pair | n | Gross | Drag20 | Residual20 | Drag40 | Residual40 | Parity |
|---|---|---|---|---|---|---|---|
| F − B | 247 | 9.08 | 0.67 | 8.42 | 1.33 | 7.75 | 272.87 |
| F − M | 247 | 5.73 | 0.65 | 5.08 | 1.29 | 4.44 | 177.46 |
| 12 − B | 245 | 6.63 | 0.19 | 6.44 | 0.38 | 6.25 | 691.89 |
| F − 134 | 247 | 20.49 | 0.63 | 19.86 | 1.26 | 19.23 | 649.75 |
| F − 12 | 245 | 1.96 | 0.46 | 1.50 | 0.92 | 1.04 | 85.12 |

| Pair | Series | HAC 95% | Block 95% |
|---|---|---|---|
| F − B | gross | [-25.91, 44.08] | [-25.18, 41.35] |
| F − B | residual20 | [-26.94, 43.78] | [-26.07, 41.06] |
| F − B | residual40 | [-27.99, 43.50] | [-26.96, 40.58] |
| F − M | gross | [-25.75, 37.20] | [-26.64, 34.94] |
| F − M | residual20 | [-26.48, 36.64] | [-27.02, 34.16] |
| F − M | residual40 | [-27.25, 36.12] | [-27.32, 33.69] |
| 12 − B | gross | [-19.36, 32.63] | [-19.57, 31.17] |
| 12 − B | residual20 | [-19.98, 32.86] | [-19.90, 31.18] |
| 12 − B | residual40 | [-20.64, 33.13] | [-20.56, 31.61] |
| F − 134 | gross | [0.09, 40.89] | [1.45, 40.38] |
| F − 134 | residual20 | [-0.84, 40.56] | [0.39, 39.80] |
| F − 134 | residual40 | [-1.80, 40.26] | [-0.54, 39.33] |
| F − 12 | gross | [-21.55, 25.47] | [-20.07, 24.44] |
| F − 12 | residual20 | [-22.25, 25.25] | [-20.56, 24.11] |
| F − 12 | residual40 | [-22.98, 25.06] | [-21.24, 24.04] |

Among 262 mature plans, 5 had no immediately preceding plan. Additional losses require compatible labels on both sides of the rebalance.
