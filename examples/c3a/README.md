# C3A | Synthetic F1–F4 reference

This example computes one completed-session [C2B panel](../c2b/README.md) from invented paths. Its 62 identifiers, 380 live dates, one special session, outage, stock gaps, turnover and ATR inputs are fictional. It generates no forward labels and never calls the ledger. The commands use the Python 3.13 standard library from the repository root.

```sh
python -B -m examples.c3a.fixture --market available --f5 admit --simple admit --smoke
python -B -m examples.c3a.fixture --market available --f5 admit --simple admit --panel-only
python -B -m examples.c3a.fixture --market available --f5 admit --simple admit
python -B -m examples.c3a.fixture --market available --f5 admit --simple admit --minimum 58 --smoke
python -B -m examples.c3a.fixture --market missing --smoke
python -B -m examples.c3a.boundaries
python -B -m unittest discover -s tests -p "test_c3a*.py" -v
python -B -m unittest discover -s review_tests -p "test_a3a*.py" -v
```

The first command produces the [smoke example](smoke.json). It calls `fortitude.decisions.freeze` and `Panel.decide` for M, B, F and R. The strict mask contains 60 names. SIM060 is missing two adjacent pairs after one earlier lost close. It qualifies at 58/60. SIM061 lacks today's close and fails both policies. The missing-market command blocks all four arms. Change either supplied gate to `block` to exercise a discretionary veto. C3A accepts pre-resolved decisions and leaves F5, fallback attribution, execution and exits to their owners.

## Input and timing contract

[Engine](../../fortitude/factors/engine.py) takes a complete increasing sequence of `(ISO date, regular)` live sessions and stable synthetic keys. Call `advance(day, quotes)` once per session in order, with `{}` on a full outage. A skipped scheduled step raises. A special session advances the daily clock only. Call `snapshot(Gates(market_available, f5, simple), minimum=60)` after close. Engine state uses no later tape. The caller owns the calendar's completeness.

- Map each key to a [Tape](../../fortitude/factors/returns.py) with a daily close, verified regular open, exactly 75 five-minute closes and volumes, verified daily INR turnover, predetermined ATR and an identity/unit eligibility flag. Use positive finite prices on a consistent basis. Pass missing values as `None` in place. Input closes for C2B and ATR should be positive paise-aligned INR amounts. The output formats money to two decimals half-up. A missing key is a missing tape. Following R2, resumption after 20 absent live steps starts fresh stock history.
- Boundary 0 is the 09:15 IST open. Boundary 75 is knowable at 15:30. A missing or zero-volume bar breaks its return and the next. Stock-day screening requires the open, first and last traded bars and at least 72 valid bars. The screen applies after close. The common clock uses each boundary's available observations independently.
- Freeze the first 100 names by descending median of at least 54 valid turnover values in 60 prior regular dates. Break ties by ascending key. No same-day replacements. An internal basket needs 60–100 names. At each observation compute the log of one plus the valid mean simple return with rounded-up 90% coverage. Remove the tested member and recheck coverage for its reference. Nonmembers use the common reference. Form daily and overnight references independently. For a synthetic external index, use `external=True` and supply `index_tape` every step, even on outages. An index has no stock-volume screen or constituent exclusion. Reference sources cannot switch.
- This fixture assumes verified identity, price basis and INR units. It does not establish any of them for real securities. The universe differs from R2's unranked proxy. No corporate-action inference or private-data adapter is included.

## Output

The default JSON document has schema `fortitude.c3a.snapshot.v1`. It includes these fields.

| Field | Meaning |
|---|---|
| `panel` | Exact decision-close object for one entry of C2B v1 `panels`. `--panel-only` emits just this object. Each row has `id, prior, eligible, missing, momentum, f1, f2, f3, f4, signal_close, atr, traded_value`. Eligibility covers identity and current grid quality. C2B also checks prior membership, missing fields and marks. |
| `marks, eligible, policy` | Same-close marks by ID, fully eligible count before gates, and matched daily minimum. The panel requires a corresponding session's marks. It is one component of a scenario. |
| `market` | Common daily and overnight returns, 23 slot moves, historical counts, interpolation indices, Q05, effective cutoffs, shock and excursion statuses. Exact decimals serialize as strings. Event boundaries `a,b,c` span zero-based slices `[a:b]` and `[b:c]`. |
| `diagnostics[id]` | Latest OLS fit, residual and close reconciliation error, daily burst, lagged risk, event responses, matched dates, independent complete raw sum, 54/60 diagnostic, complete-grid F2, rolling counts, ages, event observations with frozen slopes and both legs, and exclusion reasons. Unavailable scores are null. Observed zeros count. |
| `support` | Dated F3 and F4 participation in the prior basket, same-name intersection, and separate strict four-score count before external screens and gates. Summaries apply the 80% threshold to the joint event criterion on regular dates and separately on every fifth live date. No denominator yields null. |
| `--smoke` | `fortitude.c3a.smoke.v1` reports mask size, exclusions, selected keys, admission reasons, instruction counts and synthetic event support. It stops before any order reaches a ledger. |

Support starts from elapsed opportunities. Allow 60 regular dates for the prior basket, then 126 live dates for slope history, 60 regular dates for prior risk and 126 regular dates for event participation. Slot calibration runs concurrently. Retain every subsequent scheduled regular date and count a special rebalance as unsupported. This tiny example has eight such regular dates and two rebalance dates. It supplies no estimate of development feasibility.

## Numerical checks

- [F1](../../fortitude/factors/formation.py) fits an intercept and slope on at least 110 aligned pairs in the preceding 126 live slots, with positive market variance. Each day keeps its own slope. Only the slope times the market return is subtracted. Sum raw and adjusted log returns on the same dates in the last 60 live slots, requiring today's aligned pair. The 58 minimum never extends or scales. The 54 minimum stays out of panels.
- F2 takes the negative of the largest positive six-return residual sum, floored at zero before negation, divided by the square root of total valid residual squares divided by usable days. Require 54 days with at least one complete candidate in 60 regular slots. Gaps and overnight boundaries break windows. An unavailable or zero scale suppresses F2. The optional deletion illustration requires independent verification of aligned dates and reference conventions. The CLI omits it because daily and compounded intraday baskets can differ.
- [F3](../../fortitude/factors/events.py) scans 23 nonoverlapping three-return starts. Each historical slot needs 100 observations in 126 earlier regular dates. A missing move makes the search ambiguous. Above −0.0020 a missing cutoff is harmless. Otherwise a missing cutoff is ambiguous. Take the first move at or below the smaller of Q05 and −0.0020. Require six common follow-up moves and all nine stock residuals. Divide `A + min(0, B)` by the prior regular day's F2 scale. No replacement after a failed first shock.
- F4 freezes the latest equal high on the first decline of at least 40 log bp. Use the first later close within 5 log bp or higher. Preserve overshoot and both legs. A gap before the trigger prevents a search. After the trigger it leaves completion unknown, or first passage unknown if an independent later level verifies recovery. A gap after recovery leaves the common event intact. An internal basket with a lost compounding link cannot supply subsequent absolute levels. A new session resets the search.
- Both event scores use the stock's historical slope and own reference over common event times. Require medians of at least 12 valid F3 responses and eight completed F4 trips in the last 126 regular slots. Never replace missing observations with zeros. The 252-session sensitivity stays closed.

### Three discrepancies for Jai

`python -B -m examples.c3a.boundaries` emits `fortitude.c3a.boundaries.v1`. It passes the same synthetic inputs to the decimal reference and the unchanged [R2 event functions](../../r2/events.py). The F3 comparison is the interpolated cutoff. The F4 comparisons are final levels relative to the frozen or running high.

| A3C ID | Decimal reference | Sequential binary64 in R2 |
|---|---|---|
| F3-17 | −0.005650, equality qualifies | −0.0056500000000000005, no shock |
| F4-14 | −0.0005, recovered at level 2 | −0.0005000000000000004, incomplete |
| F4-15 | −0.0040, trigger at level 3 then incomplete | −0.003999999999999999, no decline |

**Proposed production policy, pending Jai.** Specify a canonical log observation at the input to the event clock. Use exact base-10 literals for decimal fixtures and the shortest round-trip decimal representation for a supplied binary64 log observation. Derive three-interval sums, interpolated Q05, accumulated levels, high comparisons and inclusive thresholds in decimal arithmetic. Fail closed on inexact decimal arithmetic. Do not add an epsilon or round for display before comparing. For independently supplied index levels use the observed log level relative to the open. Version the log conversion, compounding order and reference source. Before any later migration, obtain a separate release to count disagreements on identical inputs and preserve both sets of results.

C3A implements this reference with 80-digit decimal operations and an inexact trap. Price logarithms, mean simple returns, OLS, residuals, risk and medians use floating point. Decimal comparisons cannot recover information lost during price conversion. No historical impact has been measured. R2 remains unchanged.

## Acceptance map

| Independent fixture IDs | Implementation tests | Scope |
|---|---|---|
| F1-01–09 | [formation](../../tests/test_c3a_formation.py) | Intercept, aligned means, slope timing, minimum counts, zero variance and fixed masks |
| F2-01–08 | [formation](../../tests/test_c3a_formation.py) | Windows, overnight isolation, gaps, order, positive-only maximum, zero risk, negative tail and deletion |
| F3-01–14, 16–17 | [events](../../tests/test_c3a_events.py) | Calibration, AS3 variants, missing paths, traded zeros, prior scale, checkpoints and boundary |
| F3-15 | [engine](../../tests/test_c3a_engine.py) | Mutate the entire next session. Earlier snapshots, scores and event times must remain byte-identical |
| F4-01–15 | [events](../../tests/test_c3a_events.py) and [engine](../../tests/test_c3a_engine.py) | Timing, ties, legs, gaps, overshoot, statuses, medians and both numeric boundaries |
| J-01, 04–05 | [engine](../../tests/test_c3a_engine.py) | Common names and scheduled versus rebalance denominators |
| J-02–03 | [formation](../../tests/test_c3a_formation.py) | Adjacent pairs and recovery dates. J-03 supplies breadth timing externally |

The tests read [Claude's fixtures](../../review_tests/a3a_fixtures.json). Several IDs share a test. The 11 F5 and eight portfolio cases belong outside this engine. The separate 31 independent checks validate fixture arithmetic across all 73 cases. They provide no independent verification of C3A itself.
