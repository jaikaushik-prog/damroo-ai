# R4A · Forensic tables

[Frozen comparisons](PROTOCOL.md) · [Interpretation](../Fortitude-R4A.md) · [Reproduction](README.md)

Development only. As-stored prices, assumed executions, provisional market and membership. The complete serialized C3C output matched the published baseline. P is original, D removes only the permanent halt. Both use ATR14, 09:20, 20 bp each side and zero added slippage. NAV changes on initial 100 are percentage points. F is the complete ranking. B is F1. M is raw momentum. MG adds the simple gate to M. U uses F without the discretionary gate. O3 omits the F3 vote. NA indicates insufficient support.

## Matched decisions

### Paired choice comparison

Five-session bp per ten equal slots. First two samples use R3B shared-name cancellation before and after conditioning on a simple admit. The last four estimates use one fixed set of admitted dates with both entire baskets measurable at both clocks. Close uses 09:20 IST, limit leaves rejected slots in cash and both fees uses 20 bp each side. The last interval uses four lags over 266 scheduled positions. These comparisons ignore sizing, stops, funding, netting and halts.

| Rule | Pair | All n | Open | Admit n | Open | Matched n | Open | Close | Limit | Both fees | HAC 95% |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 60 | F−B | 110 | -13.40 | 84 | -24.87 | 82 | -28.77 | -21.28 | -22.99 | -24.80 | [-69.19, 19.60] |
| 60 | F−M | 110 | -21.86 | 84 | -35.43 | 82 | -40.77 | -35.52 | -32.35 | -34.61 | [-76.69, 7.47] |
| 60 | F−O3 | 110 | -22.99 | 84 | -26.93 | 82 | -28.29 | -21.49 | -20.97 | -20.44 | [-45.70, 4.81] |
| 58 | F−B | 255 | 6.70 | 103 | -17.18 | 101 | -20.19 | -13.55 | -5.75 | -7.35 | [-57.99, 43.30] |
| 58 | F−M | 255 | 1.27 | 103 | -21.51 | 101 | -25.57 | -18.61 | -10.39 | -12.44 | [-59.34, 34.46] |
| 58 | F−O3 | 255 | -7.11 | 103 | -10.75 | 101 | -11.54 | -5.42 | -6.29 | -5.87 | [-32.47, 20.73] |

### Matched spread changes in bp

These are adjacent differences within the last four columns only. A positive value helps F. They cannot be added to daily or terminal portfolio returns.

| Rule | Pair | Open to close | Apply limit | Apply fees |
|---|---|---|---|---|
| 60 | F−B | 7.50 | -1.71 | -1.81 |
| 60 | F−M | 5.25 | 3.16 | -2.26 |
| 60 | F−O3 | 6.80 | 0.52 | 0.52 |
| 58 | F−B | 6.64 | 7.80 | -1.60 |
| 58 | F−M | 6.96 | 8.22 | -2.05 |
| 58 | F−O3 | 6.12 | -0.87 | 0.42 |

### Extreme calendar months

Up to three of each sign. Month-end changes in initial NAV units are additive. Monthly percentage returns compound.

| Rule | Arm | Loss months (NAV) | Gain months (NAV) |
|---|---|---|---|
| 60 | F | 2018-09 (-7.90), 2017-06 (-3.01), 2016-09 (-2.21) | 2018-04 (3.04), 2017-10 (3.00), 2016-10 (0.94) |
| 60 | O3 | 2018-09 (-6.86), 2021-01 (-4.34), 2021-11 (-3.89) | 2021-02 (12.16), 2020-09 (6.00), 2019-05 (4.57) |
| 58 | F | 2017-09 (-4.15), 2017-06 (-3.01), 2016-09 (-2.21) | 2016-10 (0.94) |
| 58 | O3 | 2017-09 (-3.65), 2017-06 (-3.08), 2016-09 (-1.41) | 2016-10 (1.10) |

## O3 and the observation policies

### O3 populations

O3 removes F3 and ranks F1, F2 and F4. Mask rows and selection rows each partition the common dates. Replacements count names in one ten-slot set absent in the other. Order can affect funding.

| Group | Mature panels | Simple admits | Replaced slots on admits |
|---|---|---|---|
| All common | 117 | 89 | 5 |
| Identical mask | 78 | 52 | 0 |
| Changed mask | 39 | 37 | 5 |
| Same names | 104 | 77 | 0 |
| Only order changed | 7 | 7 | 0 |
| Changed names | 6 | 5 | 5 |
| 60 extra | 0 | 0 | — |
| 58 extra | 145 | 19 | — |

### O3 equal-slot endpoint influence

Net 09:20 endpoints before portfolio overrides. Common dates require both policies. Extra dates use their own available outcomes.

| Admits | Rule | Paired n | Mean bp | Median | Largest signed magnitude | Mean excluding it |
|---|---|---|---|---|---|---|
| All common | 60 | 82 | 60.68 | 72.06 | 1107.29 | 47.75 |
| All common | 58 | 82 | 62.05 | 72.06 | 1107.29 | 49.15 |
| Same names | 60 | 70 | 73.39 | 43.86 | 1107.29 | 58.40 |
| Same names | 58 | 70 | 73.39 | 43.86 | 1107.29 | 58.40 |
| Only order changed | 60 | 7 | -52.01 | 154.15 | -777.33 | 68.87 |
| Only order changed | 58 | 7 | -52.01 | 154.15 | -777.33 | 68.87 |
| Changed names | 60 | 5 | 40.47 | 110.54 | -250.65 | 113.24 |
| Changed names | 58 | 5 | 63.01 | 113.84 | 218.36 | 24.17 |
| 58 extra | 58 | 19 | -86.30 | 4.52 | -1502.55 | -7.62 |

### O3 realized net by selection group

Halted includes decisions on or after the trigger. Investment is purchase or roll. Pooled realized sale P&L is assigned to the last scheduled cohort. A carried position can import basis from another group.

| Mode | Rule | Group | Admits | Halted | Invested | Net NAV |
|---|---|---|---|---|---|---|
| P | 60 | Same names | 77 | 0 | 72 | 29.10 |
| P | 60 | Only order changed | 7 | 0 | 7 | -0.95 |
| P | 60 | Changed names | 5 | 0 | 5 | 3.04 |
| P | 58 | Same names | 77 | 67 | 9 | -4.15 |
| P | 58 | Only order changed | 7 | 7 | 0 | 0.00 |
| P | 58 | Changed names | 5 | 5 | 0 | 0.00 |
| P | 58 | 58 extra | 19 | 17 | 2 | -3.65 |
| D | 60 | Same names | 77 | 0 | 72 | 29.10 |
| D | 60 | Only order changed | 7 | 0 | 7 | -0.95 |
| D | 60 | Changed names | 5 | 0 | 5 | 3.04 |
| D | 58 | Same names | 77 | 0 | 72 | 34.06 |
| D | 58 | Only order changed | 7 | 0 | 7 | -0.46 |
| D | 58 | Changed names | 5 | 0 | 5 | 2.52 |
| D | 58 | 58 extra | 19 | 0 | 19 | -15.50 |

### O3 concentration

Arithmetic influence on the fixed path. Removing contributions leaves later orders and halts unchanged.

| Mode | Rule | Unit | n | Net | Best | Worst | Ex largest absolute | Ex top 3 absolute |
|---|---|---|---|---|---|---|---|---|
| P | 60 | Month | 65 | 31.19 | 12.16 | -6.86 | 19.03 | 19.89 |
| P | 60 | Cohort | 84 | 31.19 | 6.72 | -3.80 | 24.47 | 15.61 |
| P | 58 | Month | 65 | -7.79 | 1.10 | -3.65 | -4.15 | 0.34 |
| P | 58 | Cohort | 11 | -7.79 | 1.92 | -3.23 | -4.57 | 0.22 |
| D | 60 | Month | 65 | 31.19 | 12.16 | -6.86 | 19.03 | 19.89 |
| D | 60 | Cohort | 84 | 31.19 | 6.72 | -3.80 | 24.47 | 15.61 |
| D | 58 | Month | 65 | 20.61 | 11.11 | -8.21 | 9.51 | 24.63 |
| D | 58 | Cohort | 103 | 20.61 | 6.20 | -6.26 | 26.88 | 14.52 |

### O3 halt timing

Same calendar. An unhalted book runs through the last observation.

| Phase | Days | ΔNAV 60 | ΔNAV 58 | Gap | Exp 60 % | Exp 58 % |
|---|---|---|---|---|---|---|
| Through first | 280 | -4.15 | -7.15 | 3.00 | 9.07 | 11.55 |
| Between | 1058 | 35.34 | -0.64 | 35.98 | 19.15 | 0.00 |
| After both | 0 | — | — | — | — | — |

## 60/60

### Portfolio outcomes

P retains the halt. D disables only the permanent halt. DD uses confirmed closing peaks. Exp is mean confirmed invested share. Vol and Sharpe use adjacent daily observations, annualized at 252. Hit counts months ≥1% over measurable months, including cash.

| Book | Net % | DD % | Exp % | Vol % | Sharpe | Traded × | Fee | Hit | Pairs | Gaps | Halt |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P F | -8.48 | -8.67 | 4.77 | 3.67 | -0.35 | 19.22 | 3.84 | 2/65 | 1329 | 4 | 2018-09-24 |
| P B | -7.39 | -8.92 | 1.75 | 2.60 | -0.45 | 8.08 | 1.62 | 0/65 | 1335 | 1 | 2017-09-27 |
| P M | -7.06 | -9.96 | 1.49 | 2.69 | -0.50 | 6.17 | 1.23 | 0/65 | 1337 | 0 | 2016-11-09 |
| P U | -5.52 | -8.62 | 8.80 | 4.75 | -0.13 | 31.86 | 6.37 | 4/65 | 1329 | 4 | 2018-09-24 |
| P MG | -8.45 | -9.04 | 1.51 | 2.41 | -0.55 | 6.83 | 1.37 | 0/65 | 1335 | 1 | 2017-06-28 |
| P O3 | 31.19 | -6.63 | 17.03 | 6.72 | 0.86 | 55.54 | 11.11 | 15/65 | 1313 | 12 | — |
| D F | 7.78 | -9.80 | 16.79 | 6.80 | 0.41 | 54.77 | 10.95 | 13/65 | 1315 | 11 | — |
| D B | 23.49 | -8.69 | 14.11 | 6.17 | 0.90 | 47.12 | 9.42 | 13/65 | 1315 | 11 | — |
| D M | 20.62 | -14.11 | 18.22 | 7.27 | 0.82 | 56.57 | 11.31 | 16/65 | 1311 | 13 | — |
| D U | 4.65 | -16.37 | 21.95 | 7.68 | 0.30 | 69.00 | 13.80 | 14/65 | 1313 | 12 | — |
| D MG | 29.48 | -10.16 | 13.68 | 6.35 | 1.05 | 46.22 | 9.24 | 17/65 | 1315 | 11 | — |
| D O3 | 31.19 | -6.63 | 17.03 | 6.72 | 0.86 | 55.54 | 11.11 | 15/65 | 1313 | 12 | — |

### Change after disabling the halt

Paths match through each trigger. After columns give changes from that close to the end in NAV units.

| Arm | Decision | NAV then | P after | D after | D−P net | D−P gross | D−P fee |
|---|---|---|---|---|---|---|---|
| F | 2018-09-24 | 91.53 | -0.01 | 16.25 | 16.27 | 23.38 | 7.11 |
| B | 2017-09-27 | 92.84 | -0.23 | 30.65 | 30.88 | 38.69 | 7.81 |
| M | 2016-11-09 | 92.94 | 0.00 | 27.68 | 27.68 | 37.76 | 10.08 |
| U | 2018-09-24 | 94.50 | -0.01 | 10.15 | 10.17 | 17.59 | 7.43 |
| MG | 2017-06-28 | 91.49 | 0.07 | 37.99 | 37.92 | 45.80 | 7.88 |
| O3 | — | — | — | — | 0.00 | 0.00 | 0.00 |

### Actual-fill reconciliation

Starting NAV 100. Gross uses the actual quantities and reference closes. All these books ended flat. Net equals gross less fees and slippage. Error is the largest absolute accounting residual before display rounding.

| Book | Bought | Sold | Gross | Fees | Slip | Net | Max error |
|---|---|---|---|---|---|---|---|
| P F | 963.37 | 958.73 | -4.6382 | 3.8442 | 0.0000 | -8.4824 | 2.8e-26 |
| P B | 407.00 | 401.22 | -5.7776 | 1.6164 | 0.0000 | -7.3940 | 7.4e-26 |
| P M | 311.44 | 305.62 | -5.8232 | 1.2341 | 0.0000 | -7.0573 | 6.1e-27 |
| P U | 1592.63 | 1593.49 | 0.8557 | 6.3722 | 0.0000 | -5.5165 | 3.9e-25 |
| P MG | 345.12 | 338.04 | -7.0808 | 1.3663 | 0.0000 | -8.4471 | 6.4e-26 |
| P O3 | 2756.05 | 2798.35 | 42.2975 | 11.1088 | 0.0000 | 31.1887 | 1.4e-24 |
| D F | 2729.14 | 2747.88 | 18.7374 | 10.9541 | 0.0000 | 7.7833 | 1.5e-24 |
| D B | 2339.76 | 2372.68 | 32.9157 | 9.4249 | 0.0000 | 23.4908 | 6.0e-25 |
| D M | 2812.36 | 2844.30 | 31.9365 | 11.3133 | 0.0000 | 20.6232 | 7.5e-26 |
| D U | 3440.84 | 3459.29 | 18.4503 | 13.8003 | 0.0000 | 4.6500 | 2.1e-24 |
| D MG | 2291.67 | 2330.39 | 38.7196 | 9.2441 | 0.0000 | 29.4755 | 3.8e-24 |
| D O3 | 2756.05 | 2798.35 | 42.2975 | 11.1088 | 0.0000 | 31.1887 | 1.4e-24 |

### Sale counts and pooled net P&L

Each of the four sale columns gives count / NAV. Over is positive shortfall from stop to sale price. Breaches compare realized losses with pooled risk budgets. Later fills are sales after the 09:20 slot. Exit delays count affected holding-days. These columns overlap the net result.

| Book | Stops | Scheduled | Trims | Halt sales | Over n | Over NAV | Breaches | Later fills | Exit delays |
|---|---|---|---|---|---|---|---|---|---|
| P F | 50 / -19.49 | 82 / 9.37 | 36 / 2.07 | 4 / -0.43 | 27 | 3.2375 | 18 | 55 | 15 |
| P B | 23 / -8.45 | 36 / 0.89 | 12 / 0.88 | 8 / -0.71 | 12 | 0.6697 | 8 | 29 | 6 |
| P M | 26 / -10.67 | 23 / 3.28 | 14 / 0.33 | 0 / 0.00 | 13 | 1.3632 | 10 | 30 | 5 |
| P U | 86 / -28.82 | 126 / 18.97 | 77 / 4.77 | 4 / -0.44 | 40 | 4.4413 | 23 | 90 | 15 |
| P MG | 25 / -9.61 | 28 / 1.20 | 11 / 0.82 | 5 / -0.86 | 13 | 0.6161 | 9 | 30 | 5 |
| P O3 | 123 / -29.66 | 253 / 48.57 | 201 / 12.28 | 0 / 0.00 | 46 | 3.8724 | 30 | 126 | 21 |
| D F | 143 / -44.39 | 263 / 40.48 | 180 / 11.70 | 0 / 0.00 | 69 | 5.5685 | 45 | 148 | 20 |
| D B | 113 / -20.21 | 264 / 29.58 | 176 / 14.12 | 0 / 0.00 | 52 | 3.9365 | 30 | 117 | 21 |
| D M | 166 / -32.16 | 328 / 32.57 | 234 / 20.21 | 0 / 0.00 | 81 | 6.1059 | 48 | 168 | 30 |
| D U | 189 / -57.13 | 322 / 47.61 | 236 / 14.17 | 0 / 0.00 | 84 | 6.7466 | 53 | 193 | 30 |
| D MG | 118 / -20.75 | 270 / 32.64 | 178 / 17.59 | 0 / 0.00 | 59 | 4.0777 | 31 | 121 | 21 |
| D O3 | 123 / -29.66 | 253 / 48.57 | 201 / 12.28 | 0 / 0.00 | 46 | 3.8724 | 30 | 126 | 21 |

### Order flow

Slots are names after portfolio overrides. Stale, halted, ordered and invested count cohorts. A rejected top-up may leave a renewed position. Counts cannot be summed as lost trades.

| Book | Slots | No ATR | No print | Limit | Funding | Full | Pending | Forced | Stale | Halted | Ordered | Invested | Buys | Rolls |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P F | 240 | 0 | 20 | 8 | 4 | 0 | 0 | 0 | 0 | 65 | 24 | 22 | 172 | 72 |
| P B | 110 | 0 | 10 | 6 | 0 | 0 | 0 | 0 | 0 | 78 | 11 | 10 | 82 | 27 |
| P M | 100 | 0 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 105 | 10 | 9 | 66 | 32 |
| P U | 420 | 0 | 20 | 15 | 14 | 0 | 0 | 0 | 0 | 73 | 42 | 40 | 294 | 157 |
| P MG | 100 | 0 | 10 | 7 | 0 | 0 | 0 | 0 | 0 | 79 | 10 | 9 | 72 | 25 |
| P O3 | 890 | 12 | 40 | 46 | 13 | 0 | 0 | 1 | 0 | 0 | 88 | 84 | 577 | 414 |
| D F | 890 | 12 | 40 | 58 | 10 | 0 | 0 | 1 | 0 | 0 | 88 | 84 | 589 | 372 |
| D B | 890 | 12 | 40 | 83 | 0 | 0 | 1 | 2 | 0 | 0 | 88 | 84 | 576 | 392 |
| D M | 1150 | 32 | 40 | 99 | 0 | 0 | 1 | 2 | 0 | 0 | 112 | 108 | 742 | 497 |
| D U | 1150 | 32 | 40 | 67 | 20 | 0 | 0 | 1 | 0 | 0 | 112 | 108 | 754 | 490 |
| D MG | 890 | 12 | 40 | 83 | 0 | 0 | 1 | 2 | 0 | 0 | 88 | 84 | 574 | 376 |
| D O3 | 890 | 12 | 40 | 46 | 13 | 0 | 0 | 1 | 0 | 0 | 88 | 84 | 577 | 414 |

### Prior-close exposure and cash

Pairs require an adjacent confirmed book return and supported market. Prior beta sums position weights times rolling leave-one-out slopes through the preceding close, including zero for cash. Cash dates are flat closes. Cash proxy is the sum of prior idle weight times same-day market return. Positive means missed market appreciation, negative means avoided market loss. This is an arithmetic exposure diagnostic outside the NAV identity.

| Book | Cash dates | Pairs | Prior exp % | Beta n | Prior beta | Cash proxy bp | bp/day |
|---|---|---|---|---|---|---|---|
| P F | 1229 | 1311 | 4.64 | 1311 | 0.0486 | 13090.45 | 9.985 |
| P B | 1290 | 1311 | 1.74 | 1311 | 0.0183 | 13126.59 | 10.013 |
| P M | 1296 | 1311 | 1.52 | 1311 | 0.0195 | 12890.39 | 9.832 |
| P U | 1142 | 1311 | 8.74 | 1311 | 0.0891 | 11996.98 | 9.151 |
| P MG | 1293 | 1311 | 1.49 | 1311 | 0.0180 | 13065.88 | 9.966 |
| P O3 | 916 | 1309 | 16.72 | 1309 | 0.1488 | 9179.10 | 7.012 |
| D F | 916 | 1311 | 16.49 | 1311 | 0.1568 | 9463.08 | 7.218 |
| D B | 916 | 1311 | 13.86 | 1311 | 0.1343 | 9730.09 | 7.422 |
| D M | 798 | 1309 | 17.92 | 1309 | 0.2053 | 8908.43 | 6.806 |
| D U | 798 | 1311 | 21.64 | 1311 | 0.2085 | 8444.18 | 6.441 |
| D MG | 916 | 1311 | 13.42 | 1311 | 0.1460 | 9827.83 | 7.496 |
| D O3 | 916 | 1309 | 16.72 | 1309 | 0.1488 | 9179.10 | 7.012 |

### Loss concentration

Percentages divide by total absolute negative NAV changes within each view. Calendar months use month ends. Cohorts group realized net sales by the last assigned signal, including pooled carried basis. Worst month identifies the month of the worst unit, including signal month for cohorts.

| Book | Unit | n | Negative | Loss pool | Worst month | Worst NAV | Worst % | Top 3 % |
|---|---|---|---|---|---|---|---|---|
| P F | Month | 65 | 7 | 16.37 | 2018-09 | -7.90 | 48.22 | 80.10 |
| P F | Cohort | 22 | 13 | 17.74 | 2018-09 | -4.04 | 22.79 | 57.05 |
| P B | Month | 65 | 5 | 7.55 | 2017-06 | -2.40 | 31.72 | 74.13 |
| P B | Cohort | 10 | 9 | 7.73 | 2017-06 | -2.02 | 26.10 | 67.23 |
| P M | Month | 65 | 3 | 7.24 | 2016-11 | -3.29 | 45.38 | 100.00 |
| P M | Cohort | 9 | 6 | 8.66 | 2016-11 | -3.29 | 37.93 | 81.33 |
| P U | Month | 65 | 8 | 17.65 | 2018-09 | -8.15 | 46.19 | 82.34 |
| P U | Cohort | 40 | 21 | 22.59 | 2018-09 | -4.17 | 18.47 | 41.95 |
| P MG | Month | 65 | 4 | 8.75 | 2016-09 | -3.80 | 43.40 | 91.05 |
| P MG | Cohort | 9 | 8 | 8.63 | 2016-09 | -2.48 | 28.70 | 66.32 |
| P O3 | Month | 65 | 13 | 22.96 | 2018-09 | -6.86 | 29.87 | 65.72 |
| P O3 | Cohort | 84 | 34 | 32.31 | 2020-08 | -3.80 | 11.77 | 32.68 |
| D F | Month | 65 | 16 | 31.24 | 2018-09 | -7.90 | 25.29 | 47.03 |
| D F | Cohort | 84 | 38 | 45.52 | 2018-09 | -4.05 | 8.89 | 23.61 |
| D B | Month | 65 | 15 | 30.67 | 2018-09 | -7.20 | 23.49 | 46.34 |
| D B | Cohort | 84 | 40 | 26.88 | 2021-11 | -2.25 | 8.38 | 23.60 |
| D M | Month | 65 | 18 | 36.41 | 2018-09 | -9.59 | 26.35 | 48.47 |
| D M | Cohort | 108 | 51 | 43.59 | 2016-11 | -3.29 | 7.54 | 19.75 |
| D U | Month | 65 | 17 | 34.76 | 2018-09 | -10.82 | 31.13 | 53.54 |
| D U | Cohort | 108 | 51 | 55.45 | 2018-09 | -4.24 | 7.64 | 18.79 |
| D MG | Month | 65 | 15 | 31.41 | 2018-09 | -7.48 | 23.80 | 47.37 |
| D MG | Cohort | 84 | 41 | 28.61 | 2016-09 | -2.48 | 8.66 | 22.62 |
| D O3 | Month | 65 | 13 | 22.96 | 2018-09 | -6.86 | 29.87 | 65.72 |
| D O3 | Cohort | 84 | 34 | 32.31 | 2020-08 | -3.80 | 11.77 | 32.68 |

### Original halt divergence

The trigger close ends its phase. Liquidation follows. An unhalted arm runs to the last date. Dash means empty phase. An unconfirmed boundary gives NA.

| A−B | Phase | Days | ΔNAV A | ΔNAV B | Gap | Exp A % | Exp B % |
|---|---|---|---|---|---|---|---|
| F−B | Through first | 283 | -6.78 | -7.16 | 0.38 | 9.51 | 8.31 |
| F−B | Between | 245 | -1.69 | -0.23 | -1.45 | 15.19 | 0.00 |
| F−B | After both | 810 | -0.01 | 0.00 | -0.01 | 0.00 | 0.00 |
| F−M | Through first | 63 | -1.28 | -7.06 | 5.78 | 27.94 | 31.64 |
| F−M | Between | 465 | -7.19 | 0.00 | -7.19 | 9.97 | 0.00 |
| F−M | After both | 810 | -0.01 | 0.00 | -0.01 | 0.00 | 0.00 |
| F−U | Through first | 528 | -8.47 | -5.50 | -2.97 | 12.13 | 22.39 |
| F−U | Between | 0 | — | — | — | — | — |
| F−U | After both | 810 | -0.01 | -0.01 | 0.00 | 0.00 | 0.00 |
| F−O3 | Through first | 528 | -8.47 | 0.20 | -8.67 | 12.13 | 12.50 |
| F−O3 | Between | 810 | -0.01 | 30.99 | -31.00 | 0.00 | 19.99 |
| F−O3 | After both | 0 | — | — | — | — | — |

### P03 §11C paired daily tests

The dependent variable is the difference in net daily simple returns. The market is the provisional prior-basket daily simple reference. MG is gate-matched raw momentum. M uses the ungated rule. Raw uses both adjacent NAV pairs. Common and alpha also require both controls. Nonzero counts common dates with a nonzero spread. Wealth uses full-period terminal NAV, independent of regression support.

| Spread | Control | Raw n | Raw bp | Fit n | Common bp | Nonzero | Wealth pp | Alpha bp | HAC 95% | Block 95% | Refits |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P F−B | MG | 1329 | -0.037 | 1311 | -0.037 | 109 | -1.09 | -0.304 | [-1.637, 1.029] | [-1.762, 0.828] | 1996 |
| P F−M | M | 1329 | 0.032 | 1311 | 0.033 | 122 | -1.43 | -0.469 | [-1.880, 0.942] | [-2.007, 0.797] | 1950 |
| P F−U | M | 1329 | -0.258 | 1311 | -0.262 | 148 | -2.97 | -0.232 | [-1.103, 0.639] | [-1.127, 0.662] | 1950 |
| P F−O3 | MG | 1313 | -2.808 | 1309 | -2.816 | 414 | -39.67 | -1.838 | [-3.781, 0.106] | [-3.587, 0.124] | 1996 |
| D F−B | MG | 1315 | -1.096 | 1311 | -1.099 | 416 | -15.71 | -1.034 | [-2.987, 0.919] | [-3.071, 0.804] | 2000 |
| D F−M | M | 1311 | -1.255 | 1309 | -1.257 | 530 | -12.84 | -0.649 | [-2.501, 1.203] | [-2.560, 1.087] | 2000 |
| D F−U | M | 1313 | 0.198 | 1309 | 0.160 | 321 | 3.13 | 0.683 | [-0.557, 1.923] | [-0.507, 1.941] | 2000 |
| D F−O3 | MG | 1313 | -1.275 | 1309 | -1.279 | 414 | -23.41 | -1.287 | [-2.457, -0.117] | [-2.530, -0.204] | 2000 |

### Control diagnostics

Control moments are on each fit sample. Moving n counts nonzero momentum-control dates. Corr measures control collinearity. SE columns are intercept standard errors in bp from full Bartlett sandwich covariances with actual live-step lags. Rank failures omit the corresponding row.

| Spread | Market bp | SD | Control bp | SD | Moving n | Corr | Market slope | Momentum slope | SE5 | SE20 | SE40 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P F−B | 9.850 | 120.991 | -0.533 | 15.333 | 47 | 0.1309 | 0.0168 | -0.1903 | 0.628 | 0.680 | 0.688 |
| P F−M | 9.850 | 120.991 | -0.543 | 17.112 | 45 | 0.1297 | 0.0231 | -0.5049 | 0.674 | 0.720 | 0.723 |
| P F−U | 9.850 | 120.991 | -0.543 | 17.112 | 45 | 0.1297 | -0.0191 | -0.2921 | 0.523 | 0.444 | 0.389 |
| P F−O3 | 9.774 | 121.016 | -0.534 | 15.345 | 47 | 0.1309 | -0.0931 | 0.1287 | 1.084 | 0.992 | 1.012 |
| D F−B | 9.850 | 120.991 | 2.656 | 40.042 | 416 | 0.3319 | 0.0384 | -0.1670 | 0.959 | 0.996 | 1.007 |
| D F−M | 9.959 | 120.914 | 2.367 | 45.805 | 530 | 0.3924 | 0.0468 | -0.4541 | 1.016 | 0.945 | 0.929 |
| D F−U | 9.959 | 120.914 | 2.367 | 45.805 | 530 | 0.3924 | -0.0127 | -0.1672 | 0.649 | 0.633 | 0.601 |
| D F−O3 | 9.774 | 121.016 | 2.616 | 40.043 | 414 | 0.3310 | 0.0056 | -0.0176 | 0.631 | 0.597 | 0.582 |

### Both invested at preceding close

Scaled reduces each realized return by the ratio of the smaller prior exposure to its own. Consequent intraday sales, purchases and gaps still differ. This does not alter any ledger.

| Spread | n | Mean bp | HAC 95% | Scaled bp | HAC 95% |
|---|---|---|---|---|---|
| P F−B | 46 | 7.718 | [-5.264, 20.700] | 6.346 | [-1.808, 14.501] |
| P F−M | 30 | 17.661 | [1.566, 33.756] | 15.511 | [5.764, 25.258] |
| P F−U | 101 | 0.159 | [-0.183, 0.500] | 0.191 | [-0.191, 0.573] |
| P F−O3 | 101 | -7.226 | [-13.910, -0.543] | -4.408 | [-10.693, 1.877] |
| D F−B | 400 | -3.242 | [-9.946, 3.463] | -3.776 | [-9.380, 1.828] |
| D F−M | 400 | -4.892 | [-10.806, 1.021] | -5.315 | [-10.528, -0.103] |
| D F−U | 400 | 0.461 | [-0.116, 1.037] | 0.469 | [-0.110, 1.048] |
| D F−O3 | 398 | -4.523 | [-7.805, -1.242] | -4.167 | [-7.252, -1.082] |

## 58/60

### Portfolio outcomes

P retains the halt. D disables only the permanent halt. DD uses confirmed closing peaks. Exp is mean confirmed invested share. Vol and Sharpe use adjacent daily observations, annualized at 252. Hit counts months ≥1% over measurable months, including cash.

| Book | Net % | DD % | Exp % | Vol % | Sharpe | Traded × | Fee | Hit | Pairs | Gaps | Halt |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P F | -8.69 | -8.88 | 2.39 | 2.75 | -0.47 | 10.19 | 2.04 | 0/65 | 1335 | 1 | 2017-09-25 |
| P B | -6.94 | -8.93 | 1.76 | 2.53 | -0.43 | 8.21 | 1.64 | 0/65 | 1335 | 1 | 2017-09-13 |
| P M | -5.44 | -9.96 | 1.69 | 2.75 | -0.37 | 6.43 | 1.29 | 1/65 | 1337 | 0 | 2016-11-09 |
| P U | -5.96 | -8.82 | 7.20 | 4.23 | -0.16 | 24.54 | 4.91 | 1/65 | 1335 | 1 | 2017-09-25 |
| P MG | -8.45 | -9.04 | 1.51 | 2.41 | -0.55 | 6.83 | 1.37 | 0/65 | 1335 | 1 | 2017-06-28 |
| P O3 | -7.79 | -9.15 | 2.41 | 2.71 | -0.51 | 10.23 | 2.05 | 1/65 | 1335 | 1 | 2017-09-22 |
| D F | 2.48 | -13.12 | 20.92 | 7.64 | 0.25 | 65.38 | 13.08 | 15/65 | 1315 | 11 | — |
| D B | 17.87 | -10.64 | 17.70 | 7.13 | 0.63 | 60.83 | 12.17 | 13/63 | 1313 | 12 | — |
| D M | 7.64 | -21.56 | 22.87 | 8.16 | 0.49 | 68.86 | 13.77 | 16/65 | 1311 | 13 | — |
| D U | -3.91 | -20.90 | 27.31 | 8.56 | 0.08 | 79.91 | 15.98 | 15/65 | 1313 | 12 | — |
| D MG | 19.22 | -12.22 | 17.24 | 7.21 | 0.73 | 58.23 | 11.65 | 16/65 | 1315 | 11 | — |
| D O3 | 20.61 | -9.98 | 21.25 | 7.56 | 0.57 | 67.69 | 13.54 | 17/65 | 1313 | 12 | — |

### Change after disabling the halt

Paths match through each trigger. After columns give changes from that close to the end in NAV units.

| Arm | Decision | NAV then | P after | D after | D−P net | D−P gross | D−P fee |
|---|---|---|---|---|---|---|---|
| F | 2017-09-25 | 91.45 | -0.14 | 11.03 | 11.17 | 22.21 | 11.04 |
| B | 2017-09-13 | 92.60 | 0.46 | 25.28 | 24.82 | 35.34 | 10.52 |
| M | 2016-11-09 | 94.56 | 0.00 | 13.08 | 13.08 | 25.56 | 12.49 |
| U | 2017-09-25 | 94.19 | -0.15 | 1.90 | 2.05 | 13.12 | 11.07 |
| MG | 2017-06-28 | 91.49 | 0.07 | 27.74 | 27.67 | 37.95 | 10.28 |
| O3 | 2017-09-22 | 92.85 | -0.64 | 27.76 | 28.41 | 39.90 | 11.49 |

### Actual-fill reconciliation

Starting NAV 100. Gross uses the actual quantities and reference closes. All these books ended flat. Net equals gross less fees and slippage. Error is the largest absolute accounting residual before display rounding.

| Book | Bought | Sold | Gross | Fees | Slip | Net | Max error |
|---|---|---|---|---|---|---|---|
| P F | 512.62 | 505.97 | -6.6536 | 2.0372 | 0.0000 | -8.6907 | 9.5e-26 |
| P B | 412.94 | 407.64 | -5.3019 | 1.6412 | 0.0000 | -6.9430 | 2.8e-26 |
| P M | 323.48 | 319.33 | -4.1546 | 1.2856 | 0.0000 | -5.4402 | 2.0e-25 |
| P U | 1227.29 | 1226.24 | -1.0503 | 4.9071 | 0.0000 | -5.9574 | 2.3e-25 |
| P MG | 345.12 | 338.04 | -7.0808 | 1.3663 | 0.0000 | -8.4471 | 6.4e-26 |
| P O3 | 514.42 | 508.67 | -5.7460 | 2.0462 | 0.0000 | -7.7922 | 7.6e-26 |
| D F | 3260.97 | 3276.53 | 15.5577 | 13.0750 | 0.0000 | 2.4827 | 2.5e-24 |
| D B | 3026.50 | 3056.54 | 30.0394 | 12.1661 | 0.0000 | 17.8733 | 1.3e-25 |
| D M | 3432.06 | 3453.47 | 21.4089 | 13.7711 | 0.0000 | 7.6378 | 4.8e-25 |
| D U | 3989.23 | 4001.30 | 12.0705 | 15.9811 | 0.0000 | -3.9106 | 3.2e-24 |
| D MG | 2896.29 | 2927.16 | 30.8692 | 11.6469 | 0.0000 | 19.2223 | 4.5e-24 |
| D O3 | 3367.67 | 3401.83 | 34.1521 | 13.5390 | 0.0000 | 20.6131 | 5.6e-24 |

### Sale counts and pooled net P&L

Each of the four sale columns gives count / NAV. Over is positive shortfall from stop to sale price. Breaches compare realized losses with pooled risk budgets. Later fills are sales after the 09:20 slot. Exit delays count affected holding-days. These columns overlap the net result.

| Book | Stops | Scheduled | Trims | Halt sales | Over n | Over NAV | Breaches | Later fills | Exit delays |
|---|---|---|---|---|---|---|---|---|---|
| P F | 30 / -9.98 | 34 / 1.50 | 18 / 1.55 | 8 / -1.76 | 17 | 1.1797 | 9 | 35 | 5 |
| P B | 23 / -8.47 | 36 / 0.89 | 12 / 0.88 | 7 / -0.25 | 12 | 0.6805 | 8 | 29 | 6 |
| P M | 26 / -10.53 | 24 / 4.66 | 17 / 0.42 | 0 / 0.00 | 13 | 1.3870 | 10 | 30 | 5 |
| P U | 69 / -19.33 | 86 / 10.70 | 70 / 4.48 | 8 / -1.81 | 31 | 2.3435 | 16 | 73 | 5 |
| P MG | 25 / -9.61 | 28 / 1.20 | 11 / 0.82 | 5 / -0.86 | 13 | 0.6161 | 9 | 30 | 5 |
| P O3 | 28 / -9.95 | 37 / 2.99 | 18 / 1.18 | 6 / -2.00 | 11 | 0.3925 | 8 | 33 | 5 |
| D F | 184 / -57.31 | 310 / 47.71 | 216 / 12.08 | 0 / 0.00 | 95 | 7.1630 | 65 | 189 | 20 |
| D B | 149 / -34.41 | 323 / 34.46 | 214 / 17.83 | 0 / 0.00 | 73 | 5.3581 | 49 | 152 | 21 |
| D M | 204 / -45.99 | 390 / 31.58 | 285 / 22.05 | 0 / 0.00 | 100 | 7.1562 | 66 | 205 | 31 |
| D U | 240 / -71.95 | 368 / 53.37 | 299 / 14.67 | 0 / 0.00 | 115 | 8.3874 | 80 | 244 | 30 |
| D MG | 150 / -33.82 | 329 / 33.74 | 211 / 19.30 | 0 / 0.00 | 74 | 5.0793 | 46 | 152 | 21 |
| D O3 | 160 / -42.66 | 303 / 50.26 | 237 / 13.01 | 0 / 0.00 | 71 | 5.4250 | 48 | 163 | 20 |

### Order flow

Slots are names after portfolio overrides. Stale, halted, ordered and invested count cohorts. A rejected top-up may leave a renewed position. Counts cannot be summed as lost trades.

| Book | Slots | No ATR | No print | Limit | Funding | Full | Pending | Forced | Stale | Halted | Ordered | Invested | Buys | Rolls |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P F | 130 | 0 | 10 | 9 | 1 | 0 | 0 | 1 | 0 | 95 | 13 | 12 | 91 | 38 |
| P B | 110 | 0 | 10 | 7 | 0 | 0 | 0 | 0 | 0 | 97 | 11 | 10 | 81 | 27 |
| P M | 110 | 0 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 128 | 11 | 10 | 73 | 41 |
| P U | 340 | 0 | 10 | 16 | 12 | 0 | 0 | 1 | 0 | 105 | 34 | 33 | 231 | 141 |
| P MG | 100 | 0 | 10 | 7 | 0 | 0 | 0 | 0 | 0 | 98 | 10 | 9 | 72 | 25 |
| P O3 | 120 | 0 | 10 | 5 | 2 | 0 | 0 | 0 | 0 | 96 | 12 | 11 | 85 | 33 |
| D F | 1080 | 12 | 40 | 73 | 13 | 0 | 0 | 2 | 0 | 0 | 107 | 103 | 724 | 461 |
| D B | 1080 | 12 | 40 | 98 | 1 | 0 | 1 | 3 | 0 | 0 | 107 | 103 | 711 | 479 |
| D M | 1390 | 32 | 40 | 116 | 3 | 0 | 1 | 3 | 0 | 0 | 136 | 132 | 910 | 621 |
| D U | 1390 | 32 | 40 | 82 | 25 | 0 | 0 | 2 | 0 | 0 | 136 | 132 | 910 | 618 |
| D MG | 1080 | 12 | 40 | 100 | 3 | 0 | 1 | 3 | 0 | 0 | 107 | 103 | 710 | 459 |
| D O3 | 1080 | 12 | 40 | 61 | 17 | 0 | 0 | 2 | 0 | 0 | 107 | 103 | 711 | 502 |

### Prior-close exposure and cash

Pairs require an adjacent confirmed book return and supported market. Prior beta sums position weights times rolling leave-one-out slopes through the preceding close, including zero for cash. Cash dates are flat closes. Cash proxy is the sum of prior idle weight times same-day market return. Positive means missed market appreciation, negative means avoided market loss. This is an arithmetic exposure diagnostic outside the NAV identity.

| Book | Cash dates | Pairs | Prior exp % | Beta n | Prior beta | Cash proxy bp | bp/day |
|---|---|---|---|---|---|---|---|
| P F | 1282 | 1311 | 2.39 | 1311 | 0.0264 | 13170.03 | 10.046 |
| P B | 1290 | 1311 | 1.75 | 1311 | 0.0186 | 13049.92 | 9.954 |
| P M | 1291 | 1311 | 1.72 | 1311 | 0.0225 | 12809.73 | 9.771 |
| P U | 1180 | 1311 | 7.30 | 1311 | 0.0758 | 11968.20 | 9.129 |
| P MG | 1293 | 1311 | 1.49 | 1311 | 0.0180 | 13065.88 | 9.966 |
| P O3 | 1283 | 1311 | 2.43 | 1311 | 0.0252 | 13222.39 | 10.086 |
| D F | 821 | 1311 | 20.67 | 1311 | 0.1992 | 10369.81 | 7.910 |
| D B | 821 | 1309 | 17.46 | 1309 | 0.1738 | 10070.28 | 7.693 |
| D M | 678 | 1309 | 22.62 | 1309 | 0.2591 | 9587.93 | 7.325 |
| D U | 678 | 1311 | 27.07 | 1311 | 0.2630 | 9387.01 | 7.160 |
| D MG | 821 | 1311 | 17.01 | 1311 | 0.1873 | 10478.55 | 7.993 |
| D O3 | 821 | 1309 | 21.00 | 1309 | 0.1903 | 10097.81 | 7.714 |

### Loss concentration

Percentages divide by total absolute negative NAV changes within each view. Calendar months use month ends. Cohorts group realized net sales by the last assigned signal, including pooled carried basis. Worst month identifies the month of the worst unit, including signal month for cohorts.

| Book | Unit | n | Negative | Loss pool | Worst month | Worst NAV | Worst % | Top 3 % |
|---|---|---|---|---|---|---|---|---|
| P F | Month | 65 | 5 | 9.63 | 2017-09 | -4.15 | 43.11 | 97.33 |
| P F | Cohort | 12 | 8 | 11.40 | 2017-06 | -3.26 | 28.59 | 72.28 |
| P B | Month | 65 | 5 | 7.10 | 2017-06 | -2.40 | 33.73 | 78.16 |
| P B | Cohort | 10 | 9 | 7.28 | 2017-06 | -2.02 | 27.72 | 68.56 |
| P M | Month | 65 | 3 | 7.37 | 2016-11 | -3.34 | 45.38 | 100.00 |
| P M | Cohort | 10 | 6 | 9.05 | 2016-11 | -3.34 | 36.93 | 79.18 |
| P U | Month | 65 | 5 | 10.13 | 2016-11 | -4.49 | 44.36 | 94.90 |
| P U | Cohort | 33 | 18 | 17.30 | 2016-11 | -2.87 | 16.56 | 44.11 |
| P MG | Month | 65 | 4 | 8.75 | 2016-09 | -3.80 | 43.40 | 91.05 |
| P MG | Cohort | 9 | 8 | 8.63 | 2016-09 | -2.48 | 28.70 | 66.32 |
| P O3 | Month | 65 | 5 | 8.89 | 2017-09 | -3.65 | 40.98 | 91.47 |
| P O3 | Cohort | 11 | 8 | 10.39 | 2017-09 | -3.23 | 31.05 | 77.11 |
| D F | Month | 65 | 19 | 43.84 | 2018-09 | -8.04 | 18.34 | 42.89 |
| D F | Cohort | 103 | 48 | 59.21 | 2020-03 | -5.46 | 9.22 | 21.67 |
| D B | Month | 63 | 19 | 48.56 | 2018-09 | -7.87 | 16.20 | 38.84 |
| D B | Cohort | 103 | 56 | 46.87 | 2020-03 | -5.37 | 11.46 | 20.32 |
| D M | Month | 65 | 24 | 52.69 | 2018-09 | -10.29 | 19.52 | 37.83 |
| D M | Cohort | 132 | 70 | 67.21 | 2020-03 | -4.64 | 6.90 | 16.32 |
| D U | Month | 65 | 20 | 48.68 | 2018-09 | -10.99 | 22.57 | 44.05 |
| D U | Cohort | 132 | 65 | 72.49 | 2020-03 | -5.12 | 7.06 | 16.97 |
| D MG | Month | 65 | 19 | 45.68 | 2018-09 | -8.03 | 17.58 | 40.84 |
| D MG | Cohort | 103 | 56 | 47.52 | 2020-03 | -5.14 | 10.81 | 20.94 |
| D O3 | Month | 65 | 14 | 40.39 | 2021-01 | -8.21 | 20.32 | 52.94 |
| D O3 | Cohort | 103 | 45 | 49.63 | 2020-03 | -6.26 | 12.62 | 25.94 |

### Original halt divergence

The trigger close ends its phase. Liquidation follows. An unhalted arm runs to the last date. Dash means empty phase. An unconfirmed boundary gives NA.

| A−B | Phase | Days | ΔNAV A | ΔNAV B | Gap | Exp A % | Exp B % |
|---|---|---|---|---|---|---|---|
| F−B | Through first | 273 | -5.17 | -7.40 | 2.23 | 9.95 | 8.67 |
| F−B | Between | 8 | -3.38 | 0.46 | -3.84 | 61.02 | 0.00 |
| F−B | After both | 1057 | -0.14 | 0.00 | -0.14 | 0.00 | 0.00 |
| F−M | Through first | 63 | -1.28 | -5.44 | 4.16 | 27.94 | 35.88 |
| F−M | Between | 218 | -7.27 | 0.00 | -7.27 | 6.60 | 0.00 |
| F−M | After both | 1057 | -0.14 | 0.00 | -0.14 | 0.00 | 0.00 |
| F−U | Through first | 281 | -8.55 | -5.81 | -2.74 | 11.40 | 34.39 |
| F−U | Between | 0 | — | — | — | — | — |
| F−U | After both | 1057 | -0.14 | -0.15 | 0.00 | 0.00 | 0.00 |
| F−O3 | Through first | 280 | -7.04 | -7.15 | 0.11 | 11.25 | 11.55 |
| F−O3 | Between | 1 | -1.51 | -0.64 | -0.86 | 55.24 | 0.00 |
| F−O3 | After both | 1057 | -0.14 | 0.00 | -0.14 | 0.00 | 0.00 |

### P03 §11C paired daily tests

The dependent variable is the difference in net daily simple returns. The market is the provisional prior-basket daily simple reference. MG is gate-matched raw momentum. M uses the ungated rule. Raw uses both adjacent NAV pairs. Common and alpha also require both controls. Nonzero counts common dates with a nonzero spread. Wealth uses full-period terminal NAV, independent of regression support.

| Spread | Control | Raw n | Raw bp | Fit n | Common bp | Nonzero | Wealth pp | Alpha bp | HAC 95% | Block 95% | Refits |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P F−B | MG | 1335 | -0.084 | 1311 | -0.086 | 59 | -1.75 | -0.248 | [-1.091, 0.595] | [-1.194, 0.506] | 1996 |
| P F−M | M | 1335 | -0.110 | 1311 | -0.112 | 77 | -3.25 | -0.439 | [-1.488, 0.610] | [-1.541, 0.636] | 1950 |
| P F−U | M | 1335 | -0.241 | 1311 | -0.246 | 137 | -2.73 | -0.176 | [-1.075, 0.724] | [-1.017, 0.811] | 1950 |
| P F−O3 | MG | 1335 | 0.034 | 1311 | 0.035 | 59 | -0.90 | 0.066 | [-0.257, 0.389] | [-0.229, 0.424] | 1996 |
| D F−B | MG | 1313 | -1.144 | 1309 | -1.148 | 512 | -15.39 | -1.221 | [-3.649, 1.208] | [-3.728, 1.208] | 2000 |
| D F−M | M | 1311 | -0.834 | 1309 | -0.835 | 651 | -5.16 | -0.753 | [-2.908, 1.401] | [-2.916, 1.359] | 2000 |
| D F−U | M | 1313 | 0.460 | 1309 | 0.423 | 398 | 6.39 | 0.805 | [-0.486, 2.097] | [-0.341, 2.210] | 2000 |
| D F−O3 | MG | 1313 | -1.043 | 1309 | -1.046 | 512 | -18.13 | -1.071 | [-2.375, 0.232] | [-2.461, 0.109] | 2000 |

### Control diagnostics

Control moments are on each fit sample. Moving n counts nonzero momentum-control dates. Corr measures control collinearity. SE columns are intercept standard errors in bp from full Bartlett sandwich covariances with actual live-step lags. Rank failures omit the corresponding row.

| Spread | Market bp | SD | Control bp | SD | Moving n | Corr | Market slope | Momentum slope | SE5 | SE20 | SE40 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P F−B | 9.850 | 120.991 | -0.533 | 15.333 | 47 | 0.1309 | 0.0067 | -0.1800 | 0.456 | 0.430 | 0.372 |
| P F−M | 9.850 | 120.991 | -0.411 | 17.508 | 50 | 0.1317 | 0.0116 | -0.5172 | 0.510 | 0.535 | 0.503 |
| P F−U | 9.850 | 120.991 | -0.411 | 17.508 | 50 | 0.1317 | -0.0205 | -0.3215 | 0.538 | 0.459 | 0.396 |
| P F−O3 | 9.850 | 120.991 | -0.533 | 15.333 | 47 | 0.1309 | -0.0010 | 0.0401 | 0.162 | 0.165 | 0.165 |
| D F−B | 9.498 | 120.693 | 2.059 | 45.520 | 512 | 0.4036 | 0.0519 | -0.2036 | 1.126 | 1.239 | 1.289 |
| D F−M | 9.959 | 120.914 | 1.584 | 51.473 | 651 | 0.4624 | 0.0667 | -0.4705 | 1.157 | 1.099 | 1.077 |
| D F−U | 9.959 | 120.914 | 1.584 | 51.473 | 651 | 0.4624 | -0.0137 | -0.1555 | 0.680 | 0.659 | 0.641 |
| D F−O3 | 9.774 | 121.016 | 2.066 | 45.510 | 512 | 0.4034 | 0.0087 | -0.0289 | 0.686 | 0.665 | 0.638 |

### Both invested at preceding close

Scaled reduces each realized return by the ratio of the smaller prior exposure to its own. Consequent intraday sales, purchases and gaps still differ. This does not alter any ledger.

| Spread | n | Mean bp | HAC 95% | Scaled bp | HAC 95% |
|---|---|---|---|---|---|
| P F−B | 46 | 6.400 | [-7.240, 20.040] | 5.327 | [-3.046, 13.700] |
| P F−M | 30 | 17.661 | [1.566, 33.756] | 15.511 | [5.764, 25.258] |
| P F−U | 54 | 0.297 | [-0.334, 0.927] | 0.357 | [-0.346, 1.060] |
| P F−O3 | 53 | 1.122 | [-3.778, 6.022] | 2.187 | [-2.782, 7.155] |
| D F−B | 493 | -2.926 | [-9.786, 3.934] | -3.013 | [-8.987, 2.961] |
| D F−M | 495 | -3.734 | [-9.655, 2.187] | -3.881 | [-9.136, 1.375] |
| D F−U | 495 | 0.525 | [0.013, 1.037] | 0.532 | [0.019, 1.046] |
| D F−O3 | 493 | -2.878 | [-6.079, 0.324] | -2.711 | [-5.772, 0.349] |
