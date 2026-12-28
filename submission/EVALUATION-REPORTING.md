# Fortitude | Which runner fills which figure

**C4C alone can fill every headline figure for the 2022–2023 validation and the 2024–2025 reserved test.** It includes the submitted system, which it calls W0 and we call F. C4B is needed only for the factor-removal, ungated and equal-sizing results. **Neither runner can produce the protocol's formal test.**

This was checked against the code and synthetic output at `db06be0`. No evaluation has been run or approved. **This is about which figures C4C can fill, not whether it is ready to run.** The [A4C audit](../review_tests/A4C-validation-readiness.md) says it is not ready yet.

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

**What this means.** The frozen [R5A rules](../Fortitude-R5A.md) reached the same conclusion. They treat validation as descriptive, so it can go ahead without the test. The formal test applies only to the reserved block and **cannot be done with C4C as it is**. The engine owner would need to add the market series and re-pin the runner. A4C suggests doing it together with its two fixes, before any 2022 data is opened. The adapter gives the plain daily F minus B difference with an interval, which is not a substitute.

## What R5A asks for beyond this

R5A sets a longer list of tables for Codex 1. The adapter covers the headline part. It does not produce halt splits, exposure, turnover, volatility, order reconciliation, 5 and 40-day interval checks, bootstrap intervals or the largest-month check. C4C's output contains what those need, except where the table above says otherwise.

**One point for Jai to settle.** R5A's primary comparison is WG minus F. Decision D13, recorded for the development comparison, says F against B. The adapter prints both and labels neither as primary.

## Making the tables

[`evaluation.py`](evaluation.py) reads one C4C aggregate and prints every C4C table above in the report's format. Try it on invented data from the repository root:

```sh
python -B -m fortitude.c4c synthetic --block alpha > alpha.json
python -B -m submission.evaluation alpha.json
```

In Windows PowerShell 5.1, `>` writes a format the adapter refuses. Use Git Bash or `cmd`.

- **It checks before it prints.** It recalculates returns, drawdowns, halts, months, win rates, costs and differences from other fields, and refuses a file that disagrees with itself.
- **It cannot approve anything.** It refuses historical results unless the release is already in Jai's [C4C registry](../fortitude/c4c/approvals.py), which is empty, and the file matches the runner's receipt through `--receipt`.
- **Synthetic output is labelled** and must never be copied into the report.
- **It cannot detect** wrong prices, or an error that affects every field consistently.
- **It cannot prove which code ran.** It checks C4C's engine digest and stated weights, but A4C-1 showed that WG's weights can change without changing either. That must be fixed in the runner.
- **It cannot spot a wrongly listed trading day** (A4C-2). It counts missing closes, which is only an indirect sign.

## How it was checked

- **Hand-worked example.** An invented file with a halt, loss breaches, a missing close and an unresolved position, because the synthetic blocks contain none of these. All 16 headline cells matched, and all 33 planted corruptions were refused.
- **Real C4C output.** On both synthetic blocks, F minus B and F minus M equalled C4B's published differences at all 24 settings, and all 96 shared portfolios agreed.
- **Published development results.** The same code reproduced the report's development column, F's yearly returns and R4A's daily means from public files. A separate calculation gave the same interval.
- **Errors planted in the adapter itself.** All 19 were caught. Two slipped through at first, so I added checks for them.

```sh
python -B -m unittest discover -s review_tests -p "test_s3b*.py"
```
