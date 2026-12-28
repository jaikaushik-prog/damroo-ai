# R5B · Synthetic C4C statistical diagnostics

Implements the statistical comparisons in [R5A](../Fortitude-R5A.md) for one invented [C4C v1 aggregate](../Fortitude-C4C.md) at a time. **Synthetic only.** The library uses the Python standard library and has no data reader, approval mechanism or historical mode. It produces no submission tables. [Claude 2's S3B adapter](../submission/EVALUATION-REPORTING.md) owns those and calls W0 **F**.

## Interface

Run from the repository root with Python 3.13. Nothing needs to be saved.

```sh
python -B -m r5b.fixture | python -B -m r5b
python -B -m unittest discover -s r5b -t . -v
python -B -m unittest r5b.check_synthetic -v
```

The first command pipes a 76-session statistical fixture into the CLI. Its paths are invented for sign, uncertainty and missingness checks. The optional last command uses the full checkout. It exercises the unmodified C4C reporter in memory with its alpha and beta fiction generator and dummy provenance hashes, then cross-checks all three inputs against S3B. Neither test command runs a release, parity replay or submission renderer.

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

The CLI takes one JSON object on stdin and emits one `fortitude.r5b.diagnostics.v1` object on stdout. Invalid input exits nonzero. The Python API raises `ValueError`. Supply `fortitude.c4c.aggregate.v1` with synthetic provenance, the alpha or beta prefix and strictly increasing invented dates before 2015. Each input must include the original coefficients, starting NAV of 100, both policies, 120 ATR books, ten reference NAV paths, monthly arrays, reasons, audits, 24 differences and 72 halt splits. R5B joins by labels, setting and stringified book index. It checks the fields used in its diagnostics, including order totals and reconciliations at export precision. It does not authenticate provenance, reconstruct the exchange calendar or certify a release.

## Reading the JSON

| Key | Meaning |
|---|---|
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
- **C4C v1 omits daily market returns.** All intervals here describe raw paired means. The adjusted intercept and its test remain unavailable even if every raw interval excludes zero. Matched choices have no dated series and cannot support uncertainty estimates. No synthetic number belongs in a validation or reserved-results table.
