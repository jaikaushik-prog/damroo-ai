# A3A · Independent factor and event acceptance fixtures

Claude Code · 27 Dec 2026 · Checks [P03 revision 1.1](../Fortitude-P03-Five-Factor-Protocol.md), the [P03 review](../Fortitude-P03-Review.md) clarifications and Jai's [approved AS1–AS6 conventions](../Fortitude-DECISIONS-AS1-AS6.md) (A3C)

These are synthetic fixtures with independently derived expected values for F1–F5, joint event feasibility and portfolio arithmetic. A later engine should load [a3a_fixtures.json](a3a_fixtures.json), build each input, and compare its outputs with `expected`. Any `wrong` field records a plausible mistaken result that a test should reject. Fixture expectations never come from implementation code.

[test_a3a_acceptance.py](test_a3a_acceptance.py) recomputes every expected value from its inputs with exact fractions. Where logarithms make a result irrational, it uses doubles with the stated tolerance. There are 31 checks over 73 fixtures, and all pass. Negative controls showed that corrupted expectations, and the superseded or wrong conventions, make the checks fail. The checks are fixture arithmetic, not a second factor engine.

```sh
python -B -m unittest discover -s review_tests -p "test_a3a*.py" -v
```

## Approved conventions (A3C)

Jai approved these on 27 Dec 2026 ([decision record](../Fortitude-DECISIONS-AS1-AS6.md); adoption logged in [DECISIONS.md](../DECISIONS.md)). They replace the A3A assumptions. AS3 changed the meaning of F3-07.

| ID | Convention |
|---|---|
| AS1 | The F5 simple rule uses valid RV from the 126 scheduled regular sessions strictly before the decision day, with at least 100 values and no extension across gaps. It interpolates linearly at index h = 0.8(n−1). It blocks only if RV is strictly above the threshold and breadth strictly below 0.40. Otherwise the rule is unavailable and the arm abstains. |
| AS2 | Every fitted emission variance must be finite and ≥ 0.000001. Equality passes. A collapsed variance is never raised to the floor. |
| AS3 (amended) | Scan the slots in order. A missing move stops the search as ambiguous. A move above −0.0020 continues even without Q05. A move ≤ −0.0020 without Q05 stops as ambiguous, including equality. Otherwise the first move ≤ min(−0.0020, Q05) is the shock. A missing follow-up invalidates it, and a later shock never replaces it. |
| AS4 | p > 0.50 is stressed and an observed p ≤ 0.50 is calm. A missing day breaks a run and gives no calm evidence. A run needs three observed stressed days in a row. A new episode needs five observed calm days, not necessarily consecutive, after the previous qualifying run. Otherwise the runs merge and the count restarts. The gate blocks at q ≥ 0.60, computed exactly from decimal inputs. |
| AS5 | A gap before the trigger makes the search unavailable. A gap after the trigger and before a verified recovery makes the trip unusable; R2 records this as `gap_after_trigger`. A gap after a verified recovery doesn't undo it. |
| AS6 | Level 0 is the 09:15 open and levels 1–75 are the closes to 15:30. Short `log_levels` arrays are complete miniature sessions. |

## Acceptance matrix

### F1 · Market-adjusted momentum

| ID | Synthetic input | Expected | Mistake to reject |
|---|---|---|---|
| F1-01 | 186 returns. Market cycles 0.010, −0.004, 0.002, −0.006. Stock r = 0.001 + 1.2m. | Every prior slope 1.2, each e = 0.001, F1 = 0.060, M60 = 0.096. First available at index 185. | Subtracting the fitted rolling intercept gives 0.000. |
| F1-02 | Market 0.60%. A gains 1.00% with β 1.5; B gains 0.80% with β 0.5. | e = +0.10% and +0.50%. Raw momentum picks A, F1 picks B. | — |
| F1-03 | 126 days with r = m, then market 0.05 and stock 0.10 on the current day. | Prior slope exactly 1, current e = 0.05. | A window that includes the current day gives slope 1.33848 and e = 0.03308. |
| F1-04 | 10 stock returns missing (those where m = 0.010), leaving 116 pairs. | Slope exactly 1.5 with both means on H. | Taking the market mean over all 126 days gives 1.47121. |
| F1-05 | 109 versus 110 valid pairs. | Unavailable versus 1.5. | — |
| F1-06 | Constant market of 0.002. | Slope and F1 unavailable. | — |
| F1-07 | F1-01 with close 150 missing, so pairs 150 and 151 are invalid. | 58 valid pairs. The 60/60 rule is unavailable. 58/60 gives F1 = 0.058, with raw momentum 0.0988 on the same dates. If today's close is missing, both rules fail. With two missing closes (56 pairs), 58/60 fails and the 54/60 diagnostic gives 0.056. | — |
| F1-08 | Same as F1-07. | 0.058. | Bridging the two-day pair, or scaling by 60/58, gives 0.060. |
| F1-09 | Same as F1-01. | 0.060. | Including the intercept gives 0.000. |

### F2 · Half-hour concentration

| ID | Synthetic input | Expected | Mistake to reject |
|---|---|---|---|
| F2-01 | A complete 75-bar day. | 70 windows a day, 4,200 over 60 days. | — |
| F2-02 | 60 days, each with u = 0.001 at bar 10 and a 0.05 overnight residual gap. | 140 windows over two days, J+ = 0.001, s = 0.001, F2 = −1. | Joining the days gives 145 windows; treating the gap as a return gives 146 windows, J+ = 0.05 and F2 = −50. |
| F2-03 | Missing bars {11}, {2}, {1}, {75}, {11, 31, 51}, {11, 31, 51, 61}. | 63, 67, ineligible, ineligible, 49, ineligible (only 71 bars). | — |
| F2-04 | +0.005 on bars 1–6 (stock P) versus bars 1, 3, …, 11 (stock Q), flat market. | J+ = 0.030 versus 0.015. Same daily sum (0.030) and sum of squares (0.00015). | — |
| F2-05 | Every return ≤ 0 (−0.04 at bar 20). Separately, a mixed day of +0.002 on bars 5–7 and −0.004 on bar 8. | J+ = 0 and F2 = 0. Mixed day: J+ = 0.006. | — |
| F2-06 | All u = 0. | s = 0, so F2 is unavailable. | — |
| F2-07 | Case A: +0.005 on bars 1–4. Case B adds −0.005 on bars 40–51. | A: J+ 0.02, s 0.01, F2 −2. B: J+ 0.02, s 0.02, F2 −1. A negative burst improves the score through the denominator. | — |
| F2-08 | One day: gaps 0.004 (stock) and 0.002 (market), a 0.020 burst plus 0.001 on other bars, β = 1. | e = 0.023 = 0.002 + 0.021, and deleting the burst leaves 0.003, exactly. If the burst's day is outside F1's dates, omit the illustration. | Using a daily equal-weight reference instead of compounded intervals (8% versus 10.25%) makes the deletion inexact by 0.0206 per unit of β. |

### F3 · Persistent defence

| ID | Synthetic input | Expected | Mistake to reject |
|---|---|---|---|
| F3-01 | Starts from 09:15 to 14:45, every 15 minutes. | 23 starts, 15:00 excluded, the last follow-up ends at 15:30. | — |
| F3-02 | History v = −0.0040 + 0.0001k, n = 126. | Index 6.25, Q05 = threshold = −0.003375. | — |
| F3-03 | History v = −0.0030 + 0.0001k, n = 100, then n = 99. | Index 4.95, Q05 = −0.002505. With 99 observations it is unavailable. | — |
| F3-04 | Calm history v = −0.0010 + 0.00001k. | Q05 = −0.0009375 but the threshold is −0.0020. A −0.0015 shock is no event; −0.0020 is an event. | — |
| F3-05 | Shocks of −0.003375 and −0.003374. | Event, then no event (the comparison is ≤). | — |
| F3-06 | Slots 3 and 7 both qualify. | Event at slot 3, starting 10:00. | — |
| F3-07 (amended) | Slot 3 qualifies. Slot 1 varies: −0.0010, −0.0020 or −0.0030 with Q05 unavailable; a missing move; or −0.0010 with Q05 available. | Event at slot 3; ambiguous (threshold); ambiguous (threshold); ambiguous (missing move); event at slot 3. | Treating −0.0010 with no Q05 as ambiguous, which was the superseded A3A expectation. Letting −0.0020 pass. |
| F3-08 | Slot 3 qualifies but a market follow-up bar is missing. Separately, stock X lacks a follow-up bar while Y is complete. | `missing_followup`, and slot 7 never substitutes. X is unavailable and Y is valid. | — |
| F3-09 | β 1, s⁻ 0.02, market shock −0.010, flat follow-up. P: −0.003 then +0.001. Q: −0.003 then −0.009. | A = 0.007. h = 0.35 for P and −0.10 for Q. The immediate-only score is 0.35 for both. | — |
| F3-10 | Prices carried through zero-volume bars. | Unavailable. | 0.5. |
| F3-11 | Stock moves exactly with the market. | h = 0, and the event counts. | — |
| F3-12 | One follow-up bar missing, or a stock-day with only 71 valid bars. | Unavailable in both cases. | — |
| F3-13 | Prior 60 days have Σu² = 0.0004 each; the event day has 0.01. | s⁻ = 0.02, h_P = 0.35. | A risk window ending on the event day gives s = 0.023664 and h = 0.295804. |
| F3-14 | 12 event scores, then the first 11 only. | Median 0.225, then unavailable. | — |
| F3-15 | Change any data after 15:30 on t. | F3 at t is unchanged. | — |
| F3-16 | δ = 0.2, M_A = −0.01, no true response. | Spurious h = 0.1. For B of ±0.01, E[min(0,B)] = −0.005. | — |
| F3-17 | History of 7 × −0.0057, 1 × −0.0055 and 118 × 0. Shock of −0.00565. | Q05 = threshold = −0.00565 exactly, so it is an event. | A float sum gives −0.0056500000000000005 and the ≤ test fails. |

### F4 · Market round trip

| ID | Synthetic input (common log levels) | Expected | Mistake to reject |
|---|---|---|---|
| F4-01 | 0, .0010, .0010, 0, −.0020, −.0030, −.0010, .0003, .0006 | Completed with a = 2 (latest high), b = 5, c = 8. | Anchoring at the first high, a = 1. |
| F4-02 | Decline of exactly −0.0040, versus −0.0039. | Trigger at b = 2, versus no decline. | — |
| F4-03 | Recovery of exactly −0.0005, versus −0.0006. | Completes at c = 3, versus incomplete. | — |
| F4-04 | 0, .0010, −.0030, .0030. Stock gains 0.0150, β = 1. | c = 3, market sum 0.0020, L = 0.0130. | Capping the market move at the anchor gives 0.0150. |
| F4-05 | Largest decline −0.0039. | No decline. | — |
| F4-06 | Triggers, then stays at −0.0020 through bar 75. | Incomplete, and excluded from the median. | — |
| F4-07 | A missing bar before the trigger; a missing bar after the trigger with no later recovery; the same with a later recovery. | Search unavailable; completion unknown; first passage unknown. L is unavailable in each. | — |
| F4-08 | The market completes but the stock is missing bar 6. | The market event counts; the stock's L is unavailable. | — |
| F4-09 | 100 → 99 → 99.8 at the close, then 100 at the next open. | Incomplete. The next day can't complete it. | — |
| F4-10 | F4-01 timing. Stock gains 0.0100, its leave-one-out market falls 0.0020. | L = 0.0120, with timing from the common path. | Using the common market gives 0.0104. Taking event times from the leave-one-out path. |
| F4-11 | Market 100 → 99 → 100; A ends at 101, B at 99. | L_A = +99.50 bp, L_B = −100.50 bp. | — |
| F4-12 | 8 completed trips, plus 3 incomplete. | Median 0.002. With 7 trips, unavailable. | Counting incomplete trips as zero. |
| F4-13 | 0, .0010, −.0030, .0006, missing, −.0050 | Completed with a = 1, b = 2, c = 3; the later gap doesn't undo the recovery. | Marking it completion unknown. |
| F4-14 | Moves −0.0044 then +0.0039 (levels 0, −.0044, −.0005). | Completed with a = 0, b = 1, c = 2, at exactly the recovery boundary. | Accumulating floats reports incomplete. |
| F4-15 | Moves +0.0095, −0.0021, −0.0019 (levels 0, .0095, .0074, .0055). | Triggered at b = 3 by an exactly 40 bp decline, then incomplete. | Accumulating floats reports no decline. |

### Joint feasibility

| ID | Synthetic input | Expected |
|---|---|---|
| J-01 | A 100-name basket. F3 qualifies names 1–60, F4 names 41–100. | 60 and 60, but only 20 jointly, so the joint screen fails. |
| J-02 | Close d missing. | Pairs d and d+1 are invalid; d−1 and d+2 are valid. |
| J-03 | One missing close, history otherwise complete. | Strict 60/60 recovers at d+61, relaxed 58/60 at d+2, 50-close breadth at d+50. If breadth gates new risk, the relaxed rule gains 11 dates. |
| J-04 | Eligible only on dates 1, 6, 11 and 16 out of 1–20, rebalancing every fifth date from date 1. | 20% of scheduled dates (fails 80%) but 100% of rebalance dates (passes). Report both. |
| J-05 | Successes on dates 6–10 of post-warm-up dates 1–10. | Share 0.5. Starting the count at the first success, which would give 1.0, is a mistake. |

### F5 · Market gate

| ID | Synthetic input | Expected | Mistake to reject |
|---|---|---|---|
| F5-01 | p = (0.6, 0.4), T = [[.9, .1], [.2, .8]], b = (0.5, 2). | p = (31/107, 76/107), q = 639/1070 ≈ 0.5972, admit. | — |
| F5-02 | P03's worked example. | q = 0.6625, block. | — |
| F5-03 | F5-01 with the states listed in reverse order. | Same q, 639/1070. | — |
| F5-04 | Emission (1, 1). | p = (0.62, 0.38), prediction only. | — |
| F5-05 | Two missing steps (h = 3). | T³ = [[.781, .219], [.438, .562]], p = (3219/10343, 7124/10343). Stepping through the gap and applying T³ agree. | Treating the observations as adjacent gives F5-01's p. |
| F5-06 | Exact q = 0.6 from p = (0.5, 0.5), stress column (0.4, 0.8); and from p = (0.30, 0.70), column (0.25, 0.75). Stress p of 0.70, 0.71 and 0.69 with column (0.25, 0.75). | Block in both. q = 0.6 blocks, 0.605 blocks, 0.595 admits. | In doubles, `(1−0.70)×0.25 + 0.70×0.75` = 0.5999999999999999, which would admit. Compute exactly from the decimal inputs (AS4). |
| F5-07 | Floor 0.000001. Variances (0.80, 1e-9), (0.80, NaN), (0.80, 0.02), (0.80, 0.000001), (0.80, 0.00000099). | Reject, reject, pass, pass (equality), reject. | Raising a collapsed variance to the floor so that it passes. |
| F5-08 | Separations of 0.9 and 1.0 training SD. | Reject, pass. | — |
| F5-09 | Spell strings (S stress, C calm, `-` missing): A `SSSCCCCCSSSCCCCCSSS`; B with a missing day inside the last run; C with only four calm days between the first two runs; D `SSSCC-CCCSSS`; E `SSSCC-CCSSS`; F `SS-SCCCCCSSS`; G `SSSCCSSSCCCCCSSS`. | A 3 (passes), B 2, C 2, D 2 (five calm days across a gap still separate), E 1 (four calm days merge), F 1 (a gap breaks the first run), G 2 (a merge restarts the count). | Joining short runs across a gap. |
| F5-10 | Prior RV = 0.00001k (80th percentile 0.001). | RV 0.00101 with breadth 0.39: block. RV 0.001 with 0.39: admit. RV 0.00101 with 0.40: admit. Fewer than 100 prior values: abstain and block. Missing current evidence: block every arm. | — |
| F5-11 | 100 valid RV values (0.00001k) in the 126-session window. | h = 79.2, so RV80 = 0.8 × v₇₉ + 0.2 × v₈₀ = 0.000792. RV equal to it with breadth 0.39: admit. RV 0.0007921 with 0.39: block; with 0.40: admit. 99 values: unavailable, abstain. | — |

### Portfolio arithmetic

| ID | Synthetic input | Expected |
|---|---|---|
| P-01 | Values 3, 1, 4, 1, 5. | R = 0.5, 0.125, 0.75, 0.125, 1. |
| P-02 | N = 10, 60, 61, 100. Tie at the cutoff (K03 vs K04). A variant with non-positive F1. | Shortlists of 3, 18, 19, 30. K03 wins the tie on the stable key. The variant keeps only K01 and K02. |
| P-03 | One shortlisted name. | Every R = 0.5, S = 0.5. |
| P-04 | Three candidates, ten slots. | 3 selected, 7 slots in cash. |
| P-05 | Four names with tied combined scores. | S = 7/12, 7/12, 5/12, 5/12. Order W1, W2, W3, W4 by stable key. |
| P-06 | Inserted names return +1.4% each, displaced names +0.4% each, two switches. | With K = 10: D = 2.0%, D/K = D/10 = 0.20%, D/J = 1.0%. With K = 4: D/K = 0.50%. Unchanged: zeros, with D/J undefined. K = 0: a separate cash decision. |
| P-07 | Log market returns 0.01 and −0.02. | Simple returns 0.0100502 and −0.0198013. |
| P-08 | Six days of R_m, R_M and R_F. | Regressing F−M and F on [1, R_m, R_M] gives the same intercept and market slope; only M's slope differs, by exactly 1. |

## Remaining discrepancies with R2 (A3C cross-check)

I ran the F3 and F4 inputs through R2's public functions `threshold`, `shock` and `excursion` (in `r2/events.py` at `dd567db`). This was a comparison only. No expectation here comes from R2, and the committed checks don't import it.

- **Agreement.** Every original F3 and F4 fixture agrees, including the amended F3-07 outcomes and F3-08 `missing_followup`. R2 already implements amended AS3.
- **Remaining discrepancy, a boundary policy question.** R2 compares accumulated binary floats directly against −0.0020, −0.0040 and −0.0005. When an exact-decimal input sits on a boundary, the float result can disagree:

  | Fixture | Exact expectation | R2 |
  |---|---|---|
  | F3-17 | Q05 −0.00565; a −0.00565 shock qualifies | −0.0056500000000000005; no qualification |
  | F4-14 | Completed, c = 2 | `incomplete` |
  | F4-15 | Triggered at b = 3 | `no_decline` |

  A randomized search over 200,000 short paths of four-decimal moves found such disagreements only at exact equality. Real log returns almost never land exactly on these decimals, so the effect on historical counts should be negligible, but it isn't measured. P03 and the AS decisions fix exact arithmetic only for q. **Decision needed:** compute F3 and F4 boundary comparisons in exact decimal, or adopt a documented tolerance (for example, treat |x − threshold| ≤ 1e-12 as equality). Until then, F3-17, F4-14 and F4-15 will fail against a float implementation.

## Limits

- The fixtures are deliberately small, and the long series are generator rules. They check definitions, boundaries and leakage, not realistic data.
- The approved AS1–AS6 conventions are built in. A future change to them would change the affected expected values.
- **Corrections during this work.** I first claimed that `ceil(0.30 × 100)` evaluates to 31 in floating point. The check showed it is 30, and floats match exact arithmetic for every N up to 1,000, so the claim was removed. One joint-feasibility check was also fixed after a fixture-construction error. In A3C, F3-07 changed to follow amended AS3, and F3-08 now reports `missing_followup`.
