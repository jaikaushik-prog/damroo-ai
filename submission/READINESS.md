# Fortitude | Submission readiness

Reassessed on 28 December 2026 against `main` at `a941631` and the official Problem 1 brief. The brief was read privately and is not in this repository.

**Ready for Jai's final review and submission.** The code, report, one-page note, project description and dashboard are in place. The validation results are published and shown in the dashboard, and the [narrated demo](https://fortitude-demo-jai.tanmandrill64.chatgpt.site) is public. Jai can now review the one-page note and complete the portal entry. The 2024–2025 test is sealed.

## Remaining checklist, in priority order

The brief gives the end time as **19:00 IST on 28 December 2026**. [START-HERE](../START-HERE.md) mentions an early cutoff at **15:00**, so confirm the time on the portal first.

| | Item | Owner | What is needed |
|---|---|---|---|
| ☐ | **1. Confirm the portal** | Jai | Exact deadline, accepted formats, and whether an entry can be edited |
| ☑ | **2. Publish the validation export** | Codex 1, with Jai's approval | Done at `01b8861` |
| ☑ | **3. Fill in the validation figures** | Claude Code | Done. [How they are checked](#how-the-validation-figures-are-checked) |
| ☑ | **4. Record the narrated demo** | Jai | Done, as Jai confirmed |
| ☑ | **5. Check the recording link** | ChatGPT | [Public demo · 3:29](https://fortitude-demo-jai.tanmandrill64.chatgpt.site) opened without a sign-in prompt. Playback and all eight chapter buttons were checked in Chrome. |
| ☐ | **6. Review the [one-page note](ONE-PAGER.md)** | Jai | It must be a truthful account of AI use, mistakes and human choices |
| ☐ | **7. Check the final commit** | Jai or an assistant | Run the quickstart from a fresh clone |
| ☐ | **8. Submit** | Jai | Paste the [project description](PROJECT-DESCRIPTION.md). Save the confirmation |

### The reserved test

**We recommend submitting with 2024–2025 still sealed.** Opening it needs a final freeze, an independent check of the data calendar and a separate approval from Jai. The formal test planned for it also needs a daily market series that the runner doesn't export. Adding that means changing and rechecking the runner first. There is no safe way to rush this.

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
| Decision system and factors, with reasons | 25 | Partial | Five defined factors, a clear decision with reasons, and a test of each one | No factor has been shown to help. In validation the original system trailed F1 alone in every setting |
| Backtest quality | 25 | Partial | Rules fixed first, one validation run on data kept aside, costs, every setting and loss published, and an [audit](../review_tests/A3E-verification.md) that passed the accounting, execution and leakage checks | The original system lost in both periods, validation covers only two years, and the last period is sealed. Prices, membership and fills are unverified |
| Code quality | 20 | Strong | Standard-library Python, broad tests, independent audits, working setup, and a one-run lock on evaluation data | One [minor counting defect](../review_tests/A3E-verification.md) remains in the development engine, with no effect on published books. The evaluation runners fix it. No automated checks on push |
| Risk management | 15 | Partial | Target, loss limit per trade and overall, size cap, gate, and breaches reported | 18 of 172 development sales and 12 of 140 validation sales exceeded their planned loss. The permanent halt left long periods in cash. A restart policy exists only as synthetic research |
| Demo and explanation, with the AI log | 15 | Ready | One-page note, ten-step guided tour, a dashboard view of the [validation results](../dashboard/docs/demo-1080p/15-validation.png), and a recorded narrated demo | [Public video](https://fortitude-demo-jai.tanmandrill64.chatgpt.site) with eight chapters and an MP4 download |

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
| Data kept unseen until a final test | **Partly met.** 2022–2023 was kept back, then run once and published. 2024–2025 is still sealed. An early quality scan read both | [Validation results](BACKTEST-REPORT.md#validation-results-20222023) |
| Working code with setup instructions | Met. Historical runs need private data | [Quickstart](../README.md#quickstart) |
| Report: profit by period, win rate, largest drawdown, results against targets | Met | [Summary](BACKTEST-REPORT.md#summary-for-the-brief) |
| Short demo | [Watch the narrated demo · 3:29](https://fortitude-demo-jai.tanmandrill64.chatgpt.site) | [Short script](DEMO-SCRIPT.md), [screens](../dashboard/docs/demo-1080p/README.md) |
| One page: design, limits, omissions and AI log | Draft ready, one A4 page. Needs Jai's review | [One-page note](ONE-PAGER.md) |
| Historical or simulated data only, no real money | Met | No broker connection |
| Bonus: a factor of your own, and where it came from | Possible with F2, F3 or F4. It adds no points | [Question 26](JUDGE-QA.md#design-and-ai) |

We chose a 3:29 recording, a 1% monthly target, 20 bp per side, an 8% halt and ten positions. The brief specifies no exact demo duration.

## How the validation figures are checked

- **One source.** Every validation figure comes from the [approved export](../examples/c5b/dashboard.json).
- **Recomputed.** `python -B -m submission.validation` recalculates returns, months, win rates, costs and differences from other fields, then prints every table in the [report](BACKTEST-REPORT.md#validation-results-20222023).
- **Tested.** `python -B -m unittest discover -s review_tests -p "test_s5*.py"` fails if a table differs from the export, if a stated result is wrong, or if a short document uses a percentage that is not in the report.

**Do not run the validation command again.** The approval is used up. The start marker is what blocks a second run.

## Still pending

| Item | Status |
|---|---|
| Reserved evaluation, 2024–2025 | Sealed. Not approved, not run |
| Factor removals on unseen data (C4B) | Not run. No approval |
| Demo link | [Public watch page](https://fortitude-demo-jai.tanmandrill64.chatgpt.site). Playback and chapter navigation verified |

## Checks run for this package

Run on Windows 11 with Python 3.13.14 and Node, in an isolated checkout. The full Python suites ran at `4f96a99`. The engine has not changed since. Test files that did change were rerun on `18c94cc` or `01b8861`.

| Check | Result |
|---|---|
| Engine tests, `tests/` | All passed. The approval-related check in `test_c4c.py` was fixed at `18c94cc` |
| Independent review tests, `review_tests/` | All passed, apart from one that A3E marks as an expected failure and three that do not apply. The approval-related checks in A4C and A4F were fixed at `3169fee` |
| R2, R3A, R3B, R3C, R4A, R4C, R4D, C1B, C1C, R5B | 22, 29, 19, 17, 17, 15, 10, 21, 9 and 26 passed |
| Runners after validation | C4C refuses the reserved block. C4B refuses both blocks. I did not run C4C's validation command |
| Dashboard fixtures, tests and build | Passed, with 165/165 tests, at `a941631` |
| Ten-step tour in Edge | Passed at eight screen sizes with no external requests at `01b8861`. D8 records its own browser checks in the [AI log](../AI_LOG.md) |
| Demo script in Edge | All ten steps, then the Weighting tab, worked at 1440×900 and 1920×1080 at `01b8861` |
| R4C and R4D figures in the report | All match their source reports |
| Validation figures | Every table matches the approved export. The main claims are recomputed from it |
| Development headline figures | Recomputed from the [published JSON](../examples/c3c/aggregate.json). Unchanged |
| Local links and anchors in the README and `submission/` | All resolved |
| One-page note | Prints on one A4 page |

**From the earlier S1 check, not repeated:** a clean `npm ci`, the C2A and C2B README commands, and the synthetic replay. Their files have not changed.

**Not tested**
- The validation run, its private output, and its receipt. I checked the published export, not the prices behind it.
- The other historical runs, which need private data. R3B, R3C, R4A, R4C and R4D figures come from their reports.
- Double-clicking `Start-Fortitude.cmd`. I started the server it uses from a command line.
- macOS and Linux, and the README's C1 audit command.

**Recording.** The published video uses Jai’s narration and runs 3 minutes 29 seconds. The earlier short script is a separate walkthrough.

**For the A3E owner.** One A3E test requires the C3C report to omit the +34.34% figure. The [C3C clarification](../Fortitude-C3C.md#reporting-clarification--28-december-2026) therefore describes that result and links to the number instead of printing it. That assertion can now be retired.
