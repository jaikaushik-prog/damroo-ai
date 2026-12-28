# Fortitude | Historical development report

**The full five-factor system lost 8.48% after costs in its primary development simulation.** It trailed the F1-only baseline by 1.09 percentage points and ordinary momentum by 1.43. The separate test of stock choices was inconclusive. No out-of-sample test has been run.

These results use as-stored prices and assumed fills. Historical membership, corporate actions, rupee units and executable liquidity are unverified, so they do not measure investable performance.

Evidence is taken from commit [`51b166a`](https://github.com/jaikaushik-prog/damroo-ai/commit/51b166a). The later [R4A diagnosis](../Fortitude-R4A.md) at `1b64b8d` is reported in its own section because it was designed after the results were known.

## Data

| Item | Value |
|---|---|
| Source | 497 five-minute NSE equity CSV files with date, OHLC and volume |
| Development period | 2 February 2015 to 31 December 2021, 47,913,984 rows |
| Portfolio period | 8 August 2016 to 31 December 2021, 1,338 trading dates |
| Labels retained | 446, of which 407 had complete scores at some point |
| Missing sessions | 18 scheduled dates, 17 of them on a repeating 101-day pattern. Never filled |
| Validation, 2022–2023 | Not opened for performance |
| Reserved, January 2024 to August 2025 | Not opened for performance. An early quality scan read these files, so they are **not pristine** |

Sources: [C1](../outputs/C1.md), [C1B](../outputs/C1B.md), [C1C](../outputs/C1C.md), [C3C](../Fortitude-C3C.md).

## Method

1. After each fifth session, score stocks on F1–F4 using past data only. At least 60 names need all four scores.
2. Keep the top 30% by F1 with a positive score. Rank them by the equal average of four percentile ranks and take up to ten.
3. F5 blocks new entries when market variance is above its 80th percentile **and** fewer than 40% of stocks are above their 50-day average.
4. Enter at the next session's 09:20 bar close and exit five sessions later.
5. Apply a 2% entry limit, a two-ATR stop, a 10% position cap, a 0.5% planned risk budget and a permanent halt at an 8% confirmed drawdown.

The [protocol and full grid](../examples/c3c/PROTOCOL.md) were committed before any portfolio outcome was seen. The hidden Markov model planned for F5 was deferred, so F and its simple-gate control R are the same system here.

**Arms.** M is raw momentum. MG adds the gate. B uses F1 with the gate and is the primary baseline. F is the full system. U is F without the gate. O1–O5 each remove one factor.

## Three separate studies

| Study | Question | Outcome |
|---|---|---|
| [C3B](../Fortitude-C3B.md) | Can a portfolio be run on verified inputs? | No. 0 of 267 decisions were formally eligible, and results were left null |
| [R3B](../Fortitude-R3B.md) and [R3C](../Fortitude-R3C.md) | Do four factors choose better stocks than F1, before costs? | Inconclusive |
| [C3C](../Fortitude-C3C.md) | What happens with costs, stops and assumed fills? | F lost 8.48% |

Their numbers answer different questions and should not be combined.

## Primary result

Settings: 60/60 coverage, 09:20 IST, 20 bp per side, no added slippage, ATR sizing. Holding cash at zero interest would have returned 0%.

| Arm | Net return | Max drawdown | Sharpe | Mean exposure | Months ≥1% | Halted |
|---|---:|---:|---:|---:|---:|---|
| M, raw momentum | −7.06% | −9.96% | −0.50 | 1.49% | 0/65 | Nov 2016 |
| MG, momentum with gate | −8.45% | −9.04% | −0.55 | 1.51% | 0/65 | Jun 2017 |
| B, F1 with gate | −7.39% | −8.92% | −0.45 | 1.75% | 0/65 | Sep 2017 |
| **F, full system** | **−8.48%** | **−8.67%** | **−0.35** | **4.77%** | **2/65** | **Sep 2018** |
| U, F without gate | −5.52% | −8.62% | −0.13 | 8.80% | 4/65 | Sep 2018 |

The arms held different amounts of cash and halted on different dates, so these gaps do not isolate stock-selection skill. F was tested at 48 settings. **Every one lost money and halted.**

**Passive context.** An arbitrary ten-stock basket finished at 833.70 from 100, with a 45.01% drawdown and 54.02% of its value in one stock. Survivorship and unverified adjustments make it unsuitable as a benchmark, but F was far below it on the same data.

## Costs

F traded 19.22 times its starting value and paid 3.84 units in fees from a starting value of 100. Prices moved against it by a further 4.64 units, so fees were not the only cause of the loss.

| Setting, strict coverage, 09:20 | F net return | F minus B |
|---|---:|---:|
| 20 bp per side | −8.48% | −1.09 pp |
| 20 bp plus 5 bp slippage | −9.06% | −2.53 pp |
| 20 bp plus 10 bp slippage | −9.94% | −3.07 pp |
| 40 bp per side | −8.42% | −1.19 pp |

The 40 bp loss is slightly smaller because that book halted a year earlier. Across the 24 ATR-sized settings F beat B once, by 0.57 points, and never beat M or U. With equal sizing it beat B and M in none of 24. An independent review estimated statutory charges at roughly 11–12 bp per fill, unverified, so [40 bp may be the more realistic case](../review_tests/A3D-verification.md).

## Monthly performance

F had 5 positive months, 7 negative months and 53 at zero. All 39 months after the halt were cash.

| Year | Nonzero monthly returns, % | Year, % |
|---|---|---:|
| 2016 (from Aug) | Sep −2.215 · Oct +0.958 · Nov −0.176 · Dec −0.085 | −1.54 |
| 2017 | Jun −3.052 · Sep −1.968 · Oct +3.207 | −1.91 |
| 2018 | Jan −1.161 · Apr +3.187 · Jul +0.705 · Aug +0.219 · Sep −7.943 | −5.24 |
| 2019–2021 | None. Halted | 0.00 |

The yearly figures compound the published monthly values. Every arm and setting is in the [aggregate JSON](../examples/c3c/aggregate.json).

## Risk

- **The halt.** The confirmed peak was 100.21 on 8 September 2016. On 21 September 2018 value fell from 95.39 to 92.51 in one session. On 24 September it closed at 91.53, below 92% of the peak. The remaining positions were sold and trading stopped.
- **Stops slipped.** Of 50 stop sales, 27 filled below the stop, by 3.24 units in total. Eighteen of 172 sales lost more than their planned budget.
- **Blind spots.** Four closes lacked a confirmed value, and 2,760 held five-minute slots had no supported price. Some stop breaches may be hidden.
- **The gate.** At strict coverage, vetoes avoided five losing baskets averaging −550 bp and missed four gains averaging +390 bp. Nine cases are too few to judge.

## Did the extra factors choose better stocks?

This test ignores costs, stops and cash. It compares five-session returns on the same dates.

| Coverage rule | Dates | F minus B | 95% interval |
|---|---:|---:|---|
| 60/60, primary | 110 | **−13.40 bp** | −57.07 to +30.27 |
| 58/60, sensitivity | 255 | +6.70 bp | −27.31 to +40.70 |

The positive sensitivity figure comes from its extra dates. On the 110 shared dates, 58/60 averaged −20.45 bp. All five predeclared factor verdicts were inconclusive.

## Ablation

Each row removes one factor at the primary settings, then repeats under 58/60 coverage.

| Removed | 60/60 net | 58/60 net | What it suggests |
|---|---:|---:|---|
| Nothing (F) | −8.48% | −8.69% | Reference |
| F1 | +17.35% | +3.23% | The momentum screen may have hurt |
| F2 | −9.79% | −9.79% | F2 helped slightly here |
| F3 | **+31.19%** | **−7.79%** | F3 hurt in one sample. The result was unstable |
| F4 | −8.07% | −8.22% | Little difference |
| F5 | −5.52% | −5.96% | The gate did not help returns |

**This is evidence against the full design.** At the primary setting, removing any factor except F2 did better. We did not promote the F3 omission. It was found after the fact, changed sign with coverage, and avoided the halt that ended F's trading. With equal sizing at the same time and cost it lost 6.93%. Of 528 active books, 18 made money and 16 of those used strict coverage. All 18 omitted F1, F3 or F4.

The choice test agrees in part. Adding F2 to the other three contributed +24.02 bp, but adding it to F1 alone contributed −1.96 bp. Adding F3 and F4 together contributed −11.44 bp.

## Why it lost: later diagnosis

[R4A](../Fortitude-R4A.md) reproduced the full simulation, then examined the loss. It is exploratory and changes none of the results above.

- **Losses were concentrated.** September 2018 made up 48% of all losing-month losses. Individual stop sales lost 19.49 units, partly offset by other sales.
- **The halt kept F in cash but did not cause the original loss.** With only the halt disabled, F returned +7.78%, F1 alone +23.49% and raw momentum +20.62%. F still ranked behind both, and its drawdown grew to 9.80%.
- **The adjusted test did not pass.** F minus B had an estimated intercept of −0.304 bp a day, with a 95% interval of −1.637 to +1.029. The protocol required a positive lower bound.
- **F3 has adverse evidence, with considerable uncertainty.** Its apparent harm depends heavily on halt timing and a few periods.

The halt-free figures are a diagnostic, not an alternative result for this strategy.

## Pending or not done

| Item | Status |
|---|---|
| Validation, 2022–2023 | **Pending.** Needs Jai's release and an approved data adapter. The [runner](../Fortitude-C4A.md) is rehearsed on synthetic data only |
| Reserved evaluation | **Pending.** Must be described as outcome-unseen, not pristine |
| Verified identity, corporate actions, units and liquidity | **Unavailable** |
| Protocol's primary adjusted-return test (P03 §11C) | **Done on development data. Not passed.** See R4A above |
| Portfolio-level random-ranking and longer-momentum controls | **Not run.** R3B has a gross random-ranking check |
| Other four weekly start offsets | **Not run** |
| Hidden Markov gate, HAR-RV sizing, ICIR weights | **Deferred** |

## Verification

For this report I recomputed the table values above from the [published aggregate](../examples/c3c/aggregate.json), including F's volatility, Sharpe ratio, drawdown and compounded months. The historical simulation itself needs private data and **was not rerun here**. C3C reports two identical full runs, and R4A reports reproducing the aggregate exactly. R4A figures here are taken from its report. Test results are in [READINESS.md](READINESS.md#checks-run-for-this-package).
