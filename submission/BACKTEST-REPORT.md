# Fortitude | Historical development report

**The full five-factor system lost 8.48% after costs in its primary development simulation.** It trailed the F1-only baseline by 1.09 percentage points and ordinary momentum by 1.43. The separate test of stock choices was inconclusive. **The final unseen test has not been run.**

These results use as-stored prices and assumed fills. Historical membership, corporate actions, rupee units and executable liquidity are unverified, so they do not measure investable performance.

Evidence is taken from commit [`51b166a`](https://github.com/jaikaushik-prog/damroo-ai/commit/51b166a). The later [R4A diagnosis](../Fortitude-R4A.md) at `1b64b8d` is reported in its own section because it was designed after the results were known.

## Summary for the brief

| Asked for | Result, primary setting |
|---|---|
| Profit by period | 2016: −1.54% · 2017: −1.91% · 2018: −5.24% · 2019–2021: 0.00%, halted. [Monthly figures](#monthly-performance) |
| Win rate | 86 of 172 sales profitable after costs, 50.0% |
| Largest drawdown | −8.67% |
| Against the 1% monthly target | Met in 2 of 65 months, 3.1% |
| Against the 0.5% planned loss per trade | Exceeded on 18 of 172 sales |
| Against the 8% overall loss limit | Triggered on 24 September 2018. Trading stopped |
| Trading costs | 20 bp per side in the primary run, stressed to 40 bp plus 10 bp slippage |
| Unseen data | 2022 onwards kept back. **Final test pending** |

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

F was tested at 48 settings. **Every one lost money and halted.**

**These returns cannot rank the arms.** They held different amounts of cash and halted on different dates. An [independent audit](../review_tests/A3E-verification.md) passed the accounting and execution but rejected any ranking of factors or stock selection from these totals. F against B shows why:

| Date | F | B | F minus B | What happened |
|---|---:|---:|---:|---|
| 27 September 2017 | 93.219 | 92.840 | +0.38 | B's drawdown halt triggered at the close |
| 28 September 2017 | 93.526 | 92.606 | +0.92 | B sold its last positions |
| 31 December 2021 | 91.518 | 92.606 | −1.09 | F had kept trading until September 2018 while B sat in cash |

F was ahead when B stopped, and the final shortfall arose afterwards. This does not show that F is better. On shared decisions it [trailed B](#same-date-comparison).

**Passive context.** An arbitrary ten-stock basket finished at 833.70 from 100, with a 45.01% drawdown and 54.02% of its value in one stock. Survivorship and unverified adjustments make it unsuitable as a benchmark, but F was far below it on the same data.

## Costs

F traded 19.22 times its starting value and paid 3.84 units in fees from a starting value of 100. Prices moved against it by a further 4.64 units, so fees were not the only cause of the loss.

| Setting, strict coverage, 09:20 | F net return | F minus B |
|---|---:|---:|
| 20 bp per side | −8.48% | −1.09 pp |
| 20 bp plus 5 bp slippage | −9.06% | −2.53 pp |
| 20 bp plus 10 bp slippage | −9.94% | −3.07 pp |
| 40 bp per side | −8.42% | −1.19 pp |

The 40 bp loss is slightly smaller because that book halted a year earlier. Across the 24 ATR-sized settings F beat B once, by 0.57 points, and never beat M or U. With equal sizing it beat B and M in none of 24. These rates are scenarios. We have not checked them against actual charges, spreads or market impact.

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

### Same-date comparison

C3C also measured complete five-session cohorts, after limits and fees and without stops or the halt. Its table mixes two sets of dates:

| Arms | Complete cohorts | Dates included | Mean return |
|---|---:|---|---|
| F and B | 82 of 89 | Admitted by the gate | F 0.402%, B 0.650% |
| M and U | 106 of 115 | Also includes vetoed dates and dates without enough gate history | M 0.462%, U 0.204% |

F's 0.402% should not be compared with M's 0.462%. [R4A](../Fortitude-R4A.md) compared them on the same 82 cohorts:

| Same 82 cohorts, after limits and fees | Difference | 95% interval |
|---|---:|---|
| F minus B | −24.80 bp | −69.19 to +19.60 |
| F minus M | −34.61 bp | −76.69 to +7.47 |

F trailed both, and both intervals include zero.

## Did each factor help?

| Factor | Why we chose it | What the tests show |
|---|---|---|
| F1 Market-adjusted momentum | Raw momentum can be hidden market exposure | Not shown to help. Choosing by F1 trailed raw momentum by 8.46 bp on 110 dates |
| F2 Durability | A gain from one burst may not last | The most encouraging, but inconclusive. It added 24.02 bp to the other three and −1.96 bp to F1 alone |
| F3 Persistent defence | Early strength in a shock can fade | Adverse evidence, uncertain. It added 15.16 bp to F1 and F2, but −22.99 bp once F4 was included |
| F4 Recovery strength | Holding a gain through a round trip may show demand | Inconclusive. It added 11.54 bp to F1 and F2, but −26.61 bp once F3 was included |
| F5 Market stability | Momentum entries may fail in stressed markets | Inconclusive. It avoided five losing baskets and missed four gains |

Figures are gross five-session differences at 60/60 coverage from [R3B](../Fortitude-R3B.md) and [R3C](../Fortitude-R3C.md). All five predeclared verdicts were inconclusive.

### Removing one factor from the portfolio

Net return at 20 bp with ATR sizing and no slippage:

| Removed | 60/60, 09:20 | 60/60, 09:25 | 58/60, 09:20 | 58/60, 09:25 |
|---|---:|---:|---:|---:|
| Nothing (F) | −8.48% | −7.46% | −8.69% | −9.03% |
| F1 | +17.35% | −7.18% | +3.23% | −7.84% |
| F2 | −9.79% | −9.19% | −9.79% | −9.19% |
| F3 | +31.19% | +33.58% | −7.79% | −8.55% |
| F4 | −8.07% | **+34.34%** | −8.22% | −8.09% |
| F5 | −5.52% | −6.29% | −5.96% | −5.31% |

**These results are unstable and do not identify a better system.**

- **F4 depends on five minutes.** At 09:20 the version without F4 halted in September 2017 and lost 8.07%. At 09:25 it never halted and gained 34.34%, the best of all 528 active books. Execution time was the only setting that changed. At 40 bp the 09:25 version lost 8.22%.
- **F1 depends on it in the opposite direction.** The gain at 09:20 became a loss at 09:25.
- **F3 depends on the coverage rule.** Its gain appears at both times under 60/60 and at neither under 58/60. With equal sizing at 09:20 and 20 bp it lost 6.93%.
- **Gains are rare.** Of 528 active books, 18 made money, all without F1, F3 or F4, and 16 of them under 60/60 coverage.

We did not adopt any of these versions. They were seen after the results, on overlapping runs of one history.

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
| Validation, 2022–2023 | **Pending.** Needs Jai's release |
| Reserved evaluation, 2024–2025 | **Pending.** Needs a later, separate release. Must be described as outcome-unseen, not pristine |
| Historical data adapter for both | **Pending.** Not built. The [runner](../Fortitude-C4A.md) has been rehearsed on synthetic data only |
| Verified identity, corporate actions, units and liquidity | **Unavailable** |
| Protocol's primary adjusted-return test (P03 §11C) | **Done on development data. Not passed.** See R4A above |
| Portfolio-level random-ranking and longer-momentum controls | **Not run.** R3B has a gross random-ranking check |
| Other four weekly start offsets | **Not run** |
| Hidden Markov gate, HAR-RV sizing, ICIR weights | **Deferred** |

## Verification

For this report I recomputed the table values above from the [published aggregate](../examples/c3c/aggregate.json), including F's volatility, Sharpe ratio, drawdown and compounded months. The historical simulation itself needs private data and **was not rerun here**. C3C reports two identical full runs, and R4A reports reproducing the aggregate exactly. The [A3E audit](../review_tests/A3E-verification.md) independently checked C3C's code and published figures, but could not rerun the private data. R4A figures are taken from its report and have no independent review on `main`. Test results are in [READINESS.md](READINESS.md#checks-run-for-this-package).
