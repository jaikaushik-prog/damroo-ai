# R5B–R5D · C4C statistical diagnostics

**Ready for an independently reviewed, owner-authorized C4C result.** [R5A](../Fortitude-R5A.md) at `6ede9c7` pins [C4C](../Fortitude-C4C.md) at `75ee3d9`. R5D validates the new calendar evidence before computing the unchanged statistics. [S3B](../submission/EVALUATION-REPORTING.md) owns presentation and calls W0 **F**.

This module grants no evaluation authority. It consumes supplied aggregates without opening market partitions or running a strategy.

## Synthetic interface

Run from the repository root with Python 3.13. Nothing needs to be saved.

```sh
python -B -m r5b.fixture | python -B -m r5b
python -B -m unittest discover -s r5b -t . -v
python -B -m unittest r5b.check_synthetic r5b.check_guarded -v
```

The first command uses 76 invented sessions. The last command needs the full checkout. It generates fictional C4C tapes, recreates the synthetic receipt metadata using temporary invented files and checks the complete alpha and beta aggregate digests. It also compares results with S3B. Neither suite runs a historical release or parity replay.

```python
from r5b import analyze
from r5b.fixture import synthetic

result = analyze(synthetic())
row = next(r for r in result["comparisons"]
           if (r["pair"], r["minimum"], r["execution"], r["fee_bp"], r["slippage_bp"])
           == ("WG-W0", 60, "09:20", 20, 0))
print(row["daily"]["mean_bp"], row["daily"]["hac"]["20"])
print(result["unsupported"]["adjusted_alpha"])
```

The CLI takes one JSON object on stdin and emits one `fortitude.r5b.diagnostics.v1` object on stdout. Invalid input exits nonzero. The Python API raises `ValueError`. Supply `fortitude.c4c.aggregate.v1` with synthetic provenance, the alpha or beta prefix and strictly increasing invented dates before 2015. Each input must include the original coefficients, starting NAV of 100, both policies, 120 ATR books, ten reference NAV paths, monthly arrays, reasons, audits, 24 differences and 72 halt splits. R5B joins by labels, setting and stringified book index. It checks the fields used in its diagnostics, including order totals and reconciliations at export precision. The standalone synthetic interface does not authenticate provenance, reconstruct the exchange calendar or certify a release.

## R5D · Guarded calendar integration

The [C4E handoff](../Fortitude-C4E.md#s3b-and-r5c-handoff) adds `audit.history_unobserved` and `audit.target_unobserved` to the existing aggregate. Both are strictly increasing arrays of distinct canonical ISO dates. A session appears only when **no stream has any record**. A record with zero volume or an unsupported price still counts. An empty array means no such outage in that partition. Both fields absent or both null in legacy synthetic fixtures mean unknown. Authenticated inputs require both arrays.

The prefix ends immediately before absolute `first_index`. The target starts at that index, including its first day even if unobserved. The aggregate calendar lists only target dates. To check exact prefix membership and detect omitted sessions, R5D uses an **independently signed-off calendar review**. This is an R5D input and leaves the C4C report and receipt unchanged.

| Review field | Required value |
|---|---|
| `schema` | `fortitude.r5d.calendar.v1` |
| `block`, `release_sha256` | Same target and release as the authorized C4C run |
| `history` | Complete ordered IST feature session dates, including outages. Development for validation, then also the approved validation clock for reserved evaluation. Length equals `first_index`. |
| `target` | Complete ordered IST target dates, exactly equal to `calendar` |
| `history_unobserved`, `target_unobserved` | Independently verified outage lists, matching the two audit arrays date for date |

All four date arrays use `YYYY-MM-DD`. The reviewer supplies the canonical SHA-256 of this exact object separately through a trusted channel. Use [C4B's digest convention](../fortitude/c4b/adapter.py) with sorted keys, compact ASCII JSON and no trailing newline. The checksum binds the reviewed contents. It cannot establish who reviewed them. Never derive the expected lists or trusted digest from the result under review. Keep all review material and results private.

### Contract for an authorized future result

Use a trusted checkout in a fresh process with the sole matching [C4C registry entry](../fortitude/c4c/approvals.py). Retain the original runner stdout receipt independently. Its schema must be `fortitude.c4c.receipt.v1` with the matching `block`, `release_sha256`, `aggregate_sha256` and 120 `books`.

- Python accepts `analyze_authorized(aggregate, receipt, block=expected_block, review=review, review_sha256=trusted_digest)` from `r5b`. Pass parsed JSON objects.
- The CLI accepts `--block validation` or `--block reserved`. A trusted launcher supplies the independent digest via `FORTITUDE_R5D_REVIEW_SHA256`. Stdin takes one object with exactly three object-valued keys, `aggregate`, `receipt` and `review`. No command-line approval or fingerprint overrides exist. Without a block, the CLI remains synthetic only.
- [S3B](../submission/evaluation.py) checks the engine pin, owner approval and release and aggregate digests. R5D verifies the calendar against the trusted review and preserves every live step and the original five-session phase. S3B book verification and R5B reconciliation run on the same snapshot. A mismatch stops analysis for review without emitting partial diagnostics or falling back to synthetic mode.

### Synthetic verification

Both canonical synthetic reports matched the [C4E checksums](../examples/c4c/checks.json). Alpha starts at index 380 and beta at 398. Each has the single invented history absence `2000-05-10` and no target absences. Additional tests exercise the first and last target dates, prior validation history, missing masks, independently altered calendars and receipts, and a longer statistical fixture. Tests use temporary in-process registry substitutions only. No approval files change.

## Reading the JSON

| Key | Meaning |
|---|---|
| `calendar_audit` | Verification status and history and target session and outage counts. No date lists are copied here. |
| `comparisons` | Five signed pairs in each of 24 settings. WG minus W0, B and M, then W0 minus B and M. Terminal net returns are percentages. Lifts and mean exposure differences are percentage points. |
| `daily` within a pair | Paired mean in bp, possible, usable and nonzero pairs, constant-series flag, 95% HAC intervals and bootstrap support. Available only for 09:20, 20 bp fees and zero slippage under each policy. |
| `halt` | First trigger, left/right/tied/neither, sessions remaining and lead through that close before liquidation plus subsequent change. Nonpositive through the halt and positive at the end sets `lead_only_after`. Timing alone cannot identify a causal effect. |
| `monthly` | Signed contribution with greatest absolute monthly P&L difference, earliest in a tie. Subtract it from the fixed terminal spread. `lead_erased` means a positive spread becomes nonpositive. Missing months suppress this check. |
| `coverage` | Panels per in-bounds signal, gates, changes, and matched means differenced in bp per ten slots on common complete admits. `WG_60_minus_58` compares the two WG reference paths. Membership overlap remains unknown. |
| `robustness` | Separate counts for each arm’s profit, positive lift and profitable improvement. Each transition changes only coverage, clock, fee or slippage. Counts show support and positive signs lost or gained. Missing comparisons stay out of paired counts. |
| `unsupported` | Explicit reasons for missing adjusted alpha, formal superiority, matched intervals, equal-exposure and membership comparisons. |

Profit and lift each require a strictly positive value. On starting wealth of 100, ending NAV minus 100 preserves more precision than the rounded return fraction. Published WG gaps take precedence after reconciliation. S3B differences based on two independently rounded fractions can differ by about 0.0000001 pp. No setting is chosen by its outcome.

## Statistical limits

- Pair adjacent confirmed close-to-close simple returns. Keep cash days and leave the first calendar slot empty as in [R4C inference](../r4a/inference.py). A missing mark breaks both neighboring pairs. Unusable pairs carry zero HAC influence and retain their calendar distance.
- Use the Bartlett kernel at 5, 20 and 40 live lags, with 20 primary. Intervals use the paired mean ±1.96 standard errors. Draw 2,000 moving-block replicates of 20 consecutive live slots with replacement, seed 17 and identical starts across arms. Truncate the last block. Average only paired observations in each draw and interpolate the 2.5th and 97.5th percentiles.
- Below 20 usable pairs, report counts and the available mean without intervals. Both 18-session C4C fixtures exercise this rule. Withhold bootstrap bounds below 1,900 nonempty draws. Constant differences can yield zero-width descriptive intervals. Flags identify sparse investment, a full block after a halt, stale marks and concentration. These diagnostics cannot establish superiority.
- `provisional` marks incomplete paths. An unresolved final holding suppresses terminal comparisons and their decompositions even with an ending mark. Independently observed daily pairs remain descriptive. An absent halt is `not_applicable`. Missing trigger marks or unexported paths give `unavailable` with a reason.
- **C4C v1 omits daily market returns.** All intervals here describe raw paired means. The adjusted intercept and its test remain unavailable even if every raw interval excludes zero. Matched choices have no dated series and cannot support uncertainty estimates. No synthetic number belongs in a validation or reserved-results table. Authorization leaves these limitations unchanged.
