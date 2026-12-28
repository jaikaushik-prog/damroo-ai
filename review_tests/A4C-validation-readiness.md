# A4C · Validation readiness audit of C4B and C4C

> **Update.** C4E (`75ee3d9`) closed all three findings below. The current verdict is in [A4F](A4F-readiness.md). The rest of this page is the original audit of `aeff739`.

**Verdict: not ready for release.** I found no lookahead, block contamination, ranking error or accounting error in C4C at `aeff739`. Two confirmed defects in the release safeguards and one untested stage should be closed first. Both historical blocks stay sealed. Everything here used invented prices, public dates and published aggregates.

**The private validation record prepared in [C4D](../Fortitude-C4D.md) should not be approved as it stands.** It is tied to the C4C revision that has defect A4C-1. Fixing that changes the engine digest, so the record must be rebuilt and [R5A](../Fortitude-R5A.md), which freezes `aeff739`, must name the new revision. The manifest and calendar can stay the same.

## Fix before any release

### A4C-1 · High · The approved digest does not cover all the code that runs

`preflight` fingerprints named files. Python also executes files that are not on the list, and any of them can change a rule.

| | |
|---|---|
| Smallest input | In a scratch copy, append three lines to `r4c/__init__.py` that make `order` use (1,2,1,2) whenever (2,2,1,1) is requested |
| Expected | `engine_sha256` changes, so an approved release is refused |
| Actual | The digest stays `85642037…`. The alpha run completes, its result changes from the published `fa1a8738…` to `1ff32198…`, and the export still says WG is `[2,2,1,1]` |
| Also shown | Appending `CAP *= 2` through `fortitude/c3c/__init__.py` doubles the position cap with C4B's digest unchanged |
| Consequence | An approved historical run could use different rules from those Jai approved, and its report would not show it. The owner's manual revision check is the only protection |
| Uncovered, C4B | `__init__.py` in `c1b`, `c1c`, `fortitude`, `fortitude/c3b`, `fortitude/c3c`, `fortitude/factors`, `r2`, `r3a`, `r3b` |
| Also uncovered, C4C | `r4a/__init__.py`, `r4c/__init__.py`, `fortitude/c3c/__main__.py`, and `r4c/replay.py` (development parity only) |
| Fix (Codex 1) | Fingerprint every repository module that is loaded, or list these files. Keep only the approval registries exempt |
| Regression | `test_the_approved_digest_covers_every_executed_module`. It skips with the open list now and passes once the list is empty |

No such drift exists today. The files are ordinary docstrings and imports.

### A4C-2 · Medium · A wrongly listed session shifts the strategy and the report does not say so

The loader refuses a trading day that is missing from the clock. It cannot refuse a listed day on which nobody traded, because a real outage looks the same.

| | |
|---|---|
| Smallest input | Alpha's calendar with one extra Saturday, 2001-06-23, and no rows for it |
| Expected | Accepted as a possible outage, and named or counted in the export |
| Actual | Accepted. The next two signals move from 29 June and 6 July to 28 June and 5 July. Eligible 60/60 panels fall from 4 to 2 and in-block panels from 3 to 2. W0's return changes from −0.22% to −0.12%. No audit field counts sessions without data |
| Consequence | One calendar mistake changes every later rebalance date in the block. The only traces are indirect: a missing NAV mark and fewer panels |
| Fix (Codex 1) | Export the dates, or at least the number, of listed sessions with no observations, for the target and for its history. Compare them with the signed-off list before using any result |
| Regression | `test_a_session_nobody_traded_is_visible_in_the_export`. It skips as open now |

The reverse error, a real outage left out of the calendar, leaves no trace in the data at all.

**How much it matters in 2022–2023:** dropping only the Diwali session of 24 October 2022 would move 58 of the 98 usable signal dates. The loader would catch that one, because prints exist for it. It would not catch an extra day.

**C4D's published counts agree with mine.** From a holiday list I wrote from memory I get 247 and 245 ordinary days, 494 live sessions, 36,924 five-minute starts and 99 signals with 98 usable. The first signal is 4 January 2022, the last usable one is 19 December 2023 with exit on 28 December, and 27 December is rejected. This does not replace checking the private file against the exchange notices.

### A4C-3 · Blocker by omission · The full-size feature rebuild has never been compared with known answers

A historical run recomputes F1–F4 and the gate from raw bars. Both development parity checks used frozen scores instead, as C4B and C4C disclose. My independent P03 rebuild agreed on 62 invented names, which supports the logic but not the full-size run. Time and memory are also unmeasured, and a crash after the start marker spends the release.

**Required:** on the authorised machine, run the C4B formation over development only. Compare it with all 73,413 frozen rows, 267 gates and pool sizes, and record time and peak memory. This opens no new period, but it needs Jai's go-ahead and Codex 1's private installation. I have not run it.

C4D reports too little free memory for the planned run on the current machine. That makes a failed one-shot run a real risk, not a theoretical one.

## Your nine points

| # | Point | Result | Evidence |
|---|---|---|---|
| 1 | No lookahead | **Pass** | Rewriting all later prices, volumes and gates leaves earlier scores, picks and NAV unchanged. Data past the block is never read. Alpha never opens beta's files |
| 2 | Warm-up across the seam | **Pass** at 62 names | Files loaded in parts equal one continuous read, field by field. Scores and gate at each block's second signal match an independent rebuild. Full size: A4C-3 |
| 3 | Fresh capital | **Pass** | Every block starts at 100 with no holdings, peak or halt, including after a halted block |
| 4 | Five-session continuity | **Pass** given a correct clock | Signals stay exactly five sessions apart over two seams with short and unresolved days. A cohort that crosses a seam belongs to neither block. Clock errors: A4C-2 |
| 5 | WG (2,2,1,1) | **Pass** | Matches pairwise counting on 60 panels at both coverage rules. Ten neighbouring weight sets are all detected |
| 6 | Identical rules | **Pass** | Same picks give identical W0, WG, B and M books at four clock and cost pairs, ATR and EW. Only M ignores the discretionary gate. Adding WG leaves all 96 control rows equal to C4B's |
| 7 | Halt | **Pass** | Triggers at exactly 92% of the confirmed peak, sells next session, never restarts in the block. No recovery policy is present in C4C |
| 8 | Reserve not contaminated | **Pass**, by procedure in part | Refused before any lookup, even beside a planted release file and vault. The code does not require a completed validation before a reserved approval |
| 9 | Safeguards and reporting | **Partly** | 15 altered records and 12 damaged inputs refused, without spending the marker for a bad record. One claim per release. Returns, drawdown, monthly rows, halt splits and matched means recomputed. Open: A4C-1, A4C-2 |

Accounting: 120 invented markets, each arm against a separate exact-fraction ledger. The published [development receipt](../examples/c4c/development.json) agrees with C3C on all 96 control returns, and its WG returns appear in the R4C evidence. I did not rerun development.

## Acceptance criteria for C4C

1. A4C-1 and A4C-2 closed, with their two regressions passing instead of skipping.
2. A4C-3 matched in full, with time and peak memory recorded.
3. The whole A4C suite passes on the exact revision to be approved. Then rebuild the C4D record and update R5A's revision.
4. Preflight lists one target only, and its digests match the approval.

## Decisions for Jai

- **Approve R5A's choice of runner, or change it now.** R5A uses C4C only: W0, WG, B, M and MG with ATR sizing. C4B's ablations and equal-capital sizing would then not be run. Running both on the same block later would invite choosing between them.
- **Decide on the missing exports now.** R5A says C4C cannot supply the daily market control its superiority test needs. The formal test for the reserved block therefore cannot be computed from the current export. If you want it, add it in the same change as A4C-1 and A4C-2, so the digest is refrozen once.
- **Record WG's status in DECISIONS.md.** It was chosen after seeing development results, its adjusted interval includes zero, and it lost 9.17% at 58/60. R4C keeps W0 as the baseline. Report both coverage rules and all cost settings whatever they show.
- **Have the private session list approved** by someone other than its author, including the 28 and 29 June 2023 change. C4D could not obtain the exchange's own copy of that notice.
- **Record the C4D preparation step in DECISIONS.md.** It read validation file hashes and timestamps. C4D reports no prices interpreted, and I have not checked the private evidence.
- **Record the P02 fresh-data answer.** The 2024–2025 block can only be called outcome-blind.

## Reproduce

```sh
python -B -m unittest discover -s review_tests -p "test_a4c*.py"
```

[Suite](test_a4c_acceptance.py) · [Independent rules](a4c_oracle.py). 94 tests: 85 pass and 9 skip. Six skips are the two open findings on each runner and block. Three are comparisons that only apply to C4C. All 24 planted errors were caught: 8 in the ledger, 16 in WG ranking, gating, costs, halts and labels.

Limits: the ledger checks use C4B's portfolio class, which C4C imports unchanged. The path that starts from a real approval was not executed, because that needs an approval and private files. Corporate actions, survivorship and real fills remain unverified, as the source documents state.
