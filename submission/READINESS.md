# Fortitude | Submission readiness

Reassessed on 28 December 2026 against `main` at `aeff739` and the official Problem 1 brief. The brief was read privately and is not in this repository.

**Not ready to submit yet.** The code, report, one-page note, dashboard and demo script are in place. The final unseen test has not been run and the demo has not been recorded.

## Remaining checklist, in priority order

The brief gives the end time as **19:00 IST on 28 December 2026**. [START-HERE](../START-HERE.md) mentions an earlier cutoff, so confirm the time on the portal first.

| | Item | Owner | What is needed |
|---|---|---|---|
| ☐ | **1. Confirm the portal** | Jai | Exact deadline, accepted formats, and whether an entry can be edited |
| ☐ | **2. Decide on the unseen test** | Jai | Release validation, or submit with the test clearly marked as not run. See below |
| ☐ | **3. Record the demo** | Jai | Follow the [script](DEMO-SCRIPT.md). Check the link while signed out |
| ☐ | **4. Review the [one-page note](ONE-PAGER.md)** | Jai | It must be a truthful account of AI use, mistakes and human choices |
| ☐ | **5. Check the final commit** | Jai or an assistant | Run the quickstart from a fresh clone |
| ☐ | **6. Submit** | Jai | Save the confirmation |

### The unseen test

Two locked runners exist: [C4C](../Fortitude-C4C.md) for the submitted system and the weighting experiment, and [C4B](../Fortitude-C4B.md) for the submitted system and all factor removals. [C4D](../Fortitude-C4D.md) has prepared the 2022–2023 file records and trading calendar for C4C.

**C4C is not ready for release.** The [A4C audit](../review_tests/A4C-validation-readiness.md) found no lookahead or accounting error, but it says to fix three things first. In order:

1. **Codex 1 closes the two defects.** The approval digest misses some files that run (A4C-1), and a wrongly listed trading day goes unreported (A4C-2).
2. **Codex 1 tests the full-size feature rebuild** on development data against the 73,413 known rows, and records time and memory (A4C-3). This needs Jai's go-ahead.
3. **The C4D record is rebuilt** and R5A names the new version. The current record should not be approved.
4. **Someone other than its author approves the session list**, and Jai records whether fresh data is available, as [P02](../Fortitude-P02.md) requires.
5. **Jai's written release**, committed as a separate change. The machine needs at least 4 GiB of free memory, which it did not have.
6. **For 2024–2025:** a reviewed validation, a final freeze and a second release.

If this cannot be done carefully before the deadline, submit without it and say so. Do not rush it, and do not tune afterwards.

**Settle these before opening any 2022 data:**

- **Which runner.** If there is time for only one, use C4C. It fills [every headline figure](EVALUATION-REPORTING.md). C4B adds the factor removals and equal sizing. This replaces our earlier advice to run C4B first.
- **Which comparison comes first.** [R5A](../Fortitude-R5A.md) makes the experiment against our system (WG minus F) primary. Jai's decision D13, recorded for the development comparison, makes F against B primary. Jai should record which one applies to unseen data. The report shows both.
- **The formal test.** R5A treats validation as descriptive, so this does not block it. The reserved test needs a daily market series that neither runner outputs. If Jai wants it, A4C suggests adding it together with the two fixes, so the runner is frozen again only once.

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
| Backtest quality | 25 | Partial | Rules fixed first, costs, 48 settings, all losses kept, and an [audit](../review_tests/A3E-verification.md) that passed the accounting, execution and leakage checks | **No final unseen test.** Prices, membership and fills are unverified |
| Code quality | 20 | Strong | Standard-library Python, broad tests, independent audits, working setup | One [minor counting defect](../review_tests/A3E-verification.md) remains in the development engine, with no effect on published books. The evaluation runners fix it. No automated checks on push |
| Risk management | 15 | Partial | Target, loss limit per trade and overall, size cap, gate, and breaches reported | 18 of 172 sales exceeded their planned loss. The halt left 39 months in cash. A restart policy exists only as synthetic research |
| Demo and explanation, with the AI log | 15 | Partial | One-page note, ten-step guided tour and matching script | **Demo not recorded.** Script not rehearsed |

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
| Data kept unseen until a final test | **Partly met.** 2022 onwards is unopened for performance, though an early quality scan read it. **The test is pending** | [Unseen evaluation](BACKTEST-REPORT.md#unseen-evaluation) |
| Working code with setup instructions | Met. Historical runs need private data | [Quickstart](../README.md#quickstart) |
| Report: profit by period, win rate, largest drawdown, results against targets | Met | [Summary](BACKTEST-REPORT.md#summary-for-the-brief) |
| Short demo | **Pending recording** | [Script](DEMO-SCRIPT.md) |
| One page: design, limits, omissions and AI log | Draft ready, one A4 page. Needs Jai's review | [One-page note](ONE-PAGER.md) |
| Historical or simulated data only, no real money | Met | No broker connection |
| Bonus: a factor of your own, and where it came from | Possible with F2, F3 or F4. It adds no points | [Question 21](JUDGE-QA.md#design-and-ai) |

**Our choices, not rules in the brief:** a 90-second demo, the 1% target, the 20 bp cost, the 8% halt and ten positions.

## Adding evaluation results later

Each place that must change is marked with a hidden `EVAL` comment. List them with:

```sh
grep -rn "EVAL" README.md submission
```

| Place | Change |
|---|---|
| [Backtest report](BACKTEST-REPORT.md#unseen-evaluation) | Run the [reporting adapter](EVALUATION-REPORTING.md#making-the-tables) on the released C4C aggregate and copy its headline column. Then update the summary row and the pending table |
| [README](../README.md) | The finding at the top and the limitation |
| [One-page note](ONE-PAGER.md) | The first sentence of **Limits**. Recheck that it prints on one page |
| [Demo script](DEMO-SCRIPT.md) | The last spoken line. The dashboard's "Sealed" label needs its owner to change it too |
| [Judge answers](JUDGE-QA.md) | Question 10 |
| This page | The checklist, scoring and brief tables |

Report the result whichever way it goes. Leave every development figure as it is.

## Still pending

| Item | Status |
|---|---|
| Validation, 2022–2023 | Not released, not run |
| Reserved evaluation, 2024–2025 | Not released, not run |
| Historical adapters | C4B and C4C are built and tested on development and synthetic data. Both are locked |
| Demo recording | Not done |

## Checks run for this package

Run on Windows 11 with Python 3.13.14 and Node 24.18.0, in an isolated checkout. The Python and dashboard suites ran at `6510e09`. R4D and C4C then added new files only, and their own tests ran at `aeff739`.

| Check | Result |
|---|---|
| Engine tests, `tests/` | 172/172 passed |
| Independent review tests, `review_tests/` | 356 run. 355 passed and one is marked by A3E as an expected failure |
| R2, R3A, R3B, R3C, R4A, R4C, C1B, C1C | 22, 29, 19, 17, 17, 15, 21 and 9 passed |
| R4C, R4D and C4C tests at `aeff739` | 15/15, 10/10 and 11/11 passed |
| C4B and C4C evaluation runners | Both refuse both historical blocks. All four synthetic hashes match the published ones |
| Dashboard fixtures, tests and build | Passed, with 99/99 tests |
| Ten-step tour in Edge | Passed at four screen sizes with no external requests |
| README dashboard command on port 5176, and the offline server used by the launcher | Both loaded |
| R4C and R4D figures in the report | All match their source reports. WG yearly returns recomputed from published months |
| [Reporting adapter](EVALUATION-REPORTING.md#how-it-was-checked) at `db06be0`, `test_s3b*.py` | 16/16 passed. Synthetic and public files only |
| Development column of the evaluation table | Recomputed from the [published JSON](../examples/c3c/aggregate.json) |
| Local links and anchors in the README and `submission/` | All resolved |
| One-page note | Prints on one A4 page |

**From the earlier S1 check, not repeated:** a clean `npm ci`, the C2A and C2B README commands, and the synthetic replay. Their files have not changed.

**Not tested**
- The historical runs, which need private data. R3B, R3C, R4A, R4C and R4D figures come from their reports.
- Double-clicking `Start-Fortitude.cmd`. I started the server it uses from a command line.
- macOS and Linux, and the README's C1 audit command.
- Demo timing. The script has about 195 spoken words.

**For the A3E owner.** One A3E test requires the C3C report to omit the +34.34% figure. The [C3C clarification](../Fortitude-C3C.md#reporting-clarification--28-december-2026) therefore describes that result and links to the number instead of printing it. That assertion can now be retired.
