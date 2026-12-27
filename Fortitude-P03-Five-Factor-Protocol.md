# Fortitude · Five factors and the test for incremental alpha

**P03 revision 1.1 | Research protocol for Jai Kaushik | 27 December 2026 | NSE cash equities | Long or cash**

This is a proposed specification ready for a decision before examining returns. It records no empirical trading result, grants no access to data and makes no change to the repository. The worked examples are synthetic. The historical numbers below are public observations about coverage.

**Revision 1.1 · Order of work.** First complete and archive the fixed five-factor development tests in sections 1–13. Only then consider the two independent experiments below. Both are planned before validation. They do not change the five decision inputs, the primary comparison or any current data restriction.

| Stage | What changes | What stays fixed |
|---|---|---|
| Core | Compare the five inputs with conventional momentum and the predeclared controls. | Four equal ranking weights, F5 admission and ATR sizing for F. |
| Section 14 · Rolling ICIR | Compare equal, group-balanced and adaptive factor weights. | F1 shortlist, F5 and ATR sizing. |
| Section 15 · HAR-RV | Compare volatility forecasts and position sizes. | Original equal-weight ranks, candidate order, F5 and all hard risk limits. |

The 504-slot windows, 126-row minima and fallback rules in the extensions are proposed research choices. Verify support on development and record any amendment before viewing comparative returns. Neither extension is required for the initial event-feasibility review.

## 1. What a judge should be able to verify

Two stocks finish with similar momentum. One rose in a single burst and gave up its relative strength after a market shock. The other gained gradually and held up when the market fell and recovered. Do the differences help pick the next five sessions' winners after turnover, missed fills and costs?

There are three distinct claims.

| Claim | Decisive comparison | What could defeat it |
|---|---|---|
| The entire system improves on an ordinary strategy | Full portfolio versus ungated raw 60-session momentum | No reliable net advantage, or an advantage explained by market and momentum exposure |
| Five-minute price paths improve stock selection | Full portfolio versus F1 alone with the same shortlist and F5, plus a randomized ranking check | Random reordering works equally well, or the apparent gain comes from cash, stops or one halt |
| The market gate protects capital or times entries | Same ranked portfolio with HMM, simple rule and no gate | Lower risk is reproduced by holding more cash, or high stress also blocks the best rebounds |

Keep the pre-existing **primary test** of the path hypothesis, full portfolio minus gated F1. Also report full minus ordinary momentum even if the primary result is unattractive. Do not select the headline after opening the outcome tables.

### Decisions relative to the earlier drafts

| Item | Choice in this protocol |
|---|---|
| F1 | Fit with an intercept. Subtract the beta term only. Retain steady stock-specific drift. |
| F2 | Penalise the largest positive market-adjusted half hour relative to typical intraday risk. Report overnight dependence separately. A large negative burst earns no extra credit by construction of the numerator. |
| F3 | Divide the weaker of two cumulative responses by risk known before the event. Use shock size to define events. |
| F4 | Keep the full completed market excursion. Test its incremental value over F3 and its own down leg. |
| F5 | One market-wide entry decision. Compare a filtered two-state HMM with a simple variance and breadth rule. |
| Ranking | Recompute all four percentile ranks inside the F1 shortlist. This amends the whole-universe rank combination in P01. |
| Portfolio | Net repeated holdings. Charge traded quantity only. Forced risk exits take precedence. Show both assumptions about same-open sale proceeds. |
| Models | Keep ATR sizing and equal factor weights for the main experiments. Test ICIR and HAR-RV separately after core development, as specified in sections 14 and 15. Black–Litterman remains outside this protocol. |

## 2. Data and timing contract

**Separation.** The current evidence covers data access and observations. Later data access needs a separate owner release. The calendar is IST.

| Period | Intended use | Boundary |
|---|---|---|
| 2 Feb 2015 – 31 Dec 2021 | Development, including trailing warm-up | First count market events and factor availability without forward labels. Outcome work is a separate stage. |
| 1 Jan 2022 – 31 Dec 2023 | Validation | Keep sealed until rules, variants, costs, seeds and release are recorded. |
| 1 Jan 2024 – 26 Aug 2025 | Reserved evaluation | C1 already inspected aggregate quality and two action windows. Performance is reportedly unseen. Describe this precisely. |
| Fresh extension, if sourced | Strict unseen evaluation | Require documented provenance and no prior inspection of outcomes. Do not claim a fresh period is available. |

Carry permissible past feature history across a boundary. Start each portfolio block in cash. An evaluation block may use the previous session's signal for its first open. Assign observations by their entry block. Discard any earlier training label or cohort whose scheduled exit crosses the boundary. Preserve unresolved holdings explicitly. Freeze the final code, source versions, manifest, seeds and command before a single final run.

**Daily clock.** Count all confirmed live exchange sessions for orders, gaps, returns, carrying positions, exits and HMM transitions. On a regular session, use 75 five-minute bars labelled by start time from 09:15 to 15:25. The final bar becomes usable at 15:30. Count standard regular sessions for the intraday statistics. A missing scheduled date still occupies its place. Special or interrupted sessions cannot silently become full regular sessions.

Let $P_{i,d,0}=O_{i,d}$, the verified regular open, and $P_{i,d,k}$ the close of bar $k$. Use prices on a consistent corporate-action basis. Define

$$
x_{i,d,k}=\log(P_{i,d,k}/P_{i,d,k-1}),\qquad
g_{i,d}=\log(O_{i,d}/C_{i,d-1}),\qquad
r_{i,d}=\log(C_{i,d}/C_{i,d-1}).
$$

On a complete, common price basis, $r=g+\sum x$. Use this as a reconciliation check. A verified daily close and a final five-minute close may differ. Label the series and do not expect an exact identity when conventions differ. Use a valid adjacent daily pair for daily returns. Never convert a gap in observations into a five-minute move.

**Stock eligibility.** Reconstruct dated EQ identities and the top 100 by median INR traded value over the 60 prior regular sessions through $t-1$, with at least 54 valid days. Prefer verified exchange turnover. The fallback sum of bar close times share volume requires consistent historical units and a complete valid grid. Use a stable identifier to break ties. Freeze membership before session $t$. Never backfill today's failures with names chosen after observing $t$.

- For an ordinary intraday day require real endpoints and at least 72 valid positive-volume bars. Each return needs its own valid boundaries. Reject a six-bar window if any required return is missing. An unchanged traded price can earn a true zero.
- For stock paths require aligned, positive and consistent prices with positive trading volume. Do not fill missing price paths. Use the end-of-day eligibility screen only after that day is complete. At an opening instant the completed bar's fields are unavailable.
- Use effective-dated split and bonus adjustments for signals. Handle raw prices, quantities, entitlements and distributions consistently in the ledger. Separate unverifiable identities and units. Do not claim an investable NSE-wide panel from a surviving set of files.
- Keep the candidate set, common mask, reason for each failure and date denominators. If fewer than 60 names have all four stock scores, no new risk. Retain the date and existing obligations. Run a separate ordinary strategy that does not need the path mask to expose hidden market timing from availability.

**Market reference.** Prefer a synchronized Nifty 500 price series with compatible daily data and at least 98% complete regular grids after common inception on development. This is a proposed coverage rule. If unavailable, freeze an internal equal-weight reference using the previous-close basket of 60–100 eligible names. Require at least 90% of that fixed basket rounded up at each observation. The common interval return is

$$
x_{m,d,k}=\log\left(1+\frac{1}{n_{d,k}}\sum_{j\in V_{d,k}}(\exp x_{j,d,k}-1)\right).
$$

$V$ contains the valid members at the interval, without filtering on the rest of the day. Compound these returns to form the shared market path. Use a compatible close-to-close construction for daily returns. All names share the same market event times. For a stock's own beta and residuals exclude that name from an internal basket and recalculate the 90% threshold. Denote that reference by $m(i)$. For an external index use the index directly and disclose self-inclusion. Do not splice references by date. A missing common interval makes the affected event unavailable.

**The 18-date issue.** C1C reports that at least 60 provisional labels met input screens on 578 of 1,698 regular dates using 60/60 daily inputs, 1,430 using 58/60, and 1,481 using 54/60. These counts include warm-up. No verified market alignment, event count, return or forecast follows from them.

- Keep 60/60 as the reference and prefer recovering the missing dates. Without reliable recovery, predeclare a separate 58/60 development sensitivity. On the fixed last 60 live dates require today's pair, at least 58 valid adjacent pairs, and the same valid dates for the raw and beta-adjusted sums for that name. Report the actual count. Sum observed contributions only. Never bridge the missing date, extrapolate the sum to 60 or reach further back.
- Keep the complete 60-day raw benchmark separately. Label the relaxed pair as observed-day momentum, and show results on the strict intersection. Never choose between these rules from returns. A looser formation rule does not resolve a missing held mark, stop path or execution.

## 3. F1 · Market-adjusted momentum

**Question.** How much of a stock's recent strength remains after accounting for its market exposure?

For each live date $d$, take the previous 126 live sessions ending at $d-1$. Fit the daily regression $r_{i,s}=a+\beta r_{m(i),s}+\epsilon_s$ on at least 110 aligned observations with positive market variance. Use the fitted slope

$$
\hat\beta_{i,d-1}=
\frac{\sum_s(r_{m(i),s}-\bar r_{m(i)})(r_{i,s}-\bar r_i)}
{\sum_s(r_{m(i),s}-\bar r_{m(i)})^2}.
$$

Freeze this slope before observing day $d$. For each of the 60 days ending at $t$, use its own historical slope.

$$
e_{i,d}=r_{i,d}-\hat\beta_{i,d-1}r_{m(i),d},\quad
F_{1,i,t}=\sum_{d=t-59}^{t}e_{i,d},\quad
M_{60,i,t}=\sum_{d=t-59}^{t}r_{i,d}.
$$

**Why omit the intercept in the score?** If the true process is $r_i=a+\beta r_m$ with stable $a$, subtracting the fitted intercept as well would remove the persistent effect we want to measure. At 10 log bp of daily stock-specific drift, the intended contribution is 600 log bp over 60 sessions. A rolling forecast error including the intercept would be near zero in that exact case. The score is a market-adjusted strength measure and can still carry industry exposure.

**Illustration.** If the market gains 0.60 log percent, A gains 1.00 with beta 1.5, and B gains 0.80 with beta 0.5, their contributions are +0.10 and +0.50 log percentage points. Raw strength chooses A. F1 prefers B.

**Evidence.** Compare F1 alone with raw momentum under the same gate. Replace both the F1 screen and its ranking input with raw momentum in the full model. Within raw-momentum groups control for beta, volatility, turnover and historical sector if verified. A beta reduction by itself supports an exposure claim only.

## 4. F2 · Dependence on the strongest half hour

**Question.** Among similar winners, are gains concentrated in one unusually strong intraday interval less persistent?

Freeze the same prior beta within each day. Subtract market exposure bar by bar.

$$
u_{i,d,k}=x_{i,d,k}-\hat\beta_{i,d-1}x_{m(i),d,k},\qquad
J^+_{i,t}=\max\left(0,\max_{d,k}\sum_{h=0}^{5}u_{i,d,k-h}\right).
$$

Search all complete six-return windows inside the last 60 regular sessions. A perfect 75-bar day has 70 starts, or up to 4,200 candidates. Overnight gaps are excluded. Require at least 54 usable days with a complete candidate. Let $D$ be those days and $K_d$ their valid individual intraday returns.

$$
s_{i,t}=\sqrt{\frac{1}{|D|}\sum_{d\in D}\sum_{k\in K_d}u_{i,d,k}^2},\qquad
F_{2,i,t}=-\frac{J^+_{i,t}}{s_{i,t}}.
$$

Zero or unavailable risk makes the score unavailable. Record candidate counts and valid-interval counts. Partial records can suppress both risk and extremes. Repeat the diagnostic on complete grids. The descriptive residual strength after deleting one window is $F_1-J^+$ when both use the same sessions and beta conventions and the selected window contributes to F1. Where the clocks differ, recompute the illustration on aligned sessions or omit it. Rank on $-J^+/s$ to avoid adding the momentum level twice.

**Illustration.** A and B have +12 log percentage points of market-adjusted strength and 2 points of daily intraday risk. If their best windows contribute 2 and 9 points, F2 is −1 and −4.5. Removing the best window leaves +10 and +3. A ranks higher. A concentrated move might instead be durable new information.

**Evidence.** Compare against the largest positive daily market-adjusted return scaled by the same risk. Control for the largest adjusted overnight gap, volatility, the largest negative intraday window and valid window count. Check high and low F2 within matched F1 ranks. A signed trim $-(J^+-J^-)/s$ rewards a large negative burst in the numerator. Exclude it from the main score. If daily concentration performs just as well, the five-minute feature has no demonstrated advantage here.

## 5. F3 · Persistent defence during shocks

**Question.** Does apparent strength when the market falls survive the next 30 minutes?

Use one shared market event clock. On a regular day the 23 eligible 15-minute slots start at 09:15, 09:30, …, 14:45. Define $m_{d,j}$ as the three-bar common log return for slot $j$. For each slot use only that same slot in the 126 prior regular dates, at least 100 valid observations, and a linear empirical fifth percentile. Take the day's first eligible shock satisfying

$$
m_{d,j}\leq\min\{-0.0020,\ Q_{0.05}(m_{d-126:d-1,j})\}.
$$

Require an observable search for the first qualifying slot. Flag ambiguous earlier intervals rather than selecting a convenient later shock. The initial price is the opening print at 09:15 or the valid close immediately preceding a later start. The next six bars must finish on the same day. No later event substitutes for a stock with a missing path.

For the nine valid contiguous bars form the immediate response $A$ and the incremental follow-up $B$. The scale $s_{i,e^-}$ uses the F2 risk rule on regular sessions ending before the event day.

$$
A_{i,e}=\sum_{\mathrm{shock}}u_{i,k},\qquad B_{i,e}=\sum_{\mathrm{next\ 30m}}u_{i,k}.
$$

$$
h_{i,e}=\frac{\min(A_{i,e},A_{i,e}+B_{i,e})}{s_{i,e^-}}
=\frac{A_{i,e}+\min(0,B_{i,e})}{s_{i,e^-}},\qquad
F_{3,i,t}=\operatorname{median}_{e\in E_{126,t}}h_{i,e}.
$$

Require 12 valid completed events in the last 126 regular dates. A traded response of exactly zero counts. A missing event does not. This measures the weaker of two checkpoints. It says nothing about the exact low between them.

**Illustration.** Beta is 1, market shock −1.00%, both stocks −0.30%, so $A=+0.70\%$. Follow-ups of +0.10% and −0.90% in residual terms give retained responses +0.70% and −0.20%. With 2% prior risk the event scores are +0.35 and −0.10. Immediate defence cannot distinguish these two stocks.

**The bias to test.** Even if $B$ has zero mean, $\min(0,B)=(B-|B|)/2$ has mean $-E|B|/2$. High-volatility names suffer a larger mechanical penalty. Prior risk scaling reduces the scale difference. It cannot remove beta error, changing volatility or stale trading.

**Evidence.** Replace the numerator by $A$ on exactly the same events. Compare with low beta and with downside beta, the OLS slope with an intercept on negative-market days in the prior 126 sessions, requiring 30 such days for this diagnostic. Check the most liquid half, unchanged traded bars and mirror upward shocks. Compare future returns and future adverse excursions separately. If only adverse excursions improve, label the benefit protection.

## 6. F4 · Strength after a market round trip

**Question.** If the market returns close to its earlier level, which stocks retain a gain?

Use the common market open and completed five-minute closes. Track the running high and its latest timestamp $a$. Freeze that anchor at the first qualifying decline $b$. Find the first later same-session close $c$ satisfying the recovery condition.

$$
\log(M_b/M_a)\leq-0.0040,\qquad
c=\min\{k>b:\log(M_k/M_a)\geq-0.0005\}.
$$

Thus the trigger is 40 log bp down and recovery is within 5 log bp of the frozen high or better. The trigger is observable before any later trough. Use at most the first excursion of the day. An interruption that invalidates the running high makes the search unavailable. A verified decline that never recovers is incomplete. Keep those classifications separate. Never finish a trip tomorrow.

For a stock with a complete traded path and a valid reference throughout, compute

$$
L_{i,e}=\sum_{k=a+1}^{c}u_{i,d,k}=
\log(P_{i,c}/P_{i,a})-\hat\beta_{i,d-1}\sum_{k=a+1}^{c}x_{m(i),d,k},
\qquad F_{4,i,t}=\operatorname{median}_{e\in C_{126,t}}L_{i,e}.
$$

Require eight completed and observed excursions in the last 126 regular dates. The common market sets the clock. The stock-specific market path in the subtraction may end away from the original high. Retain all overshoot. Store the two legs $a\to b$ and $b\to c$ separately.

**Illustration.** With a common external reference, market 100 → 99 → 100, both stocks 100 → 99.3, then A reaches 101 and B reaches 99. The market contribution is zero. A contributes approximately +99.50 log bp, B −100.50. Both had the same initial decline.

**Evidence.** Compare the whole trip with its first leg. Compare recovery conditional on F3. Repeat with F4 events on non-F3 days only and report how many names still qualify. Show market triggers, completions, incomplete trips, reference failures, median duration and age of the latest valid observation. On dates without a recovery the omission is economically meaningful. Do not assign zero. Do not infer anything about all selloffs from recovered events alone.

### Why these are two separate hypotheses

A quick selloff followed by a continuing decline can count for F3 while F4 remains incomplete. A slow decline followed by recovery might qualify for F4 without ever crossing the F3 threshold. Both can occur on one date. Measure their overlap. A correlation alone cannot establish redundancy.

With F1, F2 and F5 held fixed, let $v_0,v_3,v_4,v_{34}$ be mean net daily returns with neither, only F3, only F4 and both. Report $v_{34}-v_3$, $v_{34}-v_4$ and $v_{34}-v_3-v_4+v_0$. These are portfolio contrasts, including any interaction from reranking and execution.

**Development feasibility rule.** Count F3 and F4 support after a full common warm-up and keep subsequent data failures in the denominator. Report it on all scheduled regular dates and separately on rebalance dates. Use 80% of post-warm-up scheduled regular dates with at least 60 names meeting each event requirement in the prior basket as a proposed development screen. Report the four-score intersection separately. If event support alone fails, a single 252-regular-session event lookback sensitivity is allowable before any forward labels. Keep thresholds and minimum counts fixed. If still sparse, flag the design as infeasible. A replacement needs its own version and rationale. Do not silently relax the threshold or add a sixth input.

## 7. F5 · Market stability and the decision to enter

**Question.** Should the next group of positions be admitted? A single number shared by every stock cannot change their order.

Build one daily vector on the independent or internal common reference and the prior-close stock universe.

$$
RV_t^m=\sum_{k=1}^{75}x_{m,t,k}^2,\quad
B_t=\frac{1}{n_t}\sum_i {\bf1}\{C_{i,t}>\operatorname{SMA}_{50,i,t}\},\quad
X_t=(\log\max(RV_t^m,10^{-12}),\operatorname{sd}_i(r_{i,t}),B_t).
$$

Use a complete regular reference grid for RV. Use sample standard deviation and the same valid cross-section for dispersion and breadth. Require 50 valid consecutive closes including today for each moving average, at least 60 constituents with both features, and report the fraction of the fixed membership used. Do not infer zero variance on incomplete days.

**Transparent comparator.** Block a new group when $RV_t^m$ exceeds the 80th percentile of prior 126 regular-session RV and $B_t<0.40$. Require 100 valid prior RV observations. Record unavailable features separately from a discretionary risk block.

**HMM.** With calm and stressed latent states $Z_t$, let $T_{ab}=\Pr(Z_t=b\mid Z_{t-1}=a)$, and model standardized observations as $X_t\mid Z_t=j\sim N(\mu_j,\operatorname{diag}(\sigma_j^2))$. For each month's first live session, fit on at most the previous 504 live steps with at least 252 valid observations, standardized from that training window alone. Use fixed seeds 11, 23 and 47. Choose the converged nondegenerate fit with highest training likelihood. Label the state with greater mean log RV as stress.

Refilter the historical training window under the new fit to obtain the last filtered probability. Start the new month from that posterior. Never revise past decisions. Let $b_t$ be the vector of emission densities evaluated at the current standardized observation. With row vector $p$,

$$
\tilde p_t=(p_{t-1}T)\odot b_t,\qquad
p_t=\tilde p_t/(\tilde p_t{\bf1}),\qquad
q_t=(p_tT)_{\rm stress}.
$$

Block new exposure when $q_t\geq0.60$. Existing obligations retain their exit rules. For $p_t=(0.25,0.75)$ and next-stress transition probabilities $(0.10,0.85)$, the forecast is $0.25(0.10)+0.75(0.85)=0.6625$. This estimates a latent state probability. It does not estimate a 66.25% chance of losing money.

**Gaps matter in this sample.** C1B's provisional input count gave a maximum uninterrupted run of 144 and 19 trailing 504-step windows at month starts with at least 252 potentially valid observations. These counts do not validate a fit. Preserve missing live steps in training and filtering. For an entirely missing emission, use likelihood vector $(1,1)$, propagating $p$ by $T$ once per step. Apply the same marginalization in the training likelihood, with no emission-statistic contribution from a missing day. For observations $h$ live steps apart, the transition is $T^h$, including $h-1$ missing steps. Never concatenate observations across a hole as adjacent sessions. If the implementation cannot handle this, designate the simple gate for that period and disclose the limitation. Missing current market evidence blocks new risk across all matched arms.

**Model identification.** Require convergence, finite variances, separation of state mean log RV by at least one training standard deviation and at least three stress spells of three observed consecutive days with filtered stress mass above 0.5, separated by at least five observed calm days. Otherwise use the simple rule for the month when available. These are proposed stability criteria, not established statistical constants. Log each month's occupancy, separation, transitions, seed disagreements, fallback and blocked cohorts. Report the share of decisions actually made by the HMM.

**Evidence.** Compare the identical stock strategy with HMM plus fallback, the simple rule and no discretionary gate. Check next-session RV, actual five-session outcomes for blocked hypothetical baskets and days lost to missed rebounds. Rank $q$ against the observable event of next regular session RV exceeding the historical threshold fixed at $t$, using only complete adjacent observations. Show event frequencies by $q$ bands below 0.30, 0.30–0.60 and at least 0.60. Compare blocked and admitted groups on common support. For an exposure diagnostic, multiply the ungated series by the ratio of average invested exposure in the gated and ungated runs, capped at one, keeping the remainder in cash. This ex-post comparison cannot determine live positions. Also test circular shifts of the discretionary block sequence at eligible cohort dates. Shifts are a retrospective placebo. They do not produce a live signal. If the simple rule matches the HMM, report that. Never report cross-sectional IC for F5.

## 8. From four stock scores to decisions

1. At the completed close, intersect the four valid stock scores with today's eligible prior basket. With fewer than 60 stocks, suspend new entries. Keep the common mask for all matched comparisons, including omissions.
2. On eligible dates, sort descending F1, breaking exact ties by stable security key. Take the first $\lceil0.30N_t\rceil$ names, retaining only strictly positive F1. No positive candidate means no entry. If the shortlist has one name, assign its rank 0.5 for each factor. If there are fewer than ten, take at most those available.
3. Recompute ascending percentile ranks **within the shortlist** for each of the four factors, using average ties. For $n>1$ let $R_{j,i,t}=(\operatorname{rank}(F_{j,i,t})-1)/(n-1)$. Choose by

$$
S_{i,t}=\tfrac14(R_{1,i,t}+R_{2,i,t}+R_{3,i,t}+R_{4,i,t}).
$$

4. Rank by descending $S$, then stable security key. F5 admits or blocks up to the first ten. Leave failed slots in cash. The five-input decision is distinct from sizing, execution and emergency overrides. Log BUY, HOLD, SELL and STAY OUT reasons with a trace from dated inputs to final orders.

**Why rerank?** Using full-panel ranks inside the top 30% restricts F1 to about 0.7–1.0 while the others can span 0–1. Equal coefficients then give F1 little variation. Local reranking restores a comparable range. F1 still determines the shortlist and gets one of the four votes. Correlated inputs can still dominate jointly, hence the four-way test. For diagnostics over the full panel, use ranks over the full panel and label them separately.

### Execution and sizing held constant for the core comparisons

| Setting | Rule for the simulation |
|---|---|
| Calendar | One signal every fifth exchange session for the next open. Signal at close $t$, earliest entry open $t+1$, scheduled exit open $t+6$. A missing day is never skipped. |
| Capital | ₹10,00,000 initial equity per block. Long or flat. Cash earns zero. Ten slots, no leverage. Target 1% net per full calendar month, tracked separately from evidence of alpha. |
| Limit and size | $L=1.02C_t$, stop distance $D=2\,ATR_{14}$ using the mean of the last 14 daily true ranges. Let $E$ be confirmed closing equity, $V$ trailing median INR traded value and $c$ the per-side fee rate. Freeze whole shares at the signal. |
| Costs | $c=0.002$ per executed side. Stress $0.004$. Round half-up to paisa on each actual fill. These are scenario costs. Rebuild historical fees only with verified data. |
| Cash | Mandatory exits before priority buys. Net carried holdings to target quantity. No forced same-open re-entry. Keep spendable cash separate from ledger cash. Default to excluding same-open proceeds for purchases. Report the other setting as sensitivity. |
| Fills | Buy only on a tradable opening print at or below limit and with cash for the full frozen order after charges. Cancel an unfilled buy. A blocked exit waits until a tradable instant. Never allow a later price or full-bar volume to select an earlier opening fill. |
| Risk | Stop relative to entry. Gap through stop uses first executable opening price. Intrabar stop-price fill on a touch is an assumption. Missing mark keeps the position and suspends new risk. Confirmed closing NAV at or below 92% of its confirmed peak cancels buys, liquidates at the next tradable opens and halts for that block. |

$$
n_i=\left\lfloor\min\left(\frac{0.005E}{D+2cL},\frac{0.10E}{L},\frac{0.005V}{L}\right)\right\rfloor.
$$

True range is $\max(H_d,C_{d-1})-\min(Low_d,C_{d-1})$. The risk term estimates planned loss, not a guarantee against gaps. Report actual breaches. Synthetic tradability is an explicit input in C2A. A real archive needs a separately documented, causal fill policy and a delayed-fill sensitivity. OHLCV does not establish order-book availability or a guaranteed fill. An unreconciled held position blocks a definitive performance claim.

## 9. The comparison matrix

All arms labelled matched share dates, eligibility, observed-data restrictions, starting capital, target slots, costs, exit rules and sizing. Each runs its own cash and position ledger. Differences in actual exposure, turnover and halt dates are outputs to explain. Section 15 explicitly varies the sizing rule.

| Arm | Selection | Gate | Purpose |
|---|---|---|---|
| M | Positive raw 60-session momentum, top 30%, highest ten | None | Conventional matched benchmark |
| MG | Same as M | F5 | Determine what the gate does to raw momentum |
| B | Highest F1 on the positive F1 shortlist | F5 | Baseline for the path hypothesis |
| F | Four ranks on that same shortlist | F5 | Full proposed system |
| U | Same four ranks as F | None | Does F5 help this exact strategy? |
| R | Same four ranks as F | Simple variance and breadth rule | Does the HMM earn its complexity? |
| N | F1 plus placebo rankings in the same shortlist | F5 | Can dilution or diversification mimic the result? |
| M-native | Raw momentum on its own available stock universe | None | Cost of the path data requirement and coverage-induced timing |
| M-long | Raw trailing momentum skipping the latest month | None | Conventional longer formation check on aligned history |
| Passive | Buy the initial equal-weight eligible basket and carry it, including exits and cash | None | Context for market direction |

An arm with no discretionary gate still obeys data integrity, no-leverage and risk constraints. The native arm uses only its own required data, recorded independently. It is an economic comparator rather than a controlled ablation. Passive retains its initial names and never reselects when other arms fail a data screen.

For the longer formation check use $M_{\rm long}=\log(C_{t-21}/C_{t-252})$ with action-consistent endpoints and verified continuity. This is a long-only adaptation of prior 2–12 month momentum, not a reconstruction of the academic long–short factor. Recompute F on the common longer-history mask for this diagnostic. Use identical execution dates and costs. Do not penalize new listings in the main comparison.

### An exact accounting identity

For daily simple net returns on the same calendar,

$$
r_F-r_M=(r_F-r_B)+(r_B-r_{MG})+(r_{MG}-r_M).
$$

Read these terms as reranking, market adjustment, and gating raw momentum, in that order. This identity also holds for arithmetic means. It does not decompose differences in compound annual growth rates. Contributions depend on the order of changes. Evaluate F5 on the full ranking via $F-U$ as well.

### Does an individual factor help conventional momentum on its own?

Run five planned standalone challenges in addition to the five omissions. These answer different questions. Omissions measure the marginal contribution in the full model. Standalone challenges measure what someone using ordinary momentum could gain from adding one feature.

| Challenge | Hold fixed | Change |
|---|---|---|
| F1 alone versus M | No discretionary gate and common execution | Replace raw momentum with F1 for the screen and ordering. |
| M plus F2, F3 or F4 versus M | Same positive raw top-30% shortlist and no discretionary gate | In three separate runs, order candidates by the mean of the local raw momentum percentile and the one new factor percentile. |
| MG versus M | Raw selection and execution | Add the F5 gate. |

Show net mean differences and intervals. These contrasts are descriptive. If claiming an individual standalone discovery, apply Holm adjustment to these five tests as an additional family and clearly distinguish it from the omission family. Never choose between the two definitions after observing which gives a smaller p-value.

### Noise comparison

For each of 20 fixed seeds 101–120 generate an independent persistent random path per stable stock key and each of the three placeholder scores. Use independent standard normal starting values and innovations, independent of prices. For each regular session update $z_t=0.98z_{t-1}+\sqrt{1-0.98^2}\,\eta_t$. Each date rank these three random series inside the same shortlist and combine with the genuine rank of F1 at equal weights. Use seeded keys independent of future membership and preserve stock identity through time. A fixed 0.98 is a design choice. Check its realized rank persistence, F1 distribution and turnover against the real ranking. A large mismatch weakens this comparison.

Run each seed through the same portfolio rules. Report F minus the average placebo, the distribution across seeds and whether F changed which stocks won the marginal slots. Twenty seeds are a diagnostic, not a precise randomization p-value.

## 10. A test of the actual choices

Build an equal-weight hypothetical portfolio at each scheduled decision, before stops, gates, funding, trading costs or position limits beyond the ten slots. Preserve the same predetermined calendar, shortlist and number $K$ selected in F and B. Use action-consistent opening levels and a consistent distribution convention for these labels. Use fixed five-session gross returns for this diagnostic and keep tradability failures distinct. Report joint coverage for $K$ and the number of observable changes. The investing ledger answers the after-cost question.

$$
y_{i,t}=\frac{O_{i,t+6}}{O_{i,t+1}}-1,\qquad
\Delta^{\rm choice}_t=\frac{\sum_{i\in F_t\setminus B_t}y_{i,t}-\sum_{i\in B_t\setminus F_t}y_{i,t}}{K}.
$$

Overlapping names cancel exactly. Keep no-change decisions with zero spread. With no eligible candidates, show a cash decision separately. If a necessary label is missing, record an incomplete comparison and the affected side. Never replace a missing loser, delete a held exposure or redefine the candidate list using future information. Show the fraction of planned comparisons that can be measured. Display the difference per changed slot and per total portfolio slot.

**Synthetic example.** The two portfolios agree on eight of ten names. The two inserted stocks average +1.4%, and the two displaced stocks average +0.4%. Gross choice contribution is $2/10\times(1.4\%-0.4\%)=0.20\%$, or **20 bp for the portfolio over five sessions**. The investable gain can be smaller or negative after costs and differing fills. Report the rejected winners as prominently as avoided losses.

For a demo, select the earliest fully observable scheduled switch in the chosen demonstration block using a fixed rule independent of its future outcome. Display both stocks, their signal dates, historical paths, ranks, actual eligible opening quotes and the subsequent outcome. Include one loss separately, identified as a selected example. Never present a hypothetical spread as a live fill.

## 11. Cross-sectional and portfolio tests

### A. Does the factor predict anything?

For each eligible formation date and stock input, compute the Spearman rank information coefficient $IC_{j,t}=\operatorname{corr}_{\rm rank}(F_{j,i,t},y_{i,t})$. Use full-panel scores for all four and the F1 shortlist for F2–F4. Label constant inputs undefined. Show mean, median, positive-date fraction, valid dates, quintile returns, top-minus-bottom and the historical coverage of forward labels. The long–short spread is diagnostic only.

On each full-panel date regress five-session forward simple returns, in basis points, on centered full-panel percentile ranks.

$$
10^4y_{i,t}=a_t+\sum_{j=1}^4b_{j,t}(R^{\rm all}_{j,i,t}-0.5)+\gamma_t^\top Z_{i,t}+\epsilon_{i,t}.
$$

$Z$ contains centered ranks of raw 60-session momentum, prior beta, trailing 20-session daily volatility and log trailing median traded value. Include dated sector controls only when available and estimable. Use complete labels for estimation only. Report which dates lose observations. Skip and count singular fits. Report collinearity between raw momentum and F1. Average slopes with equal date weights. A 75th versus 25th percentile contrast corresponds to half a slope. Treat slopes as conditional associations.

On the actual shortlist compare upper and lower thirds of F2–F4 when each side has at least five stocks. Also match on F1 and volatility. For F1, compare high and low F1 stocks within raw momentum groups. Replicate on the scheduled non-overlapping cohort dates. A positive IC outside the shortlist may have no use for the decision.

### B. Does each factor change net results?

Rerun the ledger with a single input removed. Freeze the same mask before omitting an input and renormalize remaining weights.

| Removed | Exact change | Key challenge |
|---|---|---|
| F1 | Remove both its positive top-30% screen and score. Rank F2–F4 on the common eligible panel. | Also replace F1 with raw momentum in both places to isolate beta adjustment from universe breadth. |
| F2 | Keep the shortlist, average F1, F3 and F4. | Substitute the scaled best daily return. Check gap and tail controls. |
| F3 | Keep the shortlist, average F1, F2 and F4. | Substitute immediate defence and control for volatility and stale trading. |
| F4 | Keep the shortlist, average F1, F2 and F3. | Substitute first-leg strength. Run the F3/F4 factorial comparison. |
| F5 | Retain all four scores, admit every eligible group. | Compare simple rule, equal-average exposure, timing shifts and missed rebounds. |

Check that scrambling an omitted input after fixing eligibility leaves reduced decisions unchanged. A drop in the full model's edge after costs is counted, never edited away. If a factor improves drawdown alone, describe it as risk management.

### C. Is any excess return distinguishable from ordinary exposures?

Mark confirmed holdings at each exchange close, accounting for cash, distributions, costs and trades. With no external flows use $r_{p,t}=NAV_{p,t}/NAV_{p,t-1}-1$. Start the first day relative to initial capital. Do not report a stale mark as confirmed performance or compress missing intervals. Resolve dates first, or label incomplete metrics as provisional.

For the **primary** paired test let $D_t=r_{F,t}^{net}-r_{B,t}^{net}$. On a common daily grid fit

$$
D_t=\alpha_{\Delta}+\beta_m r_{m,t}+\beta_p r_{MG,t}^{net}+\varepsilon_t.
$$

The broad market is the predeclared daily market reference. MG is ordinary momentum under the same gate and mask. Cash earns zero. For the whole-system test let $D_t=r_{F,t}^{net}-r_{M,t}^{net}$ and use ungated M as the momentum control. For stock-score omissions use MG. For gate comparisons use M. Report the control series and check that regressors are identifiable. A conditional intercept is relative to the included controls. It cannot remove unmeasured sector, style or survivor effects.

Report the paired net mean in daily bp, regression intercept in daily bp with a 95% confidence interval, and realized compound wealth difference. Keep the matched long-only portfolio and its risk rules as the main product outcome. Repeat a selection diagnostic without the portfolio-wide halt to locate divergence. Show dates of diverging halts and exposure. Report exposure and beta at the previous close, plus actual trade timing. A diagnostic scaling both portfolios down to their shared minimum prior-close gross exposure is useful where both were invested. It cannot equalize unexpected intraday exits. Do not use realized exposure later in the day to choose that morning's scale.

## 12. Statistical rules and what to claim

1. Treat the **date** as the unit of inference. The 79 million bars do not give 79 million independent bets. Adjacent five-session forward labels overlap, names share shocks and changing portfolio cash induces serial dependence. No fixed variance multiplier is justified.
2. On daily means, ICs, cross-sectional slopes and regression intercepts use Newey–West HAC standard errors with Bartlett weights and 20 live-session lags. Report sensitivity to 5 and 40. Use the full coefficient covariance for regressions. Use true exchange-step distances, never a compressed index across missing dates. For non-overlapping cohort series keep the five-session grid and report the number of usable cohorts. Use four cohort lags as the comparable diagnostic.
3. For paired uncertainty use 2,000 bootstrap replicates. In each replicate sample blocks of 20 consecutive live sessions with replacement from within the same evaluation period until the original sample length is reached, truncating the last block. Use seed 17. Resample all arms and controls **together** and refit the regression. Report 2.5% and 97.5% quantiles. Resample the dated realized output, never shuffled raw bars. Long halts can break stationarity. Flag concentration in a single episode.
4. Require positive mean net lift and a positive lower bound of the primary two-sided 95% HAC interval for the adjusted intercept. For a formal joint claim of path and conventional-momentum outperformance, evaluate the full-versus-raw result second in a fixed sequence after the primary passes, using the same requirement. Still publish all estimates if the first fails. Treat the five individual full-minus-omission intercepts as a separate secondary family. Use two-sided Holm adjustment at 5%, sorted p-values against $0.05/(5-j+1)$ until the first failure. A significant adverse effect is adverse evidence. Do not select variants on the reserved interval.
5. Check signs by calendar subperiod, costs at 20 and 40 bp per side, the other four five-session start offsets, same-open proceeds on and off, missing data rules and the placebo. Keep the primary configuration unchanged. If F beats B but fails the noise comparison, do not credit the path data. If F beats M through lower exposure and the adjusted intercept is inconclusive, claim only measured risk or return differences.
6. If the HMM is unavailable on most decisions, describe results as simple-rule or mixed-policy outcomes and report exact counts. If there are too few switches, shocks, realized cohorts or distinct stressed episodes, the uncertainty is part of the result. A significant development fit alone is insufficient.

### Evidence to put in the backtest report

| Table | Required fields |
|---|---|
| Eligibility | Scheduled dates, prior basket, daily availability, valid windows, F3 shocks, F4 triggers/completions, common stocks, exclusions, stale days, missing labels, training support |
| Stock evidence | Score direction, IC with interval, conditional slope, top–bottom and shortlist spreads, forward adverse excursion, omission effect and adjusted p-value |
| Decision evidence | Changed names per rebalance, switches measurable, added versus displaced return, missed winners, avoided losses, noise comparison, first eligible example |
| Investable outcomes | Net wealth, gross and net return, fees, turnover, exposure, beta, orders, filled and cancelled trades, trade win rate, worst drawdown, worst 5% of daily returns, stale marks, overshoot, halt dates |
| Monthly outcomes | Net P&L in INR, net return, percentage of full calendar months reaching 1%, partial months separately, cash days and reasons |
| Evidence limits | Internal or independent market reference, price and volume units, survivor selection, action handling, actual model and fallback use, chronology and release history |

For downside comparisons, use the minimum valid intraday low relative to the entry open from entry through the last held session, including the scheduled exit open as a final point. Report missing spans. A five-minute low is an excursion diagnostic only. It does not show the sequence of trades inside that bar.

## 13. Implementation order under the hackathon clock

**First, an event feasibility table.** Once explicitly released on isolated development inputs, count the past market shocks and completed trips, then each stock's valid participation and rolling 12/8 eligibility. Report actual market-reference quality, prior-basket status, HMM feature availability, 60/60 and 58/60 common support and reasons for missing scores. After market event times are fixed, stock-path availability uses observation masks. Detecting events requires market returns. Constructing an internal reference also requires the underlying stock returns. A provisional internal reference remains provisional. Do not infer formal eligibility if units or identity are unresolved.

**Second, a locked development run.** After a separate release, build each point-in-time stock score and its history, the matched raw and F1 comparisons, the simple rule, the full model, the choice comparison and the no-gate control. Complete the other predeclared tests and HMM comparisons before interpreting returns. Use the same frozen factor table across matched arms. Prioritize a correct ledger, one complete result and an honest exception report if time runs short.

**Third, archive the core and review the extensions.** Save the exact data manifest, code revision, decision configuration, eligibility masks, signal lists, ledger reconciliation, results and unresolved exceptions. Require the core comparisons, omissions, cost stress, placebo and F5 controls to be complete and reconciled before beginning either extension. A negative result is still a result. An unresolved execution error must be fixed before attributing returns to a new method.

**Fourth, run separately authorized development extensions.** Run section 14 against the frozen baseline. Restore that same baseline for section 15. Do not feed the winning rank weights into HAR-RV. If time is insufficient, keep the core submission and list unrun experiments. Log the actual scope, command, cutoffs, test outcomes, skipped cases and relevant evidence in the milestone handoff. A read-only session should supply a proposed log entry in chat.

**Fifth, validation and evaluation.** Decide which predeclared variants will run, record the choice and freeze the comparison matrix before validation. Retain the equal-weight ATR baseline even if a challenger leads development. Keep 2022 onward sealed until separately released. Log any later deviation, protect the reserved period and never present a development result as final evidence.

### Small acceptance tests with known answers

| Check | Expected property |
|---|---|
| Change future prices, volume or stock histories | Every earlier score, HMM probability, eligibility flag, size and decision stays identical. |
| Stable drift on a nonconstant market | Daily market-adjusted drift of 10 log bp for 60 days contributes 600 log bp. |
| Intraday ordering | Six +0.5 log percentage point bars packed together give a best six-bar sum of 3.0. The same six moves on bars 1, 3, 5, 7, 9 and 11 with flat intervening bars give 1.5. Daily gain and realized variance match. |
| Missing predecessor | A gap invalidates the return after it. No eligible six-bar window crosses it. |
| Immediate defence | With prior risk 2%, $A=0.7\%$, $B=-0.9\%$, F3 event score is −0.10. A missing follow-up is unavailable. A fully observed zero counts. |
| Recovery | Market 100 → 99 → 99.8 fails the five-log-bp tolerance. Reaching 100 tomorrow cannot complete today's trip. |
| State filter | Stress forecast 0.6625 blocks. State relabelling leaves the result unchanged. Missing emissions advance the transition clock. |
| Portfolio choice | Eight common names and two changes averaging +1 percentage point apiece produce +20 bp per ten-slot portfolio. |
| Omission and fees | Altering a removed score cannot change the reduced portfolio on the frozen mask. An unchanged netted holding incurs no trade cost. |

## 14. After the core tests · Does rolling ICIR improve the ranking?

**Question.** On the very same positive F1 shortlist, does giving more weight to inputs with stronger, steadier past rank correlations improve the stocks we choose? This changes the ranking of F1–F4. F5 remains a single admission decision. No forecast of stock risk is used to weight these inputs.

| Arm | Weights on F1, F2, F3, F4 | Interpretation |
|---|---|---|
| W0 · Primary control | 25%, 25%, 25%, 25% | Reuse the frozen full strategy F, including ATR sizing. |
| WG · Group balance | 1/3, 1/3, 1/6, 1/6 | Give F3 and F4 one combined vote to check for overlapping defence and recovery signals. |
| WI · Adaptive | Half equal weight and half positive rolling ICIR | Change only the four ranking weights, with no reversal of a factor's direction. |

### How to calculate WI without looking ahead

1. **Freeze once per month.** Let $c$ be the last completed live session before that month. Evaluate the 504 scheduled daily formation slots ending at $c-6$. Use only labels with a planned exit at $s+6\leq c$ that were actually known by the cutoff. If an exit is missing, never replace it with a later day's price. The next month's weights stay fixed until the following refit.
2. **Measure the decision being made.** For each historical formation date $s$, use the original F1 shortlist before F5 and execution. Compare the four local percentile ranks with the same five-session open-to-open outcomes from section 10. Use daily hypothetical decisions, even between scheduled portfolio rebalances. Require at least 10 labelled stocks and 80% of that day's shortlist. If any correlation is undefined, drop the date for all four estimates. Report the date and reason. Never use label availability to reconstruct the historical shortlist.
3. **Use common dates.** Require at least 126 usable daily IC vectors inside that fixed window. Do not reach further back to fill gaps. Give each date equal weight. For $j=1,\ldots,4$, calculate

$$
IC_{j,s}=\operatorname{Spearman}_{i}(R_{j,i,s},y_{i,s}),\qquad
a_j=\max\left(0,\frac{\operatorname{mean}_s IC_{j,s}}{\operatorname{sd}_s IC_{j,s}}\right).
$$

4. **Shrink the weights.** Use the sample standard deviation. Assign zero raw weight to a factor with undefined or near-zero IC dispersion (at most $10^{-8}$). With insufficient common history, or if all $a_j$ are zero, use W0 for the entire month. Otherwise use

$$
w_j=\frac{0.5}{4}+0.5\frac{a_j}{\sum_{\ell=1}^4 a_\ell},\qquad
S^{WI}_{i,t}=\sum_{j=1}^4 w_jR_{j,i,t}.
$$

Weights sum to one and range from 12.5% to 62.5%. The ratio is a measure of historical consistency. Overlapping outcomes prevent interpreting it as a significance test. It is not annualized.

**Worked check.** Positive ICIRs of 0.30, 0.20, 0.40 and 0.10 give weights of **27.5%, 22.5%, 32.5% and 17.5%**. The last six formation dates, $c-5$ through $c$, lack mature labels. Changing any of their future exit prices must leave the new month's weights unchanged.

### How to evaluate the change

Compare WI minus W0 and WG minus W0 on the complete common evaluation calendar, including fallback months. Preserve the F1 screen, F5, ATR sizing formula, initial capital, execution assumptions, costs and risk limits. Reuse section 10 for changes in the selected names and sections 11–12 for net differences and uncertainty. Compare decisions on their scheduled five-session grid. Show the difference in selection, turnover, fees, gross exposure, drawdown and adjusted return. Report the fraction of WI months using W0, weight histories and the effective number of ranking inputs $1/\sum_j w_j^2$.

Keep W0 as the core result. A gain explained by reduced exposure, a single month, fallback coverage, or gains lost to costs is weak evidence for adaptive weighting. If WG works as well as WI, document that the data do not establish a need for monthly weight estimation.

## 15. After the core tests · Does HAR-RV improve position sizing?

**Question.** Can a five-session volatility forecast improve the allocation to stocks the core strategy has already selected? Run this separately from WI. Restore W0 and use the exact same pre-trade order of candidate names, F5 decisions and signal dates in every sizing arm. Realized fills and risk overrides may differ and must be reported.

### A. Forecast the risk actually held

Use stock-specific, unlevered five-minute log returns $x$, including their market component. Use the same verified action basis throughout. On a complete regular session define

$$
RV_{i,d}=\sum_{k=1}^{75}x_{i,d,k}^2,\qquad
\overline{RV}^{(h)}_{i,t}=\frac1h\sum_{j=0}^{h-1}RV_{i,t-j},\quad h\in\{1,5,22\}.
$$

Five-minute bars generate **variance**. Take the square root only when converting a forecast into a volatility for sizing. Keep inputs in decimal return units and forecasts in daily variance units. Missing bars do not count as zero. For this comparison require complete consecutive regular sessions on the live grid for each intraday window. Keep dates with missing forecasts on the portfolio calendar.

| Exposure for a decision at close $t$ | Included observations | Reason |
|---|---|---|
| Entry | Open $t+1$ | The gap from close $t$ to this open occurs before our planned entry. |
| Intraday | $RV_{t+1}$ through $RV_{t+5}$ | Five held intraday sessions. |
| Overnight | $g_{t+2}^2$ through $g_{t+6}^2$ | Five held gaps, ending at the scheduled exit open. |
| Exit | Open $t+6$ | Exclude the rest of the exit day. |

Suppressing the stock index, forecast average future intraday variance directly and evaluate total risk against a realized variance proxy.

$$
Y^{\rm day}_t=\frac15\sum_{h=1}^5 RV_{t+h},\qquad
Y_t=Y^{\rm day}_t+\frac15\sum_{h=2}^6 g_{t+h}^2.
$$

This target describes the planned holding interval irrespective of early stops. Use the actual ledger to evaluate risk after stops, blocked exits and netted repeated holdings. Missing future observations make the forecast error unavailable, never the original trading decision.

### B. Fit a direct five-session HAR model

$$
Y^{\rm day}_s=b_0+b_dRV_s+b_w\overline{RV}^{(5)}_s+b_m\overline{RV}^{(22)}_s+\varepsilon_s.
$$

Fit ordinary least squares separately for each stock before the first live session of each month. Use the same cutoff $c$ as WI, the last 504 scheduled formation slots ending at $c-6$, and at least 126 complete training rows. Require a full-rank design. Apply the fixed monthly coefficients to the latest predictors at each signal close. Do not select lookbacks or coefficients by backtest profit.

Forecast the overnight component separately with $G_t=\frac1{20}\sum_{h=0}^{19}g_{t-h}^2$ using 20 valid adjacent gaps. The total daily forecast is $f_{HAR,t}=\widehat{Y}^{\rm day}_t+G_t$. Reject nonpositive or nonfinite intraday forecasts, unavailable gap windows and failed fits. Count every fallback.

| Forecast | Calculation at close $t$ | Overnight treatment |
|---|---|---|
| HV20 | Sample variance of the last 20 consecutive daily open-to-open log returns $o_d=\log(O_d/O_{d-1})$ through $d=t$ | Already included |
| EWMA | Weighted mean of $o_{t-h}^2$ for $h=0,\ldots,59$, with weights proportional to $0.94^h$ and summing to one | Already included |
| RV20 | $\overline{RV}^{(20)}_t + G_t$ | Add once |
| HAR-RV | Direct fitted intraday forecast plus $G_t$ | Add once |

**Test the forecast first.** On identical stock-date observations with observed $Y_t$ and all four positive forecasts $f_t$, compare mean squared error and QLIKE. For $Y_t>0$ the losses are

$$
L_{\rm MSE}=(Y_t-f_t)^2,\qquad L_{\rm QLIKE}=Y_t/f_t-\log(Y_t/f_t)-1.
$$

A perfect forecast has zero loss. For a genuine zero target retain MSE and use $\log f_t+Y_t/f_t$ for paired QLIKE differences on all dates. This gives the same differences for positive targets without taking a logarithm of zero. Average paired losses across selected names within a date, then across dates. Report common coverage, exclusions and uncertainty with the paired blocks in section 12. Compare HAR with RV20 first, then HV20 and EWMA. Lower forecast loss alone cannot establish portfolio value.

### C. Test position sizing with the selection frozen

The control is section 8's ATR sizing. Run the four competing variance forecasts through the same inverse-volatility rule. For each preselected stock set $\hat\sigma_i=\sqrt{5f_i}$ and calculate

$$
a_i=\frac{1/\hat\sigma_i}{\sum_{j\in K}1/\hat\sigma_j},\qquad
n_i^{(f)}=\left\lfloor\min\left(\frac{a_iE}{L_i},
\frac{0.10E}{L_i},\frac{0.005V_i}{L_i},\frac{0.005E}{D_i+2c_{\rm fee}L_i}\right)\right\rfloor.
$$

$K$ is the fixed list before fills. Use each arm's own confirmed closing equity $E$. Use the unchanged buy limit $L_i$, verified traded value $V_i$, ATR stop distance $D_i$ and per-side charge $c_{\rm fee}$. Keep integer quantities, priority order, funding checks, netting and the block halt. Freeze the targets at the close. If any selected name lacks any required forecast at the cutoff, use the ATR control formula for the whole cohort in every sizing arm. Keep a separate count of common fallback decisions and show the subset on which the rule actually changed quantities.

**A cap can erase a sizing experiment.** With at most ten stocks and a 10% cap, redistributing until fully invested would force ten equal 10% allocations whenever possible. Leave unused cash unallocated. Equal-capital targets under these same limits reproduce the section 8 ceiling, so verify that identity instead of counting a duplicate baseline as independent evidence. Measure how often the risk and liquidity caps bind.

**Test the portfolio second.** Compare HAR versus ATR and HAR versus the three simple forecast alternatives on all scheduled dates. Report net return, realized volatility, Sharpe and Sortino under the same zero cash return convention, maximum drawdown, mean loss on the worst 5% of days, turnover, fees, average invested exposure, missed fills and stop overruns. Show equal-exposure diagnostics. If holding more cash explains smaller drawdowns, report that explicitly. Never infer stock-selection alpha from a sizing improvement.

### Acceptance checks for both extensions

| Synthetic or structural check | Expected result |
|---|---|
| Change any price or label unavailable at a monthly cutoff | No change to that month's fitted coefficients or ranking weights. Later live inputs can still change later forecasts. |
| All four ICIRs nonpositive, or 125 usable dates | The entire month's weights are 25% each. |
| Five-session target with daily RV of 0.0004 and each held squared gap of 0.0001 | Average total daily variance 0.0005. Five-session volatility is $\sqrt{5(0.0005)}=5\%$. |
| Change only the pre-entry gap or post-exit intraday return while preserving held returns | The fixed-horizon risk target stays identical. |
| Forecast variance quadruples | Unnormalized inverse-volatility weight halves. Check this before normalizing or applying caps. |
| HAR invalid for one candidate | Same planned candidates and cohort-wide ATR fallback, with a reason recorded. |
| Compare the sizing arms before applying independent ledger overrides | Candidate identifiers, order, gate and signal date match W0. Any mismatch invalidates the sizing comparison. |

**Interpretation.** Sections 14 and 15 are exploratory. Publish the primary result regardless of their outcome. Do not choose the best-looking combination on validation or the reserve. A joint ICIR plus HAR strategy would be a separate experiment requiring a new specification.

## Boundaries and sources

Project context at [13bb810](https://github.com/jaikaushik-prog/damroo-ai/tree/13bb810d5d4f42c636684fa7272e50604cf4cb43) includes [P01](https://github.com/jaikaushik-prog/damroo-ai/blob/13bb810d5d4f42c636684fa7272e50604cf4cb43/Fortitude-P01.md), [P02](https://github.com/jaikaushik-prog/damroo-ai/blob/13bb810d5d4f42c636684fa7272e50604cf4cb43/Fortitude-P02.md), [R1](https://github.com/jaikaushik-prog/damroo-ai/blob/13bb810d5d4f42c636684fa7272e50604cf4cb43/Fortitude-R1.md), [independent review](https://github.com/jaikaushik-prog/damroo-ai/blob/13bb810d5d4f42c636684fa7272e50604cf4cb43/review_tests/A1B-review-P01.md), [corrections in the AI log](https://github.com/jaikaushik-prog/damroo-ai/blob/13bb810d5d4f42c636684fa7272e50604cf4cb43/AI_LOG.md), [C1B](https://github.com/jaikaushik-prog/damroo-ai/blob/13bb810d5d4f42c636684fa7272e50604cf4cb43/outputs/C1B.md) and [C1C](https://github.com/jaikaushik-prog/damroo-ai/blob/13bb810d5d4f42c636684fa7272e50604cf4cb43/outputs/C1C.md). All market illustrations above are constructed. There are no realized performance estimates in this protocol.

The references motivate competing explanations and methods. They do not establish that these project-specific thresholds predict NSE returns.

- [Blitz, Huij and Martens, Residual Momentum](https://doi.org/10.1016/j.jempfin.2011.01.003) and [Ken French, Daily Momentum Factor](https://mba.tuck.dartmouth.edu/pages/faculty/Ken.French/Data_Library/det_mom_factor_daily.html) motivate the market-adjusted and longer raw benchmarks.
- [Da, Gurun and Warachka, Frog in the Pan](https://doi.org/10.1093/rfs/hhu003) motivates testing the pattern of information arrival. The half-hour measure is Fortitude's hypothesis.
- [Bollerslev, Patton and Quaedvlieg, Realized Semibetas](https://public.econ.duke.edu/~boller/Papers/Semibeta.pdf) motivates separating signed market responses. [Daniel and Moskowitz, Momentum Crashes](https://www.nber.org/papers/w20439) motivates examining rebounds and missed recoveries.
- [Carnegie Mellon, Hidden Markov Models and Particle Filtering](https://www.cs.cmu.edu/~15281-f25/coursenotes/hmm_pf/index.html) covers the forward recursion and information available at decision time.
- [Newey and West, HAC covariance](https://www.nber.org/papers/t0055) and [R statistical documentation, multiple comparisons](https://stat.ethz.ch/R-manual/R-devel/RHOME/library/stats/html/p.adjust.html) cover the statistical methods.
- [Rank ICIR definition, section 2.3.7](https://opus.lib.uts.edu.au/bitstream/10453/190638/1/thesis.pdf#page=48) gives the consistency statistic. The positive clipping, shrinkage, local shortlist and monthly weight schedule are Fortitude choices.
- [Corsi, A Simple Approximate Long-Memory Model of Realized Volatility](https://doi.org/10.1093/jjfinec/nbp001) and [Bollerslev and coauthors, section on HAR forecasting](https://public.econ.duke.edu/~boller/Papers/BMPQ.pdf#page=5) motivate the daily, weekly and monthly components. The direct five-session target and gap treatment are project choices.
- [Patton, Volatility Forecast Comparison Using Imperfect Volatility Proxies](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf) discusses losses used to compare variance forecasts when realized variance is a proxy.
