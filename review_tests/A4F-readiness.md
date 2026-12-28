# A4F · Final validation readiness review

| | Verdict |
|---|---|
| **Engineering** | **READY** for one C4C validation run, at engine digest `f2b18f08…a223` (commit `75ee3d9`) |
| **Permission to run** | **NOT YET GIVEN.** Jai's approvals below are outstanding and both registries are empty |

All three A4C findings are closed and I found no new engineering blocker, including in R5D. The one piece of independent evidence still missing is the signed list of empty 2022–2023 sessions. This review approves nothing. It used invented prices, public dates and published text only.

## The three findings

| Finding | Status | Evidence |
|---|---|---|
| **A4C-1** Digest missed code that runs | **Closed, tested** | Changing any repository module a run loads now changes the digest or stops preflight. Only the two approval registries are exempt. I repeated the WG weight attack and the position cap attack, and both are refused. So are an added package file and edits to the configuration, the R4C protocol and the reviewed C3C report |
| **A4C-2** Empty sessions were not reported | **Closed, tested** | `audit.history_unobserved` and `audit.target_unobserved` name the right dates on each side of the seam, including the first day of a block. An empty alpha session becomes history in beta. Missing evidence stops a historical report |
| **A4C-3** Full-size rebuild never compared | **Closed on published evidence** | [C4E](../Fortitude-C4E.md) reports 73,413 rows, 267 gates and 267 pools matching, in 980.4 s at 603.5 MiB. I did not rerun it, because it needs private data |

For A4C-3 I checked what can be checked in public:

- C4E's comparison accepts an independently built reference on invented data. It stops on every error I planted: each score column, coverage count, row order, a lost row, gate, pool, a lost signal, all 11 ranked arms and the WG weights.
- The row and panel counts equal those [R3B](../Fortitude-R3B.md) published earlier. The 4,182 and 1,900 selection counts follow from 380 panels.
- The receipt is prose. It says the final code was used but does not print the engine digest. **Settled since:** [C4F](../Fortitude-C4F.md) published the one-line JSON, and its engine digest is the approved one.

## Other checks

**The repair changed nothing else.** I ran the code before and after C4E on both invented blocks: 552 C4B and 120 C4C books each. Every field is identical except the two new lists and the digests.

**Rehearsal on the real calendar.** I ran C4C's formation, 120 books and report over the public 2022–2023 session list, joined to the true development clock, with 65 invented names. It included two outages, a suspension, a late listing, a stock that stops trading, a malformed bar and trades outside market hours.

- 99 scheduled decisions, one rejected at the end, 494 sessions and 24 months, as in [A4D](A4D-calendar.md).
- The Diwali decision of 12 November 2023 opened nothing.
- Every selection list matched my own ranking. Four full books matched my exact-fraction ledger.

**Calendar.** C4E reports that the private file matches my A4D reference with no missing, extra or mistimed session. Its worked dates around 12 November 2023 are correct. I have not seen the private file.

**R5A.** The protocol is identical to the version frozen in `6c1e1c6` except for the runner revision, which now correctly names `75ee3d9`. Hypotheses, decision rules and settings are unchanged, and the runner's weights, arms, coverage rules, times, fees and slippage match it.

**Tests.** A4C: 91 passed, 3 not applicable. The two regressions now fail, not skip, if a finding returns. A4F 23, A4D 16, A4E 16, S3B 16, C4B/C4C/C4E 31, C3C/R4A/R4C 53 and R5B–R5D 51 passed.

## Outstanding before a run

**Owner approvals (Jai).** These block the run.

1. Record whether a fresh data extension exists or is unavailable, as [P02](../Fortitude-P02.md) and R5A require. `DECISIONS.md` has no such entry.
2. Record the decisions being tested. `DECISIONS.md` stops at D14, whose primary comparison is F against B. It does not mention WG, R5A's primary comparison of WG against W0, or acceptance of the data limits listed in [C4C's checklist](../Fortitude-C4C.md#owner-release-checklist).
3. Obtain the [independent calendar sign-off](#calendar-sign-off-for-r5d) below.
4. Give written approval for one validation run, naming the revision, release ID and digest. Then commit that single registry line on its own.

**At launch (operator).**

- Use a clean checkout with no untracked or ignored files, and confirm preflight prints the digest above. The digest covers the files that run today. It cannot see a stray file that shadows a standard library module.
- Have at least 4 GiB of memory free. I measured 3.7 GiB free on this PC during the review. I estimate the run needs a little over 1 GiB, so this is a margin, not a proven need.
- The start marker is claimed before the data is read. A crash after that spends the approval.

## Calendar sign-off for R5D

[R5D](../r5b/README.md) (`6c7a5e6`) is **compatible with C4E** and did not touch the engine. It needs a private calendar review, with its digest held separately, before it will compute any statistic. On my full 494-session rehearsal it accepted the matching review and refused ten altered ones: lost, added, changed or misplaced dates, a null list, another release and another block. The full-length report, including a book with an unresolved holding, also passed S3B's checks and R5D's statistics. I did not use the approval path.

**What is settled by public evidence, and what is not:**

| Review field | Expected value | Still needs independent sign-off? |
|---|---|---|
| `history` | 1,713 development dates, digest `3e5d9bae…38a3` | No. Confirm the digest |
| `target` | 494 dates from A4D, digest `e09fb935…2b8a` | No. Confirm the digest |
| `history_unobserved` | The 18 dates in [C1C](../outputs/c1c-diagnosis.json), digest `961cf463…1bad` | No. Confirm the digest |
| Session hours | Not in R5D's review. A4D digest `f77d5a84…0bdbe` of the release calendar | No. C4E reports a match. Confirm it on the rebuilt record |
| **`target_unobserved`** | **The 2022–2023 sessions on which no stream has any record** | **Yes. This is the only date evidence that public sources cannot settle** |
| `release_sha256` | Digest of the final release record | Yes, as part of the record review |

Digests use C4B's compact JSON. The full values are in `SignOff` in [the tests](test_a4f_readiness.py).

**The remaining sign-off, exactly:**

1. Someone other than the person who runs C4C lists the empty 2022–2023 sessions from timestamps only, with no prices. Count a session as observed if any stream has any record that day, even outside trading hours or with zero volume. C4E uses that definition. C4D says it reconciled these timestamps privately, but no signed list is published or confirmed.
2. Compare that list with my prediction below and explain every difference.
3. Finalise the release record first, then write its digest into the review. A new release needs a new review.
4. Jai records the reviewer, the time and the review's digest outside the review file, **before** approving the run. Nothing may be copied from the result.

**My prediction for step 2.** C1C showed that 17 of the 18 development gaps fall on every 101st calendar day from 1 January 2015. If that export fault continues, these five sessions are empty: **10 March and 28 September 2022, and 18 April, 28 July and 6 November 2023.** This comes from public dates. I have not seen the data.

**R5D has one gap, not blocking.** It checks how many history dates there are, but not each one, because the report does not export them. It accepted a review with 26 February 2021 changed to a Saturday. No statistic would change, and the history digest above closes the gap.

**Know this before spending the run.** If the five gaps are real, at most **35 of the 98 usable decisions** can pass the primary 60/60 rule, against 95 at 58/60. The same rule reproduces the 117 development panels exactly. The primary WG against W0 comparison would then rest on few cohorts, concentrated in mid-2022 and early 2023. That is a reason to expect a weak answer, not a reason to change the frozen settings.

## Limits to remember when reading the result

- **The full historical command has never run from start to finish.** That is by design. Its parts are tested separately, and I read the rest against the custody rules without finding a fault.
- **Zero-volume rows count as observed.** A session holding only such rows is not listed as an outage. Compare both lists with the signed-off record, and also look at stale marks.
- **A held stock that stops trading freezes its book.** The final return is then withheld and new entries stop. This is the agreed rule. In my rehearsal it happened to B, M and MG.
- Validation is descriptive under R5A. It cannot by itself prove that WG is better.

```sh
python -B -m unittest discover -s review_tests -p "test_a4f*.py"
```

[23 tests](test_a4f_readiness.py). The calendar rehearsal takes about a minute.
