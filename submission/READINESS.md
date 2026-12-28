# Fortitude | Submission readiness

Reassessed on 28 December 2026 against `main` at `8f808ad` and the official Problem 1 brief. The brief was read privately and is not in this repository.

**Not ready to submit yet.** The code, report, one-page note, dashboard and demo script are in place. Validation has been run once, but its result has not been reviewed or published, and the demo has not been recorded. The 2024–2025 test is sealed.

## Remaining checklist, in priority order

The brief gives the end time as **19:00 IST on 28 December 2026**. [START-HERE](../START-HERE.md) mentions an early cutoff at **15:00**, so confirm the time on the portal first.

| | Item | Owner | What is needed |
|---|---|---|---|
| ☐ | **1. Confirm the portal** | Jai | Exact deadline, accepted formats, and whether an entry can be edited |
| ☐ | **2. Review the validation result** | Jai | Open the private `report.html` that [C5B](../Fortitude-C5B.md) prepared, and approve its export for publication |
| ☐ | **3. Fill in the pending figures** | An assistant | Use only the approved export. [Steps below](#adding-the-validation-result) |
| ☐ | **4. Record the demo** | Jai | Follow the [script](DEMO-SCRIPT.md). It works with or without the result. Check the link while signed out |
| ☐ | **5. Review the [one-page note](ONE-PAGER.md)** | Jai | It must be a truthful account of AI use, mistakes and human choices |
| ☐ | **6. Check the final commit** | Jai or an assistant | Run the quickstart from a fresh clone |
| ☐ | **7. Submit** | Jai | Save the confirmation |

If item 2 can't be finished before the deadline, submit with the figures marked as pending. The documents are already worded for that.

### The reserved test

**We recommend submitting with 2024–2025 still sealed.** Opening it needs a reviewed validation, a final freeze and a separate approval from Jai. The formal test planned for it also needs a daily market series that the runner doesn't export. Adding that means changing and rechecking the runner first. There is no safe way to rush this.

**Useful, not blocking**
- Rehearse explaining the code and making a small change. Finalists do this in a 15-minute live call.
- Complete the blank lines at the top of [DECISIONS.md](../DECISIONS.md). Record the C3C approval there too. It appears only in the [C3C protocol](../examples/c3c/PROTOCOL.md).
- Record the recovery policy approval in DECISIONS.md. Only [A4B](../review_tests/A4B-recovery.md) mentions it, and it covers synthetic work only.
- Get an independent check of R4A, R4C and R4D.
- Choose a licence. The repository is public and has none.

## Against the scoring

Ratings are our own judgement, not predicted scores.

| Area | Points | Rating | Strengths | Gaps |
|---|---:|---|---|---|
| Decision system and factors, with reasons | 25 | Partial | Five defined factors, a clear decision with reasons, and a test of each one | No factor has been shown to help, and both removal and reweighting results are unstable |
| Backtest quality | 25 | Partial | Rules fixed first, costs, 48 settings, all losses kept, and an [audit](../review_tests/A3E-verification.md) that passed the accounting, execution and leakage checks | **Validation result not published yet, and the reserved test is sealed.** Prices, membership and fills are unverified |
| Code quality | 20 | Strong | Standard-library Python, broad tests, independent audits, working setup, and a one-run lock on evaluation data | One [minor counting defect](../review_tests/A3E-verification.md) remains in the development engine, with no effect on published books. The evaluation runners fix it. No automated checks on push |
| Risk management | 15 | Partial | Target, loss limit per trade and overall, size cap, gate, and breaches reported | 18 of 172 sales exceeded their planned loss. The halt left 39 months in cash. A restart policy exists only as synthetic research |
| Demo and explanation, with the AI log | 15 | Partial | One-page note, ten-step guided tour, a Weighting screen that explains our best-looking experiment, and a matching script | **Demo not recorded.** Script not rehearsed |

The brief says a missed profit target will not cost points if the testing is honest and well explained. That makes clear reporting of the losses important.

## Against the brief

| The brief asks for | Status | Where |
|---|---|---|
| One product, one market | Met | NSE cash equities |
| At least two years of daily data | Met, provisional data | 2015–2021 development history |
| Five factors, with reasons and whether each helped | Met. None was shown to help | [Factor table](BACKTEST-REPORT.md#did-each-factor-help) |
| A clear decision and a reason for each trade | Met | [Dashboard](../dashboard/README.md), [ledger trace](../examples/c2a/README.md) |
| Entry, exit and position size rules | Met | [Method](BACKTEST-REPORT.md#method) |
| Profit target, plus maximum loss per trade and overall | Met as rules. Losses can exceed both limits | 1% a month, 0.5% planned per trade, 8% overall |
| Backtest with trading costs | Met, with assumed fills | [Report](BACKTEST-REPORT.md) |
| Data kept unseen until a final test | **Partly met.** 2022–2023 was kept back and then run once. **Its result is pending review.** 2024–2025 is still sealed. An early quality scan read both | [Unseen evaluation](BACKTEST-REPORT.md#unseen-evaluation) |
| Working code with setup instructions | Met. Historical runs need private data | [Quickstart](../README.md#quickstart) |
| Report: profit by period, win rate, largest drawdown, results against targets | Met | [Summary](BACKTEST-REPORT.md#summary-for-the-brief) |
| Short demo | **Pending recording** | [Script](DEMO-SCRIPT.md) |
| One page: design, limits, omissions and AI log | Draft ready, one A4 page. Needs Jai's review | [One-page note](ONE-PAGER.md) |
| Historical or simulated data only, no real money | Met | No broker connection |
| Bonus: a factor of your own, and where it came from | Possible with F2, F3 or F4. It adds no points | [Question 24](JUDGE-QA.md#design-and-ai) |

**Our choices, not rules in the brief:** a two-minute demo, the 1% target, the 20 bp cost, the 8% halt and ten positions.

## Adding the validation result

1. **Jai reviews** the private package that [C5B](../Fortitude-C5B.md) built from the finished run, and approves it for publication.
2. **Use that approved export**, `fortitude.c5b.validation.v1`. It has every figure the report needs. The [reporting adapter](EVALUATION-REPORTING.md#making-the-tables) can print the headline table from the original output as a cross-check.
3. **Keep the rest private:** the original output, receipt, marker and calendar review.
4. **Fill every pending figure at once** in the places below. Leave every development figure as it is.
5. **Run the tests** with `python -B -m unittest discover -s review_tests -p "test_s3b*.py"`. They fail if only part of the validation column is filled, or if a sealed cell changes.

Each place is marked with a hidden `EVAL` comment. List them with `grep -rn "EVAL" README.md submission`.

| Place | Change |
|---|---|
| [Backtest report](BACKTEST-REPORT.md#unseen-evaluation) | Both validation columns, then the opening line, the summary, data and status rows |
| [README](../README.md) | The finding at the top and the first validation limitation |
| [One-page note](ONE-PAGER.md) | The first sentence of **Limits**. Recheck that it prints on one page |
| [Demo script](DEMO-SCRIPT.md) | The validation sentence in step 12. The dashboard's "Sealed" label refers to the reserve and stays |
| [Judge answers](JUDGE-QA.md#unseen-data) | Questions 8 and 9 |
| This page | The checklist, scoring and brief tables |

Report the result whichever way it goes.

**Do not run the validation command again.** The approval is used up. The command is no longer refused at the first check, because the release stays registered. The start marker is what blocks a second run.

## Still pending

| Item | Status |
|---|---|
| Validation, 2022–2023 | Run once. Result pending review |
| Reserved evaluation, 2024–2025 | Sealed. Not approved, not run |
| Factor removals on unseen data (C4B) | Not run. No approval |
| Demo recording | Not done |

## Checks run for this package

Run on Windows 11 with Python 3.13.14 and Node, in an isolated checkout at `4f96a99` plus these edits. [C5B](../Fortitude-C5B.md) then added new files only, and I ran its tests at `8f808ad`.

| Check | Result |
|---|---|
| Engine tests, `tests/` | 186 run, 185 passed. One failed for the reason below. C5B's 8 new tests passed |
| Independent review tests, `review_tests/` | 531 run. 524 passed, 3 did not apply, 1 is marked by A3E as an expected failure, and 3 failed for the reason below |
| R2, R3A, R3B, R3C, R4A, R4C, R4D, C1B, C1C, R5B | 22, 29, 19, 17, 17, 15, 10, 21, 9 and 26 passed |
| Runners after validation | C4C refuses the reserved block. C4B refuses both blocks. I did not run C4C's validation command |
| Dashboard fixtures, tests and build | Passed, with 109/109 tests |
| Ten-step tour in Edge | Passed at four screen sizes with no external requests |
| Demo script in Edge | All ten steps, then the Weighting tab, worked at 1440×900 and 1920×1080 |
| R4C and R4D figures in the report | All match their source reports |
| Pending and sealed cells | A test fails if validation is only partly filled, or if a reserved cell changes |
| Development column of the evaluation table | Recomputed from the [published JSON](../examples/c3c/aggregate.json). Unchanged |
| Local links and anchors in the README and `submission/` | All resolved |
| One-page note | Prints on one A4 page |

**Four tests now fail, as a side effect of the approval.** They check that no release is registered, which was true until Jai approved validation. They are one in `test_c4c.py`, two in `test_a4c_acceptance.py` and one in `test_a4f_readiness.py`. The C4C and A4F files pass in full on the commit just before the approval. Their owners should update these checks. They do not suggest a fault in the engine.

**From the earlier S1 check, not repeated:** a clean `npm ci`, the C2A and C2B README commands, and the synthetic replay. Their files have not changed.

**Not tested**
- The validation run, its private output, and its receipt. Their status comes from C5A's log entry.
- The other historical runs, which need private data. R3B, R3C, R4A, R4C and R4D figures come from their reports.
- Double-clicking `Start-Fortitude.cmd`. I started the server it uses from a command line.
- macOS and Linux, and the README's C1 audit command.
- Demo timing. The script has about 240 spoken words for 115 seconds.

**For the A3E owner.** One A3E test requires the C3C report to omit the +34.34% figure. The [C3C clarification](../Fortitude-C3C.md#reporting-clarification--28-december-2026) therefore describes that result and links to the number instead of printing it. That assertion can now be retired.
