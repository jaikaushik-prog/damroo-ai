# A3D · Independent pre-backtest verification of C3A and R3A

Claude Code, 28 December 2026. Tested from an isolated worktree of `main` at `c266d2f`. That includes:
- C3A (`cbd3b2a`, with C3B's `bb98cff`/`c266d2f` changes to `engine.py` and `events.py`);
- R3A (`0d06c2c`);
- the C3B protocol (`16af4da`), runner (`bb98cff`) and development report (`c266d2f`);
- R3B (`0e71fac`).

C3B landed during the assignment, so Part 4 ran against it. R3B code and results (`a51203b`) and the R3C protocol (`a2c90a2`) landed afterwards. They are outside A3D's scope and change no file under test; the suites were confirmed at `a2c90a2`. Synthetic data only. No private market data, reserved period, model fit or broker access. No production file was changed.

## Verdicts

| Component | Verdict | Basis |
|---|---|---|
| C3A factors F1–F4, membership and event clocks | **PASS** | 41 tests. Every applicable A3A/A3C fixture reproduces, including the exact-decimal F3-17, F4-14 and F4-15 boundaries. Rerun green after C3B's D11 change to the stock event legs. |
| R3A evidence, simple gate, HMM eligibility and policy | **PASS** | 17 tests. All eleven F5 fixtures reproduce. The CLI reproduces `r3a/example.out.json` byte for byte. |
| Part 3 leakage audit | **PASS** | No look-ahead found in any of the 13 mutation classes, on C3A alone or through the C3B pipeline. |
| C3B integration (synthetic) | **PASS** | 15 black-box CLI tests plus 10 integration tests cover all 18 assigned priorities except an end-to-end discretionary veto, which the recipe cannot construct (see Part 4). |
| C3B historical results | **Not assessable** | Correctly null. 0 of 267 decisions are formally eligible, because dated identity, units and execution evidence are absent (`Fortitude-C3B.md`). This is the configured `absent_evidence` behaviour, not a failure. |

Confirmed defects: none, at P0, P1 or P2. The P2 notes and methodological risks below are not defects. Two of the notes (P2-1 and P2-2) were resolved by C3B during the assignment.

Tests run: `python -B -m unittest discover -s review_tests -p "test_*.py"` gives 169 of 169 passing at `c266d2f`. A3D adds 83 of those (41 C3A, 17 R3A, 10 integration, 15 C3B black-box). The other 86 are the A2C, A3A and A3B suites. `review_tests/a2b_expected_values.py` passes 45 of 45.

## Method and independence

- **What I tested against.** Expected values come from the A3A/A3C fixture file, written before C3A existed, and from hand derivations written into each test. C3A's and R3A's public pure functions, `Engine` and the C2B `freeze` interface are always the system under test, never the oracle. C3B is tested only through `python -m fortitude.c3b --stdin` with synthetic recipes. Its cash and NAV are replayed from the reported fills, and every charge is recomputed. I read two guard lines of C3B code only to confirm the P2-1 resolution. I didn't read `tests/test_c3a_*.py`, the R3A tests or the dashboard.
- **Independent rebuilds.** Three engine checks recompute quantities with my own code:
  - every same-slot Q05 cutoff on the synthetic C3A calendar, as an exact-fraction linear fifth percentile over the 126 previous regular slots;
  - the first-shock scan under amended AS3;
  - the final day's common reference from the raw synthetic tapes. This covers the zero-volume bar rule, the opening needing bar 1, log1p of the mean expm1 and rounded-up 90% coverage. It matched C3A's daily reference and all 23 decimal slot sums exactly.
- **My own mistakes.** Six first-run failures traced to my expectations, not the implementation:
  - I passed fraction strings to a decimal API.
  - I sized a top-100 tie test with only 99 eligible names.
  - I picked an absence-reset observable that depends on beta, which is still warming up.
  - I mutated the smallest RV value, which cannot move P80.
  - I placed a J-03 gap inside beta warm-up.
  - I read `daily` from a C3B report run without `--trace`.

  I corrected each expectation from the specification, never from the output, and each test still distinguishes the cases it targets.

## Fixture-to-implementation coverage matrix

Test files: `C` = `test_a3d_c3a.py`, `R` = `test_a3d_r3a.py`, `I` = `test_a3d_integration.py`.

| Fixtures | Implementation check | Result |
|---|---|---|
| F1-01, F1-09 | `C:F1.test_constant_drift_intercept_fitted_but_not_subtracted`: F1 = 0.060, M60 = 0.096; the intercept is fitted at 0.001 and excluded | Pass |
| F1-02 | Illustration only. The same slope check is in F1-01 and F1-03 | n/a |
| F1-03 | `C:F1.test_rolling_ols_excludes_current_observation`: β = 1, e = 0.05; plus `test_first_available_at_index_185` | Pass |
| F1-04, F1-05 | `C:F1.test_aligned_sample_and_109_110_111_pairs`: 116 pairs give 1.5; 109 pairs give `too_few_pairs`; 110 and 111 pairs give 1.5 | Pass |
| F1-06 | `C:F1.test_zero_market_variance` | Pass |
| F1-07, F1-08 | `C:F1.test_60_58_54_missing_pairs_no_bridging`: 0.058 and 0.0988 at 58/60; today missing is unavailable under both; 0.056 at 54/60. `test_missing_close_breaks_two_pairs_in_engine` checks no bridging through `Engine` | Pass |
| — | `C:F1.test_each_date_keeps_its_own_historical_slope`: 74 daily slopes against my OLS, frozen after later data | Pass |
| F2-01, F2-03 | `C:F2.test_70_windows_and_missing_predecessor`: 70, 63, 67, ineligible, ineligible, 49, ineligible | Pass |
| F2-02, F2-05 | `C:F2.test_no_overnight_window_and_positive_only_numerator` | Pass |
| F2-04, F2-07 | `C:F2.test_ordering_and_denominator_with_negative_burst`: −2 versus −1 | Pass |
| F2-06 | `C:F2.test_zero_scale_and_insufficient_history`, also covering 59 days, 53/60 and 54/60 | Pass |
| F2-08 | `C:F2Deletion`: 0.003, and omitted when the window date is not an F1 date or the basis differs | Pass |
| F3-01 | `C:F3.test_23_eligible_starts` | Pass |
| F3-02, F3-03, F3-04, F3-05, F3-17 | `C:F3.test_q05_interpolation_and_exact_equality`: indices 6.25 and 4.95; n = 99 unavailable; calm floor −0.0020; equality qualifies; −0.00565 is exact | Pass |
| F3-06, F3-07, F3-08 | `C:F3.test_amended_AS3_first_shock_and_no_replacement`: all five AS3 variants; `missing_followup` with no slot-7 replacement | Pass |
| F3-09, F3-11, F3-12 | `C:F3.test_defence_scores_lagged_scale_and_valid_zero`: 0.35, −0.10, a valid traded zero, missing path, stock screen | Pass |
| F3-10 | `C:F3.test_F3_10_stale_carried_prices_are_missing_not_zero` | Pass |
| F3-13 | `C:EngineLeakage.test_L6_current_event_risk_excluded_from_its_denominator` | Pass |
| F3-14 | `C:F3.test_median_minimum_and_window`: 0.225; 11 events unavailable; warm-up | Pass |
| F3-15 | `C:EngineLeakage.test_L1_L7_future_calendar_flags_cannot_change_an_earlier_snapshot` and `test_L4_advance_is_strictly_one_scheduled_step` | Pass |
| F3-16 | Beta-error illustration, with no implementation boundary. Slope correctness is covered by F1 | n/a |
| F4-01 to F4-07, F4-13 to F4-15 | `C:F4.test_state_machine_matches_fixtures`: every status and (a, b, c), including the exact-decimal F4-14 (0, 1, 2) and F4-15 incomplete (1, 3) | Pass |
| F4-04, F4-08 | `C:F4.test_overshoot_legs_and_stock_only_gap`: L = 0.0130, legs sum, stock-only gap unavailable | Pass |
| F4-09 | `C:F4.test_no_overnight_completion` | Pass |
| F4-10 | `C:EngineLeakage.test_event_expiry_and_common_event_times` and `C:JointAndMembership.test_leave_one_out_at_the_coverage_floor` | Pass |
| F4-11, F4-12 | `C:F4.test_F4_11_round_trip_illustration_and_F4_12_median`: 0.00995…, −0.01005…, 0.002, 7 trips unavailable | Pass |
| J-01, J-05 | `C:JointAndMembership.test_joint_intersection_and_denominators` and `C:EngineLeakage.test_J05_support_denominator_starts_at_structural_warmup`: support starts at index 372, my own count 61 + 126 + 60 + 126 − 1 | Pass |
| J-02 | `C:F1.test_missing_close_breaks_two_pairs_in_engine` | Pass |
| J-03 | `C:F1.test_J03_recovery_dates_after_one_missing_close`: d+2 at 58/60, d+61 strict. `R:Evidence.test_J03_breadth_returns_50_closes_after_a_gap`: d+50 | Pass |
| J-04 | `C:EngineLeakage.test_L11_rebalance_phase_is_calendar_index_4_mod_5` and `feasibility` | Pass |
| F5-01 to F5-05 | `R:HMM.test_filtering_and_forecasts`: 31/107, 76/107, 639/1070, 31/50, T³, 60211/103430, 0.6625 | Pass |
| F5-06 | `R:HMM.test_exact_q_060` and `R:Policy.test_supplied_probability_drives_f5_without_reselection` | Pass |
| F5-07, F5-08 | `R:HMM.test_numerical_eligibility` | Pass |
| F5-09 | `R:HMM.test_episode_separation_across_missing_observations`, cases A–G | Pass |
| F5-10, F5-11 | `R:SimpleGate.test_F5_10_and_F5_11_boundaries`, `R:Evidence.test_simple_history_99_100_and_interpolation`, `R:Policy.test_fallback_provenance_and_abstention` | Pass |
| P-01 to P-06 | C2B portfolio fixtures, verified in [A3B](A3B-c2b-verification.md). The C3A → C2B handoff is re-checked in `I:GateHandoff` | Pass (A3B) |
| P-07, P-08 | Regression-return conventions belong to the R3B analysis, which is protocol-only on main | Pending (no R3B code) |

### Other assigned C3A and R3A items

| Item | Test | Result |
|---|---|---|
| Prior basket: 53/54 valid of 60, 59 slots, top 100, ties by key | `C:JointAndMembership.test_prior_basket_ranking_ties_and_minimum` | Pass |
| Historical membership timing: becomes a member at the 54th valid prior value | `C:EngineLeakage.test_L2_L3_L7_membership_uses_previous_60_regular_dates_only` | Pass |
| Chronological reset after 20 absent live steps, but not after 19 | `C:EngineLeakage.test_L10_absence_reset_after_20_live_steps_only` | Pass |
| Simultaneous eligibility at 60/60 and 58/60 | `C:EngineLeakage.test_L8_missing_close_policies_in_example`: 60 names, then 61 with SIM060 | Pass |
| 75 complete intervals; a flat grid is valid | `R:Evidence.test_75_complete_intervals` | Pass |
| 59/60 constituents; 49/50 consecutive closes; breadth equality | `R:Evidence` | Pass |
| 99/100 valid RV values; 126 slots; h = 0.8(n − 1) | `R:Evidence.test_simple_history_99_100_and_interpolation` | Pass |
| Current RV excluded; specials skipped; regular outages kept; slot 127 is outside | `R:Evidence.test_current_rv_excluded_and_special_days_skipped` | Pass |
| Missing market versus missing history | `R:SimpleGate.test_missing_market_versus_missing_history` | Pass |
| HMM eligibility: convergence, likelihood, 252/504 support, variance floor, separation, episodes, incomparable windows, seed-order tie | `R:HMM.test_month_selection` | Pass |
| Supplied probability for the selected seed only, with no reselection | `R:Policy.test_supplied_probability_drives_f5_without_reselection` | Pass |
| Fallback provenance, abstention, ungated comparison | `R:Policy.test_fallback_provenance_and_abstention` | Pass |
| Nullable gate contract and the v1 limitation | `R:Policy.test_nullable_contract`, `I:GateHandoff.test_nullable_abstention_is_not_representable_in_v1` | Pass. C3B carries v2 (Part 4 item 2) |

## Part 3 · Leakage audit

`Engine.advance` accepts exactly one scheduled completed session at a time and rejects skipped or repeated dates (L4). Its only forward input is the calendar of dates and regular flags. Future prices, volume, bars and openings therefore can't reach an earlier snapshot through the interface. The tests below target the calendar and the same-day paths, where leakage could still occur.

| # | Mutation class | Evidence | Result |
|---|---|---|---|
| 1 | Future prices change prior decisions | Structural: the streaming interface. L1/L7 flips 13 future regular flags after day 340, and the day-340 snapshot is byte-identical | No leak |
| 2 | Future volume changes past membership | Structural. L2: membership appears exactly at the 54th valid prior value | No leak |
| 3 | Same-day liquidity selects today's prior basket | L3: today's turnover of 9e12 or 0, or an exclusion today, leaves today's basket, traded values and market reference unchanged | No leak |
| 4 | Later missing bars change earlier market clocks | Structural, plus L4. The common clocks never use the end-of-day stock screen | No leak |
| 5 | Look-ahead in event thresholds | L5: every Q05 on the example matches my strictly-prior 126-slot oracle, and every first shock matches my AS3 scan | No leak |
| 6 | Current event risk in its own denominator | L6: today's prior scale equals yesterday's F2 scale and differs from today's | No leak |
| 7 | Future observations change earlier eligibility | L1/L7 | No leak |
| 8 | Wrong compounding or daily clock compression | L8: the F1 window is the last 60 live dates, including the special session and outage clock. The daily log return equals overnight plus 75 intraday moves within 1e-12. F2 uses 60 regular days | No leak |
| 9 | Survivor filtering from later disappearance | L9: a vanishing member stays in the panel as ineligible and leaves the basket only after seven missing slots | No leak |
| 10 | Continuity across long gaps | L10: no bridged first pair; fresh history after 20 absent live steps, and no reset after 19 | No leak |
| 11 | Rebalance phase shifts when warm-up ends | L11: the phase is fixed by calendar index, and the first support date (index 372) is not a rebalance. The phase does depend on the calendar's first date (P2-1) | No leak |
| 12 | Different stock universes across arms | `I:GateHandoff.test_common_mask_and_policy_sensitivity` and A3B item 1: one mask for all eleven arms | No leak |
| 13 | Future opening availability affects selection | The C3A snapshot contains no t+1 information. Fill-time cancellations do not re-rank or backfill (A3B items 11 and 13) | No leak |

**Can exclusions after signal formation alter the historical candidate list?** I found no way. The checks:
- Day t's basket is frozen before day t's data arrives (L3).
- A day-t exclusion only removes that day's liquidity value, so it affects baskets from t+1 onward.
- Signal-time mask exclusions apply to every arm before the shortlist.
- Fill-time failures are not backfilled.

The remaining exposure is input provenance. C3A trusts the caller's `eligible` flag and turnover. If the C3B adapter derived identity eligibility from later records, such as a delisting list, C3A couldn't detect it. The adapter must date every screen as of t.

## Part 4 · C3B integration

C3B's runner landed at `bb98cff`/`c266d2f` during the assignment. Each scenario below was predicted before its run. File prefix `X` = `test_a3d_c3b_blackbox.py`; `I` = `test_a3d_integration.py`.

| # | Priority | Evidence | Result |
|---|---|---|---|
| 1 | C3A → R3A reference consistency | `I:ReferenceConsistency`: my rebuild matches C3A bit for bit. C3B feeds R3A from `engine.common_intervals` and the frozen IDs | Pass |
| 2 | Nullable gate contract | `X:test_insufficient_history_abstains_only_required_gates`: ABSTAIN is recorded as an abstention, never as a veto (`vetoes` = 0 in every arm) | Pass |
| 3 | ADMIT, BLOCK and ABSTAIN | ADMIT and ABSTAIN end to end in C3B. BLOCK (`F5_BLOCK`, `SIMPLE_BLOCK`) via `I:GateHandoff`. The recipe can edit openings and lows but not closes, so it cannot make breadth < 40% with RV > P80. An end-to-end C3B veto is therefore untested | Partial |
| 4 | Missing current evidence in every matched arm | `X:test_missing_current_market_blocks_all_arms_and_exits_continue`: an RV_GRID gap gives `market_available` false and no buys in any of the eleven arms | Pass |
| 5 | Insufficient history affects only the required gates | Prediction confirmed: signals 374, 379 and 384 abstain (99 valid RV values); 389 admits (102). Gated arms have 3 abstentions and 3 cohorts; M, U and O5 have 6 cohorts | Pass |
| 6 | Existing exits survive admission blocks | Under the missing market at 379, all ten scheduled exits of the 374 cohort fill on 2001-06-18 in every arm | Pass |
| 7 | Future mutation across the pipeline | `X:FutureMutation`: edits at 392–395 leave every arm's trace and every signal through index 391 byte-identical | Pass |
| 8 | Entry at t+1 and exit at t+6 | `X:test_signals_entries_exits_and_last_cohort`: every signal, plus all fills at 09:15 on entry dates | Pass |
| 9 | Last permissible cohort | 406 sessions: 399 exits at 405 and 404 is `BLOCK_BOUNDARY`. 405 sessions: 399 is blocked too | Pass |
| 10 | Multi-cohort continuity | Per-event cash replay and closing NAV = cash + Σ qty × mark on every day in all eleven arms. At most 10 holdings | Pass |
| 11 | Repeat holdings and net quantity changes | No symbol both sells and buys at one instant; overlaps net to REDUCE orders | Pass |
| 12 | Missing marks and deferred exits | Untradable SIM054 at 380 exits SCHEDULED at 381. A missing SIM057 close makes the book stale and `net_return` null | Pass |
| 13 | Gap-through-stop | Opening of ₹100 on SIM057 gives a STOP_OPEN sale at ₹100.00 × 536, charge ₹107.20, `assumed_intrabar` false, in every arm | Pass |
| 14 | Confirmed 8% halt | A ₹1 opening for every name gives a halt on 2001-06-12 in every arm, with no buys afterwards and no restart. The exact 92% boundary is covered in A3B | Pass |
| 15 | Independent sizing at 20 and 40 bp | `--all` order is 60/20, 60/40, 58/20, 58/40. 40 bp charges are recomputed per fill. First-cohort targets are identical; later targets differ and follow the lower 40 bp NAV | Pass |
| 16 | F = R under a simple-only gate | `f_equals_r` holds, daily NAV is identical, and provenance differs (F carries `HMM_UNAVAILABLE_SIMPLE_FALLBACK`) | Pass |
| 17 | F−M decomposition | Contrasts equal net-return differences, and F−M = (F−B) + (B−MG) + (MG−M) to 1e-15. Here B, MG and M coincide on this synthetic path, so the identity is checked but weakly exercised | Pass |
| 18 | Unreconciled holdings stop definitive results | A stale held mark nulls the book's performance. The historical run publishes nulls with 0 eligible decisions | Pass |
| — | 09:20 delayed sensitivity | Every scheduled fill moves to 09:20 | Pass |
| — | Frozen configuration | `I:FrozenConfiguration`: the window, phase, stride, lags, policies, factor minima, universe, D11, gate, weights, arms, comparisons, fee runs and execution parameters match D10–D14, AS7–AS9 and the reviewed C2B contract | Pass |

**Unexpected result, explained.** A single missing five-minute bar for every name at index 379 also empties the masks at 384 and 389 (`INSUFFICIENT_COVERAGE`, `atr` missing). The frozen ATR uses 14 consecutive live true ranges on complete daily ranges, so one incomplete grid removes ATR for 14 live steps. This follows the config, so it is not a defect. It is recorded as risk 12.

## Findings

### Confirmed defects

None. I found no P0 look-ahead, accounting, evidence or evaluation-boundary defect and no P1 factor or execution mismatch.

### P2 notes (robustness, interface and specification)

| ID | Note | Reproduction | Expected | Actual | Status and suggested regression assertion |
|---|---|---|---|---|---|
| P2-1 | C3A's own support flag uses `index % 5 == 4` relative to the `Engine` calendar, not `signal_origin` | Prepend one live day (1999-12-31) to the C3A example calendar | Rebalances stay 2001-06-08 and 2001-06-15 | 2001-06-07 and 2001-06-14 | **Resolved in C3B.** `guarded.py` requires the calendar to be exactly config start to end, and `pipeline.py` schedules from `phase_index`/`stride`. Keep that guard. Any other `Engine` caller must start on `config.start` |
| P2-2 | C3A's snapshot did not export the 75-interval common grid that R3A's RV needs | Inspect `snapshot["market"]` at `cbd3b2a` | A reusable grid | Slots only | **Resolved at `bb98cff`** (`engine.common_intervals`). Regression: `I:ReferenceConsistency` |
| P2-3 | A zero-volume bar becomes a missing price, but zero daily turnover counts as a valid liquidity day. A stock with a stale close and no trades is also never "absent" | `prior_basket({"X": [0.0]*6 + [5e6]*54})` | Specification choice | X is a member with 60 valid values | Fix the adapter's no-trade convention and test that a no-trade day is None |
| P2-4 | `Fortitude-R3A.md` counts and the R3B design use R2's unranked proxy, which can exceed 100 names. C3A, C2B and C3B use the top 100 and reject more than 100 | Documentation | One stated population per study | Two populations. `Fortitude-C3B.md` now states that no R2 basket was substituted | Each report names its universe; R3B results are not read as C3B evidence |
| P2-5 (informational) | D11 exact sums trap `Inexact`. A residual of 1e-90 beside 0.001 raises `decimal.Inexact` rather than returning a value | `defence(Event("completed",0,3,9,0), [1e-90, 0.001, -0.002] + [0.0005]*6 + [0.0]*66, 0.02)` | A value | Raises | Fail-loud and unreachable for binary64 log-move residuals, whose nonzero span is about 36 digits against 80 of precision. No action beyond documenting the bound |

### Unresolved methodological risks (not defects)

1. **Universe split (P2-4).** C3B F−B and R3B gross choices answer questions on different populations. R3A's availability numbers do not transfer to C3B.
2. **Data prerequisites.** The config requires verified dated EQ identity, action basis and INR turnover, which R2/R3A list as unresolved. Under `absent_evidence`, the honest outcome may be a null formal simulation. The runner should check these flags, not assume them.
3. **Execution evidence.** The config forbids completed-bar OHLCV inference and needs independently timestamped executable opens. A first five-minute bar's open is a retrospective observation of the auction price, not evidence that the order size could fill. R3B says this explicitly. C3B must not present R3B opening ratios as executable returns.
4. **Cost adequacy.** By public fee schedules, which I did not re-verify in this session, statutory delivery charges are roughly 11–12 bp per fill: STT about 0.1% a side, plus stamp duty, exchange, SEBI and GST charges. That leaves under 10 bp of the 20 bp charge for spread and impact. Treat the 40 bp run as the realistic stress, not the pessimistic one.
5. **Intrabar stops and price bands.** A stop-touch fill at the stop price is optimistic. A lower-band day can leave an exit unfilled even when the bar shows volume. OHLCV cannot show queue position, so "blocked exit waits" needs an explicit non-fill rule.
6. **Leave-one-out at the coverage floor.** At exactly 54 of 60 observed members, every observing member loses its own reference (53/59 < 90%), while non-observing members keep theirs (`C:test_leave_one_out_at_the_coverage_floor`). Residual missingness then concentrates on marginal-coverage days, which cluster around outages and stress. This follows P03 literally. Report the counts.
7. **Single-name influence on common event times.** With equal weights, one member's −12% interval contributes about −20 bp to a 60-name basket. That alone can reach the F3 floor. Leave-one-out protects the residual, not the event time (P03 review).
8. **Simple-only F5.** Under D12, F and R are the same arm, so F−R is zero by construction. F5 evidence rests on R3B's veto-versus-admit stratification. That stratification becomes false evidence if abstentions are logged as vetoes. C3B keeps them separate (Part 4 item 2), and R3B must do the same.
9. **Platform reproducibility of exact boundaries.** D11 converts binary64 `log`, `expm1` and `log1p` outputs to decimals. A one-ulp libm difference across platforms can flip an exact-equality event. Pin the interpreter and OS for the formal run and digest the event outputs.
10. **ATR source.** C3B's synthetic generator derives ATR from invented daily extrema. The historical ATR rule on provider price units (444,193 positive ATR14 label-days of 643,232) is not checkable without private data.
11. **Inference scale.** About 267 signals with four-lag HAC and ≥20-cohort minima leave little power for F−B. Preserve null results as R3B requires, and avoid reading the 60/58 and 20/40 grid as four independent tests.
12. **ATR availability is fragile** (`X:test_one_missing_bar_removes_atr_for_14_live_steps`). One missing bar removes a name for about three signals. With real five-minute gaps this may bind more than any factor minimum. Report ATR-caused exclusions separately.
13. **The end-to-end veto path is untested in C3B** (Part 4 item 3). Before historical runs, add a recipe edit that can lower breadth, such as close edits, or a fixed-snapshot test of a C3B veto day.

## Files

- [test_a3d_c3a.py](test_a3d_c3a.py): Parts 1 and 3, 41 tests.
- [test_a3d_r3a.py](test_a3d_r3a.py): Part 2, 17 tests.
- [test_a3d_integration.py](test_a3d_integration.py): Part 4 contracts and handoff, 10 tests.
- [test_a3d_c3b_blackbox.py](test_a3d_c3b_blackbox.py): Part 4 C3B black-box, 15 tests.
