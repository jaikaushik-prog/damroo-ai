# Fortitude | Backtest report

**The original system, W0, lost 8.48% after costs in development, 2016–2021.** It trailed the F1-only baseline by 1.09 percentage points and ordinary momentum by 1.43. The separate test of stock choices was inconclusive.

**In validation, 2022–2023, W0 lost 1.73%.** It trailed F1 alone by 1.37 points and beat raw momentum by 0.36. The experiment, **WG, gained 2.65%**, but the main 95% interval for its daily lead over W0 includes zero. Every portfolio hit its loss limit and stopped by February 2023.

We claim no trading edge from either period. The 2024–2025 test is sealed.

This report keeps the two periods apart: [development](#summary-for-the-brief) first, then [validation](#validation-results-20222023).

These results use as-stored prices and assumed fills. Historical membership, corporate actions, rupee units and executable liquidity are unverified, so they do not measure investable performance.

Evidence is taken from commit [`51b166a`](https://github.com/jaikaushik-prog/damroo-ai/commit/51b166a). Later studies have their own sections because they were designed after the results were known: the [R4A diagnosis](../Fortitude-R4A.md), the [R4C weighting experiment](../Fortitude-R4C.md) and its [R4D follow-up](../Fortitude-R4D.md).

**Which system is which.** Every development headline is for **the original equal-weight system**. The development studies call it **F**. [R4C](#experimental-challenger-group-balanced-weights) and validation call the same system **W0**. **WG** is an experimental challenger with different factor weights. It is not our submitted system.

## Summary for the brief

Development period only.

| Asked for | Result, primary setting |
|---|---|
| Profit by period | 2016: −1.54% · 2017: −1.91% · 2018: −5.24% · 2019–2021: 0.00%, halted. [Monthly figures](#monthly-performance) |
| Win rate | 86 of 172 sales profitable after costs, 50.0% |
| Largest drawdown | −8.67% |
| Against the 1% monthly target | Met in 2 of 65 months, 3.1% |
| Against the 0.5% planned loss per trade | Exceeded on 18 of 172 sales |
| Against the 8% overall loss limit | Triggered on 24 September 2018. Trading stopped |
| Trading costs | 20 bp per side in the primary run, stressed to 40 bp plus 10 bp slippage |
| Unseen data | 2022–2023: run once. W0 lost 1.73%. [Validation results](#validation-results-20222023). 2024–2025: **sealed, not run** |

## Data

| Item | Value |
|---|---|
| Source | 497 five-minute NSE equity CSV files with date, OHLC and volume |
| Development period | 2 February 2015 to 31 December 2021, 47,913,984 rows |
| Portfolio period | 8 August 2016 to 31 December 2021, 1,338 trading dates |
| Labels retained | 446, of which 407 had complete scores at some point |
| Missing sessions | 18 scheduled dates, 17 of them on a repeating 101-day pattern. Never filled |
| Validation, 2022–2023 | Run once on 28 December 2026. [Results](#validation-results-20222023) |
| Reserved, 1 January 2024 to 26 August 2025 | Sealed. Not opened for performance. An early quality scan read these files, so they are **not pristine** |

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

F was tested at 48 settings. **Every one lost money and halted.** The main setting under both data rules:

| Main setting | 60/60, strict | 58/60, relaxed |
|---|---:|---:|
| F net return | −8.48% | −8.69% |
| M net return, raw momentum | −7.06% | −5.44% |
| F minus B | −1.09 pp | −1.75 pp |
| F minus M | −1.43 pp | −3.25 pp |
| WG minus F, experiment | +32.78 pp | −0.48 pp |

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

## Experimental challenger: group-balanced weights

F3 and F4 both measure how a stock holds up when the market falls, so equal votes give that idea half the total. [R4C](../Fortitude-R4C.md) tested one fixed alternative after the main results were known.

| | F, equal weights | WG, group-balanced |
|---|---|---|
| Role | **Frozen baseline and submitted system** | Experiment only |
| Weights, F1 / F2 / F3 / F4 | ¼, ¼, ¼, ¼ | ⅓, ⅓, ⅙, ⅙ |
| Rules, costs, gate, stops and halt | The same | The same |
| Rule fixed before | Any portfolio result | The WG results, but after F's results were known |

**WG gained under one coverage rule and lost under the other.** Both runs use 09:20, 20 bp per side and no slippage:

| Coverage | WG net | F net | WG max drawdown | WG months ≥1% | WG halt |
|---|---:|---:|---:|---:|---|
| 60/60, strict | **+24.29%** | −8.48% | −5.62% | 14/65 | None |
| 58/60, sensitivity | **−9.17%** | −8.69% | −9.17% | 0/65 | 27 Sep 2017 |

| WG net return by year | 2016 (from Aug) | 2017 | 2018 | 2019 | 2020 | 2021 |
|---|---:|---:|---:|---:|---:|---:|
| 60/60 | −2.23% | +0.21% | +4.37% | +6.06% | +11.21% | +3.05% |
| 58/60 | −2.23% | −7.10% | 0.00% | 0.00% | 0.00% | 0.00% |

Across all fee, slippage and timing settings, WG made money in 11 of 12 strict runs. It lost money and halted in all 12 runs at 58/60. These runs share one history, so they are not 24 independent tests.

### How much came from the halt

The permanent halt made the strict gap much larger. F triggered its halt on 24 September 2018. WG did not, and kept trading.

| Strict coverage | WG | F | WG's lead |
|---|---:|---:|---:|
| Change by F's halt trigger | −2.01 | −8.47 | 6.46 |
| Change afterwards | +26.31 | −0.01 | 26.32 |
| Final | +24.29 | −8.48 | 32.78 |

Figures are units from a starting value of 100, so they equal percentage points. Differences use unrounded values.

- **About 80% of the lead came after F stopped.** WG averaged 19.59% invested from then on, while F was in cash.
- **Both were losing at that point.** WG lost less in September 2018, 3.30 units against 7.90, and so stayed above the 8% limit.
- **At 58/60 the sequence reversed.** WG was 0.56 ahead when F triggered, lost more over the next two sessions, then halted too and finished 0.48 behind.

A few early decisions determined who was still trading during the later gains. The final returns therefore cannot show that WG chooses better stocks.

### Why the coverage rules disagree

[R4D](../Fortitude-R4D.md) traced the gap between WG's own two runs. The relaxed rule accepts stocks with 58 valid days out of 60, which opens extra trading dates.

| Strict WG's lead over 58/60 WG | Points |
|---|---:|
| At the 58/60 halt trigger, 27 September 2017 | 3.35 |
| Added afterwards | 30.11 |
| Final gap | 33.47 |

- **Two extra investments used up the loss room.** They cost the 58/60 run 3.46 units, and one of them made up 93% of that. On the 11 admitted dates both runs shared up to the trigger, WG chose the same stocks in the same order.
- **Most of the gap came later.** About 90% of it appeared after the trigger, almost all while the 58/60 run was in cash.
- **Ranking barely changed.** On 82 shared dates the two runs differed by 0.19 bp after fees.

So the result depends heavily on which dates are tradable and on one loss limit. R4D measures when the gap arose. It cannot say what the halted run would have earned.

### Did WG choose better stocks?

This comparison uses the same dates for every arm, after entry limits and fees, without stops or the halt:

| WG minus | 60/60, 82 dates | 95% interval | 58/60, 101 dates | 95% interval |
|---|---:|---|---:|---|
| F, equal weights | +25.61 bp | −0.32 to +51.54 | +17.55 bp | −7.58 to +42.69 |
| B, F1 alone | +0.82 bp | −45.32 to +46.95 | +10.21 bp | −41.88 to +62.29 |
| M, raw momentum | −9.00 bp | −56.13 to +38.13 | +5.11 bp | −44.44 to +54.66 |

- **Against F, WG looks better, but this is not settled.** The intervals above include zero. A second method for the strict case gives +0.01 to +52.14, which just excludes it.
- **Against simpler choices, there is no clear gain.** On strict dates WG matched F1 alone and trailed raw momentum.
- **The entry limit matters.** Before limits and fees, the strict lead over F was 12.27 bp. Limits alone raised it to 25.57 bp.

### What the uncertainty means

R4C also applied the protocol's risk-adjusted test to daily returns, WG minus F:

| Coverage | Estimate a day | 95% interval |
|---|---:|---|
| 60/60 | +1.488 bp | −0.467 to +3.442 |
| 58/60 | −0.154 bp | −0.427 to +0.119 |

**WG did not pass.** The protocol needed a lower bound above zero. One month, February 2021, supplied 8.88 of the 32.78-point strict lead.

**Our reading.** WG was a reasonable idea to test on unseen data. These development results are not evidence of a profitable strategy, and we kept the equal-weight baseline. The dashboard shows this comparison on its [Weighting screen](../dashboard/README.md#group-weighting-and-coverage). C4C later reproduced R4C's tables, but neither R4C nor R4D has an independent review.

## Recovery after a halt: synthetic research only

[A4B](../review_tests/A4B-recovery.md) designed and tested a limited restart after an 8% drawdown. **It has only been run on invented prices.** It has no historical result, is not part of F or WG, and nothing in this report uses it. Its author warns that a historical run would be a case study, because we already know prices rose after the halts.

## Validation results, 2022–2023

Validation was run once on 28 December 2026, with the rules fixed first. Read this section on its own. These returns must not be added to the development returns.

### What validation showed

All figures use the main setting unless stated: 60/60, 09:20 IST, 20 bp per side, no added slippage.

**Profitability.** W0 lost 1.73% and lost money in all 24 settings. WG gained 2.65%, about 1.32% a year, and made money in 11 of 24. W0 earned 1.35 units before costs and paid 3.08 in fees, so costs turned a small gain into a loss.

**Against simpler choices.** W0 trailed F1 alone in all 24 settings, so the extra factors with equal votes did not help. It beat raw momentum in 12 of 24. WG beat W0 and raw momentum in all 24, and F1 alone in 14, including all 12 at 60/60.

**Monthly target.** Both W0 and WG reached 1% in 3 of 24 months. Most later months were cash, and we count them as misses.

**Risk and the permanent halt.** All 120 portfolios lost 8% from their peak and stopped for good, between 21 December 2022 and 22 February 2023. W0 then sat in cash for 11 months and WG for 10. WG was not safer: its worst fall was 8.25%, against 8.16%. W0 exceeded its planned loss on 12 of 140 sales and WG on 13 of 144.

**When WG's lead appeared.** WG was 4.83 points ahead when W0 halted and lost 0.45 of that afterwards. In development it was the other way round: about 80% of the lead came after the halt. The largest single month, August 2022, gave 2.22 of the 4.38 points.

**Costs.** WG's gain depends on cheap trading. At 20 bp per side it made money in 10 of 12 settings. At 40 bp it made money in 1 of 12.

**Statistical uncertainty.** WG's average lead over W0 was 0.93 bp a day, with a 95% interval of −0.32 to +2.19 bp. A second method gives −0.09 to +2.45. Both include zero. At 58/60 the methods disagree: −0.03 to +2.46 and +0.23 to +2.69. None of these is the protocol's formal test, which needs data the runner does not export.

**Stock choice.** On the same 31 dates, WG's picks averaged 16.37 bp better than W0's after fees, but both averages were losses. WG's picks trailed F1 alone by 8.86 bp and raw momentum by 3.61. The portfolio result therefore does not show that WG chooses better stocks than simpler methods.

**Our reading.** WG met the rule set beforehand: it made money and beat W0. It did so under both data rules, unlike in development. That is a reason to keep studying it. It is not a reason to trade it, and W0 stays our submitted system.

**Data quality.** Five of 494 sessions had no data, and every portfolio had one or two closes without a confirmed value, so results are provisional. Prices, adjustments, survivorship and fills are unverified.

### How validation was run

| Step | Record |
|---|---|
| Rules fixed first | [R5A](../Fortitude-R5A.md) and Jai's decisions [D15–D18](../DECISIONS.md#changes) |
| Independent checks | [Readiness audit](../review_tests/A4F-readiness.md) of the runner, and a [calendar sign-off](../review_tests/A4G-signoff.md) using timestamps only |
| Approval | Jai's written approval for one run, recorded as a [single registry line](https://github.com/jaikaushik-prog/damroo-ai/commit/65e8031) |
| Run | [C4C](../Fortitude-C4C.md) ran once, with no retry or tuning. An earlier launch attempt stopped before the runner started |
| Checks on the output | [C5A](https://github.com/jaikaushik-prog/damroo-ai/commit/4f96a99) records that the receipt, [reconciliation](EVALUATION-REPORTING.md) and [calendar checks](../r5b/README.md) passed. Jai then approved the [published export](../examples/c5b/README.md), which is the source of every validation figure here |

The run covers W0, the experiment WG, F1 alone (B), raw momentum (M) and raw momentum with the F5 gate (MG). It starts each portfolio at 100. [C4B](../Fortitude-C4B.md), which tests the factor removals, was **not** run, so validation cannot show whether each factor helped.

### Rules for reading the result

These rules were fixed before the run:

- **The main comparison is WG minus W0** after costs at 60/60 (D15). W0 stays our submitted system.
- **WG counts as a profitable improvement only if it both makes money and beats W0.** Beating W0 while losing money is only a smaller loss.
- **Validation describes. It cannot prove an edge.** The formal test needs a daily market series that [neither runner outputs](EVALUATION-REPORTING.md#needs-something-neither-runner-has).
- **Limited evidence was expected, and that is what we got.** Before the run, our audit [predicted](../review_tests/A4F-readiness.md#calendar-sign-off-for-r5d) that at most 35 of 98 decisions could pass the strict 60/60 rule, if the missing days in our data kept their earlier pattern. The actual number was 35.

<!-- VALIDATION TABLES: START -->
### Portfolio results

Main setting: 09:20 IST, 20 bp per side, no added slippage, ATR sizing. Each portfolio starts again at 100. **60/60 is the primary rule.**

| Coverage | Portfolio | Net return | Largest drawdown | Sharpe | Average invested | Halt |
|---|---|---|---|---|---|---|
| 60/60 | **W0**, original system | −1.73% | −8.16% | −0.19 | 11.79% | 30 Jan 2023 |
| 60/60 | WG, experiment | +2.65% | −8.25% | 0.23 | 11.69% | 13 Feb 2023 |
| 60/60 | B, F1 only | −0.36% | −8.32% | −0.04 | 9.00% | 27 Jan 2023 |
| 60/60 | M, raw momentum | −2.10% | −8.30% | −0.18 | 10.82% | 22 Feb 2023 |
| 60/60 | MG, momentum with gate | −2.84% | −8.67% | −0.30 | 9.51% | 21 Feb 2023 |
| 58/60 | **W0**, original system | −4.38% | −9.26% | −0.40 | 11.70% | 22 Dec 2022 |
| 58/60 | WG, experiment | +1.27% | −8.82% | 0.10 | 11.68% | 22 Dec 2022 |
| 58/60 | B, F1 only | +0.65% | −9.36% | 0.06 | 9.24% | 22 Dec 2022 |
| 58/60 | M, raw momentum | −5.68% | −9.79% | −0.45 | 9.87% | 23 Dec 2022 |
| 58/60 | MG, momentum with gate | −0.48% | −8.46% | −0.04 | 9.26% | 22 Dec 2022 |

### Against the benchmarks

Differences in net return. Cash at zero interest would have returned 0%.

| Comparison | 60/60 | 58/60 |
|---|---|---|
| WG minus W0, primary | +4.38 pp | +5.64 pp |
| WG minus B | +3.01 pp | +0.62 pp |
| WG minus M | +4.74 pp | +6.95 pp |
| W0 minus B | −1.37 pp | −5.02 pp |
| W0 minus M | +0.36 pp | +1.31 pp |

### Profit by year

| Coverage | Portfolio | 2022 | 2023 |
|---|---|---|---|
| 60/60 | **W0**, original system | +2.14% | −3.79% |
| 60/60 | WG, experiment | +7.38% | −4.41% |
| 60/60 | B, F1 only | +3.07% | −3.33% |
| 60/60 | M, raw momentum | +2.36% | −4.36% |
| 60/60 | MG, momentum with gate | +1.81% | −4.57% |
| 58/60 | **W0**, original system | −4.38% | 0.00% |
| 58/60 | WG, experiment | +1.27% | 0.00% |
| 58/60 | B, F1 only | +0.65% | 0.00% |
| 58/60 | M, raw momentum | −5.68% | 0.00% |
| 58/60 | MG, momentum with gate | −0.48% | 0.00% |

### Monthly target

The target was 1% a month. Months in cash count as misses.

| Coverage | Portfolio | Months ≥1% | Up | Down | Flat | Not measured |
|---|---|---|---|---|---|---|
| 60/60 | **W0**, original system | 3/24 | 4 | 4 | 16 | 0 |
| 60/60 | WG, experiment | 3/24 | 4 | 5 | 15 | 0 |
| 60/60 | B, F1 only | 3/24 | 5 | 3 | 16 | 0 |
| 60/60 | M, raw momentum | 3/24 | 6 | 4 | 14 | 0 |
| 60/60 | MG, momentum with gate | 3/24 | 5 | 4 | 15 | 0 |
| 58/60 | **W0**, original system | 3/24 | 3 | 5 | 16 | 0 |
| 58/60 | WG, experiment | 3/24 | 3 | 5 | 16 | 0 |
| 58/60 | B, F1 only | 4/24 | 5 | 3 | 16 | 0 |
| 58/60 | M, raw momentum | 3/24 | 5 | 4 | 15 | 0 |
| 58/60 | MG, momentum with gate | 3/24 | 5 | 3 | 16 | 0 |

### Risk and activity

| Coverage | Portfolio | Winning sales | Stop sales | Sales beyond planned loss | Profit before costs | Fees | Closes not confirmed | Unresolved holdings |
|---|---|---|---|---|---|---|---|---|
| 60/60 | **W0**, original system | 72/140 | 35 | 12/140 | +1.35 | 3.08 | 1 | 0 |
| 60/60 | WG, experiment | 79/144 | 33 | 13/144 | +5.71 | 3.07 | 1 | 0 |
| 60/60 | B, F1 only | 71/125 | 31 | 7/125 | +1.73 | 2.10 | 1 | 0 |
| 60/60 | M, raw momentum | 82/156 | 37 | 12/156 | +0.39 | 2.48 | 2 | 0 |
| 60/60 | MG, momentum with gate | 74/137 | 33 | 9/137 | −0.58 | 2.26 | 1 | 0 |
| 58/60 | **W0**, original system | 74/153 | 44 | 13/153 | −1.14 | 3.24 | 1 | 0 |
| 58/60 | WG, experiment | 81/150 | 39 | 15/150 | +4.29 | 3.02 | 1 | 0 |
| 58/60 | B, F1 only | 80/145 | 36 | 10/145 | +2.96 | 2.31 | 1 | 0 |
| 58/60 | M, raw momentum | 76/164 | 47 | 15/164 | −3.32 | 2.36 | 2 | 0 |
| 58/60 | MG, momentum with gate | 78/144 | 38 | 11/144 | +1.76 | 2.24 | 1 | 0 |

Profit before costs and fees are in units per 100 of starting value.

### Costs, timing and coverage

Net return at every fee, slippage and entry time.

| W0: fee + slippage | 60/60, 09:20 | 60/60, 09:25 | 58/60, 09:20 | 58/60, 09:25 |
|---|---|---|---|---|
| 20 + 0 bp | −1.73% | −2.35% | −4.38% | −4.31% |
| 20 + 5 bp | −3.19% | −2.38% | −5.36% | −5.03% |
| 20 + 10 bp | −3.08% | −2.98% | −5.22% | −5.58% |
| 40 + 0 bp | −4.18% | −4.00% | −6.81% | −6.92% |
| 40 + 5 bp | −5.50% | −4.64% | −7.70% | −7.48% |
| 40 + 10 bp | −5.34% | −5.19% | −7.51% | −7.98% |

| WG: fee + slippage | 60/60, 09:20 | 60/60, 09:25 | 58/60, 09:20 | 58/60, 09:25 |
|---|---|---|---|---|
| 20 + 0 bp | +2.65% | +2.64% | +1.27% | +1.02% |
| 20 + 5 bp | +1.78% | +2.19% | +0.14% | +0.49% |
| 20 + 10 bp | +1.10% | +1.60% | −0.04% | −0.17% |
| 40 + 0 bp | +0.39% | −0.23% | −1.52% | −1.85% |
| 40 + 5 bp | −0.82% | −0.01% | −2.56% | −2.68% |
| 40 + 10 bp | −0.91% | −0.50% | −2.71% | −3.31% |

| Settings | W0 made money | WG made money | WG beat W0 | WG did both | W0 halted | WG halted |
|---|---|---|---|---|---|---|
| 60/60 | 0/12 | 7/12 | 12/12 | 7/12 | 12/12 | 12/12 |
| 58/60 | 0/12 | 4/12 | 12/12 | 4/12 | 12/12 | 12/12 |
| All | 0/24 | 11/24 | 24/24 | 11/24 | 24/24 | 24/24 |

These settings share one history, so they are not independent tests.

### When the difference arose

| Coverage | Pair | First halt | Gap at that halt | Change afterwards | Largest single month | Which month |
|---|---|---|---|---|---|---|
| 60/60 | WG minus W0 | 30 Jan 2023 | +4.83 pp | −0.45 pp | +2.22 pp | 2022-08 |
| 60/60 | WG minus B | 27 Jan 2023 | +3.74 pp | −0.73 pp | −2.50 pp | 2022-03 |
| 60/60 | WG minus M | 13 Feb 2023 | +2.94 pp | +1.80 pp | −3.56 pp | 2023-01 |
| 60/60 | W0 minus B | 27 Jan 2023 | −1.24 pp | −0.13 pp | −1.95 pp | 2022-03 |
| 60/60 | W0 minus M | 30 Jan 2023 | −1.45 pp | +1.82 pp | +3.74 pp | 2023-02 |
| 58/60 | WG minus W0 | 22 Dec 2022 | +5.90 pp | −0.26 pp | +2.23 pp | 2022-08 |
| 58/60 | WG minus B | 22 Dec 2022 | +1.03 pp | −0.41 pp | −2.47 pp | 2022-03 |
| 58/60 | WG minus M | 22 Dec 2022 | +5.86 pp | +1.09 pp | +3.68 pp | 2022-02 |
| 58/60 | W0 minus B | 22 Dec 2022 | −4.87 pp | −0.15 pp | −1.92 pp | 2022-03 |
| 58/60 | W0 minus M | 22 Dec 2022 | −0.04 pp | +1.35 pp | +3.40 pp | 2022-02 |

### Statistical uncertainty

Average difference in daily return, with two kinds of 95% interval. A range that includes zero cannot tell the two portfolios apart.

| Coverage | Pair | Days (days that differ) | Mean a day | 95% HAC | 95% bootstrap |
|---|---|---|---|---|---|
| 60/60 | WG minus W0 | 491 (103) | +0.93 bp | −0.32 to +2.19 bp | −0.09 to +2.45 bp |
| 60/60 | WG minus B | 491 (103) | +0.58 bp | −1.19 to +2.34 bp | −1.09 to +2.55 bp |
| 60/60 | WG minus M | 489 (122) | +0.88 bp | −1.13 to +2.89 bp | −1.07 to +3.04 bp |
| 60/60 | W0 minus B | 491 (101) | −0.35 bp | −1.77 to +1.07 bp | −1.93 to +1.14 bp |
| 60/60 | W0 minus M | 489 (122) | −0.06 bp | −1.65 to +1.54 bp | −1.66 to +1.62 bp |
| 58/60 | WG minus W0 | 491 (107) | +1.22 bp | −0.03 to +2.46 bp | +0.23 to +2.69 bp |
| 58/60 | WG minus B | 491 (107) | +0.10 bp | −1.98 to +2.17 bp | −1.93 to +2.40 bp |
| 58/60 | WG minus M | 489 (115) | +1.36 bp | −0.88 to +3.60 bp | −0.75 to +3.77 bp |
| 58/60 | W0 minus B | 491 (107) | −1.12 bp | −2.92 to +0.68 bp | −3.15 to +0.72 bp |
| 58/60 | W0 minus M | 489 (115) | +0.14 bp | −1.83 to +2.11 bp | −1.87 to +2.20 bp |

### How much evidence there is

| Coverage | Decisions with enough data | Admitted by F5 | Blocked by F5 | W0 invested | WG invested |
|---|---|---|---|---|---|
| 60/60 | 35/98 | 31 | 4 | 20 | 21 |
| 58/60 | 95/98 | 41 | 5 | 21 | 21 |

### Did it choose better stocks?

Average five-session result on the same dates, after limits and 20 bp fees, without stops or halts. The export has no interval for these.

| Coverage | Complete dates | W0 | WG | B | M | WG minus W0 | WG minus B | WG minus M |
|---|---|---|---|---|---|---|---|---|
| 60/60 | 31/31 | −21.24 bp | −4.87 bp | +3.99 bp | −1.26 bp | +16.37 bp | −8.86 bp | −3.61 bp |
| 58/60 | 41/41 | −25.55 bp | −8.42 bp | +13.46 bp | +22.99 bp | +17.13 bp | −21.88 bp | −31.41 bp |

### Month by month, 60/60

| Month | W0 | WG | B | M | MG |
|---|---|---|---|---|---|
| 2022-01 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| 2022-02 | +2.12% | +2.22% | +0.75% | +1.17% | +1.17% |
| 2022-03 | −0.51% | −1.05% | +1.42% | +0.97% | +0.97% |
| 2022-04 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| 2022-05 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| 2022-06 | −1.31% | −0.27% | −2.63% | −2.11% | −2.11% |
| 2022-07 | +1.81% | +3.18% | +2.59% | +2.03% | +2.03% |
| 2022-08 | +2.63% | +4.71% | +4.20% | +2.98% | +2.98% |
| 2022-09 | −2.75% | −1.80% | −3.50% | −2.93% | −3.45% |
| 2022-10 | 0.00% | 0.00% | 0.00% | +0.01% | 0.00% |
| 2022-11 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| 2022-12 | +0.24% | +0.33% | +0.44% | +0.35% | +0.35% |
| 2023-01 | −3.79% | −3.99% | −3.33% | −0.71% | −3.25% |
| 2023-02 | 0.00% | −0.43% | 0.00% | −3.68% | −1.36% |
| 2023-03 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| 2023-04 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| 2023-05 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| 2023-06 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| 2023-07 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| 2023-08 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| 2023-09 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| 2023-10 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| 2023-11 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| 2023-12 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
<!-- VALIDATION TABLES: END -->

## Final test, 2024–2025

**Sealed. Not run and not approved.** It covers 1 January 2024 to 26 August 2025. An early quality scan read these files, so we call the period "outcome-unseen", not "pristine". Opening it needs a reviewed validation, a final freeze and Jai's separate approval.

## Pending or not done

| Item | Status |
|---|---|
| Reserved evaluation, 2024–2025 | **Sealed.** See [above](#final-test-20242025) |
| Factor removals on unseen data (C4B) | **Not run** |
| Verified identity, corporate actions, units and liquidity | **Unavailable** |
| Protocol's primary adjusted-return test (P03 §11C) | **Done on development data. Not passed.** See R4A above. For unseen data it is unavailable, because [neither runner outputs what it needs](EVALUATION-REPORTING.md#needs-something-neither-runner-has) |
| Portfolio-level random-ranking and longer-momentum controls | **Not run.** R3B has a gross random-ranking check |
| Other four weekly start offsets | **Not run** |
| Hidden Markov gate, HAR-RV sizing, ICIR weights | **Deferred** |

## Verification

For this report I recomputed the table values above from the [published aggregate](../examples/c3c/aggregate.json), including F's volatility, Sharpe ratio, drawdown and compounded months. The historical simulation itself needs private data and **was not rerun here**. C3C reports two identical full runs, and R4A reports reproducing the aggregate exactly. The [A3E audit](../review_tests/A3E-verification.md) independently checked C3C's code and published figures, but could not rerun the private data. R4A, R4C and R4D figures are taken from their reports. None has an independent review on `main`. I recomputed WG's yearly returns from R4C's published months, and they reproduce both final returns. The validation tables are generated from the [published export](../examples/c5b/dashboard.json) by [`validation.py`](validation.py), which first recomputes returns, months, win rates and differences. A test fails if any table differs from the export. Test results are in [READINESS.md](READINESS.md#checks-run-for-this-package).
