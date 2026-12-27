# R3A · Standalone synthetic F5 gate

Use Python 3.13 and the standard library from the repository root. The CLI reads one invented snapshot from stdin and writes one JSON trace to stdout. It takes no paths. No model is fitted and the gate cannot touch holdings or exits.

```powershell
python -B -m unittest discover -s r3a -t . -v
Get-Content -Raw -Encoding UTF8 r3a/example.in.json | python -B -m r3a
```

For a POSIX shell use `python -B -m r3a < r3a/example.in.json`. Compare the result with [example.out.json](example.out.json). The [availability analysis](../Fortitude-R3A.md) uses only previously published R2 aggregates.

## API and input contract

[example.in.json](example.in.json) uses `fortitude.r3a.input.v1` with `source` equal to `synthetic`. Arrays are oldest first. A missing scheduled observation occupies a null slot. Pass finite numbers or decimal strings. Use the agreed price basis throughout.

| Field | Meaning |
|---|---|
| `today` | `regular` and `daily_reference` are independent booleans. `intervals` holds 75 completed common five-minute log moves, including the first from the open. A missing grid can be null. |
| `prior_members` | Frozen prior-close IDs mapped to aligned live closes through today. Use null for missing closes. Include every prior ID in the denominator. |
| `prior_regular_rv` | Scheduled regular RV values computed from complete grids strictly before today. Retain unavailable grids as null, even during outages. A complete grid can be used without a full feature vector. |
| `candidates` | Optional supplied synthetic monthly evidence for seeds 11, 23 and 47. An omitted seed is unavailable. Empty means the HMM is unavailable. |
| `stress_by_seed` | Optional map from seed to today's filtered stress probability. No current probability participates in seed selection. |

For in-memory use, build a chronological sequence of `Day` objects from [features.py](features.py). Supply `Day(True, None, False)` for a missing regular session. A special consumes a live close and an HMM step but no regular RV slot. Provide aligned live close series for the membership frozen before the chosen day.

```python
from r3a.features import evidence_at
from r3a.hmm import choose_month
from r3a.policy import decide

month = choose_month(candidates)  # supplied Candidate objects at month start
market, history = evidence_at(days, prior_members, at=decision_index)
gates = decide(market, history, month, stress_by_seed)
```

- `realized_variance` returns the sum of 75 squared moves or None. A verified flat grid has zero RV. `log_rv` floors only the log argument at 1e-12. The simple threshold uses raw RV.
- `cross_section` requires 50 consecutive positive closes through today. Compare 50 times today's close strictly against the sum. Use the last adjacent log move from the same series for sample SD with denominator n−1. Below 60 names both features are missing. The trace reports eligible count, total and share. Keep the daily reference flag from the upstream coverage check. A complete vector is ordered as log RV, dispersion and breadth.
- `simple_history` takes the last 126 scheduled regular slots, requiring the full elapsed window and 100 valid grids. Interpolate at zero-based 4(n−1)/5. `simple_gate` blocks only for RV strictly above that value **and** breadth strictly below 2/5. Both equality cases admit.
- `evidence_at` reads no subsequent prices or grids. The standalone snapshot caller supplies the cutoffs, frozen membership and validated reference intervals. This package cannot authenticate how an upstream snapshot was constructed.

### Conditional HMM interface

[HMM helpers](hmm.py) operate on supplied numbers. The caller freezes the previous **up to 504 live steps** at the first live session of each month and standardizes using that training window alone. All seeds must share the same observation mask. Supply `Candidate` with seed, convergence flag, finite training log likelihood, two training-standardized log-RV means, a 2 × 3 array of original fitted emission variances, a row-stochastic 2 × 2 transition matrix, and a chronological `training_stress` sequence.

- The higher log-RV mean labels stress. Require separation ≥1 training SD, every original variance finite and ≥0.000001, at least 252 observed training vectors and at least three qualifying episodes. Eligibility never clips variances. The log-RV floor is separate.
- Supply filtered stress p, with null wherever the observation was missing. Count a run at three consecutive observed p > 0.50. Five observed p ≤ 0.50 since the last qualifying run start a new episode. Gaps break a run and contribute no calm evidence. Calm days can be separated by gaps. A merged qualifying run restarts the separation count.
- `choose_month` rejects malformed evidence, compares eligible seeds by training likelihood and resolves exact ties in 11, 23, 47 order. If eligible seeds report incompatible masks it refuses the comparison. Retain the resulting `Month` through the month. A missing selected posterior cannot trigger reselection by today's data.
- `filter_step` advances an externally supplied two-state posterior once per live step. Use a null emission for a missing vector. For a gap of h−1 steps, propagate h−1 times and update on the hth step. Carry that state forward even though the missing day supplies no episode evidence. No smoothing or transition estimation occurs.
- `forecast` converts filtered p and the calm-to-stress and stress-to-stress transitions to exact fractions of their round-trip decimal representations. Compute (1−p)a + pb and compare directly with 3/5. At p = 0.70, a = 0.25 and b = 0.75, q is exactly 0.60 and blocks. Matrix rows for the filtering helper must sum to one.

The `fortitude.r3a.output.v1` trace represents exact fractions as strings (for example `"119/200"`). Only the displayed log RV and sample SD use 14 significant digits. No display conversion enters any decision. The synthetic example supplies 252 observed training probabilities and 27 missing steps. Today has a valid market vector and just 99 valid prior grids. F5 admits at q = 0.595. The simple comparator abstains. The ungated comparison clears the market check.

## C2B integration contract

The [current schema](../examples/c2b/README.md) requires booleans for both decisions when market evidence exists. [The validator and decision code](../fortitude/decisions.py) reject null in that case and currently treat a falsey gate as a block. Changing validation alone would misclassify missing history.

[policy.py](policy.py) emits separate `decision`, `source`, `missing_reason` and `fallback` fields. `hmm_missing` records why the model could not act. The entry instruction is one of ADMIT, DISCRETIONARY_BLOCK or ABSTAIN. A source is HMM, SIMPLE or NONE. Only a real discretionary block maps to false.

| Current X | HMM usable | Simple history | F5 | Simple R | Ungated M/U/O5 |
|---|---|---|---|---|---|
| Missing | Any | Any | Abstain | Abstain | Abstain |
| Present | Yes | Yes | HMM decision | Simple decision | Admit |
| Present | Yes | No | HMM decision | Abstain | Admit |
| Present | No | Yes | Simple fallback | Simple decision | Admit |
| Present | No | No | Abstain | Abstain | Admit |

Missing X means `MISSING_CURRENT_MARKET` for all arms. A needed but unsupported simple rule means `INSUFFICIENT_HISTORY` on the affected arm. Set `HMM_UNAVAILABLE_SIMPLE_FALLBACK` only when the simple rule actually made the F5 decision. It can admit or block. Count source, fallback, absence and discretionary action separately. Preserve all prior exit obligations.

### Minimal change for Codex 1

1. Keep existing v1 input and output unchanged. Merge `gates.v1_flags()` into an existing panel only when representable. It raises for per-arm abstention, and the JSON trace then returns `c2b_v1: null`. Do not substitute false, drop the panel or set market availability false.
2. In a versioned panel contract accept the same three fields from `gates.panel_flags()` with nullable `f5` and `simple` even when `market_available` is true. Keep the R3A audit trace alongside the panel, keyed by decision close. Existing boolean inputs remain valid. Preserve the shared boundary, market and stock screens.
3. At the current gate check, branch on **is None** before **is False**. For null, emit ABSTAIN with the gate's missing reason, retain pre-gate selections and issue no new orders on that arm. False alone emits F5_BLOCK or SIMPLE_BLOCK. True clears that gate. M/U/O5 never consult an arm-specific gate. Missing shared evidence still stops them. Existing ledger checks and exits continue independently.

The validator regression only calls `freeze` with an empty invented stock list. No workflow executes a portfolio or changes C2B.

## Acceptance fixture matrix

The tests load [Claude's A3C fixture file](../review_tests/a3a_fixtures.json) directly. The [acceptance notes](../review_tests/A3A-acceptance.md) and [approved decisions](../Fortitude-DECISIONS-AS1-AS6.md) define the expectations.

| Cases | Checks | Executable coverage |
|---|---|---|
| F5-01, 02, 03 | Forward update, worked forecast, reversed state order | [test_acceptance.py](test_acceptance.py) · test_f5_01_to_05_filter_and_state_order |
| F5-04, 05 | Missing likelihood, three transitions across two holes, posterior and q | Same method |
| F5-06 | Both exact equalities, above and below, decimal and float inputs | test_f5_06_exact_decimal_boundaries |
| F5-07, 08 | Variance floor, nonfinite seeds and one-SD separation | test_f5_07_variances and test_f5_08_separation |
| F5-09 | All seven separation and missing-step patterns | test_f5_09_episodes |
| F5-10, 11 | Simple strict boundaries, 100/99 observations and fractional index 79.2 | test_f5_10_11_simple_and_fallback |
| J-03 | Single-gap recovery and 11-live-date difference | test_j_03_isolated_gap |
| Additional feature cases | 59/60, shared sample, flat/incomplete grids, special sessions, future mutation | [test_features.py](test_features.py) |
| Additional policy cases | Numerical rejection, seed choice, fallback, per-arm nulls, C2B v1 and CLI reproduction | [test_policy.py](test_policy.py) |
