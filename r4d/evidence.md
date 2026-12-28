# R4D · Diagnostic tables

[Protocol](PROTOCOL.md) · [Report](../Fortitude-R4D.md) · [Checks](README.md)

R4C development comparison, 09:20 IST, 20 bp per side, no added slippage. Strict means 60/60. Sensitivity means 58/60. The gate is the original simple rule. One of 267 scheduled signals crossed the boundary. The other 266 slots include missing panels. All differences are strict minus sensitivity unless labelled WG minus W0.

### Scheduled panels and simple gate

Phase uses formation close relative to the 58/60 halt. Slots and neither repeat for each panel group. Extra means only 58/60 has at least 60 eligible names. An admit after a halt is an opportunity only.

| Phase | Slots | Neither | Panel | Dates | Missing current | Short history | Veto | Admit |
|---|---|---|---|---|---|---|---|---|
| Through | 56 | 1 | Common | 31 | 2 | 15 | 3 | 11 |
| Through | 56 | 1 | Extra | 24 | 19 | 3 | 0 | 2 |
| After | 210 | 3 | Common | 86 | 0 | 0 | 8 | 78 |
| After | 210 | 3 | Extra | 121 | 102 | 0 | 2 | 17 |
| All | 266 | 4 | Common | 117 | 2 | 15 | 11 | 89 |
| All | 266 | 4 | Extra | 145 | 121 | 3 | 2 | 19 |

### Membership and WG decisions on common dates

Same order, order only and different sets partition dates. The last two columns split 58/60 additions to the strict selections by whether the added name passed 60/60.

| Phase | Stage | n | Same mask | Same shortlist | Same order | Order only | Different sets | Added slots | Newly eligible | Already eligible |
|---|---|---|---|---|---|---|---|---|---|---|
| Through | Panel | 31 | 31 | 31 | 31 | 0 | 0 | 0 | 0 | 0 |
| Through | Admit | 11 | 11 | 11 | 11 | 0 | 0 | 0 | 0 | 0 |
| After | Panel | 86 | 47 | 55 | 70 | 6 | 10 | 10 | 8 | 2 |
| After | Admit | 78 | 41 | 49 | 63 | 5 | 10 | 10 | 8 | 2 |
| All | Panel | 117 | 78 | 86 | 101 | 6 | 10 | 10 | 8 | 2 |
| All | Admit | 89 | 52 | 60 | 74 | 5 | 10 | 10 | 8 | 2 |

### Eligibility and histories of the 58/60 selections

Mean counts use the unranked four-score intersection before the 60-name minimum. The last three columns count selected name-date slots by daily history.

| Phase | Panel | Stage | n | Mean count 60 | Mean count 58 | Full pairs | 59 pairs | 58 pairs |
|---|---|---|---|---|---|---|---|---|
| Through | Common | Panel | 31 | 217.3 | 217.3 | 310 | 0 | 0 |
| Through | Common | Admit | 11 | 216.7 | 216.7 | 110 | 0 | 0 |
| Through | Extra | Panel | 24 | 0.0 | 216.4 | 0 | 10 | 230 |
| Through | Extra | Admit | 2 | 0.0 | 240.0 | 0 | 0 | 20 |
| After | Common | Panel | 86 | 301.8 | 302.3 | 852 | 0 | 8 |
| After | Common | Admit | 78 | 305.1 | 305.6 | 772 | 0 | 8 |
| After | Extra | Panel | 121 | 0.0 | 289.8 | 0 | 0 | 1210 |
| After | Extra | Admit | 17 | 0.0 | 295.9 | 0 | 0 | 170 |
| All | Common | Panel | 117 | 279.4 | 279.8 | 1162 | 0 | 8 |
| All | Common | Admit | 89 | 294.1 | 294.6 | 882 | 0 | 8 |
| All | Extra | Panel | 145 | 0.0 | 277.7 | 0 | 10 | 1440 |
| All | Extra | Admit | 19 | 0.0 | 290.0 | 0 | 0 | 190 |

### Difference in pooled means

Subtract sensitivity from strict. Last three effects sum to the total before rounding. Strict mix is its overall minus paired mean. Sens mix is its paired minus overall mean.

| Measure | Strict n | Sens n | Paired n | Strict | Sens | Total gap | Paired gap | Strict mix | Sens mix |
|---|---|---|---|---|---|---|---|---|---|
| Gross | 82 | 101 | 82 | 105.94 | 87.93 | 18.01 | -4.31 | 0.00 | 22.32 |
| Limit | 82 | 101 | 82 | 102.37 | 82.24 | 20.14 | -0.04 | 0.00 | 20.18 |
| Net | 82 | 101 | 82 | 65.84 | 45.82 | 20.02 | -0.19 | 0.00 | 20.21 |
| Open lift | 110 | 255 | 110 | 18.54 | 6.03 | 12.51 | -3.13 | 0.00 | 15.64 |
| Net lift | 82 | 101 | 82 | 25.61 | 17.55 | 8.06 | 0.29 | 0.00 | 7.77 |

### Stock choices on common and additional dates

All figures in bp per ten slots. Gross, Limit and Net are WG endpoints. Open lift is pre-gate WG minus W0 using changed opening labels. Net lift uses complete admitted R4C endpoints. Pair before subsetting common panels. Mask and pick partitions overlap.

| Measure | Group | Dates | Strict | Sens | Difference |
|---|---|---|---|---|---|
| Gross | Common | 82 | 105.94 | 110.25 | -4.31 |
| Gross | Same mask | 45 | 90.05 | 90.05 | 0.00 |
| Gross | Wider mask | 37 | 125.26 | 134.80 | -9.54 |
| Gross | Same WG set | 72 | 110.80 | 110.80 | 0.00 |
| Gross | Changed WG set | 10 | 70.91 | 106.22 | -35.31 |
| Gross | Extra | 19 | NA | -8.39 | NA |
| Limit | Common | 82 | 102.37 | 102.41 | -0.04 |
| Limit | Same mask | 45 | 93.89 | 93.89 | 0.00 |
| Limit | Wider mask | 37 | 112.70 | 112.79 | -0.09 |
| Limit | Same WG set | 72 | 107.41 | 107.41 | 0.00 |
| Limit | Changed WG set | 10 | 66.09 | 66.42 | -0.33 |
| Limit | Extra | 19 | NA | -4.84 | NA |
| Net | Common | 82 | 65.84 | 66.03 | -0.19 |
| Net | Same mask | 45 | 55.81 | 55.81 | 0.00 |
| Net | Wider mask | 37 | 78.05 | 78.46 | -0.41 |
| Net | Same WG set | 72 | 70.45 | 70.45 | 0.00 |
| Net | Changed WG set | 10 | 32.69 | 34.22 | -1.53 |
| Net | Extra | 19 | NA | -41.38 | NA |
| Open lift | Common | 110 | 18.54 | 21.67 | -3.13 |
| Open lift | Same mask | 72 | 23.90 | 23.90 | 0.00 |
| Open lift | Wider mask | 38 | 8.39 | 17.45 | -9.05 |
| Open lift | Same WG set | 100 | 22.76 | 25.25 | -2.49 |
| Open lift | Changed WG set | 10 | -23.66 | -14.15 | -9.51 |
| Open lift | Extra | 145 | NA | -5.83 | NA |
| Net lift | Common | 82 | 25.61 | 25.32 | 0.29 |
| Net lift | Same mask | 45 | 32.34 | 32.34 | 0.00 |
| Net lift | Wider mask | 37 | 17.43 | 16.78 | 0.65 |
| Net lift | Same WG set | 72 | 26.85 | 27.09 | -0.23 |
| Net lift | Changed WG set | 10 | 16.67 | 12.58 | 4.09 |
| Net lift | Extra | 19 | NA | -15.97 | NA |

### WG admitted net endpoints by formation phase

Some five-session outcomes finish after the phase boundary. These are separate from realized P&L.

| Panel | Phase | n | Strict bp | Sens bp |
|---|---|---|---|---|
| Common | Through | 9 | -5.30 | -5.30 |
| Common | After | 73 | 74.61 | 74.82 |
| Extra | Through | 2 | NA | -184.77 |
| Extra | After | 17 | NA | -24.51 |

The largest absolute additional WG endpoint was formed after the 58/60 halt.

### Choice uncertainty and influence

Dates retain their 266 original slots. Four-lag HAC, paired four-cohort moving blocks, 2,000 replicates, seed 17. Under 20 observations report descriptive values only. Extreme is the signed largest absolute value. Year checks omit each represented signal year.

| Measure | Group | Policy | n | Mean | Median | Positive | HAC 95% | Block 95% | Extreme | Ex extreme | Ex year min | Ex year max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Net | Common | 60 minus 58 | 82 | -0.19 | 0.00 | 4 | [-6.65, 6.27] | [-6.66, 6.51] | 161.34 | -2.18 | -3.32 | 2.67 |
| Net | Extra | 58 | 19 | -41.38 | 61.58 | 11 | NA | NA | -1306.03 | 28.88 | -87.18 | 28.88 |
| Open lift | Common | 60 | 110 | 18.54 | 23.82 | 63 | [-4.53, 41.61] | [-3.90, 40.94] | 376.08 | 15.26 | 9.05 | 28.43 |
| Open lift | Common | 58 | 110 | 21.67 | 19.97 | 62 | [-0.78, 44.12] | [-0.05, 44.06] | 376.08 | 18.42 | 12.75 | 29.89 |
| Open lift | Same mask | 60 | 72 | 23.90 | 23.82 | 42 | [-6.91, 54.71] | [-6.77, 55.73] | 376.08 | 18.94 | 9.50 | 33.73 |
| Open lift | Same mask | 58 | 72 | 23.90 | 23.82 | 42 | [-6.91, 54.71] | [-6.77, 55.73] | 376.08 | 18.94 | 9.50 | 33.73 |
| Open lift | Wider mask | 60 | 38 | 8.39 | 26.03 | 21 | [-23.34, 40.13] | [-29.62, 46.03] | -344.63 | 17.93 | -20.97 | 25.52 |
| Open lift | Wider mask | 58 | 38 | 17.45 | 17.25 | 20 | [-11.87, 46.77] | [-16.62, 53.50] | -344.63 | 27.23 | -5.97 | 31.10 |
| Open lift | Extra | 58 | 145 | -5.83 | -21.67 | 62 | [-25.97, 14.31] | [-25.44, 15.13] | 474.43 | -9.17 | -13.17 | 0.70 |
| Net lift | Common | 60 | 82 | 25.61 | 6.22 | 48 | [-0.32, 51.54] | [0.01, 52.14] | 390.79 | 21.10 | 16.99 | 35.44 |
| Net lift | Common | 58 | 82 | 25.32 | 10.66 | 47 | [-1.43, 52.06] | [-1.05, 52.39] | 390.79 | 20.81 | 16.64 | 34.52 |
| Net lift | Same mask | 60 | 45 | 32.34 | 5.07 | 27 | [-8.71, 73.39] | [-7.95, 75.29] | 390.79 | 24.19 | 16.48 | 40.88 |
| Net lift | Same mask | 58 | 45 | 32.34 | 5.07 | 27 | [-8.71, 73.39] | [-7.95, 75.29] | 390.79 | 24.19 | 16.48 | 40.88 |
| Net lift | Wider mask | 60 | 37 | 17.43 | 17.73 | 21 | [-8.94, 43.80] | [-14.96, 48.94] | -297.38 | 26.18 | -0.39 | 28.28 |
| Net lift | Wider mask | 58 | 37 | 16.78 | 26.30 | 20 | [-12.05, 45.61] | [-14.71, 49.74] | -297.38 | 25.51 | 2.09 | 25.72 |
| Net lift | Extra | 58 | 19 | -15.97 | -26.22 | 8 | NA | NA | 342.73 | -35.89 | -25.70 | -6.90 |

### Wealth difference on the actual paths

NAV units on initial 100. Exp is average confirmed close exposure. Count invested groups by entry session. Gap is the change in the strict lead. The total includes the three preceding periods.

| Period | Steps | 60 gross | Fees | Net | Exp % | Invested | 58 gross | Fees | Net | Exp % | Invested | Gap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Start to trigger | 283 | -3.8810 | 1.7390 | -5.6200 | 9.49 | 10 | -6.9787 | 1.9958 | -8.9745 | 11.85 | 12 | 3.3545 |
| Trigger to flat | 1 | 0.3762 | 0.0179 | 0.3583 | 50.18 | 0 | -0.0903 | 0.1088 | -0.1992 | 0.00 | 0 | 0.5574 |
| Flat to end | 1054 | 39.2306 | 9.6741 | 29.5565 | 18.74 | 74 | 0.0000 | 0.0000 | 0.0000 | 0.00 | 0 | 29.5565 |
| Total | 1338 | 35.7258 | 11.4310 | 24.2948 | 16.80 | 84 | -7.0691 | 2.1046 | -9.1737 | 2.50 | 12 | 33.4685 |

### Decision close that triggered the halt

Both books ended this session with the same signal and security keys. Room is measured against 92% of the confirmed peak. One unit of NAV equals one percentage point of starting capital.

| Policy | Previous NAV | Previous room | Change | Close NAV | Room | Stop sales | Held names |
|---|---|---|---|---|---|---|---|
| 60 | 96.1182 | 4.1182 | -1.7382 | 94.3800 | 2.3800 | 1 | 8 |
| 58 | 92.7132 | 0.7132 | -1.6877 | 91.0255 | -0.9745 | 1 | 8 |

The two extra investments shared 7 selected names. Their last attributed sale or transfer was 2 live steps before the trigger. A transfer can keep units invested under a common renewal.

### Confirmed risk state

The same two dates apply to both books. Room is confirmed NAV less the original halt line.

| Policy | Cut | Date | Last peak date | Peak | 92% line | NAV | Room | Drawdown % |
|---|---|---|---|---|---|---|---|---|
| 60 | 58 trigger | 2017-09-27 | 2016-09-06 | 100.0000 | 92.0000 | 94.3800 | 2.3800 | -5.62 |
| 60 | 58 flat | 2017-09-28 | 2016-09-06 | 100.0000 | 92.0000 | 94.7383 | 2.7383 | -5.26 |
| 58 | 58 trigger | 2017-09-27 | 2016-09-06 | 100.0000 | 92.0000 | 91.0255 | -0.9745 | -8.97 |
| 58 | 58 flat | 2017-09-28 | 2016-09-06 | 100.0000 | 92.0000 | 90.8263 | -1.1737 | -9.17 |

### Cumulative activity through the trigger

Counts come from the actual ledgers. A top-up can also be a roll.

| Policy | Ordered cohorts | Invested | Orders | Buys | Rolls | Missing | Limit | Funding | Slot | Forced | No ATR | Pending | Missing held bars | Blocked exit days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 60 | 11 | 10 | 110 | 81 | 28 | 10 | 4 | 1 | 0 | 0 | 0 | 0 | 704 | 4 |
| 58 | 13 | 12 | 130 | 95 | 38 | 10 | 7 | 1 | 0 | 0 | 0 | 0 | 708 | 4 |

### Cohort attribution through the trigger

Peak means the last confirmed peak of 58/60 before the trigger. All is the total, followed by its nonempty parts. Buys and sales are actual notional. Gross includes the change in marked inventory and values carried units at the actual roll print on both sides. No fee for a transfer.

| Policy | From | Group | Signals | Name-signals | Buys | Sales | Gross | Fees | Net |
|---|---|---|---|---|---|---|---|---|---|
| 60 | Start | All | 10 | 95 | 464.7571 | 404.7388 | -3.8810 | 1.7390 | -5.6200 |
| 60 | Start | Same set | 10 | 95 | 464.7571 | 404.7388 | -3.8810 | 1.7390 | -5.6200 |
| 60 | Peak | All | 10 | 95 | 464.7571 | 404.7388 | -3.8810 | 1.7390 | -5.6200 |
| 60 | Peak | Same set | 10 | 95 | 464.7571 | 404.7388 | -3.8810 | 1.7390 | -5.6200 |
| 58 | Start | All | 12 | 113 | 529.6882 | 468.2020 | -6.9787 | 1.9958 | -8.9745 |
| 58 | Start | Same set | 10 | 95 | 436.0956 | 404.4150 | -3.8347 | 1.6810 | -5.5158 |
| 58 | Start | Extra | 2 | 18 | 93.5926 | 63.7870 | -3.1440 | 0.3148 | -3.4588 |
| 58 | Peak | All | 12 | 113 | 529.6882 | 468.2020 | -6.9787 | 1.9958 | -8.9745 |
| 58 | Peak | Same set | 10 | 95 | 436.0956 | 404.4150 | -3.8347 | 1.6810 | -5.5158 |
| 58 | Peak | Extra | 2 | 18 | 93.5926 | 63.7870 | -3.1440 | 0.3148 | -3.4588 |

### Realized and marked P&L through the trigger

Pooled realized P&L already includes allocated charges. Stop shortfall is inside P&L. This is a second view of the same loss.

| Policy | From | Stops | Net | Scheduled | Net | Trims | Net | Halt sales | Net | Unrealized change | Stop shortfall |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 60 | Start | 24 | -7.678 | 35 | 1.406 | 14 | 1.484 | 0 | 0.000 | -0.831 | 0.638 |
| 60 | Peak | 24 | -7.678 | 35 | 1.406 | 14 | 1.484 | 0 | 0.000 | -0.831 | 0.638 |
| 58 | Start | 28 | -9.397 | 39 | 0.677 | 17 | 1.478 | 0 | 0.000 | -1.733 | 0.750 |
| 58 | Peak | 28 | -9.397 | 39 | 0.677 | 17 | 1.478 | 0 | 0.000 | -1.733 | 0.750 |

### Common formation fills through the trigger

Match by execution session, signal, anonymous key and reason. Quantities can differ. Exclude the bookkeeping transfer on rolls.

| From | Reason | Matched | Only strict | Only sensitivity |
|---|---|---|---|---|
| Start | buy | 80 | 1 | 0 |
| Start | stop | 24 | 0 | 0 |
| Start | scheduled | 35 | 0 | 0 |
| Start | trim | 14 | 0 | 0 |
| Start | halt_sale | 0 | 0 | 0 |
| Peak | buy | 80 | 1 | 0 |
| Peak | stop | 24 | 0 | 0 |
| Peak | scheduled | 35 | 0 | 0 |
| Peak | trim | 14 | 0 | 0 |
| Peak | halt_sale | 0 | 0 | 0 |

### Concentration of losses through the trigger

Aggregate by signal or by anonymous security first. Shares use the absolute sum of losing units within each row. Exclusions subtract booked contributions without changing any trade or risk state. NA if fewer than the stated number lost.

| Policy | From | Group | Unit | Units | Losing | Net | Negative pool | Top 1 % | Net ex 1 | Top 3 % | Net ex 3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 60 | Start | All | Cohort | 10 | 7 | -5.620 | 9.777 | 32.75 | -2.418 | 77.95 | 2.001 |
| 60 | Start | All | Security | 49 | 34 | -5.620 | 11.726 | 10.64 | -4.372 | 22.97 | -2.927 |
| 60 | Peak | All | Cohort | 10 | 7 | -5.620 | 9.777 | 32.75 | -2.418 | 77.95 | 2.001 |
| 60 | Peak | All | Security | 49 | 34 | -5.620 | 11.726 | 10.64 | -4.372 | 22.97 | -2.927 |
| 58 | Start | All | Cohort | 12 | 9 | -8.975 | 13.132 | 24.46 | -5.763 | 69.14 | 0.105 |
| 58 | Start | All | Security | 52 | 38 | -8.975 | 14.881 | 8.32 | -7.736 | 19.11 | -6.130 |
| 58 | Start | Extra | Cohort | 2 | 2 | -3.459 | 3.459 | 92.87 | -0.247 | NA | NA |
| 58 | Start | Extra | Security | 11 | 9 | -3.459 | 3.579 | 15.71 | -2.896 | 43.18 | -1.913 |
| 58 | Peak | All | Cohort | 12 | 9 | -8.975 | 13.132 | 24.46 | -5.763 | 69.14 | 0.105 |
| 58 | Peak | All | Security | 52 | 38 | -8.975 | 14.881 | 8.32 | -7.736 | 19.11 | -6.130 |
| 58 | Peak | Extra | Cohort | 2 | 2 | -3.459 | 3.459 | 92.87 | -0.247 | NA | NA |
| 58 | Peak | Extra | Security | 11 | 9 | -3.459 | 3.579 | 15.71 | -2.896 | 43.18 | -1.913 |
