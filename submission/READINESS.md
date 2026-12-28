# Fortitude | Submission readiness

Reassessed on 28 December 2026 against `main` at `ae51120` and the official Problem 1 brief. The brief was read privately and is not in this repository.

**Not ready to submit yet.** The code, report, one-page note and dashboard are in place. The final unseen test has not been run and the demo has not been recorded.

## Blockers, in priority order

The brief gives the end time as **19:00 IST on 28 December 2026**.

1. **Final unseen test.** The brief asks for it. It needs Jai's written release and a historical data adapter that does not exist yet. If it cannot be done safely in time, submit with it clearly marked as not run. Do not rush it or tune afterwards.
2. **Demo recording.** The dashboard and [script](DEMO-SCRIPT.md) are ready. Record it, then check the link while signed out.
3. **Jai's review of the [one-page note](ONE-PAGER.md).** It must be a truthful account of AI use, mistakes and human choices.
4. **Submission route.** The brief does not say how to submit, which formats are accepted or whether entries can be edited. Check the portal.
5. **Final commit.** Run the quickstart from a fresh clone of the chosen commit, submit, and save the confirmation.

**Useful, not blocking**
- Rehearse explaining the code and making a small change. Finalists do this in a 15-minute live call.
- Complete the blank lines at the top of [DECISIONS.md](../DECISIONS.md). Record the C3C approval there too. It appears only in the [C3C protocol](../examples/c3c/PROTOCOL.md).
- Get an independent check of R4A.
- Choose a licence. The repository is public and has none.

## Against the scoring

Ratings are our own judgement, not predicted scores.

| Area | Points | Rating | Strengths | Gaps |
|---|---:|---|---|---|
| Decision system and factors, with reasons | 25 | Partial | Five defined factors, a clear decision with reasons, and a test of each one | No factor has been shown to help, and removal results are unstable |
| Backtest quality | 25 | Partial | Rules fixed first, costs, 48 settings, all losses kept, and an [audit](../review_tests/A3E-verification.md) that passed the accounting, execution and leakage checks | **No final unseen test.** Prices, membership and fills are unverified |
| Code quality | 20 | Strong | Standard-library Python, broad tests, independent audits, working setup | One [minor counting defect](../review_tests/A3E-verification.md) remains, with no effect on published books. No automated checks on push |
| Risk management | 15 | Partial | Target, loss limit per trade and overall, size cap, gate, and breaches reported | 18 of 172 sales exceeded their planned loss. The halt left 39 months in cash |
| Demo and explanation, with the AI log | 15 | Partial | One-page note, guided tour and script | **Demo not recorded.** Script not rehearsed |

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
| Data kept unseen until a final test | **Partly met.** 2022 onwards is unopened for performance, though an early quality scan read it. **The test is pending** | [Pending items](BACKTEST-REPORT.md#pending-or-not-done) |
| Working code with setup instructions | Met. Historical runs need private data | [Quickstart](../README.md#quickstart) |
| Report: profit by period, win rate, largest drawdown, results against targets | Met | [Summary](BACKTEST-REPORT.md#summary-for-the-brief) |
| Short demo | **Pending recording** | [Script](DEMO-SCRIPT.md) |
| One page: design, limits, omissions and AI log | Draft ready, one A4 page. Needs Jai's review | [One-page note](ONE-PAGER.md) |
| Historical or simulated data only, no real money | Met | No broker connection |
| Bonus: a factor of your own, and where it came from | Possible with F2, F3 or F4. It adds no points | [Question 18](JUDGE-QA.md#design-and-ai) |

**Our choices, not rules in the brief:** a 90-second demo, the 1% target, the 20 bp cost, the 8% halt and ten positions.

## Still pending

| Item | Status |
|---|---|
| Validation, 2022–2023 | Not released, not run |
| Reserved evaluation, 2024–2025 | Not released, not run |
| Historical data adapter | Not built. [C4A](../Fortitude-C4A.md) refuses historical runs |
| Demo recording | Not done |
| R4C, a comparison of factor weights | [Planned](../r4c/PROTOCOL.md). No results used here |

## Checks run for this package

Run on Windows 11 with Python 3.13.14 and Node 24.18.0, in an isolated checkout of `ae51120` plus this update.

| Check | Result |
|---|---|
| Engine tests, `tests/` | 155/155 passed |
| Independent review tests, `review_tests/` | 248 run. 247 passed and one is marked by A3E as an expected failure |
| R2, R3A, R3B, R3C, R4A, C1B, C1C | 22, 29, 19, 17, 17, 21 and 9 passed |
| Dashboard fixtures, tests and build | Passed, with 87/87 tests |
| Dashboard walkthrough in Edge, including the guided tour | Passed at seven sizes with no external requests |
| README dashboard command on port 5176 | Page and app code loaded |
| Three A3E figures and the factor-removal table | Recomputed from the [published JSON](../examples/c3c/aggregate.json) |
| Local links and anchors in the README and `submission/` | All resolved |
| One-page note | Prints on one A4 page |

**From the earlier S1 check, not repeated:** a clean `npm ci`, the C2A and C2B README commands, and the synthetic replay. Their files have not changed.

**Not tested**
- The historical runs, which need private data. R3B, R3C and R4A figures come from their reports.
- macOS and Linux, and the README's C1 audit command.
- Demo timing. The script has about 170 spoken words.

**For the A3E owner.** One A3E test requires the C3C report to omit the +34.34% figure. The [C3C clarification](../Fortitude-C3C.md#reporting-clarification--28-december-2026) therefore describes that result and links to the number instead of printing it. That assertion can now be retired.
