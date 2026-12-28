# Fortitude | Historical development report

**The full five-factor system lost 8.48% after costs in its primary development simulation.** It trailed the F1-only baseline by 1.09 percentage points and ordinary momentum by 1.43. The separate test of stock choices was inconclusive. **Validation on 2022–2023 has been run once and its result is awaiting review.** The 2024–2025 test is sealed.

These results use as-stored prices and assumed fills. Historical membership, corporate actions, rupee units and executable liquidity are unverified, so they do not measure investable performance.

Evidence is taken from commit [`51b166a`](https://github.com/jaikaushik-prog/damroo-ai/commit/51b166a). Later studies have their own sections because they were designed after the results were known: the [R4A diagnosis](../Fortitude-R4A.md), the [R4C weighting experiment](../Fortitude-R4C.md) and its [R4D follow-up](../Fortitude-R4D.md).

**Which system is which.** Every headline figure here is for **F, the frozen equal-weight system**. [R4C](#experimental-challenger-group-balanced-weights) calls it W0. **WG** is an experimental challenger with different factor weights. It is not our submitted system.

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
| Unseen data | 2022–2023: run once, **result pending review**. 2024–2025: **sealed, not run**. [Results table](#unseen-evaluation) <!-- EVAL report summary --> |

## Data

| Item | Value |
|---|---|
| Source | 497 five-minute NSE equity CSV files with date, OHLC and volume |
| Development period | 2 February 2015 to 31 December 2021, 47,913,984 rows |
| Portfolio period | 8 August 2016 to 31 December 2021, 1,338 trading dates |
| Labels retained | 446, of which 407 had complete scores at some point |
| Missing sessions | 18 scheduled dates, 17 of them on a repeating 101-day pattern. Never filled |
| Validation, 2022–2023 | Run once on 28 December 2026. Result pending review <!-- EVAL report data --> |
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

## Unseen evaluation

| Block | Status |
|---|---|
| **Validation, 2022–2023** | **Run once on 28 December 2026. Result pending Jai's review.** This report says nothing yet about whether it was good or bad |
| **Reserved, 1 January 2024 to 26 August 2025** | **Sealed. Not run and not approved** |

### How validation was run

| Step | Record |
|---|---|
| Rules fixed first | [R5A](../Fortitude-R5A.md) and Jai's decisions [D15–D18](../DECISIONS.md#changes) |
| Independent checks | [Readiness audit](../review_tests/A4F-readiness.md) of the runner, and a [calendar sign-off](../review_tests/A4G-signoff.md) using timestamps only |
| Approval | Jai's written approval for one run, recorded as a [single registry line](https://github.com/jaikaushik-prog/damroo-ai/commit/65e8031) |
| Run | [C4C](../Fortitude-C4C.md) ran once, with no retry or tuning. An earlier launch attempt stopped before the runner started |
| Checks on the output | [C5A](https://github.com/jaikaushik-prog/damroo-ai/commit/4f96a99) records that the receipt, [reconciliation](EVALUATION-REPORTING.md) and [calendar checks](../r5b/README.md) passed. [C5B](../Fortitude-C5B.md) packaged the figures for review. They are private, and I have not seen them |

The run covers F (which C4C calls W0), F1 alone (B), raw momentum (M) and the experiment WG. It starts each portfolio at 100. [C4B](../Fortitude-C4B.md), which tests the factor removals, was **not** run, so validation cannot show whether each factor helped.

### How the result will be read

These rules were fixed before the run:

- **The main comparison is WG minus F** after costs at 60/60 (D15). F stays our submitted system.
- **WG counts as a profitable improvement only if it both makes money and beats F.** Beating F while losing money is only a smaller loss.
- **Validation describes. It cannot prove an edge.** The formal test needs a daily market series that [neither runner outputs](EVALUATION-REPORTING.md#needs-something-neither-runner-has).
- **A weak answer was expected.** Before the run, our audit [predicted](../review_tests/A4F-readiness.md#calendar-sign-off-for-r5d) that at most 35 of 98 decisions could pass the strict 60/60 rule, if the missing days in our data kept their earlier pattern.

### Headline results

"Pending" means the figure is waiting for review. "Sealed" means the test has not been run.

<!-- EVAL report table: fill the validation column only from the C5B export after Jai approves it. Values must match submission/evaluation.py. Keep the development column unchanged. -->

| Primary setting, 60/60 | C4C field | Development, 2016–2021 | Validation, 2022–2023 | Reserved, Jan 2024 – 26 Aug 2025 |
|---|---|---:|---:|---:|
| F net return | `net_return` | −8.48% | Pending | Sealed |
| F minus B | Two `net_return` rows | −1.09 pp | Pending | Sealed |
| F minus M | Two `net_return` rows | −1.43 pp | Pending | Sealed |
| Largest drawdown | `max_drawdown` | −8.67% | Pending | Sealed |
| Win rate of sales | `wins` / `sells` | 50.0% | Pending | Sealed |
| Months at or above 1% | `target_months` / `measured_months` | 2/65 | Pending | Sealed |
| Sales beyond planned loss | `loss_breaches` / `sells` | 18/172 | Pending | Sealed |
| Fees, per 100 of starting value | `fees` | 3.84 | Pending | Sealed |
| Halt date | `halt` | 24 Sep 2018 | Pending | Sealed |
| F net return at 58/60 | `net_return` | −8.69% | Pending | Sealed |
| F minus B at 58/60 | Two `net_return` rows | −1.75 pp | Pending | Sealed |
| F minus M at 58/60 | Two `net_return` rows | −3.25 pp | Pending | Sealed |
| *Experiment:* WG net return at 60/60 | `net_return` | +24.29% | Pending | Sealed |
| *Experiment:* WG net return at 58/60 | `net_return` | −9.17% | Pending | Sealed |
| *Experiment:* WG minus F at 60/60 | `differences` | +32.78 pp | Pending | Sealed |
| *Experiment:* WG minus F at 58/60 | `differences` | −0.48 pp | Pending | Sealed |
| Profit by month and year | `monthly`, `primary_nav` | [Above](#monthly-performance) | Pending | Sealed |

### Context to publish with it

A return on its own can mislead, as the [weighting experiment](#experimental-challenger-group-balanced-weights) showed. These figures must appear alongside it:

| Context | Development, 2016–2021 | Validation, 2022–2023 | Reserved |
|---|---:|---:|---:|
| Complete same-date decisions, of those admitted, 60/60 | 82/89 | Pending | Sealed |
| Complete same-date decisions, of those admitted, 58/60 | 101/108 | Pending | Sealed |
| Same-date choices, WG minus F, 60/60 | +25.61 bp | Pending | Sealed |
| Same-date choices, WG minus F, 58/60 | +17.55 bp | Pending | Sealed |
| Same-date choices, WG minus B, 60/60 | +0.82 bp | Pending | Sealed |
| Same-date choices, WG minus M, 60/60 | −9.00 bp | Pending | Sealed |
| WG's lead over F at F's halt, 60/60 | +6.46 pp | Pending | Sealed |
| Lead added after that halt | +26.32 pp | Pending | Sealed |
| Sessions with no data | 18 | Pending | Sealed |

**Rules for filling it in**
- Use only the [C5B export](../Fortitude-C5B.md) after Jai approves it. Fill every row at once, whatever the sign.
- If a return is unavailable, write "Unavailable" and say why. Never replace it with zero.
- Show both coverage rules. WG stays an experiment even if it did well, and F stays the headline system even if it did badly.
- Keep each period separate. Never add an evaluation return to the development return.
- Do not change the system between validation and the reserved test.
- Running C4B on 2022–2023 now would invite choosing between two sets of results. If it is ever run, label it exploratory.
- Call the reserved block "outcome-unseen", not "pristine". An early quality scan read its files.

## Pending or not done

| Item | Status |
|---|---|
| Validation, 2022–2023 | **Run once. Result pending review and publication** |
| Reserved evaluation, 2024–2025 | **Sealed.** Needs a reviewed validation, a final freeze and a separate approval |
| Factor removals on unseen data (C4B) | **Not run** |
| Verified identity, corporate actions, units and liquidity | **Unavailable** |
| Protocol's primary adjusted-return test (P03 §11C) | **Done on development data. Not passed.** See R4A above. For unseen data it is unavailable, because [neither runner outputs what it needs](EVALUATION-REPORTING.md#needs-something-neither-runner-has) |
| Portfolio-level random-ranking and longer-momentum controls | **Not run.** R3B has a gross random-ranking check |
| Other four weekly start offsets | **Not run** |
| Hidden Markov gate, HAR-RV sizing, ICIR weights | **Deferred** |

## Verification

For this report I recomputed the table values above from the [published aggregate](../examples/c3c/aggregate.json), including F's volatility, Sharpe ratio, drawdown and compounded months. The historical simulation itself needs private data and **was not rerun here**. C3C reports two identical full runs, and R4A reports reproducing the aggregate exactly. The [A3E audit](../review_tests/A3E-verification.md) independently checked C3C's code and published figures, but could not rerun the private data. R4A, R4C and R4D figures are taken from their reports. None has an independent review on `main`. I recomputed WG's yearly returns from R4C's published months, and they reproduce both final returns. Test results are in [READINESS.md](READINESS.md#checks-run-for-this-package).
