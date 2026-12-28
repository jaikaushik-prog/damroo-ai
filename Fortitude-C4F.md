# C4F · One-run validation preparation

**Jai accepted D15–D17 and confirmed D18. Independent sign-off and separate one-run approval are still required.** No historical validation, registry changes or reserved access. The validation boundary remains 2022-01-01 through 2023-12-31 inclusive IST. Development history supplies features only.

## Before approval

- [x] Jai confirmed [D15–D18](DECISIONS.md#changes). Keep W0 as baseline and WG as the development-selected challenger under [R5A](Fortitude-R5A.md). No previously uninspected fresh extension is available for this competition. C1 reviewed quality across the supplied history and two bonus windows in the reserve. Keep 2024-01-01 through 2025-08-26 sealed and describe it as outcome-blind only.
- [ ] A reviewer other than the C4C operator follows [A4G](review_tests/A4G-signoff.md) and completes the independent timestamp review before comparing it with the private C4F draft. Any record on the date counts, including outside-hours, unsupported or zero-volume records. Keep partial sessions and genuine outages on the calendar. Explain any difference from [A4F's independent prediction](review_tests/A4F-readiness.md#calendar-sign-off-for-r5d) before signing.
- [ ] Check the four public calendar digests in [A4F](review_tests/test_a4f_readiness.py) and [A4D](review_tests/A4D-calendar.md). Reconcile the complete history, target, expected outage lists, hours and private release record. Preserve the exact development history digest independently because the aggregate carries only its length.
- [ ] Jai retains the reviewer, operator, IST timestamp, verified release and the [R5D](r5b/README.md) review digest separately in a trusted private record. The proposed review uses canonical compact ASCII JSON without a trailing newline. Regenerate the review for any new release. No approval follows from a checksum alone.
- [ ] Before any attempt, confirm a clean checkout without ignored or untracked files, a separate 64-bit CPython 3.13.14 interpreter, unchanged fingerprints, protected local storage and at least 4 GiB of available RAM, preferably 8 GiB. Allow 45–90 minutes as a planning estimate. The full historical operation has never run.
- [ ] Only after Jai’s separate written grant, follow the [C4C procedure](Fortitude-C4C.md#owner-release-checklist) for the single C4C validation registry line. C4B stays empty. Retain the start marker, failures, independent stdout receipt and private aggregate. A failed attempt after claiming the marker spends the authorization. Stop for owner review. Never retry automatically.

D15–D18 supersede the pending decision prompts in the original private packet. The packet contains the exact proposed wording, the release bindings, a timestamp-only reconciliation and a separate sign-off template. Keep all of it outside Git. The calendar permits 98 in-bounds decisions and at most 97 opportunities to open positions, since the 12 November 2023 short session provides no new signal. Neither number is an admission count.

## Evidence

Checked the [runner](https://github.com/jaikaushik-prog/damroo-ai/commit/75ee3d93243b317457b5dccdf2904cf000d642c6) against the reviewed [C4C checks](examples/c4c/checks.json) and the matching engine files on main. The 120-book grid and both empty registries agree. The preparation used the previous routing receipts, pinned C1B masks, original C4D timestamp inventory, [A4D reference](review_tests/a4d_calendar.py) and rebuilt C4E record. It opened no raw market streams. A future authorized reader must still check the underlying bytes.

The following is the retained one-line aggregate from [C4E development reconstruction](Fortitude-C4E.md#reconstruction-evidence), included to identify the exact timed engine. C4F did not rerun formation.

```json
{"c4b_lists":4182,"c4c_lists":1900,"engine_sha256":"f2b18f0800dd594cbfcd2c3a3f23508c360af0dfc66dae374e639d5d8b0da223","formation_peak_mib":574.1,"formation_seconds":155.3,"gates":267,"history_seconds":818.9,"panels":{"58":263,"60":117},"peak_mib":603.5,"pools":267,"python":"3.13.14","rows":73413,"schema":"fortitude.c4e.development.v1","total_seconds":980.4}
```

## Safe reproduction

```sh
python -B -m fortitude.c4b preflight
python -B -m fortitude.c4c preflight
python -B review_tests/a4d_calendar.py
python -B -m unittest discover -s review_tests -p "test_a4f*.py"
python -B -m unittest discover -s r5b -t .
python -B -m unittest r5b.check_synthetic
```

The updated A4F suite passed 23 tests. R5B–R5D passed 26 unit tests and four synthetic integration tests here. The invented calendar rehearsal uses public dates. Private checks refused 16 corrupted metadata cases and 11 calendar, boundary and phase mutations. The owner authorization path was not exercised. No outcome or claim about superiority follows from these checks.
