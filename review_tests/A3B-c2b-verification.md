# A3B · Independent C2B black-box verification

Claude Code · 27 Dec 2026 · Verdict **PASS** for the synthetic comparison plumbing in scope

## What was tested

| Item | Value |
|---|---|
| Implementation | C2B at `b1170e3`. Tested from an isolated checkout of main at `6ebc128`. `fortitude/`, `examples/` and `tests/` are byte-identical to `b1170e3`. |
| Interface | `python -B -m fortitude.c2b - --arms all` plus flags, with synthetic `fortitude.c2b.scenario.v1` JSON on stdin and the `fortitude.c2b.report.v1` report on stdout. |
| Sources for the expectations | [examples/c2b/README.md](../examples/c2b/README.md), [P03 r1.1](../Fortitude-P03-Five-Factor-Protocol.md), [the P03 review](../Fortitude-P03-Review.md) and the [A3A fixtures](A3A-acceptance.md). |
| Independence | No `fortitude` module is imported. Expected selections come from my own rank helper, and accounting checks replay the reported fills by hand. I didn't read the engine code or Codex's tests. |
| Data | Synthetic only: 60–101 invented names, prices near 100, ATR 2 and binding 500-share sizes. |

```sh
python -B -m unittest discover -s review_tests -p "test_a3b*.py" -v
```

**Results:** 34/34 A3B tests pass. All earlier review suites still pass at this checkout (A2C, A3A and A3B together). Codex's C2B suite passes 20/20; I ran it as a smoke check only and didn't read it.

## Coverage of the twenty assigned items

| # | Item | Test evidence | Result |
|---|---|---|---|
| 1 | Common eligibility mask | Excluding names for a missing f3, ineligibility, outside-prior status or a missing mark removes them from every arm's ranking, M included. Mask size 66. | Pass |
| 2 | 59 versus 60 names | 60 admits. 59 blocks entries in all eleven arms and sets a panel reason. | Pass |
| 3 | Positive top 30% and stable ties | 21 of 70. A tie at 21st place goes to the lower ID. Nonpositive F1 is dropped after the cut (17 names remain). | Pass |
| 4 | Within-shortlist percentiles | Ranks with average ties match my derivation to 1e-12 for F, B, O1, O2 and M. A3A P-01 passes. | Pass |
| 5 | Singleton and empty shortlist | A singleton gets ranks of 0.5, score 0.5 and one buy. An empty shortlist gives no selection and no buys. | Pass |
| 6 | Equal-weight F1–F4 | Scores and order match. A3A P-05 (7/12, 7/12, 5/12, 5/12, ordered by ID) passes. | Pass |
| 7 | F5 blocks entries, not ranks | f5 false blocks MG, B, F and O1–O4. F and U have identical rankings. simple false blocks only R. | Pass |
| 8 | Missing market evidence | No arm buys, including M, U and O5. | Pass |
| 9 | Membership of M, MG, B, F, U, R, O1–O5 | All eleven pre-gate selections match my derivation. | Pass |
| 10 | O5 equals U | The full arm records are identical. | Pass |
| 11 | Future-data mutation | Changing every quote, mark and panel after D5 leaves the D0 decisions, daily records through D5 and events through D5 identical. | Pass |
| 12 | Independent ledgers | Replaying every fill from ₹10,00,000 reproduces the reported cash and NAV in every arm and on every confirmed day. One book can halt while another trades. A blocked holding counts toward the ten-position limit. | Pass |
| 13 | Same-open proceeds | Default: 9 of 10 rotation buys fill and the cash is ₹5,47,100 (S044 cancelled). With the flag: 10 fill and the cash is ₹4,97,000. | Pass |
| 14 | Scheduled exits and boundary | Sales at t+6 carry reason SCHEDULED. A repeated selection is netted. A boundary cohort is rejected even when later quotes exist. There are no events after the block end. The first-signal rule holds without a preceding session. An omitted panel blocks entries but keeps exits. | Pass |
| 15 | Stale valuation and unresolved holdings | A stale date and the day after it have null returns, and the block net P&L is null. A stale close on a signal date blocks new risk only in books holding that name. An untradable exit at the block end leaves {S000: 500} unresolved. | Pass |
| 16 | Net P&L, costs, turnover and exposure | Charges ₹2,020, net P&L ₹7,980, ending NAV ₹10,07,980, turnover ₹10,10,000, D1 exposure 500,000/999,000. At 40 bp: 500 shares charged ₹200 each. | Pass |
| 17 | Full versus partial months | January and March are partial (target null). February is full and meets the 1% target, checked against its opening equity. The denominator is 1. | Pass |
| 18 | D/K, D/10 and D/J | Two switches give D = 0.05, D/K = D/10 = 0.005 and D/J = 0.025. | Pass |
| 19 | Missing changed versus unchanged labels | A missing unchanged label still gives D = 0.05, flags the row incomplete and records the failure. A missing changed label makes D null and reduces measured coverage. | Pass |
| 20 | F−M = F−B + B−MG + MG−M | Each spread equals the difference of the arms' net returns and the identity holds to 1e-15. Exact daily spreads +0.001 and −0.001 give a mean of zero. | Pass |

**Adversarial and contract cases.** The CLI exits nonzero with no output for:
- a null F5 while market data is available;
- a duplicate ID;
- a panel dated off the calendar;
- a signal close that conflicts with the mark;
- more than 100 prior members.

**Negative controls.** These prove the tests can detect wrong output:
- Corrupting one daily cash value by one paisa makes the reconciliation fail.
- A selection built with descending ID ties is distinguished from the reported, correct ascending order.

## Findings

| Class | Finding |
|---|---|
| **Confirmed defect** | None found. |
| **Incorrect test expectation** (mine, corrected) | **1.** I expected a nonzero mean F−M spread. F avoids M's D1 entry fee and pays the same fee at D6, so the mean is exactly zero; the test now asserts the derived daily spreads. **2.** My first halt scenario ignored C2B's ATR stops. The 83 open gaps through the 96 stops before the close, and the halt then triggers at an 8.68% drawdown. The test now asserts the stop sales and the halt. **3.** Before the first run, my mutation case also altered the cut-date panel and created conflicting signal closes. I fixed this before executing. |
| **Ambiguous specification** (not blocking) | A single stale date nulls the whole block's net P&L, even if later dates reconcile. This follows the README and is conservative. P03 §11C also allows incomplete metrics to be labelled provisional, so Jai should confirm that null rather than "provisional" is intended. |
| **Untested functionality** | **(a)** `risk_breaches` diagnostics. **(b)** Multiple blocks and halts across block boundaries. **(c)** The arms N (noise placebo), M-native, M-long and Passive from P03 §9, which C2B doesn't yet implement. **(d)** F1–F5 feature computation, the HMM, and the A3A F1–F5 and F5 fixtures, which are outside C2B. **(e)** Any historical data. |

## Verdict

**PASS.** Every assigned item passes against independently derived expectations on synthetic inputs, with no blocking issues. The pass covers C2B's portfolio plumbing only. It says nothing about factor values, model behaviour or historical performance.
