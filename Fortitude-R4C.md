# Fortitude R4C · Does group balancing improve profitability?

**Yes in the strict primary simulation. The evidence falls short of a reliable profitability improvement.** WG returned **+24.29%** versus W0 **−8.48%** after fees. At 58/60 WG lost **9.17%** versus W0's **8.69%** loss. The primary adjusted daily spread has a 95% interval spanning zero. Keep W0 as the frozen baseline.

[Premeasurement plan](r4c/PROTOCOL.md) · [All 30 tables](r4c/evidence.md) · [Reproduction and checks](r4c/README.md) · [C3C](Fortitude-C3C.md) · [A3E](review_tests/A3E-verification.md)

## What changed

Only the ranking coefficients. W0 is the original F with four equal votes. WG uses exact integer coefficients **2, 2, 1, 1** on twice the local zero-based average ranks, equivalent to weights ⅓, ⅓, ⅙, ⅙. It gives F3 and F4 one combined vote. Both require the same eligible names, ≥60 common scores and the same strictly positive F1 shortlist within the top ⌈0.30N⌉. Stable keys break ties. B selects by F1 under the simple gate. M is raw momentum without a discretionary gate. All require current market evidence for new risk.

This is a fixed post-result development experiment, frozen at `b08f10a` against `ae51120`. Use 2 February 2015 through 31 December 2021 IST, including the original 18 outages. From 8 August 2016 the 1,338 live steps include all cash periods, 267 signals and one excluded crossing cohort. The [C3C execution rules](examples/c3c/PROTOCOL.md) remain unchanged. Orders use fractional ATR14 sizing, funding and limit checks, stops and the permanent 8% drawdown halt. Each book starts at 100. No restart or other intervention was simulated.

## Portfolio comparison

09:20 IST completed closes, 20 bp per executed side, zero extra slippage. Gross uses the actual quantities traded before explicit charges. It retains the effects of fees on sizing, funding and future halts. All books finished flat. Exposure is the average confirmed closing fraction. Volatility is annualized. Months include the partial first month and all subsequent cash months.

| Policy | Arm | Gross | Fees | Net | Turnover × | Drawdown | Exposure | Volatility | Sharpe | Up months | ≥1% |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 60/60 | **WG** | 35.726 | 11.431 | **+24.29%** | 57.16 | −5.62% | 16.80% | 6.67% | 0.75 | 19 | 14/65 |
| 60/60 | W0 | −4.638 | 3.844 | −8.48% | 19.22 | −8.67% | 4.77% | 3.67% | −0.35 | 5 | 2/65 |
| 60/60 | B | −5.778 | 1.616 | −7.39% | 8.08 | −8.92% | 1.75% | 2.60% | −0.45 | 1 | 0/65 |
| 60/60 | M | −5.823 | 1.234 | −7.06% | 6.17 | −9.96% | 1.49% | 2.69% | −0.50 | 1 | 0/65 |
| 58/60 | **WG** | −7.069 | 2.105 | **−9.17%** | 10.52 | −9.17% | 2.50% | 2.83% | −0.55 | 1 | 0/65 |
| 58/60 | W0 | −6.654 | 2.037 | −8.69% | 10.19 | −8.88% | 2.39% | 2.75% | −0.47 | 1 | 0/65 |
| 58/60 | B | −5.302 | 1.641 | −6.94% | 8.21 | −8.93% | 1.76% | 2.53% | −0.43 | 1 | 0/65 |
| 58/60 | M | −4.155 | 1.286 | −5.44% | 6.43 | −9.96% | 1.69% | 2.75% | −0.37 | 1 | 1/65 |

Strict WG traded an additional **37.934 times starting NAV** versus W0 and paid **7.587** more in fees. Its gross lead of 40.36 NAV units left **32.78 percentage points** net. At 58/60 WG traded 0.337 times more, paid 0.067 more and finished 0.48 points behind. The [monthly tables](r4c/evidence.md) include the profit and percentage return for every month. Differences use unrounded values.

### The halt amplified the strict result

| Policy | WG vs | First trigger | WG lead at trigger close | Change in lead afterward | Final lead |
|---|---|---|---:|---:|---:|
| 60 | W0 | 24 Sep 2018 | +6.46 | +26.32 | +32.78 |
| 60 | B | 27 Sep 2017 | +1.54 | +30.15 | +31.69 |
| 60 | M | 9 Nov 2016 | +5.33 | +26.02 | +31.35 |
| 58 | W0 | 25 Sep 2017 | +0.56 | −1.04 | −0.48 |
| 58 | B | 13 Sep 2017 | +3.03 | −5.26 | −2.23 |
| 58 | M | 9 Nov 2016 | +3.71 | −7.45 | −3.73 |

All six first triggers were the comparator's. NAV gaps are in units per initial 100. These splits use the trigger close, before the liquidation trades. Under strict coverage both WG and W0 were losing at W0's trigger, down 2.01 and 8.47 respectively. Through that date average exposure was similar at 12.53% and 12.13%. September 2018 cost WG 3.30 units and W0 7.90. WG avoided the halt, kept trading and invested in 84 cohorts versus W0's 22. About **80%** of the terminal lead accumulated after W0 triggered. Post-trigger exposure averaged 19.59% versus effectively zero.

At 58/60 both invested in 12 cohorts. WG lost a further 1.19 units after W0 triggered and halted two live sessions later on 27 September 2017. A few early decisions changed how much of the later market each portfolio experienced. The terminal differences cannot isolate selection skill.

## What the selections contributed

The [R3B](Fortitude-R3B.md) masks gave 117 strict and 262 sensitivity in-bound panels. WG changed 272 of 1,170 slots across all 117 strict dates. At 58/60 it changed 616 of 2,620 across 261 dates. One date changed ordering only and contributes zero to the switch spread. Among simple admits it changed 207/890 and 245/1,080 slots. Counts are aggregate to keep individual histories private.

- **Before the gate**, added less displaced opening returns per ten slots averaged +18.54 bp on 110 strict dates and +6.03 bp on 255 sensitivity dates. Each policy lost seven dates to missing switched labels. The strict 95% HAC interval was [−4.53, +41.61] bp.
- **After simple admission**, the corresponding switch spreads were +11.28 on 84/89 and +10.68 on 103/108. Shared names cancel in this comparison. For the next table every name in all four baskets must have compatible observed endpoints, reducing support to 82 and 101 dates. M is restricted to the same dates for this table only.

| Coverage | Complete admits | WG net bp | W0 net bp | B net bp | M net bp | WG−W0 | WG−B | WG−M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 60/60 | 82/89 | 65.84 | 40.23 | 65.03 | 74.84 | +25.61 | +0.82 | −9.00 |
| 58/60 | 101/108 | 45.82 | 28.27 | 35.62 | 40.71 | +17.55 | +10.21 | +5.11 |

Five-session results use ten equal slots at 09:20 on t+1 and t+6, limits and 20 bp per side. The strict gross WG−W0 difference was **+12.27 bp**. Applying entry limits increased it to **+25.57 bp** before fees. At 58/60 the corresponding figures were +11.46 and +17.38. The limit accounts for a material part of the measured change. These endpoints include post-halt opportunities and exclude order sizing, position state, stops and funding.

Strict WG beat W0 on 48 of 82 complete admits. Median lift was +6.22 bp. The 95% HAC interval [−0.32, +51.54] and paired block interval [+0.01, +52.14] straddle the decision boundary differently. At 58/60 it won 55/101 with median +4.85 and HAC [−7.58, +42.69]. All primary matched endpoint intervals for WG−B and WG−M include zero. The evidence for improvement relative to W0 is stronger than the evidence for beating simpler choices.

## Stress, exposure and concentration

| Policy | Clock | 20 bp W0 | 20 bp WG | WG lift | 40 bp W0 | 40 bp WG | WG lift |
|---|---|---:|---:|---:|---:|---:|---:|
| 60/60 | 09:20 | −8.48% | +24.29% | +32.78 pp | −8.42% | +10.42% | +18.84 pp |
| 60/60 | 09:25 | −7.46% | +24.85% | +32.31 pp | −8.54% | +11.24% | +19.78 pp |
| 58/60 | 09:20 | −8.69% | −9.17% | −0.48 pp | −9.18% | −9.24% | −0.06 pp |
| 58/60 | 09:25 | −9.03% | −8.48% | +0.54 pp | −10.42% | −10.21% | +0.22 pp |

**Costs and timing.** The strict gain survived both clocks and fee rates at zero additional slippage. Across the original 0/5/10 bp slippage settings strict WG was profitable and ahead in 11/12 cases. At 09:20, 40 bp plus 10 bp slippage it halted and returned −8.69%, 0.24 points behind W0. The corresponding 09:25 run returned +6.40% with −7.99% drawdown, very close to the halt. At 58/60 WG lost and halted in all 12 settings. It lost less than W0 in five. These are dependent replays of the same history.

**Exposure and uncertainty.** Daily simple differences preserve cash and missing dates. The strict WG−W0 unadjusted mean was +2.494 bp on 1,313 pairs, HAC [0.645, 4.343]. On the 101 days with both prior weights positive, scaling to the smaller weight reduced the mean from +8.857 to +7.105 bp, HAC [−0.747, +14.957]. At 58/60 the scaled mean was +2.003 bp on 54 such days, HAC [−3.076, +7.082]. These restricted samples cannot explain the long periods in which only WG took risk.

| Policy | WG vs | Adjusted daily bp | 95% HAC, 20 live lags | 95% paired blocks |
|---|---|---:|---|---|
| 60 | W0 | +1.488 | [−0.467, +3.442] | [−0.664, +3.268] |
| 60 | B | +1.185 | [−0.704, +3.073] | [−0.886, +2.958] |
| 60 | M | +1.023 | [−0.928, +2.973] | [−1.067, +2.917] |
| 58 | W0 | −0.154 | [−0.427, +0.119] | [−0.483, +0.063] |
| 58 | B | −0.402 | [−1.423, +0.619] | [−1.568, +0.442] |
| 58 | M | −0.587 | [−1.752, +0.579] | [−1.872, +0.560] |

The [P03](Fortitude-P03-Five-Factor-Protocol.md) regressions use 1,309 strict or 1,311 sensitivity dates with a provisional market and gated momentum MG for W0/B, ungated M for M. Of 2,000 paired block refits with seed 17, 1,996 had identified designs with MG and 1,950 with M. Only 61 sensitivity dates had nonzero WG−W0 differences on regression support. The predeclared adjusted superiority criterion fails. Halts, sparse exposure, common shocks and provisional controls limit inference.

**Influence.** Removing the single largest absolute matched spread reduced the strict mean to +21.10 bp. Omitting each signal year left +16.99 to +35.44 bp. The corresponding sensitivity results were +13.82 and +9.08 to +25.32 bp. Both policies had negative matched means in 2016 and 2021. On fixed strict ledger paths, subtracting February 2021's 8.88-point contribution left +23.89 points. Subtracting any one year's contribution left +20.61 to +33.48. The analogous 58/60 range crossed zero. This subtraction cannot undo the earlier path that determined each halt.

## Verification and limits

- Reproduced W0 first, then B, M and MG. All 96 original ATR books matched the published C3C metrics and monthly rows, including published daily NAV where available. WG then ran through the same unmodified ledger in 24 settings.
- The union grew from 8,938 to 8,966 name-signal pairs, adding paths across 22 histories. All 73,413 stock rows passed the C3C alignment check. Within the six-day requests 679 name-signal-session slots had no supported tape. The reader retained missing prices. Strict primary WG encountered 40 missing entry prints, 7,642 unsupported held bars and 12 stale closes. Gaps could hide stop breaches.
- Independent checks covered 380 policy-date panels, four published endpoint comparisons, 120 monthly compounding identities and 21,218 orders. No A3E-1 double count appeared. The synthetic observer catches it without changing execution. My first replay passed a date index instead of frame records to the C3C verifier and stopped before any portfolio measurement. I corrected the adapter, reran the guarded reader and added a regression check.
- This is a provisional internal basket with as-stored prices and assumed fractional fills. Historical identity, corporate actions, survivor bias, external benchmark, turnover units and capacity remain unresolved. No sealed periods were accessed. No performance-based choice of parameters or replacement baseline follows.
