# Fortitude C5B · Validation evidence and reserved preparation

C5A is complete. Its sole validation attempt is spent. The owner review archive and draft release stay private. C5B reads the existing evidence and permitted metadata. Neither command invokes a historical runner, reads a price stream or changes an approval. The [R5A protocol](Fortitude-R5A.md), [C4C release rules](Fortitude-C4C.md) and D15–D18 remain in force.

## Owner review archive

Open `report.html` offline. The summary distinguishes absolute profit, improvement over W0, uncertainty and missing valuations. Expand each setting to see performance, execution counts, pairwise differences and month-by-month results. `dashboard.json`, `books.csv` and `monthly.csv` accompany the report. Submit only after owner review. Keep source aggregates, calendar reviews, receipts, raw streams, individual histories and private identifiers outside version control.

### Dashboard contract

`fortitude.c5b.validation.v1` is the 2022–2023 descriptive simulation export. Join by labels. A book key consists of `minimum`, `execution` (IST), `fee_bp`, `slippage_bp`, `sizing` and `arm`. The 24 settings cross 60/60 and 58/60 with 09:20 and 09:25, 20 and 40 bp fees and 0, 5 and 10 bp adverse slippage per executed side. Every setting includes W0, WG, B, M and MG with ATR sizing. Keep WG minus W0 at 60/60, 09:20, 20 bp and zero added slippage primary.

| Field | Interpretation |
|---|---|
| `books` | 120 portfolio summaries with status, confirmed risk measures, growth, exposure, activity, costs, halts, stale marks, positions, order outcomes and decision counts. Rates are fractions. Gross P&L, slippage and fees use NAV units from 100. Turnover is two-sided reference notional divided by 100. Win rate uses sales including trims. |
| `months` | Index into each book’s `monthly_return` and `monthly_pnl`. The 2,880 long-form rows include cash months. Positive means above zero. The target is at least 1% per measured month. Keep missing, flat and negative counts separate. |
| `coverage`, `calendar_counts` | Both policies, gates, set changes and matched complete dates. The [A4D calendar](review_tests/A4D-calendar.md) has 98 in-bounds signals. The 12 November 2023 Muhurat signal reduces the maximum to 97 openings before eligibility and risk rules. |
| `matched_columns_bp`, `matched_means_bp` | Hypothetical equal-date means per ten slots for gross, limited and two fee cases. Differences are in `coverage` by rule and clock. Keep these separate from simulated books. |
| `comparisons` | WG−W0, WG−B, WG−M, W0−B and W0−M within each setting. `delta` uses left minus right in original book units. `counts` retains both denominators. `_pct` means percent and `_pp` means percentage points. Includes halt splits, largest absolute monthly contribution and flags. |
| `coverage_contrast`, `robustness` | Reference WG 60/60 minus 58/60 and the frozen paired changes across the grid. Settings share the same history. |
| `daily` inside each comparison | [R5D](r5b/README.md) paired daily mean and 95% interval in bp for reference paths only. Bartlett HAC uses lag 20 with 5 and 40 checks. The moving-block bootstrap uses 2,000 draws of 20-session blocks and seed 17. Preserve cash, missing slots, support counts and unavailable states. |

JSON nulls and empty CSV values denote missing information. `partial_marks` makes a path provisional. Unresolved holdings suppress terminal comparisons. No raw daily paths, evidence hashes, calendar lists or security identifiers are exported. C4C v1 lacks the daily market series required by R5A's adjusted test. Keep raw intervals descriptive. Formal superiority stops at the first unavailable test. No sensitivity replaces the primary setting.

### Reproduce the checks

Run in the compatible clean checkout with 64-bit CPython 3.13.14.

```sh
python -B -m unittest discover -s tests -p "test_c5b.py" -v
python -B -m unittest discover -s review_tests -p "test_a4e*.py" -q
```

The operator commands below document how the existing artifacts were created. Both require the original validation-only registry, frozen engine fingerprints and the independently signed validation digest in `FORTITUDE_R5D_REVIEW_SHA256`. Both use exclusive destinations. Preserve existing files. Never restore a spent grant to produce a report.

```sh
python -B -X utf8 -m c5b.evidence
python -B -X utf8 -m c5b.prepare
```

[Evidence](c5b/evidence.py) binds the saved validation receipt and aggregate to the registry and signed calendar. It checks S3B and R5D against the saved outputs, projects named fields and writes a deterministic four-file ZIP. [Preparation](c5b/prepare.py) uses the existing C1B receipt inventory and masks, signed history, approved validation manifest and calendar, and the [A4E public clock](review_tests/A4E-calendar.md). A new draft uses a unique release ID. Calendar, ordering, descriptor, phase or digest disagreement stops preparation.

## Reserved readiness

**Draft only.** The private draft sits outside the live runner. Its ordered manifests bind the original 497 routed keys, including header-only streams. The validation manifest and calendar must match the signed release byte for byte. The development projection and the identical validation segment supply 2,207 feature sessions. The target inventory comes solely from the earlier routing receipt. C5B has no evidence of actual reserved date coverage. `PENDING.json` intentionally has null target outages and review digest and cannot serve as a signed review.

The [A4E reference](review_tests/a4e_calendar.py) gives 412 scheduled sessions and 30,729 five-minute starts. The 409 normal sessions include 20 January 2024 and 1 February 2025. The 2 March and 18 May 2024 Saturdays run 09:15–10:00 and 11:30–12:30 IST. The 1 November 2024 Muhurat session runs 18:00–19:00. Comparing C4C with A4E gives 82 scheduled decisions and 81 within bounds. The first signal, entry and exit are 3, 4 and 11 January 2024. The last usable signal is 12 August 2025 with exit 21 August. The 20 August signal is excluded. These are calendar limits only.

### Remaining authorizations and checks

1. Jai reviews the validation package and reaffirms the unchanged R5A specification, data vintage, custody, destination and D15–D18 limitations. No fresh extension is available. Prior C1 inspection, including two bonus windows, limits the claim to outcome-blind evaluation. Retain the provisional unranked pool, assumed fills and economic caveats.
2. **Separate preparation authorization** must cover independent record-presence verification and staging the final private record. Designate an independent reviewer. Permit only custody, hash and timestamp verification of the original reserved partition. Compare all 497 stream digests, headers, counts, IST ordering and bounds to the existing manifest and A4E slots. Reconcile exceptional hours, apparent outages and partial coverage. Keep every scheduled date. Never infer absence from a periodic pattern. No price analysis or execution is needed. A4G’s validation sign-off does not cover the reserve.
3. Recheck the prefix, both part bindings and the final private release bytes in a separate controlled destination. Record the exact release ID and file SHA-256 locally. The reviewer signs the [R5D clock](r5b/calendar_audit.py) independently of any result. The seven keys are `schema` (`fortitude.r5d.calendar.v1`), `block` (`reserved`), `release_sha256`, `history`, `target`, `history_unobserved` and `target_unobserved`. Carry both earlier clock and absence lists in order and verify the target list independently. Pin SHA-256 of compact, sorted-key ASCII JSON without a final newline. Retain reviewer and IST attestation separately.
4. **Separate one-attempt approval from Jai** must name the C4C operator, reserved 2024-01-01 through 2025-08-26 inclusive IST, 2015-02-02 through 2023-12-31 for features only, engine revision `75ee3d93243b317457b5dccdf2904cf000d642c6`, frozen fingerprints, interpreter, final release ID, release digest and independently signed reserved review digest. Confirm all 120 unchanged books, 100 cash reset, original phase and halt, private outputs, no tuning or retry. Review resources and runtime first. Budget 45–90 minutes or longer under the C4C planning estimate.
5. Only after that grant, replace the sole C4C entry with the exact reserved digest in a separately reviewed one-line commit. Keep C4B empty and preserve the spent validation evidence. Verify clean source and both preflights before and after registration. Check private access, disk, no pre-existing target marker or aggregate and at least 4 GiB free RAM, preferably 8 GiB. Stop on any discrepancy. The exclusive marker consumes the attempt even on failure.
6. The future operator preserves original stdout, stderr, marker, receipt and aggregate, including adverse results. Match block, release, 120 books and aggregate digest. Require S3B reconciliation and R5D with the independently pinned reserved review. Report separately from validation. Separate partial August 2025 from full months and retain the overall rate. Withhold unsupported claims.

**No reserved approval, stream access or simulation occurred in C5B.**
