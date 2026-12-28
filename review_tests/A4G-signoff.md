# A4G · Calendar sign-off for R5D

**Status, 28 December 2026: the independent sign-off is complete for the current private release.** The scan, the review and the comparison with C4F are done, and the two reviews are identical. The evidence stays private. If the release record changes, the sign-off is void and these steps start again. The rest of this page is the procedure as it was followed.

**How this fits with C4F.** [C4F](../Fortitude-C4F.md) already holds a private draft review, which Codex 1 built from the earlier C4D timestamp inventory without reopening the data. That draft is the claim to be checked, not the independent evidence. The reviewer must finish step 3 before opening it.

This procedure approves nothing. It does not run C4C, and it reads no price, volume, return or result.

## Verified from public evidence

| Field | Dates | SHA-256 | Evidence |
|---|---:|---|---|
| `history` | 1,713 | `3e5d9bae33d28bee5a50f6747288db1bc87d68cb792c80f0c00d65e6d4d638a3` | Rebuilt here from NSE's seven annual notices, two election closures and two budget Saturdays, without project code. Equal to the engine's clock, date for date |
| `target` | 494 | `e09fb935979041a83dd6935cbc3f4877d55b4f8c8271e216084845543c8d2b8a` | [A4D](A4D-calendar.md), from exchange notices and SEBI counts |
| `history_unobserved` | 18 | `961cf46335e6520cf83d9355e8aaa9086bf107a3afba4961551bcb4a78521bad` | [C1C's published list](../outputs/c1c-diagnosis.json). 17 follow its 101-day pattern. The list also reproduces R3B's 117 eligible panels ([A4F](A4F-readiness.md)) |

The first two are independent of the project. The third is Codex 1's published observation. I confirmed that it is consistent, but only the data can prove it. C4E's rebuild also stopped unless it found 18.

```sh
python -B review_tests/a4g_signoff.py public
```

## Who may do the private step

- **Not the person or session that will run C4C.** The simplest choice is that Jai runs the scan and Codex 1 later runs C4C.
- Permission should cover only this: *read row timestamps and file hashes of the 2022–2023 partition, using `a4g_signoff.py` at this commit, and write two private files.* It does not cover prices, the reserved partition or an evaluation.

## Steps

Use PowerShell in a clean checkout of `main`, with Python 3.13. The paths are those in the [C4C checklist](../Fortitude-C4C.md#owner-release-checklist).

**0. Check the release record is final.** `release.json`, `validation.manifest.json` and `validation.calendar.json` must be in the release folder. If any of them changes later, start again.

```powershell
$release = "$env:TEMP\Fortitude-C4C\validation"
$data    = "$env:TEMP\Fortitude-P02-C1B\validation"
$out     = "$HOME\Fortitude-signoff"
New-Item -ItemType Directory $out
git status --short --ignored      # nothing unexpected
git rev-parse HEAD                # write this down
python -B -m unittest discover -s review_tests -p "test_a4g*.py"
```

**1. Scan.** About one minute, longer on a slow disk.

```powershell
python -B review_tests/a4g_signoff.py scan $data $release $out
```

It checks the release's calendar against A4D, hours included. Then it reads the 497 files named in the manifest, checks each hash and row count, and saves `empty-sessions.json`. The screen shows no dates.

**2. Explain the differences.** Open `empty-sessions.json` locally. The 101-day pattern predicts five empty sessions: 10 March and 28 September 2022, and 18 April, 28 July and 6 November 2023.

| Result | What to do |
|---|---|
| Both difference lists are empty | Nothing to explain |
| `predicted_but_observed` has dates | Acceptable. The export fault did not repeat on that date. Note it |
| `not_predicted` has dates | Check NSE's notices for that date. If the exchange traded, record it as a data gap. If it did not, stop: the calendar is wrong |

Never edit the list, the calendar or the settings to remove a difference.

**3. Build the review.**

```powershell
python -B review_tests/a4g_signoff.py review $release $out
```

This saves `calendar-review.json` in R5D's format and prints its digest.

**4. Compare with C4F's draft.** Compare the digest from step 3 with the digest of C4F's private draft review. Both use the same fields and format, so equal digests prove that every date and the release match. If they differ, stop. Compare the two files locally, find the cause and do not choose one.

**5. Sign.** In a separate private note, not in the same file, record:

```text
Reviewer (not the C4C operator):
Date and time, IST:
Repository commit:
Release digest (release_sha256 in the review):
Calendar review digest (printed in step 3):
C4F draft digest is identical: yes / no
Empty sessions: count, and a reason for each difference from the prediction
Statement: I read timestamps only and have seen no validation result.
```

**6. Then consider approval.** Jai checks that the note is dated before any approval. After an approved run, the note's digest is what goes into `FORTITUDE_R5D_REVIEW_SHA256`. Never recompute it from the result.

Keep both files and the note outside Git. To share progress publicly, say only that the sign-off is complete.

## When it stops

| Message | Meaning |
|---|---|
| `unexpected folder`, `not a validation release` | Wrong partition. The reserved folder is always refused |
| `outside the repository`, `linked path` | Move the private output |
| `not in the release`, `other files` | The record changed. Finalise it and scan again |
| `differs from the exchange notices` | Run `a4d_calendar.py` on the calendar to see the dates |
| `stream differs from the manifest`, `malformed or unordered timestamp` | The data is not what was approved. C4C would stop too, after spending the run |
| `not exchange sessions` | Rows exist on a day NSE was closed. C4C would also stop |
| `earlier scan exists`, `FileExistsError` | Evidence is never overwritten. Use a new folder and keep the old one |

## What the tool does and does not do

- It decodes the timestamp at the start of each row. The rest of the row goes only into the file hash. The tests put unreadable bytes where prices would be, and the scan still works.
- A session counts as observed if **any** stream has **any** row that day, even before the open. This is C4E's definition. On the same invented files, C4E's own reader gave the same list and R5D accepted the finished review.
- It opens only files named in the manifest and never lists the data folder.
- It cannot prove who ran it or when. That is what the signed note is for.

[Tool](a4g_signoff.py) · [10 tests](test_a4g_signoff.py), all on invented files. My first version printed a digest that R5D would have refused, because the keys were not sorted. The cross-check with C4B's digest caught it, and it is fixed.

## New sources

A4D lists the 2022–2023 sources. All links are NSE's own files.

| Notice | SHA-256 starts |
|---|---|
| Annual holidays: [2015](https://nsearchives.nseindia.com/content/circulars/CMTR28337.pdf), [2016](https://nsearchives.nseindia.com/content/circulars/CMTR31297.pdf), [2017](https://nsearchives.nseindia.com/content/circulars/CMTR33746.pdf), [2018](https://nsearchives.nseindia.com/content/circulars/CMTR36475.pdf) | `5733cf3b`, `bf33e9aa`, `2fd7ee17`, `d80ac64d` |
| [2019](https://nsearchives.nseindia.com/content/circulars/CMTR39612.pdf), [2020](https://nsearchives.nseindia.com/content/circulars/CMTR42877.pdf), [2021](https://nsearchives.nseindia.com/content/circulars/CMTR46623.pdf) | `3fe8f735`, `635535e3`, `3c922e23` |
| Election closures: [29 April 2019](https://nsearchives.nseindia.com/content/circulars/CMTR40536.pdf), [21 October 2019](https://nsearchives.nseindia.com/content/circulars/MSD42319.pdf) | `0ffd5d5c`, `bc49d769` |
| Budget Saturdays: [28 February 2015](https://nsearchives.nseindia.com/content/circulars/CMTR28939.pdf), [1 February 2020](https://nsearchives.nseindia.com/content/circulars/CMTR43290.pdf) | `0ac90d2a`, `2f667503` |
