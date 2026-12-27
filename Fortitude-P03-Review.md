# Fortitude P03 revision 1.1 — Independent five-factor review

**27 December 2026 · Codex 2 · Research design review for Jai Kaushik**

**Verdict — AMEND.** Retain the five factors, equal ranking weights and ATR sizing. Before releasing R2, define simultaneous event eligibility, settle the first-shock rule when observations are missing, and specify when the market gate must abstain. The next decision depends on how often the *same stocks* have enough history to support all four scores.

This review covers [P03 revision 1.1](Fortitude-P03-Five-Factor-Protocol.md) at [003f664](https://github.com/jaikaushik-prog/damroo-ai/commit/003f6646dfe679fc065e1a2dbae8243a86a5519d). It uses earlier written findings and mathematical checks. **R1B benchmark intersections are UNKNOWN.** The completed R1B handoff was unavailable for review. R2 remains a proposal requiring separate authorization.

## A. Factor decisions

| Input | Verdict | Decision |
|---|---|---|
| F1 · Market-adjusted momentum | **PASS** | Fit with an intercept, subtract only the market component and freeze each historical slope. Preserve 60/60 as the reference. |
| F2 · Jump concentration | **PASS** | Keep the positive-only maximum. Report the number of opportunities and the sensitivity to incomplete grids. |
| F3 · Persistent defence | **AMEND** | Make ambiguous earlier slots and missing follow-ups explicit. Use prior risk and retain the beta-error and staleness checks. |
| F4 · Recovery | **PASS** | Keep the first same-session excursion, including overshoot. Count incomplete and unobservable paths separately. |
| F5 · Market stability | **AMEND** | Preserve elapsed time during fitting and filtering. Define numerical rejection, fallback and missing-evidence rules. |

PASS means the proposed mathematics is suitable for a feasibility study. No factor has established predictive value.

## B. Five risks in order of severity

### 1. Critical — Missing sessions can control when the strategy takes risk

[C1C](outputs/C1C.md) measured provisional stock-input support on all 1,698 regular dates, including warm-up. Its combined screen includes prior grid and stock-history checks. Market alignment is a further requirement.

| Daily policy | C1C dates with at least 60 labels | Share | R1B intersection with market support |
|---|---:|---:|---|
| 60/60 reference | 578 / 1,698 | 34.04% | **UNKNOWN** |
| 58/60 sensitivity | 1,430 / 1,698 | 84.22% | **UNKNOWN** |
| 54/60 diagnostic | 1,481 / 1,698 | 87.22% | **UNKNOWN** |

**Illustrative timing check.** Suppose every stock lacks a close on one live date $d$, there is no replacement daily source, and history is otherwise complete. The gap breaks the daily pairs ending on $d$ and $d+1$. The first possible recovery dates are $d+2$ for 58/60 with today's pair required, $d+50$ for the 50-close breadth input, and $d+61$ for 60/60.

If missing breadth prevents new risk, the relaxed rule recovers **at most 11 earlier live dates** in this example, from $d+50$ through $d+60$. Rebalance timing and other screens can reduce that further. The 852 additional C1C dates cannot be interpreted as 852 additional trading opportunities.

### 2. Critical — Universe and benchmark construction affect every result

[C1B](outputs/C1B.md) retained 446 development labels without independently verified dated EQ keys. Identity, historical exits, corporate actions and consistent INR turnover remain unresolved. The provisional pool is unranked. Leave-one-out residuals remove direct self-inclusion from the stock's reference, but a large contributor can still influence the shared event time.

### 3. High — The event requirements may fail jointly

The [R1 study](Fortitude-R1.md) reported the following observation-window checks in chat. The [research log](AI_LOG.md) records the scope and cross-check. These are counts of possible starts with at least 60 complete stock paths and provisional market support.

| Window | Passing date–starts | Share |
|---|---:|---:|
| F3 · 45 minutes | 35,804 / 39,054 | 91.68% |
| F4 · 30 minutes | 106,749 / 118,860 | 89.81% |
| F4 · 60 minutes | 97,195 / 108,672 | 89.44% |
| F4 · 120 minutes | 78,228 / 88,296 | 88.60% |

These overlapping windows establish neither actual event frequency nor rolling participation. In a 100-name basket, two sets of 60 can share as few as $60+60-100=20$ names. The proposed R2 screen therefore counts their intersection.

### 4. High — Apparent defence can reflect exposure error or stale trading

A daily beta can misstate intraday shock sensitivity. C1B flagged 71,255 regular stock-days with at least six consecutive unchanged traded closes. Repeated traded prices warrant a separate check for stale observations. Compare F3 on identical events with immediate defence, downside beta, liquidity and unchanged-price diagnostics.

### 5. High — Portfolio mechanics can mimic a selection benefit

Turnover, cash, stops, missed fills and diverging drawdown halts can all move the paired result. Report changed-name outcomes, the noise portfolios, actual net orders, exposure and the comparison without the portfolio halt alongside the primary ledger.

## C. Mathematical findings and amendments

### F1 · Keep the estimated intercept out of the score

For live date $d$, let $H$ contain the valid aligned daily pairs in the preceding 126 live steps. Require at least 110 pairs and positive market variance. With $m$ denoting the stock-specific market reference, compute both means on exactly $H$.

$$
\hat\beta_{i,d-1} =
\frac{\sum_{s\in H}(m_s-\bar m_H)(r_{i,s}-\bar r_{i,H})}
{\sum_{s\in H}(m_s-\bar m_H)^2},
\qquad e_{i,d}=r_{i,d}-\hat\beta_{i,d-1}m_d.
$$

Under $r_i=a+\beta m$ with a nonconstant market, this retains $a$ each day. Subtracting the fitted intercept would erase the drift. Use each date's historical membership and slope throughout.

Let $D$ contain dates with valid $e_{i,d}$ in the fixed 60 live steps through $t$. Require $t\in D$ and at least $q$ observations. Compare $\sum_{d\in D} e_{i,d}$ with $\sum_{d\in D}r_{i,d}$ on the same dates. Never bridge gaps, extend the window or multiply by $60/|D|$. Keep the complete raw benchmark separately. Use $q=60$ as the reference, 58 as a predeclared sensitivity and 54 for availability reporting only.

### F2 · Measure the positive extreme on a fixed opportunity set

Use $u_{i,d,k}=x_{i,d,k}-\hat\beta_{i,d-1}x_{m(i),d,k}$. Search complete six-return runs within a session. Exclude the overnight gap. The first return uses the opening print. Later starts require the preceding traded close. A clean day has 70 windows, with at most 4,200 in 60 regular steps. Require 54 usable days, real endpoints and at least 72 valid positive-volume bars on each included day.

For eligible days $D$ and valid intervals $K_d$, retain

$$
J^+=\max\left(0,\max_{\text{valid runs }W}\sum_{k\in W}u_{i,d,k}\right),
\qquad s^2=\frac{1}{|D|}\sum_{d\in D}\sum_{k\in K_d}u_{i,d,k}^2,
\qquad F_2=-J^+/s.
$$

Require positive finite risk. A large negative burst can still increase the denominator. With $J^+=2$, moving $s$ from 1 to 2 improves the score from −2 to −1. Keep the positive-only numerator and the negative-tail, overnight, daily-maximum and complete-grid comparisons. The [A1B correction](AI_LOG.md) explains why signed trimming was rejected.

For a later diagnostic, scaling each day's sum of squares by $75/|K_d|$ assumes observed intervals represent the missing ones. Preserve the original scale for the primary test. Use $F_1-J^+$ as a deletion illustration only when the chosen block actually contributes to F1 on the same basis. A daily equal-weight reference can differ from compounding interval-by-interval equal weights.

### F3 · Fix eligibility before looking at the response

Use the 23 starts from 09:15 through 14:45 IST. For each slot use its valid three-bar common market moves over the preceding 126 regular dates, with at least 100 observations. Use linear interpolation at zero-based index $0.05(n-1)$ for the fifth percentile. The threshold is the smaller of that percentile and −0.0020.

1. If an earlier unobservable slot could have qualified, flag the first-shock search as ambiguous. Never use a later convenient trigger.
2. Once a common shock is established, require its six follow-up intervals. Missing market follow-up invalidates the window. A missing stock path invalidates that stock's participation. Neither allows a replacement event.
3. Freeze $s^-$ using the F2 scale through the preceding regular session. Require all nine returns and the starting boundary. Count a fully observed zero. Apply the full-day stock screen retrospectively.

For immediate and follow-up residuals $A,B$, retain $h=[A+\min(0,B)]/s^-$. Take the median of at least 12 valid event scores in 126 regular dates. Under zero conditional mean of $B$, the mean penalty from $\min(0,B)$ equals $-E|B|/2$ under the same conditioning. There is no universal null median.

With beta error $\delta=\hat\beta-\beta$, true residual responses $A^*,B^*$ and stock-specific market moves $M_A,M_B$,

$$
h=\frac{A^*-\delta M_A+\min(0,B^*-\delta M_B)}{s^-}.
$$

An overestimated beta can create apparent defence when $M_A<0$. Prior risk scaling cannot eliminate this effect. Use the immediate-only comparison on identical event paths. Mirror upward shocks help diagnose bias but do not guarantee cancellation.

### F4 · Follow only the first excursion and retain failures

Track the latest timestamp $a$ of the common running high. At the first decline of at least 40 log basis points, freeze the anchor and mark $b$. Use the first later same-session close $c$ with $\log(M_c/M_a)\ge -0.0005$. Preserve any overshoot.

$$
L_{i,e}=\log(P_{i,c}/P_{i,a})-\hat\beta_{i,d-1}\sum_{k=a+1}^{c}x_{m(i),d,k}.
$$

The common market sets the times. The stock-specific reference can finish away from its own high. Require a verifiable common search through completion and a continuous stock and reference path from the anchor. Take the median of at least eight valid completed excursions in 126 regular dates.

Separate no decline, completed recovery, verified non-recovery at close, interrupted search and completed market recovery with missing stock participation. A gap that obscures recovery leaves completion unknown. Never carry the search overnight.

Report shared dates, shared intervals, duration, age of the latest event and eligibility using only non-F3 days. Compare the full trip with the down leg. With neither factor, F3 only, F4 only and both, report the interaction $v_{34}-v_3-v_4+v_0$ on matched dates. It includes reranking and execution effects. Correlation alone cannot justify merging the factors.

### F5 · Preserve elapsed time and define failure behavior

Use complete regular reference grids for realized variance and one common cross-section of at least 60 members for dispersion and breadth. Each breadth constituent needs 50 consecutive closes. The simple rule blocks when variance exceeds the 80th percentile over the prior 126 regular dates and breadth is below 40%. Require 100 valid historical variance observations.

[C1B](outputs/C1B.md) found 744 dates with potential inputs, a longest uninterrupted run of 144 and 19 month starts with at least 252 potential observations in 504 live steps. Fit feasibility remains unverified.

- Standardize using training observations alone. Fit at month start on at most 504 previous live steps with at least 252 valid vectors. Preserve every missing step. Use seeds 11, 23 and 47.
- For the initial implementation, treat an incomplete vector as wholly missing. Set its emission likelihood to $(1,1)$. Include expected transitions across the gap in training and omit that day's emission statistics. This treats missingness as uninformative about the state, an assumption worth disclosing.
- Require convergence and a predeclared positive variance floor. Reject collapsing states. Identify stress by higher mean log variance. Apply the one-standard-deviation separation and three-spell criteria in P03 §7 on training history only. Missing days break observed runs.
- Refilter the training history under the selected parameters. Carry its final posterior forward and preserve earlier decisions. For observations $h$ live steps apart with missing emissions in between, use

$$
p_t=\frac{(p_{t-h}T^h)\odot b_t}{((p_{t-h}T^h)\odot b_t)\mathbf 1},
\qquad q_t=(p_tT)_{\mathrm{stress}}.
$$

The worked forecast $0.25(0.10)+0.75(0.85)=0.6625$ crosses the 0.60 threshold. It forecasts a latent state. For a regular-session target more than one live step away, align the horizon using $T^h$ or restrict that diagnostic to adjacent regular observations.

Use the simple rule for the month if the fit fails and inputs permit. If both policies lack support, abstain and record the reason. Missing current market evidence blocks new risk on all matched arms. Separate those dates from discretionary blocks. Report the fraction of decisions actually made by the HMM.

## D. Ranking, comparisons and attribution

Recompute average-tie percentile ranks inside the positive F1 shortlist. Use $\lceil0.30N\rceil$ before the positivity filter, a stable key at cutoffs and 0.5 for a singleton. F1 controls admission and receives one of the four ranking votes. Keep equal weights for the core test. Select up to ten names and leave failed slots in cash.

| Comparison | Question |
|---|---|
| F − B, primary | Does reranking the same F1 shortlist under the same gate help after costs? |
| F − M | Does the complete system improve on matched ordinary momentum? |
| B − MG and MG − M | What changes with market adjustment and with gating raw momentum? |
| F − U and F − R | What does the gate add, and does the HMM with fallback improve on the simple rule? |
| F − mean(N) | Can persistent noise reproduce the benefit of diluting F1? |
| M versus M-native | How much do the common mask and availability timing matter? |

Keep the native benchmark, passive basket and longer formation comparison separate. The longer measure $\log(C_{t-21}/C_{t-252})$ spans 231 return intervals. Recompute F on that longer-history mask only for the diagnostic.

Use the 20 fixed noise seeds 101–120. Generate independent persistent paths by stable stock key and placeholder factor. The innovation scale $\sqrt{1-0.98^2}$ preserves unit variance with unit-variance initialization. Advance the regular clock through temporary ineligibility. Compare actual rank persistence, F1 concentration and turnover. Twenty seeds provide a diagnostic, with limited precision for tail probabilities.

**Choice denominator.** Let $D$ be the summed gross outcomes of inserted names less those of displaced names, $K$ the number selected and $J$ the number replaced. Report $D/K$ per selected allocation, $D/10$ for ten slots with unused capital in cash, and $D/J$ per change when $J>0$. Retain zero spreads for unchanged selections, separate cash decisions when $K=0$, and flag missing required labels. With two switches worth one percentage point each and ten slots, the gross contribution is 20 bp.

**Portfolio units.** Use daily simple net ledger returns throughout attribution. Convert a log market series with $R_m=\exp(r_m)-1$. The primary regression is

$$
R_{F,t}-R_{B,t}=\alpha_\Delta+\beta_m R_{m,t}+\beta_p R_{MG,t}+\epsilon_t.
$$

The identity $F-M=(F-B)+(B-MG)+(MG-M)$ holds for daily arithmetic returns and their means. It does not decompose compound growth. In the whole-system regression, including M as a control while subtracting M on the left shifts its slope by one and leaves the intercept unchanged relative to regressing F on the same controls. Report the unadjusted paired mean, conditional intercept and wealth difference separately.

Keep the predeclared sequence of primary and whole-system tests, 20-live-step HAC inference with 5 and 40 as sensitivities, paired 20-step block resampling and Holm correction for each declared secondary family. Keep exchange-step distances intact. Overlapping labels do not imply a universal fivefold variance multiplier. Report any divergence caused by one halt, missing marks or cash. No claim of path information should rest on F beating B alone.

### Deferred extensions · Mathematical and leakage checks only

**Section 14, rolling ICIR — PASS.** With monthly cutoff $c$, the 504 formation slots run from $c-509$ through $c-6$ inclusive. Require the planned exit by $c$, actual availability by that cutoff and an allowed block. Use original shortlists and the same eligible labels and dates for all four correlations. Require 10 labelled names and 80% of the shortlist, then 126 usable daily vectors. Do not rebuild the selection from future label coverage.

For positive clipped ICIRs $a_j$, the weights $0.125+0.5a_j/\sum_\ell a_\ell$ sum to one and range from 12.5% to 62.5%. The worked weights are 27.5%, 22.5%, 32.5% and 17.5%. Apply the dispersion guard and equal-weight fallback before division. Treat ICIR as a consistency measure with overlapping observations.

**Section 15, HAR-RV — PASS with clarifications.** The planned holding-period target is

$$
Y_t=\frac15\left(\sum_{h=1}^{5}RV_{t+h}+\sum_{h=2}^{6}g_{t+h}^2\right).
$$

This includes five held intraday sessions and five held gaps. It excludes the pre-entry gap and post-exit intraday movements. Reconcile the close used in the overnight gap with the final intraday boundary. The $c-6$ training cutoff is conservative for the intraday-only component. Use the common forecast cutoff to decide cohort-wide ATR fallback. A missing future target affects loss evaluation only.

The conversion $\sqrt{5f_t}$ and paired QLIKE differences using $\log f_t+Y_t/f_t$ for positive forecasts are valid, including a zero realized target. At identical equity and limits, inverse-volatility sizing can reduce the ATR quantity ceiling but cannot raise it. Compare actual exposure. Keep both extensions deferred until the fixed core tests are complete, reconciled and archived. Restore equal-weight ranking for the separate sizing experiment.

## E. Efficient implementation plan for a later release

Process each development session once in chronological order. The routed development total in C1B is 47,913,984 rows. No timing benchmark was run for this plan.

| Step | Computation and state to retain |
|---|---|
| Clock and market | Use guarded inputs and separate live and regular clocks. Freeze prior membership. Maintain sums of simple returns and valid counts per interval. Remove the tested member's contribution when present and recompute the rounded-up 90% requirement on the remaining membership. Keep the common event clock. |
| F1 | Use rolling paired counts, sums, products and squares for the 126-step regression. Store frozen contributions in a 60-step buffer with validity bits. |
| F2 | Use 75-bit masks plus intraday prefix sums of residuals and invalid counts. Retain the daily maximum, valid-window count and sum of squares. A monotonic deque maintains the 60-step maximum in amortized constant time per day. |
| F3 | Keep 23 market histories with 126 scheduled slots each. Snapshot the prior risk scale. Determine one common event time and check each stock's path against it. |
| F4 | Scan the common path once, maintaining the latest high, trigger and first recovery. Check stock boundaries with masks. Expire F3 and F4 observations by regular date, including missing dates. |
| F5 | Build one market feature vector per live step. Use the simple rule first. Restrict later HMM estimation to monthly training windows and retain filtered decisions and fallback reasons. |
| Comparisons | Reuse an immutable stock-date table across matched arms. Keep separate ledgers and log exclusions, fill failures, net quantities and risk overrides. |

The intraday work scales linearly with observed bars for fixed lookbacks. Small dated event buffers suffice for the medians. There is no need to reread the entire history per rebalance.

## F. Proposed R2 assignment — development event feasibility

**Release required.** Limit the study to 2 February 2015 through 31 December 2021 IST. Keep 2022 onward sealed. Seek explicit permission for past market movements, event detection and the inputs necessary to establish historical eligibility. Exclude forward labels, stock ranking, strategy simulation, HMM fitting, optimization and performance comparisons.

### Minimum inputs

- The approved development calendar, validity masks, identity resets and dated prior membership.
- A synchronized common market open, five-minute path and compatible daily observations. With an internal reference, constructing this path requires authorized historical member returns.
- Stock and leave-one-out validity masks for all event boundaries, including the preceding close or first open.
- Dated flags for sufficient aligned history, positive market variance and positive finite pre-event residual risk. Without those flags or permission to establish them, report only conditional upper bounds. Presence masks alone cannot verify those numerical conditions.

### Deliverables and decision rule

1. **Resolve the outstanding R1B intersections.** For 60/60, 58/60 and diagnostic 54/60, report stock-only support, aligned daily market support, intraday reference support, breadth and variance availability, and the successive intersections. Retain the 18 missing dates. Report monthly and scheduled rebalance counts.
2. **Count market events.** For F3 report valid slot histories, threshold availability, first shocks, ambiguous searches and incomplete follow-ups. For F4 report declines, recovered trips, verified non-recoveries, interruptions, duration and overlap with F3. Keep event times common to all stocks.
3. **Measure rolling participation.** On each date, in the frozen prior basket $U_t$, count names with at least 12 valid F3 events and at least eight valid F4 completions over 126 regular dates. Define the sets $A_{3,t}$ and $A_{4,t}$ separately. Report each count, the common count, four-score input support and the further intersection with observable gate inputs.
4. **Freeze the denominator.** Determine structural warm-up from scheduled history requirements before counting successes. Include every subsequent scheduled regular date, even if a reference, basket or path fails. Report the fixed five-live-session rebalance schedule separately. Never move the start to the first successful date.

**Proposed amendment to P03 §6.** For the event screen, require at least 60 of the same prior-basket names to satisfy both event requirements on at least 80% of post-warm-up scheduled regular dates $T$.

$$
\frac{\sum_{t\in T}\mathbf{1}\{\lvert A_{3,t}\cap A_{4,t}\rvert\ge60\}}{\lvert T\rvert}\ge0.80.
$$

Report the intersection of inputs needed for all four scores and the additional intersection with gate availability separately. Do not calculate stock scores. If event coverage fails, retain the original result and allow only the predeclared 252-regular-date event lookback sensitivity before any forward labels. Keep the minimum counts, shock percentile history and thresholds fixed. If still sparse, report infeasibility and return the decision to Jai.

### Evidence boundary

| Possible with an explicitly authorized provisional internal reference | Needs verified external information |
|---|---|
| Conditional event frequency, overlap, path continuity and simultaneous participation | Historical EQ identities, membership, exits and relistings |
| Leave-one-out coverage, daily history and conditional risk support | Comparable INR turnover, action terms and historical adjustment conventions |
| Market-feature availability and reasons for abstention | Independent synchronized index and daily reference for an external benchmark claim |
| Missing-session sensitivity on the existing clock | Compatible source records to restore missing dates and evidence of executable opening prices |

### Review record

The review used [P01](Fortitude-P01.md), [P02](Fortitude-P02.md), [R1](Fortitude-R1.md), the [C1B](outputs/C1B.md) and [C1C](outputs/C1C.md) summaries, [Claude's A1B review](review_tests/A1B-review-P01.md) and the [subsequent corrections](AI_LOG.md). The examples are analytical checks. The historical counts are prior aggregate findings. No market data was opened for this review, no events were detected, no model or strategy was run, and R2 was not started.
