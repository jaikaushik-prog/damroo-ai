# A3E · Independent adversarial audit of C3C

Claude Code, 28 December 2026. The audited commit is `51b166a`: `fortitude/c3c`, `examples/c3c/aggregate.json` and `Fortitude-C3C.md`. I used source code, invented fixtures and the published aggregate only. No private market data, sealed period, model fit or production edit.

Main moved to `c96b25c` during the audit. None of the audited files changed. R4A, C4A and the submission package landed in that window; I did not verify them, and I mention them only where they affect a finding.

## Verdicts

| Area | Verdict | Basis |
|---|---|---|
| Accounting | **PASS** | An exact-fraction ledger matches cash, NAV, fees, slippage and positions in 240 random books. Count and cash identities hold in all 528 active published books. One P2 counting defect (A3E-1) never occurred in them. |
| Execution | **PASS** | Hand fixtures for all the assigned rules. 12 of 12 planted errors were detected. |
| Leakage | **PASS** | Rewriting everything after a cut never changed anything at or before it. Dates outside development are refused before their payload is used. |
| Reporting | **PASS** | All result tables and the main counts reproduce from the JSON. Two P2 omissions (A3E-2, A3E-3). |
| Research interpretation | **FAIL** | The C3C ledger cannot rank stock selection or individual factors. The report says so in general terms, but leaves out facts that change how its primary and ablation comparisons read. No code change is needed. |

No P0 or P1 correctness defect was found. The −8.48% result for F is a correct output of the frozen specification on as-stored prices.

**What would turn the last verdict into a PASS:** the three text changes under "Required wording" below.

## Findings

### A3E-1 · P2, confirmed defect · a completed trim can also be counted as a purchase

`engine.py` `execute` trims a rolled holding with `p.units -= quantity`. At 36 digits the remainder can differ from `order.target` by about 1e-38 units. `buy` then sees a positive shortfall and books a second trade.

- **Smallest failing input:** one name at a constant 100.00. ATR is 1.0 at T and 61.0 at T+5. It is selected at both signals (`test_a3e_execution.FindingOne`).
- **Expected:** `trim = 1`, `buys = 1`.
- **Actual:** `trim = 1`, `buys = 2`.
- **Consequence:** `buys` is overstated by one. If the slipped price is above the limit, `over_limit` would rise instead. The money involved is about 1e-36 NAV.
- **Published effect: none.** Every order in all 528 active books has exactly one outcome, so there is no excess. In a separate simulation, trims of 2–15% never triggered the error; it needs a large trim that takes the holding across a power of ten.
- **Regression assertion:** `test_regression_a_trimmed_roll_is_not_also_a_buy`. It is marked as an expected failure and will report an unexpected success once fixed. Setting `p.units = order.target` after the trim is one possible fix.

### A3E-2 · P2, reporting omission · the best active book in the grid is not mentioned

O4 (F without F4) at strict 60/60, 20 bp, ATR and no slippage returned **−8.07% at 09:20 and +34.34% at 09:25**. The 09:25 book never halted. It is the highest of all 528 active returns, and five minutes of execution time is the only difference.

O1 moves the other way, from +17.35% to −7.18%. `Fortitude-C3C.md` shows only the 09:20 figures. Its timing table covers F alone. The later `submission/BACKTEST-REPORT.md` says removing F4 made "little difference", which this result contradicts.

### A3E-3 · P2, reporting clarity · the cohort table mixes two date sets

F and B are measured on 82 of 89 admitted cohorts. M and U are measured on 106 of 115, which adds vetoed and insufficient-history dates. The coverage columns show this, but no sentence warns that the F and M means (0.402% and 0.462%) are not a same-date comparison. MG, which uses F's dates, averages 0.748%.

## Part 1 · Execution

The expected values come from two sources: fixtures worked out by hand from `PROTOCOL.md`, and `Ledger`, an exact-fraction replay of that protocol that calls no engine arithmetic. I had read the engine before writing the ledger, so the independence is in the derivation; it was not a blind reimplementation.

| Required check | Evidence in `test_a3e_execution.py` | Result |
|---|---|---|
| ATR sizing, fractions, fee-inclusive risk | `Sizing`: both branches by hand. The worst planned loss, with both fees, stays within 0.5% of NAV | Pass |
| Completed-bar timing, next-observation stops | `Timing`: overnight and across a three-bar gap. Sold at 80 against a stop of 96 | Pass |
| Entry-bar low excluded | `Timing`: a low of 1.00 on the entry bar is ignored at both times. The next bar's low counts, including equality | Pass |
| 09:20 versus 09:25 | `Timing`, `Limits`, `Funding` and random books at both times | Pass |
| Slipped buy limit | `Limits`: at 10 bp, 101.89 is accepted and 101.90 refused | Pass |
| Rolls, trims, failed top-ups | `Rolls`: only the difference trades. A failed top-up keeps the balance and renews expiry and stop | Pass |
| Deferred exits, mandatory sale priority | `Rolls`, `MissingAndIdentity`: a touch on the roll bar beats the roll | Pass |
| Sale-proceeds funding | `Funding`: same-instant proceeds are excluded. An earlier 09:20 sale can fund a 09:25 purchase | Pass |
| Missing bars, stale NAV, identity breaks | `MissingAndIdentity`: no orders, peak or halt on a stale close. A broken identity is never sold | Pass |
| Exact 8% drawdown, liquidation | `Halt`: real trades that end at exactly 92 trigger the halt; one tick higher does not | Pass |
| Future mutation, boundary | `RewriteA`–`D`, `Leakage`; `Boundary` in `test_a3e_inputs.py`. The 28 December 2021 signal is refused | Pass |

- **Random comparison.** 240 books cover both sizing rules, times and fees, and all three slippage levels. They include exceptional sessions, outages, crashes, rolls and vetoes. Every named mechanism had to occur in each block of 60 seeds.
- **Negative control.** Twelve wrong engines were planted, such as spending same-instant proceeds, checking the limit before slippage, or using the entry-bar low. All twelve were caught.
- **Inputs.** ATR, zero-volume exclusion and incomplete-grid rejection were rebuilt from invented bars. All eleven arms match my own ranking on 40 random panels.

**Not covered.** The private archive, the 497-stream read and the 73,413-row alignment check cannot be rerun without private data. The published historical trades themselves are not in the aggregate, so I checked them only through identities.

## Part 2 · Portfolio arithmetic

| Check | Scope | Result |
|---|---|---|
| Months compound to terminal NAV; CAGR; 1% target count over 65 months | 552 books | Pass. No null month |
| NAV path, drawdown, halt date, volatility, Sharpe, daily pairs, month ends | All 8 published daily paths | Pass |
| Volatility and Sharpe imply terminal NAV | 552 books, second-order approximation | Pass |
| Fees and slippage rebuilt from turnover and final cash | 552 books | Pass, to export rounding |
| Each order has one outcome; positions opened equal positions closed | 528 active books | Pass |
| Admitted panels = ordered + skipped + wholly missing ATR | 528 active books | Pass |
| A halt exists exactly when drawdown reaches 8%; months after the halt month are zero | 528 active books | Pass |
| F = R and U = O5 in all exported metrics | 48 settings each | Pass |
| Differences are percentage points of terminal return | 48 rows, 8 comparisons | Pass |

Two limits. F = R and U = O5 follow from identical picks and gates, so they test bookkeeping and give no evidence about the HMM. Daily paths exist only for F, B, M and U at the primary setting, so O3's daily drawdown cannot be recomputed.

**Fees in context.** F lost 4.64 NAV units before fees and paid 3.84 in fees.

## Part 3 · Research review

### Do permanent halts invalidate comparisons of selection quality?

**Yes, for terminal returns.** 514 of 528 active books halted. In all eight published daily paths, final NAV is 8.5–10.0% below that book's own peak. A terminal difference between two halted books therefore mostly measures their earlier peaks and the size of their last losses.

- **F and B.** F was ahead of B on 246 of the 263 confirmed closes where they differed, up to B's last trade. It was **0.92 points ahead** when B finished selling on 28 September 2017. The reported −1.09 arises entirely in the following year, when F was exposed and B was in cash.
- **Ledger order and cohort order disagree.** The seven gated arms share the same 82 measured cohorts, and all seven have positive mean returns after costs. The best four by cohort mean are O4, MG, B and O3. Only O1 and O3 made money in the ledger.
- **Few decisions were tested.** F acted on 24 of 89 admitted panels, B on 11, and M on 10 of its 115.

This does not make F better than B. On the shared cohorts B averages 0.650% against F's 0.402%, and R4A, published after my cut-off and not verified here, reports B still ahead with the halt disabled. The defensible claim is that no advantage for F has been shown.

Zero-return cash after a halt also shrinks the published volatility and Sharpe. F's Sharpe is −0.35 over the full window and −0.55 over the days it could trade.

### Is the passive result defensible?

**The arithmetic is; the benchmark is not.** The basket ends at 833.70. One name is worth 450.4 of that, about 45.9 times its signal price. The other nine average about 4.3 times.

- The basket is the first ten names in stable key order, drawn from a universe that survived to a later date. Selecting survivors inflates it.
- A plausible explanation is the early-alphabet names of the current index list, some of which rose many-fold from 2016 to 2021. This is general knowledge; the keys are anonymous here and I did not check it.
- The largest monthly gain is 44.5%, so a single price-scale error could explain the big winner only if that holding had first shrunk to about 1% of the basket.

It should stay labelled as context and never be called a benchmark.

### Does O3's +31.19% reflect statistical fragility?

**Yes.**

- **Timing.** It was −0.12% to September 2018 and +31.34% afterwards, when F, B, M and U were already in cash.
- **Concentration.** Without its five best months the return is +0.15%. The monthly t-statistic is 1.66, before allowing for the nine distinct active arms.
- **Survival.** Its worst drawdown was −6.63%, so it avoided the halt by 1.37 points. At 40 bp fees, raising slippage from 5 to 10 bp turns +13.80% into −8.26%.
- **Setting.** All 11 profitable O3 books use strict coverage with ATR sizing. None of the 12 sensitivity ATR books or 24 equal-weight books made money.

In its favour, O3 was profitable in 11 of its 12 strict ATR settings. That shows persistence across overlapping versions of one history, not independent confirmation.

### Do the as-stored price limitations matter?

**They matter most for passive and for any claim in rupees or of alpha.** For the active arms:

- An unadjusted 1:1 bonus on a full 10% position would look like a loss of about 5% of NAV and could trigger a halt alone. The worst published daily loss in the F, B, M and U paths is −3.28%, on 29 September 2016. The worst days fall on dates when several arms fell together. No full-size event of that kind is visible there, but smaller ones cannot be excluded.
- Prior checks ([C1B](../outputs/C1B.md)) covered only four ex-dates.
- Missing dividends are a small effect for F at 4.77% mean exposure, and a larger one for passive.
- Survivor selection affects every arm.

### Does any comparison contradict the frozen specification?

**No contradiction with the C3C protocol.** Three points to disclose:

- `PROTOCOL.md` calls for the separate cohort study if continuous accounting fails. Accounting did not fail, and the study was published anyway. It is useful, but it is an addition.
- P03 asked for a sensitivity that reuses same-open sale proceeds. C3C froze that setting off and did not report the other. It matters most for equal weighting, where about 10% of selected slots were refused for lack of cash, against about 1% with ATR sizing.
- P03 also asked for the other four start offsets. D14 deliberately replaced that with the original phase only.

### Does the five-factor implementation match the design?

**F1–F4 do.** I rebuilt all four scores, observation counts and beta from P03 for 62 invented names over 380 sessions, including damaged histories. They match `r3b/factors.py` to a relative 1e-9. The gate decision and pool size also match on that signal.

**The portfolio is not the full P03 system:**

- F5 is the simple rule only. The HMM was deferred (D12), so F and R are the same strategy.
- The universe is the unranked R2 proxy, not the 100 most liquid names.
- Execution uses the completed 09:20 close and fractional units, not an opening print and whole shares.

All three are declared.

## Required wording

1. Next to F−B: "F was 0.92 points ahead when B finished trading in September 2017. The final gap arose while B was in cash." R4A now covers most of this on main.
2. Next to the ablations: "O4 returned +34.34% at 09:25 and −8.07% at 09:20." Replace "little difference" for F4 with "unstable".
3. Under the cohort table: "F and B use admitted dates only. M and U include other dates."

## Classification

- **Confirmed defect:** A3E-1.
- **Reporting omissions:** A3E-2 and A3E-3.
- **Methodological limitations:** permanent halts, survivor selection, unverified adjustments and fills, one start phase, one history, 24 F cohorts. Unsupported held bars may also hide stop breaches: 2,760 for F.
- **Optional preferences:**
  - Include slippage in the risk budget. At 10 bp the planned loss can exceed 0.5% by a small amount; the frozen formula covers fees only.
  - Report active-window volatility and Sharpe beside the full-window values.
  - Publish daily paths for all omission arms.

## Tests

| Suite | Tests |
|---|---:|
| `test_a3e_execution.py` | 43, including one expected failure for A3E-1 |
| `test_a3e_inputs.py` | 12 |
| `test_a3e_aggregate.py` | 24 |
| **A3E total** | **79** |
| Existing `tests/test_c3c.py` | 21 pass |
| Earlier review suites | 169 pass; `a2b_expected_values.py` 45 of 45 |

```sh
python -B -m unittest discover -s review_tests -p "test_a3e*.py" -v
```

Each test class can run in its own process. With eight in parallel the A3E suites took about 90 seconds.

**My own mistakes.** First runs failed on my errors, not the engine's: a history offset, empty review-day grids, a future pick without a close, random worlds too calm to reach a halt, and two tolerances tighter than the export's rounding. I corrected each from the specification or the export precision. The one remaining disagreement was A3E-1.
