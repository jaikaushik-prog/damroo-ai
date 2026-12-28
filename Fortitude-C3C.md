# Fortitude C3C | Historical OHLCV simulation

**Exploratory development results using as-stored prices and assumed execution. Economic adjustments and investability are unverified.** [C3B's verified-execution conclusion](Fortitude-C3B.md) stands.

**F lost 8.48%** in the primary run. It trailed F1-only B by 1.09 percentage points, ordinary momentum M by 1.43 points and ungated U by 2.97 points. F halted on 24 September 2018 and never restarted. It met the 1% monthly target in 2 of 65 months. All 48 F books lost money and halted. These comparisons include different amounts of cash and different halt dates. They cannot isolate stock-selection skill.

[Frozen specification](examples/c3c/PROTOCOL.md) · [Configuration](config/c3c.json) · [Dashboard aggregate](examples/c3c/aggregate.json) · [Schema and commands](examples/c3c/README.md) · [R3B design](r3b/PROTOCOL.md)

## What was simulated

The [pre-outcome commit](https://github.com/jaikaushik-prog/damroo-ai/commit/b3f3ff9b1f278903e95c2425a4e1e1c640905ac0) fixed both coverage rules, execution times, fees, slippage and sizing. Guarded inputs span 2 February 2015 through 31 December 2021 IST. Formation ends before the first NAV on 8 August 2016. Each ledger starts at 100 and covers all 1,338 subsequent live dates including that first day. The original five-session phase gives 267 signals. The 28 December 2021 decision would cross the boundary and was rejected. All 18 full-period outages remain on the clock.

The reader checked 497 development streams, the pinned masks and the prelisting quarantine. Of 446 retained provisional labels, 407 had archived scores. Both R3B archive digests and the version passed. In manifest order the reconstructed prior pool sizes, membership, pair counts, raw momentum and prior beta matched all 73,413 scored rows. C2B exact ranks checked the frozen choices. The archive lacks a standalone identity digest. This alignment check cannot verify dated exchange identity.

| Minimum | Panels | In bounds | Simple admit | Veto | Missing current | Insufficient history |
|---|---:|---:|---:|---:|---:|---:|
| 60/60 | 117 | 117 | 89 | 11 | 2 | 15 |
| 58/60 | 263 | 262 | 108 | 13 | 123 | 18 |

The provisional unranked R2 population remains subject to survivor bias. Missing current market data blocks all matched arms. Only gated arms require simple history and admission. There is no verified INR traded-value cap, liquidity-ranked top 100, point-in-time EQ membership or corporate-action reconciliation. The books apply no independent dividend or split corrections. OHLCV cannot establish available depth or actual executions.

## Primary comparison

Strict 60/60, fractional ATR14 sizing, 09:20 IST, 20 bp per executed side and zero added slippage. A frozen 102% limit and a positive valid completed bar are required for entry at t+1. Scheduled sales start at t+6. Blocked exits wait. A low touching a stop queues a sale at the next observed traded close. A new position ignores its entry bar's low. The books net repeated holdings and exclude simultaneous proceeds from buying power. The 8% confirmed drawdown threshold triggers future liquidation, so losses can exceed 8%.

| Arm | End NAV | Net | CAGR | Ann. vol | Sharpe | Max DD | Mean exposure | Halt |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| M | 92.94 | -7.06% | -1.35% | 2.69% | -0.50 | -9.96% | 1.49% | 2016-11-09 |
| MG | 91.55 | -8.45% | -1.62% | 2.41% | -0.55 | -9.04% | 1.51% | 2017-06-28 |
| B | 92.61 | -7.39% | -1.41% | 2.60% | -0.45 | -8.92% | 1.75% | 2017-09-27 |
| F | 91.52 | -8.48% | -1.63% | 3.67% | -0.35 | -8.67% | 4.77% | 2018-09-24 |
| U | 94.48 | -5.52% | -1.05% | 4.75% | -0.13 | -8.62% | 8.80% | 2018-09-24 |
| R | 91.52 | -8.48% | -1.63% | 3.67% | -0.35 | -8.67% | 4.77% | 2018-09-24 |
| O1 | 117.35 | 17.35% | 3.01% | 6.18% | 0.52 | -8.60% | 16.97% | 2021-03-25 |
| O2 | 90.21 | -9.79% | -1.89% | 2.57% | -0.61 | -10.09% | 1.74% | 2017-06-23 |
| O3 | 131.19 | 31.19% | 5.16% | 6.72% | 0.86 | -6.63% | 17.03% | None |
| O4 | 91.93 | -8.07% | -1.55% | 2.29% | -0.56 | -8.36% | 2.00% | 2017-09-27 |
| O5 | 94.48 | -5.52% | -1.05% | 4.75% | -0.13 | -8.62% | 8.80% | 2018-09-24 |

F and R matched at every close in all 48 settings. U and O5 also matched. MG adds the simple gate to M. O1 removes the F1 screen and vote on the common mask. O2–O4 drop the corresponding vote from the F1 shortlist. The positive strict O3 result changed to −7.79% under 58/60, with a 2017 halt. No arm or parameter was promoted from these outcomes.

### Primary F ledger

- Of 89 admitted panels, 65 arrived after the halt. Of 24 ordered cohorts, 22 purchased or rolled positions. There were 72 rolls, 20 missing entry prints, eight over-limit purchases rejected and four insufficiently funded orders. Fifteen holding-days had blocked exits.
- There were 172 buys and 172 sell fills. Sales comprised 82 scheduled exits, 36 trims, 50 stops and four halt sales. Net gains occurred on 86 of 172 sells. Eighteen realized losses exceeded their allocated risk budget. Twenty-seven stops executed below threshold with aggregate shortfall of 3.2375 NAV units.
- Two-sided turnover reached 19.22 times starting NAV. Charges consumed 3.8442 NAV units. Net terminal cash was 91.5176 with no remaining positions. All 528 active books finished flat and reconciled. 514 halted. The comparison includes the cash left after liquidation. Across all active books, 294 had at least one stale close. Every month end was confirmed.
- Four closes lacked confirmed NAV on 27 June and 6 October 2017, then 15 January and 26 April 2018. There were 36 missing holding marks and 2,760 unsupported held five-minute slots. Missing prices could conceal stop breaches. Peaks and confirmed halts never use stale marks. The ledger kept positions and cash through each gap. Risk statistics use 1,329 adjacent confirmed returns for F.
- Nonzero monthly returns in percent are below. All other months returned zero, including every full month after liquidation. The JSON contains every monthly observation for every book.

| Year | Jan | Apr | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2016 | — | — | — | — | 0 | −2.215 | 0.958 | −0.176 | −0.085 |
| 2017 | 0 | 0 | −3.052 | 0 | 0 | −1.968 | 3.207 | 0 | 0 |
| 2018 | −1.161 | 3.187 | 0 | 0.705 | 0.219 | −7.943 | 0 | 0 | 0 |

Volatility uses sample standard deviation scaled by √252. Sharpe uses mean daily simple return divided by sample standard deviation times √252, with zero cash yield. CAGR uses elapsed calendar time. Drawdown uses confirmed peaks. Unobserved troughs and exclusion of returns adjacent to missing marks limit these estimates.

## Timing, fees and sizing

The differences are terminal net percentage points. All rows use ATR sizing and zero extra slippage. Higher fees can lead to an earlier halt and lower cumulative fees because each ledger runs independently.

| Minimum | Time IST | Fee bp | F net | F−B | F−M | F−U | F halt |
|---|---|---:|---:|---:|---:|---:|---|
| 60/60 | 09:20 | 20 | -8.48% | -1.09 | -1.43 | -2.97 | 2018-09-24 |
| 60/60 | 09:20 | 40 | -8.42% | -1.19 | -3.02 | -1.21 | 2017-09-27 |
| 60/60 | 09:25 | 20 | -7.46% | -0.40 | -2.55 | -1.17 | 2018-09-24 |
| 60/60 | 09:25 | 40 | -8.54% | -1.11 | -2.87 | -1.34 | 2017-09-27 |
| 58/60 | 09:20 | 20 | -8.69% | -1.75 | -3.25 | -2.73 | 2017-09-25 |
| 58/60 | 09:20 | 40 | -9.18% | -1.96 | -5.33 | -2.87 | 2017-09-22 |
| 58/60 | 09:25 | 20 | -9.03% | -2.60 | -5.55 | -3.71 | 2017-09-25 |
| 58/60 | 09:25 | 40 | -10.42% | -3.00 | -6.08 | -4.02 | 2017-09-22 |

At the strict primary time and fee, 5 and 10 bp adverse slippage per side moved F to −9.06% and −9.94%. In 23 of 24 ATR settings F trailed B. The remaining 58/60, 09:25, 40 bp plus 10 bp case was +0.57 points versus B. F trailed M and U in all 24. These overlapping scenarios are descriptive.

The separate ten-slot EW control returned −7.79% for F at strict 09:20 and 20 bp, with mean exposure 2.60%. It halted on 27 September 2017. Omitting the sizing risk cap put 97 planned targets above the 0.5% budget. EW retains the two-ATR stop and common ATR availability rule.

**Passive context only.** The first ten stable keys on the initial qualifying panel were held without reselection or active exits. The strict basket ended marked at 833.70, with 10 open holdings, 13 stale dates, −45.01% maximum confirmed drawdown and 54.02% of terminal wealth in one position. The 58/60 basket ended at 829.92. Independent quantity and terminal-mark calculations reproduced these unusually large as-stored values. Arbitrary ordering, concentration, survivor selection and unverified adjustments make them unsuitable as an investable benchmark.

## Separate measurable cohorts

The 09:20, 20 bp diagnostic uses ten equal slots on admitted nonempty panels, even after a simulated halt. Require both endpoints for every pick. An over-limit slot stays in cash. Charge both sides of each filled slot. Ignore ATR, stops, netting, funding interactions and continuous compounding. These conditional five-session means cannot replace the actual ledger. Missing cohorts may differ systematically.

| Minimum | F coverage | Mean F | B coverage | Mean B | M coverage | Mean M | U coverage | Mean U |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 60/60 | 82/89 | 0.402% | 82/89 | 0.650% | 106/115 | 0.462% | 106/115 | 0.204% |
| 58/60 | 101/108 | 0.283% | 101/108 | 0.356% | 130/139 | 0.199% | 130/139 | 0.100% |

## Reproduce

With the existing authorized C1B installation and R3B archive, run from the repository root using Python 3.13.

```sh
python -B -m fortitude.c3c --check
python -B -m fortitude.c3c
python -B -m unittest discover -s tests -p "test_c3c.py" -v
```

Independent runs with Python hash seeds 119 and 23 reproduced the same serialized aggregate. The first command checks the published aggregate. The second emits the full JSON. The third runs 21 synthetic and aggregate checks without private data. No tuning, model fitting, validation or held-out data use occurred.

## Reporting clarification · 28 December 2026

Added after the [A3E audit](review_tests/A3E-verification.md), which passed the accounting, execution, leakage and reporting checks and failed the research interpretation. **No result, protocol, configuration or source above has changed.** These notes affect how the comparisons should be read. Every figure comes from the [published aggregate](examples/c3c/aggregate.json) or [R4A](Fortitude-R4A.md).

- **F and B on two dates in September 2017.** B triggered its halt at the close on 27 September, with F at 93.219 and B at 92.840. F was 0.38 points ahead. On 28 September B sold its remaining positions and closed at 92.606, while F closed at 93.526. F was then 0.92 points ahead. Both figures are correct for their own date. B stayed in cash from there, F kept trading until its own halt in September 2018, and the final gap became −1.09 points. That gap arose while only F was exposed to the market.
- **Terminal returns cannot rank the arms or the factors.** Of 528 active books, 514 halted, on different dates. The omission results mix selection with halt timing.
- **O4 is unstable to execution time.** Removing F4 lost 8.07% at 09:20, with a September 2017 halt. With 09:25 execution as the only change, it never halted and made the largest gain of all active books. The discussion above omits this. The gain became a loss at 40 bp and under 58/60 coverage. O1 moved the other way, from +17.35% to −7.18%. O4 is not promoted. [All four settings are tabulated here](submission/BACKTEST-REPORT.md#removing-one-factor-from-the-portfolio).
- **The cohort table mixes two sets of dates.** F and B use the same 82 complete cohorts out of 89 admitted. M and U use 106 out of 115, which include dates the gate vetoed or could not assess. The F and M means of 0.402% and 0.462% are therefore not a same-date comparison. On the 82 shared cohorts R4A reports F behind B by 24.80 bp and behind M by 34.61 bp after limits and fees. Both 95% intervals include zero.
