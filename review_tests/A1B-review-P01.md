# FORTITUDE A1B: adversarial review of P01 (decision memo)

**Stage:** A1B (read-only research review) · **Reviewer:** Claude Code · **Date:** 27 Dec 2026 · **Reviews:** Fortitude-P01.md, §01–§15

**What was read.** Fortitude-P01.md in full, compared with CLAUDE.md, RESEARCH.md, TASKS.md and the earlier A1 review. Codex's C1 work, any implementation and all market data were not accessed. Every number below is a constructed example, not a result.

**Tags.** Nothing is implemented yet, so there are no reproducible defects.
- **[Fact]** A property that P01's formulas would have in any correct implementation.
- **[Hyp]** An empirical claim whose size is unverified until the C1 audit or design data.
- **[Pref]** A modelling preference.

### Decisions requested from the research chat

1. **Adopt the P0 amendments in §3 before C2/C3.** They are M1, M3, M4, M5 and M6:
   - F1 without the rolling intercept;
   - symmetric-trim F2 with overnight gaps;
   - F3 scaled by residual volatility;
   - a noise-placebo arm, netted costs, no halt in the selection test, and one common mask;
   - the HMM filter re-run through the training window after each refit.
2. **Freeze the F3/F4 decision procedure (§4) and the contingency factor VCM (§5)** in DECISIONS.md before validation.
3. **Choose the market proxy.** Recommended: an equal-weight proxy that excludes the scored stock.
4. **Record which claim each test answers** (§3.4), so no result is required to beat every alternative.

---

## 1. A1 versus P01

| A1 criticism | Status | P01 | What remains |
|---|---|---|---|
| HMM smoothed-probability leak | Fully resolved | §07 | Test T19 |
| Event timestamped at start; excursion still open at the close | Fully resolved | §06, §14 | — |
| F4 sign flips with the overnight policy | Fully resolved | §06 | — |
| Stale zero-volume bars in F3 (stale-price Cases A1–A3) | Fully resolved | §02, §05 | Handling of missing values (T15) |
| F1 residuals summing to zero | Fully resolved | §03 | Replaced by a new F1 problem (N1) |
| F2 level and ratio forms; raw bars | Fully resolved | §04 | — |
| Costs below the statutory floor | Fully resolved | §08 | — |
| Limit-locked or untradable fills | Fully resolved | §09 | — |
| F3 resilience is a downside-beta risk effect | Fully resolved (in reporting) | §01, §05 | — |
| Overlapping 5-day outcomes; HAC errors | Fully resolved | §12 | P1: IC on cohort dates only |
| Low power; honest "inconclusive" reporting | Fully resolved | §12 | — |
| HAR overnight risk and common target; Black–Litterman | Fully resolved (deferred) | §09 | — |
| Index self-inclusion | Partially | §02 | Removing one stock only works on the equal-weight (EW) proxy; a cap-weighted index can't be de-weighted from OHLCV |
| Survivorship | Partially (disclosure only) | §02 | Depends on C1; design can't fix it |
| Spliced symbol histories (360ONE) | Partially | §02 | Check the listing date for every file |
| F2 random-removal null | Partially | §04 admits it | Drop the 100 random blocks |
| F2 confounds: tails, MAX, announcement timing | Partially | §04, §10 | N2 |
| Beta error enters every F3 event | Still unresolved | §05 adds controls only | Finding 4 |
| F3 not scaled by residual volatility | Still unresolved, now worse | §05 | N3 |
| F4 censoring | Partially | §06 | The selection is a market-level event; coverage creates a hidden gate (N5) |
| F3/F4 redundancy | Partially | §06, §11 | No pre-registered decision rule; no replacement defined |
| Lower exposure mistaken for skill | Partially | §11, §12 | N4 and N6; no ex-ante beta diagnostic |
| HMM identification with few stress episodes | Partially | §07 | No identification criteria |
| Gate placebo | Partially | §12 | Block permutation doesn't preserve run lengths; [Pref] circular shift |
| Multiple testing | Partially | §12 | Forking paths: the F3/F4 switch, the 126→252 extension, HMM versus the simple rule |
| Beta shrinkage | Modelling preference, open | §03 | P1 |
| Two-stage selection | Partially | §08 | F1 carries only about 3% of the ranking weight inside the shortlist (N4) |
| Zero-alpha synthetic pipeline run | Unresolved | — | P1 |

### New concerns introduced by P01

| ID | Concern | P01 |
|---|---|---|
| N1 | Subtracting a rolling intercept turns F1 into an acceleration measure | §03 |
| N2 | F2 = −J/s measures tail heaviness and announcement timing | §04 |
| N3 | F3's min() operator combined with \|m\| scaling creates a volatility tilt | §05 |
| N4 | The primary test mixes intraday information with dilution of F1 | §08, §11 |
| N5 | Coverage failure sends every arm to cash, which acts as a hidden market gate | §06, §08 |
| N6 | Forced re-entry costs and separate drawdown halts affect the two arms differently | §08, §09 |
| N7 | The plain-momentum regressor has no gate | §11 |
| N8 | HMM initialisation after a refit is ambiguous | §07 |
| N9 | "Prefer an index" conflicts with removing the scored stock from it | §02 |

---

## 2. Five highest-priority unresolved findings

Ranked by likely effect on the headline conclusion.

### Finding 1. The primary test can't separate intraday information from F1 dilution (N4)

**[Fact] F1 barely affects the final ranking.** In §08, ranks R are computed over the whole common sample, and the shortlist is the top 30% by F1. Inside the shortlist R1 therefore lies in [0.7, 1]:
- Var(R1) = 0.3²/12 = 0.0075.
- Var(R2), Var(R3), Var(R4) = 1/12 each, if they are independent of F1.

So R1 carries about 0.0075/(0.0075 + 0.25) ≈ 3% of the variance of S. Portfolio F is close to a draw of 10 names from the shortlist that ignores F1. Portfolio B takes the top 10 by F1.

**[Fact] Counterexample with zero intraday information.**
- The shortlist has 30 names. The top 10 by F1 have expected 5-session return 0.00%; the other 20 have +0.30%.
- F2–F4 are pure noise, so F ≈ (1/3)(0) + (2/3)(0.30%) = 0.20%. B = 0.
- D = +0.20% per cohort ≈ 4 bp per day ≈ 10% a year.

The reverse also holds: if the top-F1 names are the best, D < 0 even when F2–F4 carry real information.

**Falsification test.** Add a placebo arm N with S^N = (R1 + U2 + U3 + U4)/4.
- U are persistent, seeded random scores per stock, re-ranked each day, over 20 seeds.
- If F − mean(N) ≈ 0 while F − B ≠ 0, the result is about F1 concentration, not intraday paths.

**Smallest correction.**
- Make F − mean(N) the test of the information claim, and report F's percentile within the N distribution.
- Keep F − B as the practical comparison.
- [Pref] Write S = mean(R2, R3, R4) inside the shortlist. That is what P01's formula already does in effect, and stating it is more honest.

### Finding 2. P01's F1 is an acceleration contrast, not residual momentum (N1)

**[Fact] The formula's weights sum to zero.** Hold β fixed and write w_s = r_s − β·r_m,s. Then F1 = Σ c_s·w_s with:

| Sessions | Weight c_s |
|---|---|
| s ∈ [t−59, t] | 1 − (t−s)/126, from 0.53 up to 1 |
| s ∈ [t−126, t−60] | −60/126 |
| s ∈ [t−185, t−127] | −(s−t+186)/126 |

The weights sum to zero, so adding a constant daily alpha leaves F1 unchanged.

**[Fact] Counterexample with steady drifts.**

| Stock | Residual drift | P01 F1 | Plain 60-day residual sum |
|---|---|---|---|
| A | +0.30%/day for 186 sessions | 0.0 | 18.0 |
| B | 0 until t−60, then +0.15%/day | 9.0 − 2.11 = 6.89 | 9.0 |
| C | +0.30%/day until t−60, then 0 | −13.8 | 0 |

The steadiest winner ranks in the middle, and the shortlist fills with names whose momentum is accelerating. This also changes portfolio B and every other arm. P01's acceptance test sets the intercept to zero, so it can't detect the problem.

**Falsification test.** Run constant-drift test T11. Then report the overlap between P01-F1 and amended-F1 shortlists on design data.

**Smallest correction.** e_{i,d} = r_{i,d} − β̂_{i,d−1}·r_{m,d}. Estimate β with an intercept but do not subtract â.

### Finding 3. The paired ledger has three channels that aren't selection (N5, N6, N7)

**(a) [Fact] Forced re-entry costs favour the less persistent arm.** P01 charges both sides of a "repeat", meaning a name sold and bought back at the same open.
- Realistic netting saves 2c × (repeat fraction) per cohort.
- The modelled D overstates F's advantage by 2c × (repeat_B − repeat_F).
- [Hyp] With c = 20 bp, repeat_B = 50% and repeat_F = 20%: 12 bp per cohort, about 6% a year. That could exceed any plausible true D.

**(b) [Fact] Separate drawdown halts.** Each arm has its own 8% halt. When one arm halts, the two sit in different invested states for the rest of the block, and one market path decides the sign of D.

**(c) [Fact] Coverage acts as a hidden gate.** If F3 (12 events), F4 (8 events) or the 60-stock floor fails, every arm sits in cash. This is market timing driven by how often V-shaped days occur. The plain regressor in §11 has neither the gate nor, explicitly, the mask.

**Falsification test.** Report repeat rates for each arm. Recompute D with netted costs. Count the days on which halts diverge and the days spent in cash because coverage failed.

**Smallest correction.**
- Charge costs only on changes in quantity, for every arm.
- Run the selection comparison without the portfolio halt. Report the executable strategy with its halt separately.
- Use one date mask and one stock mask for every arm, including the plain and buy-and-hold arms.
- Gate the plain portfolio before using it as a regressor.

### Finding 4. F3's min() and its |m| scaling create a volatility tilt, and beta error enters one-for-one (N3)

**[Fact] Derivation.** Let δ = β̂ − β and u = −δ·x_m + ε. Then:
- A = δ|m| + ε_A
- B = −δ·m_B + ε_B
- h = δ + ε_A/|m| + min(0, −δ·m_B + ε_B)/|m|

**[Fact] Counterexamples.**
- **Beta error.** δ = +0.2 with no noise and a flat follow-up gives A = 0.12 and h = +0.20 on every event. That reads as "avoided 20% of every shock" and is entirely beta error.
- **Volatility.** With zero resilience and zero beta error, E[min(0, B)] = −0.40σ_B. Taking σ_B = √2·σ_A, the median of h ≈ −0.47·σ_A/|m|. Two stocks with per-bar residual volatility of 0.10% and 0.30%, and |m| = 0.50%, have median h of −0.16 and −0.48. The low-volatility stock ranks higher with no information at all.
- **[Hyp] Size.** SE(β̂) ≈ 1.5/(0.9·√126) ≈ 0.15, comparable to P01's own example signal.

**Falsification test.**
- Regress F3 on log s across stocks for each date.
- Run mirror up-shock events. Beta error flips sign between up and down shocks, so a strongly negative corr(F3_down, F3_up) points to beta error or lag.
- Run simulation T14.

**Smallest correction.** h_e = min(A, A+B)/s_i, using s from F2. Keep |m| only as an event filter. Under this scaling:
- the null offset is a constant −0.093 for every stock;
- the beta-error term δ|m|/s has the same spread across stocks if σ_ε ∝ s.

### Finding 5. F2 = −J/s measures tail heaviness and announcement timing, not dependence on the trend (N2)

**[Fact] What F2 actually measures.** −J/s contains no F1 term, looks only at the upper tail, and excludes overnight gaps.

**[Fact] Counterexamples.** All use s = 2.
- **Timing.** Stocks E and G receive the same +8 residual news move, in session for E and overnight for G. Their other windows are ±1.5. F2 gives E −4.0 and G −0.75: the same news lands at opposite ends of the ranking.
- **Tails.** Stock K has symmetric fat tails (J⁺ = 6, J⁻ = 6); stock L has skewed bursts (J⁺ = 4, J⁻ = 1). F2 ranks L (−2.0) above K (−3.0). After trimming both tails, L's trend falls by 3 and K's is unchanged.

**Falsification test.**
- Report the conditional slopes of J⁺/s and J⁻/s separately. If both have the same sign and similar size, F2 is a tail or volatility effect.
- Split results by whether a stock's largest residual move was overnight or intraday.

**Smallest correction.** F2′ = −(J⁺ − J⁻)/s. Candidate blocks are within-session 6-bar windows plus beta-adjusted overnight gaps, adjusted for corporate actions (§3.1).

---

## 3. Recommended mathematical amendments

| # | Amendment | Tier |
|---|---|---|
| M1 | F1′: e = r − β̃_{d−1}·r_m; F1 = Σ_{t−59..t} e. β estimated with an intercept on [d−126, d−1]; â not subtracted. | P0 |
| M2 | Shrink beta: β̃ = w_i·β̂ + (1−w_i)·β̄_{d−1}, with w_i = V_cs/(V_cs + SE_i²). V_cs is the cross-sectional variance of β̂ minus the mean SE² (floored); β̄ is the cross-sectional mean. Use β̃ everywhere u is formed. | P1 |
| M3 | F2′ = −(J⁺ − J⁻)/s. J± = max(0, max ±block) over within-session 6-bar sums of u and over g̃_d = g_d − β̃·g_m,d. | P0 |
| M4 | F3′: h_e = min(A, A+B)/s_i. A masked event is NaN; it is never 0 and is never replaced by a later event. Fresh prices are also required on the bar just before the shock. | P0 |
| M5 | Placebo arm N as in Finding 1; netted costs; no halt in the selection test; one mask for all arms; plain arm gated. | P0 |
| M6 | After an HMM refit, re-run the filter through the training window with the new parameters. Never restart from π. | P0 (clarification) |
| M7 | For inference, use paired differences on non-overlapping cohort dates. Keep P01's HAC as a secondary check. | P1 |

### 3.1 F2: the extreme-value problem

| Option | What it ranks on | Confounds removed | Verdict |
|---|---|---|---|
| A. −J/s (P01) | Size of the best upside burst relative to daily residual volatility | Volatility level; observation count (approximately) | Mixes tail heaviness, skew, seasonality and timing |
| B. J against a volatility-matched null | (J − μ₀)/σ₀ | Same as A | **[Fact]** Gives the same ranks as A when the count N and the distribution family are shared |
| C. Adjusted for expected maximum | J − E[max \| σ, N] | Same as A | **[Fact]** Also rank-identical to A (see below) |
| D. Symmetric trim (M3) | −(J⁺ − J⁻)/s | **[Fact]** Volatility, N, kurtosis, seasonality and clustering, in expectation | **Recommended primary.** Computed in the same pass as A. |
| E. Daily frog-in-the-pan | sgn(Σe)·(%negative − %positive) over 60 daily residuals | Includes overnight gaps | Benchmark only; it can't see intraday ordering |

- **[Fact] Why B and C add nothing.** sqrt(2·ln N) changes by less than 1% as usable sessions move between 54 and 60 (N from 3,780 to 4,200 windows).
- **[Fact] Why D works.** If the joint law of the residual path, gaps included, is unchanged when its sign is flipped, then J⁺ and J⁻ have the same distribution, and E[J⁺ − J⁻] = 0 for any volatility, seasonality profile, kurtosis, clustering or N. Only skew, drift and asymmetric volatility survive.
- **[Fact] Drift is negligible.** 12 log% over 60 sessions is about 0.016% per 30-minute window, against σ ≈ 0.5% per window.

**Block bootstrap.** It is not appropriate for testing J against the stock's own bars.
- **[Fact]** The block that contains the jump is drawn at least once with probability 1 − (1 − 1/n)^n. For n = 60 session blocks that is 0.635.
- So P(max* ≥ J) ≥ 0.635 and the test can never reject.
- Resampling the daily maxima instead has the same atom at the observed maximum, and adds clustering across earnings days.
- If resampling is ever wanted:
  - resample whole sessions, in blocks of 5 consecutive sessions;
  - draw them from a disjoint earlier window (t−120…t−61);
  - keep overnight gaps attached to their own session;
  - read the result as change relative to the recent past.

  This is too slow for the hackathon: REJECT.
- D needs no resampling because J⁻ is an exactly matched null within the same stock.

**Ordering test.** Two synthetic stocks share identical daily OHLCV, momentum (+3.0 on the jump day) and realised variance (6 × 0.25). Bars that don't move have positive volume, and the market is flat.

| Stock | Path | J⁺ (6 bars) | F2 with s = 2 | J⁺ (12 bars) |
|---|---|---|---|---|
| P | Six consecutive bars of +0.5, then flat | 3.0 | −1.5 | 3.0 |
| Q | +0.5 on bars 1, 3, …, 11, with zero bars between | 1.5 | −0.75 | 3.0 |

F2 tells them apart (A and D both do). Daily frog-in-the-pan can't. However, both stocks made one burst of under an hour; F2 separates them only because the window length matches P's burst. [Pref] Keep 12 bars as a P2 robustness check.

**Recommendation.**
- **Primary:** option D, with gaps included.
- **Robustness diagnostic:** the separate J⁺/s versus J⁻/s slopes described in Finding 5.

**Computation.**
- For each stock and session, compute the 70-window rolling maximum and minimum of u, plus Σu².
- Then take a rolling 60-session maximum and mean.
- 500 stocks over 5 years is about 47M bars, minutes in vectorised numpy.
- P01's 100 random deletions per name and date (about 62.5M block sums) are uninformative: REJECT.

### 3.2 F3: beta estimation and staleness

| Correction | Fixes | Doesn't fix | Tier |
|---|---|---|---|
| Divide by residual volatility (M4) | The min() offset; uneven beta error across stocks | δ itself | P0 |
| Vasicek shrinkage (M2) | Variance of δ | Mismatch between daily beta and intraday bars | P1 |
| Downside-beta control (P01 §05; daily semibeta over 126 sessions) | Separates downside beta from genuine resilience | δ | P1; give the formula |
| 15-minute Dimson beta, or a 60-day window | Frequency mismatch, at the cost of noise (SE about 0.22 at 60 days) | — | P2 |
| Mirror up-shock events | Diagnoses δ, which flips sign | — | P1 diagnostic only |

The mirror events should not become a score:
- **[Fact]** h_down + h_up cancels δ and leaves (β_up − β_down), which is the quantity F4 already measures.
- A beta-proof F3 is therefore more redundant with F4, not less.

**The A1 stale-price cases under P01's rules.**
- **Cases A1 and A2** are masked, because P01 requires fresh prices on every bar.
- **Case A3** can't occur, because P01 reserves six bars before the close.
- **Remaining lag on bars that do trade.** A one-bar lag gives A = +0.2 and B = −0.2, so h = min(0.2, 0)/0.6 = 0. That is the right answer: min() handles lags of up to 30 minutes.

**Missing is not zero.**
- **A valid zero:** the stock moves exactly β̂·m (A = 0, B = 0). Then h = 0 and the event counts.
- **A stale shock that wasn't masked:** u = +β̂|m| per bar, so h = +1.0, the maximum possible score.
- **The required behaviour:** NaN, excluded from the 12-event minimum. nansum or forward-fill would give 0 or +1.0.

### 3.3 F5: HMM identification

**[Fact] The mathematics is correct.**
- The forward recursion and q = (p·T)_stress are right.
- The worked example (0.025 + 0.6375 = 0.6625) is right.
- Normalising at each step prevents underflow.

**Ambiguity (N8).** "Initialise from the training fit" could mean starting from π, the state distribution at the *start* of the training window. That is wrong (test T18).

**A valid filtered HMM can still mislead.**
- **[Fact]** Log-RV and dispersion are highly correlated, and the diagonal covariance counts that shared volatility twice.
- **[Hyp]** Breadth persistence may split the sample into bull and bear spells, so the gate becomes a trend filter.
- **[Fact]** Re-standardising at each refit changes the meaning of "stress", and the gate can jump on refit dates.
- **[Hyp]** One dominant crash in the training window may stop the stress state from firing in ordinary selloffs.
- **[Fact]** With high persistence, q ≈ p_stress, so the gate lags. It may block the rebound after a crash.
- **[Pref]** The threshold and features were chosen knowing past episodes.

**Diagnostics.** Report each of these at every refit.

| Diagnostic | Measure | Failure rule |
|---|---|---|
| State occupancy | Days spent in each state in the training window | — |
| Separation | Mean difference in standardised log-RV between states | Below 1.0: unidentified |
| Effective stress episodes | Spells with p > 0.5 for at least 3 sessions, separated by at least 5 calm sessions | Fewer than 3: unidentified |
| Transition stability | Change in 1/(1 − T_ss) between refits | Flag changes above 50% |
| Seed sensitivity | Agreement of filtered classifications across seeds | Below 90%: flag |
| Refit effects | Gate flips on the first session after a refit versus other sessions | Ratio above 3: flag |
| Simple-rule comparison | Cohen's kappa against the P01 rule, plus a comparison at matched block rates (thresholds set without returns) | — |

If any failure rule triggers, use the simple rule for that month.

**Evaluating a latent-state forecast.** q is the chance that the next latent state is "stress". It is not a chance of loss.
- Pre-register observable outcomes:
  - Y1: next-session market log-RV above its trailing 126-day 80th percentile;
  - Y2: the market's 5-session drawdown at or below a fixed X%.
- Report AUC and the frequency of each outcome by q bucket.
- If probabilities are needed, fit a calibration from q to P(Y) on design data only, and compare Brier scores with the simple rule.
- Never describe q ≥ 0.60 as a 60% risk of loss.

### 3.4 Primary alpha and exposure tests

| Test | Construction | Type |
|---|---|---|
| Information (selection) | Shadow cohorts: equal-weight top 10 for F, B and N; open to open over 5 sessions; cost 2c; no gate, stops, halt or cash limits. Paired differences on non-overlapping cohort dates. | Diagnostic (frictionless) |
| Executable selection | Ledger F, B, N with identical risk rules, netted costs, no halt and a common mask | Executable |
| Exposure-matched | D^E_t = r_F,t − min(1, e_F,t−1/e_B,t−1)·r_B,t, using start-of-day exposures | Diagnostic (exposures known in advance) |
| Ex-ante beta | D^β_t = (r_F − b_F·r_m) − (r_B − b_B·r_m), with b = Σ w_{t−1}·β̃_{t−1} | Diagnostic; a long-or-flat strategy can't short the market |
| Gate placebo | Circular shifts of the gate sequence within each block, over all K−1 shifts; p = (1 + #placebos ≥ actual)/(1 + #placebos) | Executable schedules, read as a diagnostic |
| §11 regression intercept | Coefficients estimated after the fact | Diagnostic |

**Tests answer different claims.**

| Claim | Evidence | Note |
|---|---|---|
| Prediction | §10 IC and slopes | — |
| Information | F − mean(N) | — |
| Practical value | F − B | — |
| Protection | D^E, D^β, tail statistics | — |
| Gate value | Placebo percentile | — |

None of these requires beating buy-and-hold or plain momentum.

**Endogeneity [Fact].** The plain portfolio draws from the same universe and is ungated. It is acceptable as a style control only after gating and masking.

---

## 4. F3/F4 contingency decision procedure

All three examples use P01's definitions on one market path, in log %.
- The market is at its high at time a.
- The shock is three bars of −0.20, so m = −0.60. The F4 trigger fires on bar 2.
- The follow-up is +0.20, and two later bars of +0.20 complete the excursion, so log(M_c/M_a) = 0.
- Stocks respond with semibetas: β_d on down bars and β_u on up bars. This gives:
  - A = 0.60(β̂ − β_d)
  - B = 0.20(β_u − β̂)
  - L = 0.60(β_u − β_d)

**Example 1: identical rankings.** All stocks have β̂ = 1.

| Stock | β_d, β_u | h | L |
|---|---|---|---|
| X | 0.8, 1.2 | 0.20 | +0.24 |
| Z | 1.0, 1.0 | 0 | 0 |
| Y | 1.2, 0.8 | −0.267 | −0.24 |

Both rank X > Z > Y.

**Example 2: opposite rankings.**

| Stock | Setup | h | L | Ranks higher on |
|---|---|---|---|---|
| V | Symmetric β = 0.7, β̂ = 1.0 (overestimated) | 0.20 | 0.00 | F3 |
| W | β_d = 1.0, β_u = 1.3, β̂ = 1.15 | 0.15 | +0.18 | F4 |

Delayed selling produces the same reversal. On a path with a flat follow-up and a later 3-bar recovery:
- A symmetric stock lagging by 3 bars gets h = 0 and L = −0.60.
- A stock with β_d = 1.1, β_u = 0.9 gets h = −0.10 and L = −0.12.

**Example 3: genuinely distinct information.** P and R are identical on V-shaped days (h = 0, L = 0). They differ only on trend days, where the market keeps falling and F4 has no event.

| Stock | A | B | h |
|---|---|---|---|
| P | +0.12 | +0.03 | +0.20 |
| R | +0.12 | −0.30 | −0.30 |

Only F3 sees these days. Equally, only F4 sees slow-grind excursions that never trigger a 15-minute shock.

**[Fact] When they are redundant.** F3 and F4 rank identically when:
- (i) one stock trait θ, such as semibeta asymmetry, drives both;
- (ii) both are monotone in θ with the same sign;
- (iii) beta error, lags longer than the follow-up, and idiosyncratic noise are negligible.

**[Fact] Mechanical overlap.** On a shared day where completion c falls at or before the end of the follow-up and B ≤ 0:

h·|m| = L − (residual from a to the shock) − (residual from the follow-up end to c)

**What drives them apart.**

| Source | Factor affected | Effect |
|---|---|---|
| Beta error δ | F3 only | F4's loading is ≈ log(M_c/M_a) ≈ 0 |
| Lag longer than 30 minutes | F4 only | Penalises the lagging stock |
| Trend days | F3 only | No completed F4 event |
| Slow-grind excursions | F4 only | No F3 trigger |
| Recovery overshoot | F4 only | Scales the asymmetry up |
| Long excursion duration | F4 only | Adds noise ∝ √duration |

**Why Spearman above 0.5 proves nothing.**
- **[Fact]** Shared noise on overlapping days (9 shared bars out of 27) gives a per-event correlation of about √(9/27) ≈ 0.58 with zero information.
- Conversely, two unreliable factors can show a low correlation while measuring the same trait.

**Decision procedure.** Run it on design data only and freeze it before validation.

| Step | Test | Uses returns? |
|---|---|---|
| S0 Coverage | Is F4 valid (8 or more completed events) for at least 60 stocks on at least 80% of design dates? | No |
| S1 Overlap | Share of F4 events on days that also have an F3 event; build F4ⁿˢ from non-shared days | No |
| S2 Reliability | Odd/even event split-half reliabilities r3 and r4 (Spearman–Brown). Median date-level ρ = Spearman(F3, F4ⁿˢ). Disattenuated ρ* = ρ/√(r3·r4), capped at 1. | No |
| S3 Action | Coverage fails, or r4 < 0.2 → replace F4 with VCM. ρ* ≥ 0.8 → merge: F34 = mean(R3, R4), plus VCM as the fourth stock score. Otherwise keep P01. | No |
| S4 Evidence | Partial IC of F4 given F3; conditional slopes; four-way ablation; each with HAC intervals | Yes, but reported only, never used to choose |

**Guarding against data mining.**
- Choose using information that doesn't involve returns.
- Define only one alternative, written down now.
- Timestamp the decision in DECISIONS.md.
- Run validation once on the chosen system, and report the unchosen variant as exploratory.
- Allow the 126→252 extension only on coverage grounds, before any returns are viewed.

---

## 5. Replacement volume-based factor (contingency only)

**Name.** Volume-confirmed residual moves (VCM).

**Definition.**
- Traded value per bar: v_{i,d,k} = C_{i,d,k}·Vol_{i,d,k}. Traded value is unaffected by splits.
- Abnormal activity: ℓ_{i,d,k} = log v − median of log v at the same stock and slot over the previous 20 valid sessions (at least 15 required). Using the same slot removes intraday seasonality.
- Winsorise: ũ = clip(u, ±4·s_i/√75) and ℓ̃ = clip(ℓ, ±3).
- Window W: valid bars k = 2…75 over the last 60 sessions. Bar 1 is excluded because of the opening auction (C1 decision).
- **VCM = corr_W(ũ, ℓ̃).** Higher is preferred.
- Computation: keep per-day sums of n, Σũ, Σℓ̃, Σũℓ̃, Σũ² and Σℓ̃², then roll 60 sessions. The cost is linear in the number of bars.

**Required observations.** At least 54 valid sessions and at least 3,000 valid bars. Total history needed: 80 sessions.

**Economic intuition [Hyp].** Residual gains that arrive on unusually heavy trading, with declines on unusually light trading, mark moves on which many participants actually transacted. Moves on thin trading may be cheaper to reverse. OHLCV can't show who traded, who initiated, or the order flow.

**[Fact] Why it is distinct from the other inputs.**
- It is unaffected by the mean of u (momentum) or the scale of u (volatility).
- It uses no market co-movement beyond the residual adjustment (so it isn't downside beta).
- If (u, ℓ) is symmetric when u changes sign, VCM = 0 whatever the volume–volatility link.

**Numerical example.** Two stocks share u = (+0.30, +0.30, −0.20, −0.20), so they have the same momentum, the same realised variance and the same Σℓ.

| Stock | ℓ | VCM |
|---|---|---|
| G | (0.8, 0.6, −0.4, −0.6) | +0.986 |
| H | (−0.6, −0.4, 0.6, 0.8) | −0.986 |

Real values will be small.

**Failure modes.**
- Positive skew combined with the volume–|u| link mimics F2.
- One earnings bar can dominate the correlation.
- Index rebalances, block deals and expiry days add volume that carries no information.
- Vendor conventions for the auction bar.
- Bid–ask bounce.

**Falsification test.**
- The conditional slope beyond F1–F3, F2′ and the controls.
- A placebo that permutes ℓ across days within each stock and slot (20 permutations). VCM must beat the placebo distribution.
- Report corr(VCM, F2′).

**Simpler benchmark.** The 60-session correlation of daily residuals e with daily abnormal log traded value.

---

## 6. Independent numerical acceptance tests

These are plain-language specifications, not test files.

### P01 §14, derived independently

| ID | Input | Expected (earliest use) | Wrong result | Assertion |
|---|---|---|---|---|
| T1 | Reverse every bar after the cutoff | All scores, β, q and quantities up to the cutoff unchanged | Any change (smoothing, full-sample standardisation) | Outputs match bit for bit |
| T2 | r = 1.00, r_m = 0.60, a = 0, β = 1.5 | 0.10; stock B gives 0.50 (residual for day d usable at close d) | 0.40 (no beta adjustment) | \|e − 0.10\| < 1e−12 |
| T3 | Clean 75-bar day; J = 9, s = 2 | 70 windows; −4.5 under P01 (score usable at close t once 54 sessions are usable) | 75 or 76 windows (wraparound or gap included) | Window count = 70 |
| T4 | A = 0.70, B = −0.90, m = −1.00 | −0.20 (usable at the close of the event day) | +0.70 (A only), or counted before the follow-up completes | h = −0.20 |
| T5 | Market 100 → 99 → 99.8 | Incomplete: ln(0.998) = −0.200% < −0.05%. P01's trip gives +99.50 bp and −100.50 bp. | Completed the next day; ±100 bp from simple returns | Incomplete, and values in log bp |
| T6 | p = (0.25, 0.75); transitions into stress 0.10 and 0.85 | 0.6625 → block; unchanged when labels are swapped | 0.2875 from a mis-mapped swap | q = 0.6625 |
| T7 | 10 shares, 100 → 110, 20 bp per side | Costs 2.00 + 2.20 = 4.20; net 95.80 | 96.00 or 95.60 | net = 95.80 |
| T8 | Stop 95; first executable open 90 | Fill at 90; loss of 10 per share against 5 planned (2× overrun) | Fill at 95 | Fill = 90 |
| T9 | Omission arm, with the omitted score replaced by random values | No decisions change | Any change | Decision sets identical |
| T10 | Cash identity after T7 | ΔNAV = 100 − 4.20 = 95.80 | — | Identity holds to rounding |

### Additional edge cases

| ID | Input | Expected (earliest use) | Wrong result | Assertion |
|---|---|---|---|---|
| T11 | r_i = r_m + 0.20% every day; r_m alternates ±1% | Amended F1 = 12.00; P01 gives 0.00 (first usable at the close of session 186) | 0.00 | Amended F1 = 12.00 |
| T12 | Stocks P and Q from §3.1 | 6-bar J⁺ = 3.0 and 1.5; 12-bar J⁺ = 3.0 for both | Equal at 6 bars | Values as stated |
| T13 | Stocks E and G from Finding 5 | Both −3.25 under F2′ | −4.0 and −0.75 | F2′_E = F2′_G |
| T14 | 10,000 null events per stock; σ_bar = 0.10% and 0.30%; \|m\| = 0.50% | P01 medians ≈ −0.16 and −0.48; F3′ ≈ −0.093 for both | — | Under F3′, the two medians differ by less than 0.02 |
| T15 | (a) A = B = 0. (b) One zero-volume bar in the follow-up. (c) Stale shock bars with x = 0. | (a) h = 0, counted. (b) and (c) NaN; event count unchanged; no substitution by a later event. | (c) gives h = +1.0, or 0 via nansum | (b) and (c) are NaN |
| T16 | Shock in the 14:45–15:00 slot; shock in the 15:00–15:15 slot | First is valid (follow-up 15:00–15:30, usable at the close); second is never an event | Event recorded with a truncated follow-up | No event when the shock slot ends after 15:00 |
| T17 | Running high 100.50; prints of 100.10, 100.09, 100.44, 100.45 | 100.10: no trigger (−0.3988%). 100.09: trigger (−0.4088%). 100.44: not complete (−0.0597%). 100.45: complete (−0.0498%). | Decline measured from the previous bar → never triggers | Outcomes as stated |
| T18 | Refit where the last training p_stress = 0.95 and π = (0.5, 0.5) | q = 0.8125 → block | 0.475 → admit (started from π) | q = 0.8125 |
| T19 | Persistence 0.98; filtered p_stress(t−1) = 0.05; likelihood ratio of 100 on day t | q_{t−1} = 0.068 (admit), unchanged when day t is appended | 0.629 → block (smoothed) | q_{t−1} unchanged after appending |
| T20 | 100 shares at 1,000; stop 950; 1:1 bonus; next open 505 | 200 shares; stop 475; position value 101,000; no stop; g_adj = +0.995% | Stop filled at 505 (−49.5%); g = −69.3% | No stop; quantity = 200 |
| T21 | E = 1M; close 500; ATR 10; c = 0.002; V = 50M | L = 510; D = 20; n = min(226.86, 196.08, 490.2) = 196 | 200 (uses the close) or 226 (no notional cap) | n = 196 |
| T22 | Name held in two consecutive cohorts, 100 → 120 shares at 200 | Netted cost 8.00 | 88.00 under forced re-entry | Cost = 8.00 under the netted convention |
| T23 | Synthetic iid panel; random scores; 5-day outcomes from every date | Variance of the mean IC ≈ 5× the naive iid value | Naive standard error | HAC SE / Monte Carlo SD within [0.75, 1.25] |
| T24 | Placebo integrity: set F2–F4 to N's random scores | F and N make identical decisions | Any difference | Fills identical |

---

## 7. Decisions that genuinely depend on the C1 data audit

- **Bar labels.** Start-of-bar versus end-of-bar labels change x₁, the 15-minute slot alignment and the event windows.
- **Opening auction.** Whether the first bar contains auction volume decides whether VCM excludes bar 1.
- **Market proxy.** Whether a synchronised intraday index exists. If not, use the EW proxy with each stock removed (N9).
- **History length.** It decides the design, validation and final split. F1 needs 186 sessions of warm-up. The HMM needs at least 252 training sessions plus an evaluation period.
- **Survivorship.** Whether delisted or merged issuers are present, and whether prices are adjusted.
- **Corporate actions.** Whether a corporate-action record exists for the ledger.
- **Event coverage.** Zero-volume rates, F3 valid events per 126 sessions, how often the −0.20% floor binds, F4 completions per 126 sessions, and the number of coverage-cash dates.
- **Eligibility.** The count of stocks with complete scores (60 required), special sessions, limit-lock frequency, and resolution of 360ONE.

---

## 8. Recommended minimum defensible architecture

**Architecture**
- **Universe:** P01 §02, with the market as the EW proxy excluding each scored stock.
- **F1′:** as in M1, plus shrinkage (M2) if time allows.
- **F2′:** as in M3.
- **F3′:** as in M4.
- **F4:** P01's definition, or the §4 outcome: merged F34 plus VCM, or VCM alone.
- **F5:** the P01 simple rule first. The HMM becomes F5 only if the §3.3 identification checks pass on design data; returns are not used for that choice.
- **Sizing and costs:** ATR sizing (§08) with netted costs.
- **Tests:** shadow cohorts (F, B, N); the executable ledger with no halt and a common mask; the five omissions with Holm; the four-way F3/F4 test; the gate placebo. Report HAC and paired bootstrap results.

**Recommendation tiers**

| Tier | Items |
|---|---|
| P0 | M1, M3, M4, M5, M6; freeze the §4 procedure and the §5 definition now; choose the market proxy |
| P1 | M2; F3 mirror test; separate F2 tail slopes; HMM identification diagnostics; ex-ante beta and exposure diagnostics; circular-shift placebo; inference on cohort dates; zero-alpha synthetic run; split-half reliability |
| P2 | 12-bar F2 window; F4 normalised by duration; 15-minute Dimson beta; sector controls; HAR comparison; daily VCM benchmark; best-day deletion |
| REJECT | 100 random deletions per name and date; any bootstrap null for J; Gumbel or expected-maximum adjustment (it doesn't change ranks); more HMM states or Student-t emissions; Black–Litterman; multi-scale F2 |

---

## 9. What to remove under time pressure, in order

1. HAR.
2. The HMM, keeping the simple rule.
3. The four start-offset sensitivities.
4. The 5- and 40-lag HAC variants.
5. The F3 mirror test.
6. The 20-permutation VCM placebo, unless VCM is activated.
7. Shrinkage.

Never cut M1, M3, M4, the placebo arm N, netted costs, the common mask, or tests T11, T15 and T19.

---

*All numerical examples are constructed checks. No NSE data or performance result was used or produced. Codex's C1 work was not accessed.*
