# R3B · Aggregate evidence on as-stored prices

All spreads, basket outcomes and slopes are gross simple basis points over five live sessions. ICs, rank correlations and rate differences are unitless. Every mean gives each usable signal the same weight. NA means unavailable. Intervals require at least 20 usable cohorts. No economic return, execution or net-alpha claim is supported.

[Protocol](PROTOCOL.md) · [Interpretation and limitations](../Fortitude-R3B.md)

## Formation and coverage

Scheduled coverage includes the right boundary. Every count uses the same prior basket. F1 counts include current stock quality. F2 also requires a usable window today. The event counts require 12 and eight valid participations on their respective clocks.

| Input | Signals ≥60 | Median labels | Label-signals |
|---|---|---|---|
| A3 | 263 | 275 | 76743 |
| A4 | 263 | 316 | 85826 |
| both | 263 | 275 | 76720 |
| today | 263 | 270 | 75694 |
| F1_60 | 117 | 0 | 37277 |
| F1_58 | 263 | 301 | 83757 |
| F1_54 | 263 | 302 | 83884 |
| F2 | 263 | 261 | 74873 |

| F1 minimum | Four label-signals | Four ≥60 | Also X | Also simple | R2 signals in order | Beyond boundary within Four |
|---|---|---|---|---|---|---|
| 60 | 32693 | 117 | 115 | 100 | 117/115/100 | 0 |
| 58 | 73386 | 263 | 139 | 121 | 263/139/121 | 1 |
| 54 | 73413 | 263 | 139 | 121 | 263/139/121 | 1 |

Across all regular dates, 771 F3 windows and 423 F4 trips completed. There were 118709 supported common intervals, 16 lost on member removal and 1474 complete RV grids. R2 reported 771, 423, 118709, 16 and 1474 respectively. Matching counts alone cannot prove identical event paths.

Signals crossing the development boundary 1 out of 267. All outcome tables use 266 scheduled mature slots, with missing observations retained on that clock.

## 60/60 reference

### Pre-gate choices

Of 266 mature signals, 149 lacked joint score support. F and B had 0 cash decisions. M had 0. F/B measurable 110/117 (94.02%). Full F/B union observed 110/117.

Planned selected slots per arm 1170, shared 303, replaced 867 (74.10% of slots). Unchanged dates 0. Observable changes 816 on fully measured switches. Missing added / displaced / shared labels 51 / 51 / 19.

| Series | Dates | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| F minus B per K | 110 | -13.40 | -8.29 | 50.0 | [-57.07, 30.27] | [-60.46, 32.97] |
| F minus B per changed slot | 110 | -26.29 | -7.43 | 50.0 | [-90.88, 38.29] | [-95.32, 37.96] |
| F minus B per ten | 110 | -13.40 | -8.29 | 50.0 | [-57.07, 30.27] | [-60.46, 32.97] |
| F minus M per ten | 110 | -21.86 | -17.81 | 47.3 | [-64.41, 20.68] | [-67.78, 22.47] |
| B minus M per ten | 111 | -8.39 | 0.00 | 49.5 | [-39.65, 22.88] | [-41.74, 18.28] |
| F minus raw-screen four per ten | 111 | -8.47 | 0.00 | 42.3 | [-35.72, 18.79] | [-36.57, 17.35] |
| F minus B per K, continuous closes | 100 | -23.15 | -23.60 | 49.0 | [-67.01, 20.71] | [-69.98, 22.01] |
| F per ten, common complete | 110 | 72.34 | 76.73 | 60.0 | [10.02, 134.65] | [6.70, 130.85] |
| B per ten, common complete | 110 | 85.74 | 86.94 | 57.3 | [11.20, 160.27] | [7.99, 158.75] |
| M per ten, common complete | 110 | 94.20 | 79.55 | 59.1 | [13.07, 175.32] | [9.15, 176.22] |
| F minus B, common complete | 110 | -13.40 | -8.29 | 50.0 | [-57.07, 30.27] | [-60.46, 32.97] |
| F minus M, common complete | 110 | -21.86 | -17.81 | 47.3 | [-64.41, 20.68] | [-67.78, 22.47] |
| B minus M, common complete | 110 | -8.46 | 0.63 | 50.0 | [-40.01, 23.08] | [-42.09, 18.58] |

F-M across 117 paired decisions including unused slots. Shared / added / displaced slots 311 / 859 / 859. Missing added / displaced labels 52 / 52.

B-M across 117 paired decisions including unused slots. Shared / added / displaced slots 913 / 257 / 257. Missing added / displaced labels 12 / 12.

Adverse F/B switches 55, flat 0, favorable 55. Mean added vs displaced stock outcomes 81.38 vs 99.44 bp. Foregone positive names 412 (649.18 bp mean), avoided negative names 399 (-466.96 bp mean). Negative additions 380. Counts are label-occurrences on measurable dates.

| Signal year | F/B measured | F minus B per K | F minus M per ten | B minus M per ten |
|---|---|---|---|---|
| 2016 | 15 | 83.01 | 72.43 | -10.58 |
| 2017 | 17 | -3.31 | -9.78 | -6.47 |
| 2018 | 17 | -35.39 | -17.99 | 17.40 |
| 2019 | 16 | 0.85 | 10.31 | 9.46 |
| 2020 | 27 | -90.72 | -52.62 | 36.74 |
| 2021 | 18 | 20.83 | -97.96 | -118.80 |

### Label support

| Population | Names over dates | Observed endpoint pairs | % | Complete adverse paths |
|---|---|---|---|---|
| full | 32693 | 30692 | 93.88 | 24003 |
| short | 9754 | 9149 | 93.80 | 7272 |

| Entry status | Exit status | Unavailable label-occurrences |
|---|---|---|
| absent | observed | 853 |
| observed | absent | 857 |
| unresolved_clock | observed | 291 |

Observed endpoints with at least one missing held final print 2874. All observed ratios remain economically unresolved. Unavailable labels affect measurement only.

### Cross-sectional information

ICIR uses sample SD without annualization. Delta is the paired IC less the matching raw-momentum IC. A positive low-path IC means shallower adverse excursions at higher scores. Positive frequencies are percentages.

| IC | Dates | Constant | Mean | Median | SD | ICIR | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|---|---|---|
| full M | 110 | 0 | 0.0074 | 0.0250 | 0.1615 | 0.046 | 57.3 | [-0.0235, 0.0382] | [-0.0263, 0.0367] |
| full F1 | 110 | 0 | 0.0075 | 0.0193 | 0.1461 | 0.051 | 54.5 | [-0.0214, 0.0364] | [-0.0235, 0.0336] |
| full F2 | 110 | 0 | 0.0172 | 0.0104 | 0.0769 | 0.223 | 54.5 | [0.0008, 0.0335] | [0.0009, 0.0338] |
| full F3 | 110 | 0 | 0.0106 | 0.0156 | 0.0973 | 0.109 | 60.0 | [-0.0083, 0.0295] | [-0.0075, 0.0297] |
| full F4 | 110 | 0 | 0.0056 | 0.0145 | 0.1419 | 0.040 | 53.6 | [-0.0250, 0.0363] | [-0.0239, 0.0376] |
| full Mlow | 96 | 0 | -0.0416 | -0.0497 | 0.1534 | -0.271 | 36.5 | [-0.0876, 0.0044] | [-0.0835, -0.0006] |
| full F3low | 96 | 0 | 0.0148 | 0.0332 | 0.1004 | 0.147 | 58.3 | [-0.0103, 0.0398] | [-0.0084, 0.0390] |
| short M | 110 | 0 | -0.0005 | 0.0022 | 0.1761 | -0.003 | 50.9 | [-0.0268, 0.0258] | [-0.0292, 0.0267] |
| short F2 | 110 | 0 | 0.0134 | 0.0023 | 0.1258 | 0.106 | 50.9 | [-0.0070, 0.0337] | [-0.0066, 0.0336] |
| short F3 | 110 | 0 | 0.0011 | -0.0150 | 0.1364 | 0.008 | 46.4 | [-0.0211, 0.0232] | [-0.0218, 0.0241] |
| short F4 | 110 | 0 | 0.0047 | 0.0048 | 0.1441 | 0.033 | 50.9 | [-0.0251, 0.0345] | [-0.0229, 0.0352] |
| short Mlow | 95 | 0 | -0.1394 | -0.1455 | 0.1894 | -0.736 | 18.9 | [-0.1896, -0.0892] | [-0.1829, -0.0897] |
| short F3low | 95 | 0 | -0.0106 | -0.0287 | 0.1409 | -0.075 | 44.2 | [-0.0421, 0.0210] | [-0.0404, 0.0197] |

| Sorted by | Dates | Q1 low | Q2 | Q3 | Q4 | Q5 high | Q5 − Q1 | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|---|---|---|
| full M | 110 | 88.90 | 62.42 | 76.67 | 67.46 | 83.80 | -5.11 | [-62.15, 51.93] | [-65.76, 49.83] |
| full F1 | 110 | 90.28 | 66.98 | 69.27 | 73.92 | 78.76 | -11.51 | [-59.78, 36.76] | [-62.91, 36.13] |
| full F2 | 110 | 80.03 | 66.09 | 76.09 | 75.49 | 81.52 | 1.50 | [-26.72, 29.71] | [-28.33, 28.21] |
| full F3 | 110 | 60.21 | 81.46 | 73.13 | 76.04 | 88.54 | 28.33 | [-3.42, 60.07] | [-0.90, 62.51] |
| full F4 | 110 | 90.10 | 93.73 | 74.04 | 55.00 | 66.19 | -23.91 | [-69.40, 21.57] | [-69.63, 22.41] |
| short M | 110 | 69.32 | 58.44 | 70.80 | 91.77 | 90.29 | 20.98 | [-25.81, 67.77] | [-27.08, 67.81] |
| short F2 | 110 | 71.34 | 73.42 | 74.07 | 93.65 | 68.09 | -3.25 | [-35.61, 29.12] | [-35.67, 28.98] |
| short F3 | 110 | 71.82 | 77.58 | 75.24 | 71.20 | 84.85 | 13.02 | [-26.59, 52.64] | [-27.38, 50.98] |
| short F4 | 110 | 86.71 | 82.00 | 77.44 | 59.46 | 74.37 | -12.33 | [-56.79, 32.13] | [-55.21, 31.24] |

Paired IC differences versus raw momentum within population.

| Series | Dates | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| full F1 | 110 | 0.0001 | 0.0024 | 50.9 | [-0.0120, 0.0123] | [-0.0125, 0.0122] |
| full F2 | 110 | 0.0098 | -0.0036 | 48.2 | [-0.0273, 0.0469] | [-0.0244, 0.0508] |
| full F3 | 110 | 0.0032 | 0.0050 | 52.7 | [-0.0329, 0.0394] | [-0.0309, 0.0435] |
| full F4 | 110 | -0.0017 | -0.0043 | 50.0 | [-0.0360, 0.0326] | [-0.0346, 0.0353] |
| short F2 | 110 | 0.0139 | 0.0093 | 52.7 | [-0.0181, 0.0459] | [-0.0191, 0.0487] |
| short F3 | 110 | 0.0016 | 0.0162 | 53.6 | [-0.0327, 0.0360] | [-0.0327, 0.0378] |
| short F4 | 110 | 0.0053 | 0.0127 | 53.6 | [-0.0369, 0.0475] | [-0.0370, 0.0493] |

### Dependence and incremental information

Mean within-date Spearman correlations use the frozen populations before labels.

| Pair | Full dates | Full mean | Shortlist dates | Shortlist mean |
|---|---|---|---|---|
| M / F1 | 117 | 0.920 | 117 | 0.822 |
| M / F2 | 117 | -0.142 | 117 | -0.093 |
| M / F3 | 117 | -0.010 | 117 | 0.026 |
| M / F4 | 117 | 0.092 | 117 | -0.035 |
| F1 / F2 | 117 | -0.149 | 117 | -0.132 |
| F1 / F3 | 117 | -0.033 | 117 | -0.005 |
| F1 / F4 | 117 | 0.119 | 117 | -0.008 |
| F2 / F3 | 117 | 0.051 | 117 | 0.049 |
| F2 / F4 | 117 | -0.006 | 117 | 0.015 |
| F3 / F4 | 117 | -0.002 | 117 | -0.004 |

Full cross-sections 117. Dates with a missing label 11, missing trailing volatility 0, either 11. Complete regression rows 30692. Too few rows 7, singular 0. Slopes are bp per full percentile range. Halve for the interquartile contrast. No verified liquidity or sector controls.

| Series | Dates | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| M | 110 | 29.49 | 90.42 | 56.4 | [-158.31, 217.28] | [-164.67, 218.59] |
| F1 | 110 | -18.24 | -56.91 | 47.3 | [-195.34, 158.87] | [-196.22, 161.49] |
| F2 | 110 | 5.84 | 34.26 | 56.4 | [-23.03, 34.71] | [-26.50, 32.86] |
| F3 | 110 | 15.62 | 20.13 | 56.4 | [-12.10, 43.34] | [-11.03, 43.64] |
| F4 | 110 | -17.35 | -15.88 | 44.5 | [-57.81, 23.10] | [-58.49, 25.34] |
| beta | 110 | 70.25 | 43.62 | 58.2 | [-1.45, 141.96] | [0.12, 143.03] |
| vol | 110 | -35.58 | -39.07 | 35.5 | [-74.10, 2.94] | [-76.07, 1.88] |

High minus low thirds in bp. F1 compares within raw quintiles. F2–F4 use shortlist thirds with at least five observations per side. Matched pairs use the nearest unused low-third name by F1 and volatility ranks, requiring five observed pairs.

| Series | Dates | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| F1 within raw | 110 | 2.66 | -1.61 | 50.0 | [-27.96, 33.27] | [-28.28, 34.11] |
| F2 thirds | 110 | 6.08 | -6.68 | 48.2 | [-22.68, 34.84] | [-23.40, 34.51] |
| F2 matched | 110 | 6.06 | -6.68 | 48.2 | [-22.79, 34.90] | [-23.51, 34.77] |
| F3 thirds | 110 | -4.38 | -16.29 | 45.5 | [-37.73, 28.97] | [-38.56, 27.85] |
| F3 matched | 110 | -4.37 | -16.29 | 45.5 | [-37.71, 28.98] | [-38.53, 27.89] |
| F4 thirds | 110 | -12.65 | 3.26 | 51.8 | [-50.41, 25.11] | [-49.68, 23.62] |
| F4 matched | 110 | -12.44 | 3.26 | 51.8 | [-50.24, 25.36] | [-49.41, 23.96] |

### Gross omissions and persistent noise

Per ten slots. The factorial design freezes the F1 shortlist and uses complete 12, 123, 124 and 1234 baskets on common dates. Digits denote the retained inputs. The interaction is 1234 − 123 − 124 + 12. Omitting F2 and the noise comparisons require the differing labels.

| Series | Dates | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| F3 given 12 | 110 | 15.16 | 17.63 | 54.5 | [-16.71, 47.04] | [-18.60, 46.03] |
| F4 given 12 | 110 | 11.54 | 25.17 | 56.4 | [-32.77, 55.86] | [-31.72, 53.40] |
| F3 given 124 | 110 | -22.99 | -10.02 | 45.5 | [-52.38, 6.41] | [-52.36, 8.10] |
| F4 given 123 | 110 | -26.61 | -14.92 | 43.6 | [-56.36, 3.14] | [-56.21, 3.61] |
| Joint F3 and F4 | 110 | -11.44 | -14.39 | 46.4 | [-45.21, 22.32] | [-45.95, 24.69] |
| Interaction | 110 | -38.15 | -52.98 | 39.1 | [-80.53, 4.23] | [-81.70, 5.43] |
| F minus mean noise | 107 | -12.01 | 8.81 | 53.3 | [-44.45, 20.43] | [-44.76, 22.53] |
| F minus 134 | 110 | 24.02 | 8.44 | 53.6 | [0.19, 47.84] | [-0.70, 49.33] |

F beat 3 of 20 noise arms on mean gross choice. The F-minus-noise means ranged from -53.19 to 30.12 bp, median -13.45. Only dates with all noise contrasts observable enter. Twenty seeds cannot establish a tail probability.

| Ranking | Mean F1 shortlist position percentile | Overlap with B | Kept from preceding scheduled picks |
|---|---|---|---|
| F | 0.703 | 0.259 | 0.648 |
| Mean noise | 0.733 | 0.315 | 0.600 |

### Simple F5 conditional evidence

Rows overlap. Current X partitions into supported and short history. Supported partitions into admits and vetoes. Choices are hypothetical pre-gate results. F/B/M levels share complete baskets. D/K retains measurable differences. RV is next scheduled regular variance × 10⁶. High means above the signal's frozen simple cutoff.

| Condition | Signals | Common | F | B | M | F observed | F positive | RV n | RV mean | High n | High % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Current X | 115 | 108 | 67.58 | 85.50 | 93.91 | 108 | 64 | 108 | 492.06 | 94 | 22.3 |
| Simple available | 100 | 93 | 61.87 | 87.30 | 96.29 | 93 | 52 | 94 | 557.98 | 94 | 22.3 |
| Admit | 89 | 84 | 82.70 | 107.57 | 118.13 | 84 | 48 | 83 | 553.55 | 83 | 18.1 |
| Veto | 11 | 9 | -132.52 | -101.90 | -107.56 | 9 | 4 | 11 | 591.43 | 11 | 54.5 |
| Market missing | 2 | 2 | 329.31 | 98.20 | 109.79 | 2 | 2 | 0 | NA | 0 | NA |
| History short | 15 | 15 | 102.94 | 74.36 | 79.14 | 15 | 12 | 14 | 49.45 | 0 | NA |

| Series | Dates | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| Current X | 108 | -17.93 | -23.60 | 49.1 | [-60.83, 24.98] | [-64.23, 26.63] |
| Simple available | 93 | -25.43 | -33.14 | 46.2 | [-71.86, 21.00] | [-76.20, 25.28] |
| Admit | 84 | -24.87 | -38.30 | 47.6 | [-71.70, 21.96] | [-75.28, 28.94] |
| Veto | 9 | -30.62 | -33.14 | 33.3 | insufficient | insufficient |
| Market missing | 2 | 231.12 | 231.12 | 100.0 | insufficient | insufficient |
| History short | 15 | 28.58 | 60.37 | 66.7 | insufficient | insufficient |

Missed rebounds after a veto 4/9 observed F baskets, mean of positive outcomes 389.80 bp. Negative baskets 5, mean of negative outcomes -550.39 bp. Next-grid high-RV rate difference, veto minus admit in fractions 0.3647, HAC insufficient, blocks insufficient.

### HAC lag sensitivity

Standard errors with Bartlett weights. One, four and eight cohort lags span five, twenty and forty live steps respectively.

| Series | 1 lag | 4 lags | 8 lags |
|---|---|---|---|
| F minus B per K | 24.84414 | 22.28010 | 22.59827 |
| F minus B per changed slot | 35.42453 | 32.95056 | 33.33245 |
| F minus B per ten | 24.84414 | 22.28010 | 22.59827 |
| F minus M per ten | 23.99387 | 21.70531 | 22.07676 |
| B minus M per ten | 14.05754 | 15.95095 | 17.33255 |
| full M IC | 0.01571 | 0.01576 | 0.01555 |
| full F1 IC | 0.01475 | 0.01473 | 0.01501 |
| full F2 IC | 0.00784 | 0.00835 | 0.00747 |
| full F3 IC | 0.00898 | 0.00965 | 0.00917 |
| full F4 IC | 0.01510 | 0.01564 | 0.01333 |
| full Mlow IC | 0.01831 | 0.02348 | 0.02720 |
| full F3low IC | 0.01098 | 0.01278 | 0.01323 |
| short M IC | 0.01547 | 0.01342 | 0.01227 |
| short F2 IC | 0.01151 | 0.01039 | 0.00948 |
| short F3 IC | 0.01273 | 0.01130 | 0.01116 |
| short F4 IC | 0.01402 | 0.01521 | 0.01498 |
| short Mlow IC | 0.02123 | 0.02559 | 0.02859 |
| short F3low IC | 0.01518 | 0.01608 | 0.01701 |
| M slope | 92.39109 | 95.81289 | 95.31113 |
| F1 slope | 88.53720 | 90.35909 | 91.53054 |
| F2 slope | 14.91728 | 14.72952 | 14.40355 |
| F3 slope | 14.07064 | 14.14184 | 14.20921 |
| F4 slope | 21.56891 | 20.63978 | 18.26730 |
| beta slope | 35.67834 | 36.58506 | 34.03279 |
| vol slope | 19.93373 | 19.65182 | 20.48008 |

## 58/60 sensitivity

### Pre-gate choices

Of 266 mature signals, 4 lacked joint score support. F and B had 0 cash decisions. M had 0. F/B measurable 255/262 (97.33%). Full F/B union observed 255/262.

Planned selected slots per arm 2620, shared 735, replaced 1885 (71.95% of slots). Unchanged dates 0. Observable changes 1834 on fully measured switches. Missing added / displaced / shared labels 51 / 51 / 19.

| Series | Dates | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| F minus B per K | 255 | 6.70 | 23.51 | 55.7 | [-27.31, 40.70] | [-26.32, 38.93] |
| F minus B per changed slot | 255 | 4.94 | 31.81 | 55.7 | [-44.04, 53.92] | [-43.53, 50.82] |
| F minus B per ten | 255 | 6.70 | 23.51 | 55.7 | [-27.31, 40.70] | [-26.32, 38.93] |
| F minus M per ten | 255 | 1.27 | 14.70 | 52.5 | [-29.29, 31.83] | [-29.19, 30.88] |
| B minus M per ten | 256 | -5.41 | 0.00 | 44.9 | [-23.77, 12.95] | [-23.69, 11.52] |
| F minus raw-screen four per ten | 256 | 2.77 | 0.00 | 46.1 | [-12.94, 18.48] | [-12.07, 18.03] |
| F minus B per K, continuous closes | 245 | 3.54 | 22.92 | 55.5 | [-30.36, 37.43] | [-29.72, 36.23] |
| F per ten, common complete | 255 | 62.39 | 66.96 | 60.0 | [19.22, 105.56] | [19.00, 103.14] |
| B per ten, common complete | 255 | 55.69 | 36.49 | 54.5 | [2.11, 109.28] | [1.04, 108.23] |
| M per ten, common complete | 255 | 61.12 | 50.03 | 54.5 | [6.32, 115.92] | [3.38, 114.56] |
| F minus B, common complete | 255 | 6.70 | 23.51 | 55.7 | [-27.31, 40.70] | [-26.32, 38.93] |
| F minus M, common complete | 255 | 1.27 | 14.70 | 52.5 | [-29.29, 31.83] | [-29.19, 30.88] |
| B minus M, common complete | 255 | -5.43 | 0.00 | 45.1 | [-23.86, 13.01] | [-23.79, 11.52] |

F-M across 262 paired decisions including unused slots. Shared / added / displaced slots 719 / 1901 / 1901. Missing added / displaced labels 52 / 52.

B-M across 262 paired decisions including unused slots. Shared / added / displaced slots 2085 / 535 / 535. Missing added / displaced labels 12 / 12.

Adverse F/B switches 113, flat 0, favorable 142. Mean added vs displaced stock outcomes 61.70 vs 52.39 bp. Foregone positive names 896 (592.59 bp mean), avoided negative names 926 (-469.63 bp mean). Negative additions 864. Counts are label-occurrences on measurable dates.

| Signal year | F/B measured | F minus B per K | F minus M per ten | B minus M per ten |
|---|---|---|---|---|
| 2016 | 19 | 72.34 | 65.67 | -6.67 |
| 2017 | 48 | -6.92 | -11.99 | -5.07 |
| 2018 | 47 | -38.76 | -14.80 | 23.97 |
| 2019 | 47 | 8.42 | 14.90 | 6.49 |
| 2020 | 47 | -7.62 | 8.60 | 15.88 |
| 2021 | 47 | 52.13 | -16.11 | -68.24 |

### Label support

| Population | Names over dates | Observed endpoint pairs | % | Complete adverse paths |
|---|---|---|---|---|
| full | 73001 | 70993 | 97.25 | 58003 |
| short | 21824 | 21216 | 97.21 | 17688 |

| Entry status | Exit status | Unavailable label-occurrences |
|---|---|---|
| absent | observed | 856 |
| observed | absent | 860 |
| unresolved_clock | observed | 292 |

Observed endpoints with at least one missing held final print 2878. All observed ratios remain economically unresolved. Unavailable labels affect measurement only.

### Cross-sectional information

ICIR uses sample SD without annualization. Delta is the paired IC less the matching raw-momentum IC. A positive low-path IC means shallower adverse excursions at higher scores. Positive frequencies are percentages.

| IC | Dates | Constant | Mean | Median | SD | ICIR | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|---|---|---|
| full M | 255 | 0 | 0.0046 | 0.0108 | 0.1504 | 0.030 | 52.9 | [-0.0152, 0.0243] | [-0.0160, 0.0240] |
| full F1 | 255 | 0 | 0.0081 | 0.0187 | 0.1420 | 0.057 | 54.9 | [-0.0115, 0.0277] | [-0.0126, 0.0273] |
| full F2 | 255 | 0 | 0.0098 | 0.0103 | 0.0871 | 0.112 | 53.7 | [-0.0029, 0.0225] | [-0.0030, 0.0216] |
| full F3 | 255 | 0 | -0.0057 | -0.0026 | 0.0914 | -0.062 | 48.6 | [-0.0173, 0.0060] | [-0.0169, 0.0070] |
| full F4 | 255 | 0 | 0.0206 | 0.0112 | 0.1335 | 0.154 | 52.9 | [0.0010, 0.0402] | [0.0017, 0.0409] |
| full Mlow | 230 | 0 | -0.0360 | -0.0518 | 0.1788 | -0.201 | 37.8 | [-0.0733, 0.0013] | [-0.0696, -0.0012] |
| full F3low | 230 | 0 | -0.0027 | 0.0038 | 0.1074 | -0.025 | 51.3 | [-0.0221, 0.0167] | [-0.0206, 0.0164] |
| short M | 255 | 0 | -0.0095 | -0.0039 | 0.1687 | -0.056 | 49.0 | [-0.0301, 0.0111] | [-0.0304, 0.0104] |
| short F2 | 255 | 0 | 0.0202 | 0.0127 | 0.1304 | 0.155 | 55.3 | [0.0045, 0.0358] | [0.0043, 0.0353] |
| short F3 | 255 | 0 | -0.0046 | 0.0042 | 0.1334 | -0.035 | 51.0 | [-0.0196, 0.0103] | [-0.0195, 0.0107] |
| short F4 | 255 | 0 | 0.0187 | 0.0163 | 0.1446 | 0.130 | 54.9 | [-0.0016, 0.0391] | [0.0009, 0.0397] |
| short Mlow | 230 | 0 | -0.1604 | -0.1726 | 0.1931 | -0.831 | 19.1 | [-0.1963, -0.1245] | [-0.1939, -0.1274] |
| short F3low | 230 | 0 | -0.0164 | -0.0185 | 0.1416 | -0.116 | 44.8 | [-0.0404, 0.0077] | [-0.0392, 0.0064] |

| Sorted by | Dates | Q1 low | Q2 | Q3 | Q4 | Q5 high | Q5 − Q1 | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|---|---|---|
| full M | 255 | 52.30 | 31.54 | 41.58 | 43.61 | 52.54 | 0.24 | [-31.77, 32.25] | [-33.76, 31.98] |
| full F1 | 255 | 53.56 | 33.28 | 41.43 | 39.26 | 54.06 | 0.50 | [-29.69, 30.69] | [-30.66, 30.32] |
| full F2 | 255 | 43.85 | 42.95 | 46.45 | 46.93 | 41.45 | -2.40 | [-22.35, 17.56] | [-22.46, 16.65] |
| full F3 | 255 | 44.94 | 49.47 | 42.79 | 41.42 | 42.97 | -1.97 | [-20.57, 16.62] | [-19.48, 18.32] |
| full F4 | 255 | 46.79 | 42.47 | 45.77 | 40.63 | 46.05 | -0.74 | [-28.56, 27.07] | [-27.80, 27.62] |
| short M | 255 | 40.26 | 39.43 | 45.35 | 58.73 | 55.81 | 15.56 | [-17.91, 49.03] | [-17.37, 47.57] |
| short F2 | 255 | 38.18 | 40.79 | 44.50 | 64.08 | 52.17 | 13.99 | [-10.75, 38.73] | [-9.84, 37.41] |
| short F3 | 255 | 47.40 | 50.31 | 52.59 | 43.26 | 45.72 | -1.67 | [-25.99, 22.64] | [-26.12, 22.57] |
| short F4 | 255 | 44.58 | 41.15 | 51.90 | 49.48 | 52.94 | 8.36 | [-22.33, 39.05] | [-20.21, 39.47] |

Paired IC differences versus raw momentum within population.

| Series | Dates | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| full F1 | 255 | 0.0035 | 0.0020 | 51.0 | [-0.0045, 0.0115] | [-0.0039, 0.0118] |
| full F2 | 255 | 0.0052 | -0.0110 | 47.8 | [-0.0217, 0.0322] | [-0.0210, 0.0318] |
| full F3 | 255 | -0.0102 | -0.0139 | 46.3 | [-0.0334, 0.0129] | [-0.0328, 0.0135] |
| full F4 | 255 | 0.0160 | 0.0178 | 55.7 | [-0.0040, 0.0361] | [-0.0021, 0.0390] |
| short F2 | 255 | 0.0297 | 0.0185 | 52.5 | [0.0020, 0.0574] | [0.0023, 0.0561] |
| short F3 | 255 | 0.0049 | 0.0058 | 52.2 | [-0.0214, 0.0311] | [-0.0202, 0.0324] |
| short F4 | 255 | 0.0282 | 0.0224 | 54.9 | [-0.0013, 0.0578] | [0.0015, 0.0586] |

### Dependence and incremental information

Mean within-date Spearman correlations use the frozen populations before labels.

| Pair | Full dates | Full mean | Shortlist dates | Shortlist mean |
|---|---|---|---|---|
| M / F1 | 262 | 0.933 | 262 | 0.842 |
| M / F2 | 262 | -0.159 | 262 | -0.106 |
| M / F3 | 262 | 0.007 | 262 | 0.023 |
| M / F4 | 262 | 0.106 | 262 | -0.042 |
| F1 / F2 | 262 | -0.162 | 262 | -0.137 |
| F1 / F3 | 262 | -0.010 | 262 | 0.011 |
| F1 / F4 | 262 | 0.133 | 262 | -0.016 |
| F2 / F3 | 262 | 0.052 | 262 | 0.050 |
| F2 / F4 | 262 | -0.020 | 262 | -0.030 |
| F3 / F4 | 262 | -0.022 | 262 | -0.038 |

Full cross-sections 262. Dates with a missing label 17, missing trailing volatility 62, either 74. Complete regression rows 57164. Too few rows 56, singular 0. Slopes are bp per full percentile range. Halve for the interquartile contrast. No verified liquidity or sector controls.

| Series | Dates | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| M | 206 | 30.00 | 70.47 | 54.9 | [-108.10, 168.10] | [-119.34, 171.25] |
| F1 | 206 | -11.21 | -13.59 | 49.0 | [-140.43, 118.00] | [-143.15, 123.71] |
| F2 | 206 | 21.99 | 35.17 | 62.1 | [2.57, 41.41] | [3.19, 41.61] |
| F3 | 206 | 5.49 | -0.99 | 49.5 | [-12.60, 23.58] | [-11.88, 24.53] |
| F4 | 206 | -0.91 | -9.67 | 47.1 | [-29.05, 27.23] | [-26.63, 27.92] |
| beta | 206 | 19.60 | 27.94 | 54.9 | [-38.81, 78.01] | [-38.49, 77.36] |
| vol | 206 | -24.00 | -30.16 | 41.7 | [-49.86, 1.86] | [-51.56, -0.74] |

High minus low thirds in bp. F1 compares within raw quintiles. F2–F4 use shortlist thirds with at least five observations per side. Matched pairs use the nearest unused low-third name by F1 and volatility ranks, requiring five observed pairs.

| Series | Dates | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| F1 within raw | 255 | -4.72 | -2.58 | 49.4 | [-22.77, 13.33] | [-24.67, 13.66] |
| F2 thirds | 255 | 15.89 | 14.00 | 52.2 | [-3.46, 35.24] | [-4.00, 34.74] |
| F2 matched | 206 | 13.38 | 12.48 | 51.0 | [-10.20, 36.96] | [-10.98, 36.42] |
| F3 thirds | 255 | -4.42 | -9.79 | 47.8 | [-22.91, 14.08] | [-22.52, 13.75] |
| F3 matched | 206 | -3.84 | -9.36 | 48.5 | [-25.87, 18.18] | [-25.51, 18.05] |
| F4 thirds | 255 | 11.57 | 22.23 | 56.9 | [-14.39, 37.52] | [-12.32, 38.19] |
| F4 matched | 206 | 23.00 | 27.19 | 58.7 | [-7.29, 53.29] | [-4.99, 53.67] |

### Gross omissions and persistent noise

Per ten slots. The factorial design freezes the F1 shortlist and uses complete 12, 123, 124 and 1234 baskets on common dates. Digits denote the retained inputs. The interaction is 1234 − 123 − 124 + 12. Omitting F2 and the noise comparisons require the differing labels.

| Series | Dates | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| F3 given 12 | 254 | 6.02 | 1.11 | 50.4 | [-11.43, 23.48] | [-12.05, 24.66] |
| F4 given 12 | 254 | 6.49 | 13.09 | 54.7 | [-22.35, 35.34] | [-20.76, 34.61] |
| F3 given 124 | 254 | -8.67 | 5.15 | 52.0 | [-32.18, 14.85] | [-31.78, 14.22] |
| F4 given 123 | 254 | -8.20 | 8.37 | 51.2 | [-29.31, 12.92] | [-27.94, 14.43] |
| Joint F3 and F4 | 254 | -2.17 | 10.66 | 52.0 | [-25.95, 21.61] | [-23.88, 21.04] |
| Interaction | 254 | -14.69 | 7.87 | 52.8 | [-43.65, 14.27] | [-43.39, 14.15] |
| F minus mean noise | 249 | 7.33 | 7.29 | 52.2 | [-16.58, 31.23] | [-14.42, 31.78] |
| F minus 134 | 255 | 20.50 | 9.21 | 53.7 | [0.63, 40.38] | [2.86, 40.62] |

F beat 16 of 20 noise arms on mean gross choice. The F-minus-noise means ranged from -14.06 to 31.42 bp, median 6.30. Only dates with all noise contrasts observable enter. Twenty seeds cannot establish a tail probability.

| Ranking | Mean F1 shortlist position percentile | Overlap with B | Kept from preceding scheduled picks |
|---|---|---|---|
| F | 0.706 | 0.281 | 0.644 |
| Mean noise | 0.735 | 0.316 | 0.602 |

### Simple F5 conditional evidence

Rows overlap. Current X partitions into supported and short history. Supported partitions into admits and vetoes. Choices are hypothetical pre-gate results. F/B/M levels share complete baskets. D/K retains measurable differences. RV is next scheduled regular variance × 10⁶. High means above the signal's frozen simple cutoff.

| Condition | Signals | Common | F | B | M | F observed | F positive | RV n | RV mean | High n | High % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Current X | 139 | 132 | 53.48 | 66.43 | 69.91 | 132 | 79 | 131 | 638.36 | 114 | 23.7 |
| Simple available | 121 | 114 | 46.38 | 65.80 | 68.87 | 114 | 65 | 114 | 720.96 | 114 | 23.7 |
| Admit | 108 | 103 | 66.72 | 83.90 | 88.23 | 103 | 60 | 101 | 686.45 | 101 | 18.8 |
| Veto | 13 | 11 | -144.10 | -103.60 | -112.41 | 11 | 5 | 13 | 989.07 | 13 | 61.5 |
| Market missing | 123 | 123 | 71.95 | 44.17 | 51.68 | 123 | 74 | 116 | 476.08 | 112 | 21.4 |
| History short | 18 | 18 | 98.50 | 70.37 | 76.50 | 18 | 14 | 17 | 84.45 | 0 | NA |

| Series | Dates | Mean | Median | Positive % | HAC 95% | Block 95% |
|---|---|---|---|---|---|---|
| Current X | 132 | -12.94 | -0.13 | 50.0 | [-58.75, 32.87] | [-59.72, 35.93] |
| Simple available | 114 | -19.43 | -27.07 | 47.4 | [-70.27, 31.42] | [-71.38, 34.73] |
| Admit | 103 | -17.18 | -20.60 | 48.5 | [-70.98, 36.63] | [-72.15, 42.13] |
| Veto | 11 | -40.50 | -33.14 | 36.4 | insufficient | insufficient |
| Market missing | 123 | 27.77 | 47.17 | 61.8 | [-14.79, 70.34] | [-12.29, 68.24] |
| History short | 18 | 28.13 | 51.49 | 66.7 | insufficient | insufficient |

Missed rebounds after a veto 5/11 observed F baskets, mean of positive outcomes 325.23 bp. Negative baskets 6, mean of negative outcomes -535.22 bp. Next-grid high-RV rate difference, veto minus admit in fractions 0.4273, HAC insufficient, blocks insufficient.

### HAC lag sensitivity

Standard errors with Bartlett weights. One, four and eight cohort lags span five, twenty and forty live steps respectively.

| Series | 1 lag | 4 lags | 8 lags |
|---|---|---|---|
| F minus B per K | 16.54101 | 17.34923 | 18.23607 |
| F minus B per changed slot | 23.59560 | 24.98910 | 26.47230 |
| F minus B per ten | 16.54101 | 17.34923 | 18.23607 |
| F minus M per ten | 15.94346 | 15.59383 | 15.20106 |
| B minus M per ten | 8.75289 | 9.36717 | 9.69684 |
| full M IC | 0.00972 | 0.01008 | 0.01032 |
| full F1 IC | 0.00956 | 0.01000 | 0.00998 |
| full F2 IC | 0.00586 | 0.00647 | 0.00653 |
| full F3 IC | 0.00574 | 0.00594 | 0.00586 |
| full F4 IC | 0.00926 | 0.00999 | 0.00955 |
| full Mlow IC | 0.01442 | 0.01902 | 0.02332 |
| full F3low IC | 0.00810 | 0.00990 | 0.01179 |
| short M IC | 0.01059 | 0.01053 | 0.01018 |
| short F2 IC | 0.00812 | 0.00800 | 0.00825 |
| short F3 IC | 0.00807 | 0.00762 | 0.00783 |
| short F4 IC | 0.00948 | 0.01037 | 0.01018 |
| short Mlow IC | 0.01453 | 0.01834 | 0.02144 |
| short F3low IC | 0.01025 | 0.01227 | 0.01450 |
| M slope | 70.72890 | 70.45929 | 69.19737 |
| F1 slope | 68.23745 | 65.92527 | 64.78090 |
| F2 slope | 9.82572 | 9.90599 | 9.37970 |
| F3 slope | 9.45227 | 9.23055 | 9.04448 |
| F4 slope | 14.26183 | 14.35637 | 13.44366 |
| beta slope | 26.84777 | 29.79935 | 28.99999 |
| vol slope | 13.09089 | 13.19550 | 13.54053 |

## Descriptive reconciliation of the policy means

This breakdown was added after the first result. It assigns the original measurable comparisons to overlapping and additional dates without changing scores, choices, thresholds or the primary test. Even on the same date, the two policies can have different masks and choices.

| Measurable F/B dates | Count | 60 mean bp | 58 mean bp |
|---|---|---|---|
| Both | 110 | -13.40 | -20.45 |
| 60 only | 0 | NA | NA |
| 58 only | 145 | NA | 27.29 |

## Predeclared exploratory classifications

| Input | Endpoint | Strict mean | Strict HAC 95% | Sensitivity mean | Classification |
|---|---|---|---|---|---|
| F1 | B minus M per ten (bp) | -8.38779 | [-39.65164, 22.87606] | -5.40539 | inconclusive |
| F2 | Shortlist IC | 0.01336 | [-0.00701, 0.03373] | 0.02016 | inconclusive |
| F3 | Shortlist IC | 0.00107 | [-0.02108, 0.02321] | -0.00465 | inconclusive |
| F4 | Shortlist IC | 0.00473 | [-0.02508, 0.03453] | 0.01873 | inconclusive |
| F5 | High-RV rate difference | 0.36473 | insufficient | 0.42727 | inconclusive |
