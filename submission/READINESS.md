# Fortitude | Submission readiness

Assessed on 28 December 2026 against `51b166a`, with updates for C4A (`969d8d2`) and R4A (`1b64b8d`), which landed during the work.

**Not ready to submit yet.** The code, tests and negative results are well documented. Three things matter most: there is no unseen evaluation, the official brief has not been checked against this package, and the demo is not recorded.

## Rubric assessment

The weights come from [RESEARCH.md](../RESEARCH.md). The official rubric is not in the repository. Ratings are our own judgement, not predicted scores.

| Area | Weight | Rating | Evidence | Main gap |
|---|---:|---|---|---|
| Decision quality | 25 | Partial | Five defined inputs, stated reasons, one-factor omissions, [rules set before results](../r3b/PROTOCOL.md) | Results do not support the combined ranking. Removing any factor except F2 did better at the primary setting |
| Backtesting | 25 | Partial | 48 settings per arm, costs, monthly results, [adverse findings kept](../Fortitude-C3C.md) | No unseen test. Inputs and fills are unverified |
| Code | 20 | Strong | Standard-library Python, broad tests, [independent review](../review_tests/A3D-verification.md) | Historical runs need private data. No licence or automated CI. C3C has no independent review on `main` |
| Risk | 15 | Partial | Caps, stops, gate, halt and recorded breaches | Gap losses exceeded budgets. The halt left 39 months in cash, and removing it raised drawdown |
| Explanation | 15 | Partial | README, report, Q&A, script and working dashboard | Demo not recorded, script not rehearsed, C3C not in the dashboard |

## Requirements

**Recorded in the repository.** These come from project notes, not the original brief. Check each one against the portal.

| Requirement | Source | Status |
|---|---|---|
| Five justified inputs | [R1](../Fortitude-R1.md) | Met |
| BUY, SELL and STAY OUT reasons | [R1](../Fortitude-R1.md) | Met in the ledger and dashboard |
| Position sizes, costs, risk limits, profit target | [R1](../Fortitude-R1.md) | Met. The 1% target was missed in 63 of 65 months |
| At least two years of daily history | [P01](../Fortitude-P01.md) | Met on provisional data, 2016–2021 |
| Final unseen evaluation | [P01](../Fortitude-P01.md), [P02](../Fortitude-P02.md) | **Not met** |
| Runnable code with setup | [RESEARCH.md](../RESEARCH.md) | Met for synthetic runs. Historical runs need private data |
| Historical backtest report | [RESEARCH.md](../RESEARCH.md) | Draft ready |
| Short demo | [RESEARCH.md](../RESEARCH.md) | Script ready, recording pending |
| One page on design, limits, omissions and AI use | [RESEARCH.md](../RESEARCH.md) | Draft ready. Prints on one A4 page at 10.5 pt |
| AI log | [R1](../Fortitude-R1.md) | Met |
| Explain and change code within 15 minutes | [RESEARCH.md](../RESEARCH.md) | Not rehearsed |

**Project assumptions, not confirmed rules**
- A 90-second demo.
- The 1% monthly target, 20 bp cost, 8% halt and ten positions.
- That an outcome-unseen but previously scanned period would count as unseen.
- That judges accept a historical run they cannot reproduce without private data.

**Missing from the repository. Confirm on the portal.**
- The original brief and full rubric wording.
- Demo format, maximum length and hosting rules.
- File format and page rules for the report and one-page note.
- Whether a public repository link is enough, and which commit is judged.
- Whether submissions can be edited, and team or eligibility rules.
- The deadline. [START-HERE.md](../START-HERE.md) records an early cutoff at 15:00 IST and the event ending at 19:00 IST on 28 December.

## Checklist

**Must do**
1. Jai: compare this package with the official brief, and confirm the deadline.
2. Jai: decide on the unseen test. Either freeze and release one run, or submit with it clearly marked as not done. Do not tune after opening it. The [C4A runner](../Fortitude-C4A.md) has rehearsed the process on synthetic data only. A separately approved data adapter is still needed.
3. Jai: read and correct the one-page note, especially the AI use and human decision sections.
4. Record the demo and check that its link opens while signed out.
5. Run the quickstart from a fresh clone of the final commit, then submit and save the confirmation.

**Should do**
6. Check D4 if it lands, then update the README, demo script and this page.
7. Get an independent check of the R4A diagnosis, which is summarised in the backtest report.
8. Get an independent review of the C3C engine.
9. Jai: complete the blank lines at the top of [DECISIONS.md](../DECISIONS.md). Also record the C3C approval, which appears in its [protocol](../examples/c3c/PROTOCOL.md) but not in that file.
10. Rehearse a live change, such as raising costs, and explain why the number of trades can change.

**If time allows**
11. Choose a licence. The repository is public and has none.
12. Add automated tests on push.

## Checks run for this package

Run on Windows 11 with Python 3.13.14 and Node 24.18.0, in an isolated checkout of `51b166a`.

| Check | Result |
|---|---|
| Engine tests, `tests/` | 139/139 passed |
| C4A tests, preflight and both synthetic blocks, after rebasing onto `969d8d2` | 16/16 passed, and both blocks matched their reference hashes |
| Independent review tests, `review_tests/` | 169/169 passed |
| Research and audit tests: R2, R3A, R3B, R3C, C1B, C1C | 22, 29, 19, 17, 21 and 9 passed |
| Synthetic replay | 8/8 Python tests and the Node check passed |
| C2A and C2B README commands | Output matched the published [trace](../examples/c2a/trace.json) and [summary](../examples/c2b/summary.json) |
| Dashboard cases 01–03 at 20 bp | ₹891.00, −₹10,785.60 and ₹0.00, as documented |
| Dashboard install, fixtures, tests, build | Passed, with 62/62 tests |
| Dashboard browser walkthrough in Edge | Passed at seven sizes with no external requests |
| Links in the README and these documents | All local links and anchors resolved |
| C3C figures quoted in the report | Recomputed from the published JSON |

**Not tested**
- The historical simulation, R3B, R3C and R4A runs, which need private data. Their figures were checked against published reports only.
- macOS and Linux, the README's C1 audit command, and the 40 bp dashboard cases as separate command-line runs.
- External website links in older documents, and demo timing.
