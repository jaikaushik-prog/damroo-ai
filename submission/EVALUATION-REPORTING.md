# Fortitude | Which runner fills which figure

**C4C alone can fill every headline figure for the 2022–2023 validation and the 2024–2025 reserved test.** It includes the submitted system, which it calls W0 and we call F. C4B is needed only for the factor-removal, ungated and equal-sizing results. **Neither runner can produce the protocol's formal test.**

**Status:** This guide covers the [C4C adapter](evaluation.py). The published tables come from [`validation.py`](validation.py), which reads the approved [C5B export](../Fortitude-C5B.md). C4C ran the 2022–2023 validation once, on 28 December 2026. Its [results are published](BACKTEST-REPORT.md#validation-results-20222023). The 2024–2025 test is sealed. C4B has not been run on either period.

## Headline figures, all from C4C

| Figure | C4C source | Reading it correctly |
|---|---|---|
| Net return | `net_return` for W0 | A fraction, so multiply by 100. Null if any position is unresolved, even when `end_nav` has a value |
| F minus B, F minus M | Two `net_return` rows with the same settings | **Not published directly.** C4C's `differences` are WG minus W0, B and M. Never reuse them for F |
| Largest drawdown | `max_drawdown` | A negative fraction, from confirmed closes only |
| Win rate | `wins` / `sells` | Counts sales, including partial trims, not whole trades. Null without sales |
| Months at or above 1% | `target_months` / `measured_months` | An unconfirmed month end removes that month and the next from the count |
| Sales beyond planned loss | `loss_breaches` / `sells` | A count of sales |
| Fees | `fees` | Units per 100 of starting value. Slippage is separate |
| Halt date | `halt` | The close that triggered the halt. Sales come later. Null means no halt |
| Monthly and yearly profit | `monthly`, `primary_nav` | A gap stays "Unavailable", never 0% |
| WG minus F | `differences` | The only headline comparison C4C publishes directly |
| 58/60 coverage | The same fields with `minimum` 58 | All 12 cost and time settings exist at both coverage rules |
| Same-date choices | `audit.coverage[q].matched` | Uses identical dates for F, B, M and WG. Means only |

## Needs C4B as well

| Figure | Why C4C cannot supply it |
|---|---|
| Removing F1, F2, F3 or F4 (O1–O4) | C4C does not run these portfolios |
| Removing F5, or F without the gate (O5, U) | Not in C4C. MG against M shows the gate's effect on raw momentum only |
| Equal position sizing | C4C uses ATR sizing only, so it covers 24 of F's 48 settings |
| The ten-stock passive basket (BH10) | Not in C4C |
| Entry-limit rejections in the five-session study | C4C publishes the means but not this count |

So C4C cannot show whether each factor helped on unseen data. That evidence would need C4B.

## Needs something neither runner has

| Figure | What is missing |
|---|---|
| **The protocol's primary test** ([P03 §11C](../Fortitude-P03-Five-Factor-Protocol.md)): risk-adjusted F minus B with a 95% interval | The daily market series. Neither aggregate includes it |
| An interval for same-date choices | Results for each date. Only means are published |
| Stock-ranking tests before costs, and gains or losses avoided by the gate | Not calculated by either runner |

**What this means.** The frozen [R5A rules](../Fortitude-R5A.md) reached the same conclusion. They treat validation as descriptive, so it can go ahead without the test. The formal test applies only to the reserved block and **cannot be done with C4C as it is**. The engine owner would need to add the market series and have the runner rechecked before the reserve is opened. The adapter gives the plain daily F minus B difference with an interval, which is not a substitute.

## What R5A asks for beyond this

R5A sets a longer list of tables for Codex 1. The adapter covers the headline part. The separate [R5B–R5D statistics](../r5b/README.md) add halt timing, exposure differences, 5 and 40-day interval checks, bootstrap intervals and the largest-month check.

**The main comparison is WG minus F** at 60/60, under Jai's decision [D15](../DECISIONS.md#changes). F against B was the main comparison for development only. The adapter prints both.

## Making the tables

[`evaluation.py`](evaluation.py) reads one C4C aggregate and prints every C4C table above in the report's format. Try it on invented data from the repository root:

```sh
python -B -m fortitude.c4c synthetic --block alpha > alpha.json
python -B -m submission.evaluation alpha.json
```

In Windows PowerShell 5.1, `>` writes a format the adapter refuses. Use Git Bash or `cmd`.

- **It checks before it prints.** It recalculates returns, drawdowns, halts, months, win rates, costs and differences from other fields, and refuses a file that disagrees with itself.
- **It cannot approve anything.** It refuses historical results unless the release is already in Jai's [C4C registry](../fortitude/c4c/approvals.py), which holds the validation release only, and the file matches the runner's receipt through `--receipt`.
- **Synthetic output is labelled** and must never be copied into the report.
- **It cannot detect** wrong prices, or an error that affects every field consistently.
- **It relies on the engine digest** to show which code ran. An audit found files that digest had missed. [C4E](../Fortitude-C4E.md) fixed that before validation, and [A4F](../review_tests/A4F-readiness.md) retested it.
- **It does not check the trading calendar.** The [R5D check](../r5b/README.md) does, against an independently signed list.
- **It has not changed since validation was run.**

To cross-check the published validation figures, run this on the machine that holds the private output. Do not commit the input:

```sh
python -B -m submission.evaluation <private-aggregate.json> --receipt <aggregate_sha256 from the receipt>
```

The published figures have [their own check](READINESS.md#how-the-validation-figures-are-checked).

## How it was checked

- **Hand-worked example.** An invented file with a halt, loss breaches, a missing close and an unresolved position, because the synthetic blocks contain none of these. All 16 headline cells matched, and all 33 planted corruptions were refused.
- **Real C4C output.** On both synthetic blocks, F minus B and F minus M equalled C4B's published differences at all 24 settings, and all 96 shared portfolios agreed.
- **Published development results.** The same code reproduced the report's development column, F's yearly returns and R4A's daily means from public files. A separate calculation gave the same interval.
- **Errors planted in the adapter itself.** All 19 were caught. Two slipped through at first, so I added checks for them.

```sh
python -B -m unittest discover -s review_tests -p "test_s3b*.py"
```
