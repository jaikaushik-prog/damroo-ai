# C4E · Engineering verification before validation

**Approval paused.** This work reconstructs development features through 31 December 2021 IST. The repairs used only existing validation metadata and the independent public calendar for the 2022–23 block. Both approval registries remain empty. No validation simulation, reserved access or strategy change.

## [A4C](review_tests/A4C-validation-readiness.md) findings

1. **Source coverage.** C4B fingerprints its existing manifest and every existing enclosing package initializer, including the nine identified in A4C. C4C also binds the R4A and R4C initializers, the C3C entry point and R4C replay. A fresh interpreter compares the repository modules loaded by each runner with its bound files. Only the applicable approval registries are exempt. C4A's original source pins remain intact. See [C4B checks](examples/c4b/checks.json) and [C4C checks](examples/c4c/checks.json).
2. **Outages.** Both aggregate v1 reports add ordered ISO date arrays `audit.history_unobserved` and `audit.target_unobserved`. A date qualifies when no input stream has a record. A bar with zero volume or an unsupported price still counts as observed. Keep every scheduled session in the clock. Before using a future report, compare both lists against the independently signed-off outage record and stop for review on any difference. Historical masks are mandatory. Only legacy quote-only invented fixtures can return null for absent masks. Existing S3B coverage fields are unchanged.
3. **Full development formation.** [The diagnostic](examples/c4e/parity.py) verifies the guarded C1B history and R3B decisions archive, builds C4B tapes and calls `form` across 1,713 sessions including 18 outages. All 497 stream positions remain in the calculation. Only at comparison time are the 446 populated positions mapped in manifest order to dense R3B indices. It reads decisions only and stops on the first mismatch. No labels or portfolio simulation are required.

### Reconstruction evidence

All **73,413 ordered stock rows, 267 gates and 267 pool sizes matched**. Both coverage rules matched exactly, with 117 eligible panels at 60/60 and 263 at 58/60. All 4,182 C4B and 1,900 C4C ordered selections agreed.

| Final runner | Seconds |
|---|---:|
| Guarded read and tape construction | 818.9 |
| Formation | 155.3 |
| Total including verification | 980.4 |

The process peaked at **603.5 MiB** (574.1 MiB through formation).

The comparison checks row order and every field by exact equality, including missing values. C3C verifies archived masks, shortlists and picks against C2B fractional ranks and supplies O1. The first eligible passive list is checked once per policy. WG is independently checked with R4C rational ranks at (2,2,1,1). Counts cover selection lists before execution, including lists later subject to a gate.

The timed interval starts before the guarded development read and ends after comparison and the final integrity checks. Peak is the Python process high-water working set on 64-bit CPython 3.13.14. Other checks shared the machine. This measures development formation and comparison only. A future historical run also holds target bars and processes 120 books. Recheck resources immediately before any separately approved launch. C4D plans for at least 4 GiB free RAM and prefers 8 GiB.

## [A4D](review_tests/A4D-calendar.md) calendar reconciliation

Compared the existing private calendar date by date with [the independent reference](review_tests/a4d_calendar.py) at `ed4166c` and again after its message-format update. Zero missing, extra, reordered, unresolved or mistimed sessions. The canonical file digest and all 98 in-bounds signal, entry and exit triples match. The 494 live dates (248 + 246) contain 492 ordinary sessions and 36,924 five-minute starts in total. 28 June 2023 is open and 29 June is closed. Both 24 October 2022 and 12 November 2023 have twelve starts from 18:15 through 19:10 IST and close at 19:15.

| Calendar step | Count | Interpretation |
|---|---:|---|
| Scheduled | 99 | The 1,713-session prefix fixes the phase. First signal 4 January 2022. |
| In bounds | 98 | Reject 27 December 2023. The last permitted signal is 19 December with exit 28 December. |
| Possible new entries | ≤97 | Sunday 12 November 2023 is in bounds but is a short signal session. |

The [formation loop](fortitude/c4b/formation.py) produces no stock snapshots on the short session and keeps `MISSING_CURRENT_MARKET`. All five arms, including M, abstain from new risk. There is no replacement signal or new entry from this decision on 13 November. The 6 November cohort's scheduled exit on 13 November still applies under normal deferral rules. The next signal is 20 November for possible entry on 21 November. Actual coverage, admissions and fills are unknown.

## S3B and R5C handoff

Both fields sit directly under `audit` in `fortitude.c4c.aggregate.v1`. They contain unique, increasing `YYYY-MM-DD` strings on the supplied IST session clock. Split at the absolute `first_index` with history strictly before it and target including it. An empty array means all dates in that part had at least one record. A missing key in an older export or a null in a toy test means unknown. Reject either on a future authenticated historical report.

The alpha and beta CLIs produce the following identical subset at `first_index` 380 and 398 respectively. The May date is invented. The history list includes all preceding feature sessions, including prior blocks where applicable.

```json
{"history_unobserved":["2000-05-10"],"target_unobserved":[]}
```

The S3B tests exercise its existing tables. [R5C](r5b/README.md) still requires its own check of these fields before historical diagnostics.

## Reproduction

Use a clean checkout and the pinned runtime. A4C's file-open probe treats `Fortitude-` anywhere in a path as a private-file match. Use a neutral checkout name such as `damroo-ai`.

```sh
python -B -m fortitude.c4b preflight
python -B -m fortitude.c4c preflight
python -B -m fortitude.c4c synthetic --block alpha
python -B -m fortitude.c4c synthetic --block beta
python -B -m unittest discover -s tests -p "test_c4b*.py"
python -B -m unittest discover -s tests -p "test_c4c*.py"
python -B -m unittest discover -s tests -p "test_c4e*.py"
python -B -m unittest discover -s review_tests -p "test_a4c*.py"
python -B -m unittest discover -s review_tests -p "test_a4d*.py"
python -B -m unittest discover -s review_tests -p "test_s3b*.py"
python -B -m unittest tests.test_c3c r4a.test_forensics r4c.test_group
```

On the authorised machine only, check available memory first. The first command below requires the guarded development installation and completed R3B archive. The second accepts the private C4D calendar file only. Neither starts an evaluation.

```sh
python -B -m examples.c4e.parity
python -B review_tests/a4d_calendar.py "<private-validation-calendar.json>"
```

A4C passed 91 of 94 cases, including the six former open-finding skips. The three remaining skips are C4C-only comparisons on the C4B reference. C4B passed 17, C4C 11, C4E 3, A4D 16, S3B 16 and C3C/R4A/R4C 53. No failures.

The baseline and repaired synthetic CLI reports for both alpha and beta matched field for field after excluding the two new audit arrays and the changed engine and release digests. This covers all 552 C4B and 120 C4C books per fixture. The existing independent tests and reference implementations are unchanged.

## Release boundary

The old C4D record is tied to superseded code. Its replacement must bind the verified [C4C fingerprint](examples/c4c/checks.json) and nested C4B fingerprint while retaining the identical private manifest, calendar and history projection. Keep the release identifier, digest and all private evidence outside Git. The [R5A](Fortitude-R5A.md) hypotheses and descriptive limitations remain unchanged. Jai still owns the P02 extension disclosure, independent sign-off and any future one-run decision. This check grants no permission to execute either block.
