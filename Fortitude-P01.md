# Fortitude | P01 master research design

## 01 / Research design / Does the path add alpha?

> Two shares can have the same momentum. If we know how they got there, can we choose the better one after costs?

This protocol tests **NSE cash equities**, long or flat, with decisions after the close. Five-minute bars explain the path. Daily records drive the decision. There are four stock scores and one market gate. The target is a five-session holding period. All thresholds below are proposed research defaults. The underlying data and performance have not been verified.

### The experiment that matters most

Start both portfolios on the same dates with the same eligible shares, market gate, execution, sizing and loss rules. Portfolio B takes the strongest residual momentum names. Portfolio F reranks those same candidates using all four stock scores. Test the daily net return difference F minus B. A profitable backtest alone cannot tell us whether the intraday data earned its place.

| Input | What it asks | Comparison that can defeat it |
|---|---|---|
| F1 · Residual momentum | Did the stock beat its expected market response? | Raw momentum, with the same investable universe |
| F2 · Durability | How dependent is the trend on its best half hour? | Similar momentum and volatility, random deletion |
| F3 · Resilience | Does the initial defence survive another 30 minutes? | Immediate defence alone and stale-price controls |
| F4 · Recovery | What did the stock retain when the market came back? | Drop-leg strength alone and F3 alone |
| F5 · Market stability | Is this a good time to admit a new cohort? | Always open, a simple rule and equal-exposure cash |

### Three different claims

**Prediction.** Does a higher score forecast better subsequent returns among comparable names? Use rank tests and matched comparisons.

**Incremental alpha.** Does including the factor raise after-cost returns after accounting for market and momentum exposure? Use paired portfolio comparisons with uncertainty intervals.

**Protection.** Does it lower adverse excursions, drawdown or tail loss? Report this separately. Forgoing risk can be useful even when there is no evidence of positive alpha.

### Research boundaries

This is a plan for historical simulation. No order routing is needed. The hackathon requires at least two years of daily data and an unseen final test. A longer history is preferable for estimating rare events and regimes. The clocks, formulas, tests and failure rules below are ready for a development audit. Record deviations before looking at the final interval.

## 02 / Data contract / Keep the research clock honest

### Reconstruct each traded day

Read date, open, high, low, close and volume. Map each filename to a historical security identity. Verify the exchange time zone, bar labels, corporate actions and price units. For a standard 09:15–15:30 IST session, 75 five-minute bars are expected. Start labels run from 09:15 to 15:25. End labels run from 09:20 to 15:30. Validate by session, including exceptions. Never infer the convention from a single row.

Set the first price to the first regular bar's open. Subsequent grid points are bar closes. Keep the prior-close gap separate. Use the final traded bar close as a proxy and label it as such. Do not mix it with an official closing series without checking the difference.

$$
x_{i,d,k}=\log(P_{i,d,k}/P_{i,d,k-1}),\qquad g_{i,d}=\log(O_{i,d}/C_{i,d-1})
$$

$$
r_{i,d}=g_{i,d}+\sum_{k=1}^{K_d}x_{i,d,k}=\log(C_{i,d}/C_{i,d-1})
$$

Use a consistent adjusted basis for signals. For execution use tradable prices and handle share changes and distributions in the ledger. If only adjusted prices exist, describe the unit approximation and dividend treatment. Validate gaps against corporate actions. The apparent 2015 data labelled 360ONE need vendor verification. The issuer reports listing on 19 September 2019 [9].

### Decide who could have traded

**Universe.** At the start of day t, rank historically available NSE shares by median daily traded value over the prior 60 sessions. Approximate traded value with the sum of bar close times volume on the original price and share basis. Take the top 100, requiring 54 valid days and sufficient earlier history. Use the same rule for all arms. Disclose survivor bias if the files contain only current members.

**Validity.** On normal sessions require valid opening and final prints, at least 72 positive-volume bars and consistent OHLC. Reject duplicates. Mask any feature window crossing a missing or zero-volume boundary. No fabricated returns. Retain special-session risk in portfolio P&L. Report exclusions and missing rates. A missing held quote triggers reconciliation, never deletion of the position.

**Market.** Prefer a synchronized broad NSE cash index. If unavailable, predeclare an equal-weight proxy using prior-day eligible names. Remove the scored stock from its own reference return for stock-level calculations. Keep one shared market event clock. Check results with an independent benchmark when available. Do not splice unadjusted futures rolls into cash returns.

## 03 / Factor 1 / Residual momentum

> A stock that rises 10% while its expected market response is 9% carries less stock-specific momentum than one that rises 8% against an expected 2%.

### Estimate the exposure before each observation

For each stock and day d, fit a regression on the previous 126 sessions ending at d minus one. Require at least 110 aligned observations with positive market variance. Use daily close-to-close log returns. The market-only model is a simplified adaptation of residual momentum research [1].

$$
\widehat\beta_{i,d-1}=\frac{\mathrm{Cov}(r_i,r_m)}{\mathrm{Var}(r_m)},\qquad
\widehat a_{i,d-1}=\bar r_i-\widehat\beta_{i,d-1}\bar r_m
$$

$$
e_{i,d}=r_{i,d}-\widehat a_{i,d-1}-\widehat\beta_{i,d-1}r_{m,d},\qquad
F_{1,i,t}=\sum_{d=t-59}^{t} e_{i,d}
$$

Require all 60 daily residuals. Use an aligned daily source when intraday history is incomplete. Keep complete daily and intraday coverage flags separate. A market-only residual can still reflect industry exposure. Add historical sector controls as a robustness check if available.

### The mathematical trap

An in-sample least-squares fit with an intercept makes the sum of its residuals zero. Fitting on 60 days and adding those very same 60 fitted residuals destroys the signal. Here, each day's error comes from a fit that ended before that day. Freeze historical errors as calculated.

### Hand check and falsification

| Observation | Stock A | Stock B |
|---|---|---|
| Log return for one example day | +1.00% | +0.80% |
| Market log return and fitted intercept | +0.60%, zero | +0.60%, zero |
| Prior beta | 1.50 | 0.50 |
| Residual contribution | +0.10% | +0.50% |

**Test.** Replace F1 with ordinary 60-session momentum in both the shortlist and ranking. Hold all other rules constant. Also compare F1 alone against ordinary momentum alone. Inspect the residual score within raw-momentum groups and control for volatility, sector and beta.

**What would change our view.** If the raw version performs as well after costs and market adjustment, report no demonstrated advantage from residualisation. If only beta declines, classify the effect as exposure control.

## 04 / Factor 2 / Remove the best half hour

> The demo shows the remaining momentum. The live score measures how unusual the deleted contribution was. This avoids handing the same trend two votes.

### Calculate a market-adjusted intraday move

Freeze the daily beta from F1 for the entire session. Let u be the five-minute stock log return less its beta-scaled market return. Keep the fitted daily intercept unchanged when deleting a block. This approximates a daily beta at intraday frequency, an assumption worth testing.

$$
u_{i,d,k}=x_{i,d,k}-\widehat\beta_{i,d-1}x_{m,d,k}
$$

For every complete run of six consecutive bars in the last 60 sessions, sum u. The largest positive sum is J. A 75-bar session has 70 possible six-bar windows. Never cross a session boundary or include the opening gap. Require 54 usable sessions and report their number.

$$
J_{i,t}=\max\left(0,\max_{d,k}\sum_{j=0}^{5}u_{i,d,k-j}\right),\qquad
M^{\mathrm{erase}}_{i,t}=F_{1,i,t}-J_{i,t}
$$

Use a typical intraday risk scale s. Over the same valid days D, take the square root of the mean daily sum of squared u. A zero scale is missing. This dimensionless penalty is closer to zero for a less concentrated path. It avoids dividing by near-zero momentum.

$$
s_{i,t}=\sqrt{\frac{1}{|D|}\sum_{d\in D}\sum_k u_{i,d,k}^{2}},\qquad
F_{2,i,t}=-J_{i,t}/s_{i,t}
$$

| Controlled example | Stock A | Stock B |
|---|---|---|
| F1 and daily risk scale | 12 and 2 log percentage points | 12 and 2 log percentage points |
| Best half hour | 2 points | 9 points |
| Remaining momentum | 10 points | 3 points |
| F2, higher is preferred | −1.0 | −4.5 |

### Test whether the path matters

Within comparable F1 and volatility groups, test whether smaller jump dependence predicts higher next-five-session returns. Compare with deleting the best day and 100 seeded random valid half-hour blocks per name and date, one block per replication. Compare subsequent prediction or net returns. The best block is mechanically larger than a random block.

**Failure mode.** A jump can reveal durable information. Control for the largest overnight gap and ordinary volatility. If the apparent edge disappears, or concentrated jumps lead, record the result. The exact deletion test is a proposed adaptation of research on continuous information [2].

## 05 / Factor 3 / Defence or delayed selling?

> A stock can outperform the market during the fall because it has not traded recently. The next 30 minutes help distinguish that delay from persistent strength.

### Define the market shock before looking at any stock

Partition each standard market day into non-overlapping 15-minute intervals aligned to the open. For each slot, estimate the fifth percentile of that slot's market log returns over the previous 126 sessions, requiring 100 valid observations. Trigger at the first return at or below both its historical cutoff and −0.20%. Reserve six further five-minute bars before the close. Use at most one event per day.

Let m be the market return during the shock. A is the stock's cumulative market-adjusted response during the shock. B is its response over the next six bars. Use u from F2. Require fresh prices at both ends and all intermediate bars. No later event can replace a missing observation for a particular stock.

$$
A_{i,e}=\sum_{k\in\mathrm{shock}}u_{i,k},\qquad
B_{i,e}=\sum_{k\in\mathrm{next\ 30m}}u_{i,k}
$$

$$
h_{i,e}=\frac{\min(A_{i,e},A_{i,e}+B_{i,e})}{|m_e|},\qquad
F_{3,i,t}=\mathrm{median}_{e\in E_{126,t}}(h_{i,e})
$$

Include only completed events in the last 126 sessions. Require at least 12 valid ones. The minimum uses the weaker of the two checkpoints. It ignores the intraday low between checkpoints. A later bounce cannot erase a weak initial response.

| Market shock of −1.00%, beta 1 | Stock A | Stock B |
|---|---|---|
| Stock during shock | −0.30% | −0.30% |
| A, immediate residual | +0.70% | +0.70% |
| B, following residual | +0.10% | −0.90% |
| Event score | +0.70 | −0.20 |

### The comparison that matters

Replace h with A divided by absolute market shock size. Use identical dates and eligibility. Test whether persistence adds information after controlling for low beta, downside sensitivity, traded value and the fraction of unchanged bars. Rerun on the most liquid half.

**If it only lowers losses**, report resilience as a risk effect. Downside co-movement has an empirical literature [3]. It does not imply the most defensive stocks must outperform on NSE.

## 06 / Factor 4 / When the market comes back

> F3 ends after a fixed clock interval. F4 ends when the market recovers a price level. Some shocks never recover, and the difference matters.

### Detect excursions with a forward scan

Start each regular session at the market open. Track the highest market price observed so far and the latest time a at that high. When the cumulative log decline first reaches 0.0040, freeze that high and mark the trigger b. The trigger is observable immediately, even if a lower trough follows.

After b, find the first bar close c that reaches the frozen high minus five log basis points or better. Count at most the first excursion of a session. If the market never returns by the close, mark the event incomplete. Never use tomorrow to finish it. Record every trigger, completion, duration and missing stock.

$$
\log(M_b/M_a)\leq -0.0040,\qquad
c=\min\{k>b:\log(M_k/M_a)\geq -0.0005\}
$$

$$
L_{i,e}=\log(P_{i,c}/P_{i,a})-\widehat\beta_{i,d-1}\log(M_c/M_a),\qquad
F_{4,i,t}=\mathrm{median}_{e\in C_{126,t}}(L_{i,e})
$$

Require eight completed valid events in the last 126 sessions. Require positive-volume price observations through the event. Preserve any market overshoot in L. The primary statistic is in log returns. The estimate applies only to recovered excursions. Include unresolved falls in a separate downside check.

### A hand-worked trip

| Price level | Anchor a | Trigger b | Recovery c |
|---|---|---|---|
| Market | 100 | 99 | 100 |
| Stock A | 100 | 99.3 | 101 |
| Stock B | 100 | 99.3 | 99 |

With a flat market endpoint, A contributes about +99.50 log basis points and B contributes −100.50. The drop-leg response was identical. These are illustrative prices.

### Separate recovery from defence

Store the two legs a to b and b to c. Replace the full-trip score with the first leg alone. Compare F3 and F4 jointly, and rerun after dropping shared event days from F4. Report the completion rate by regime and separate returns on future stress days. If the effect vanishes outside a few recovered shocks, describe it as conditional or inconclusive. Exclude incomplete trips from the statistic and retain their counts.

## 07 / Factor 5 / May a new position enter?

> Every stock sees the same market state on a given day. Adding that number to every ranking changes no ranks. Use it to decide whether to admit the next group of positions.

### Estimate a two-state market model

Use one observation per day. The three inputs are log intraday market realised variance, cross-sectional dispersion of daily stock returns, and the fraction of stocks above their trailing 50-session moving average. Use the same point-in-time universe. RV is a sum of squared market log returns. Floor it at 0.000000000001 before taking logs.

$$
X_t=(\log RV^m_t,\ \mathrm{sd}_{i}(r_{i,t}),\ \mathrm{breadth}_{50,t}),\qquad
X_t\mid Z_t=j\sim N(\mu_j,\Sigma_j)
$$

Use a two-state Gaussian HMM with diagonal covariance. Fit once before the first session of each month on up to 504 preceding sessions, minimum 252. Standardise from the same training data. Try three fixed seeds, 11, 23 and 47. Select the converged fit with the best training likelihood. Label the higher mean log-RV state as stress after each refit. Log fit failures, state occupancy and transitions.

### Filter, then forecast

Let T be the row-stochastic transition matrix, b the vector of observation densities, and p a row vector of filtered probabilities. Initialise from the training fit, filter chronologically and update at each completed close. Save past decisions unchanged when refitting [4,5].

$$
p_t=\frac{(p_{t-1}T)\odot b(X_t)}{\sum_j (p_{t-1}T)_j b_j(X_t)},\qquad
q_t=(p_tT)_{\mathrm{stress}}
$$

Block new positions when q is at least 0.60. Open positions retain their existing exit rules. With p = (0.25, 0.75) and transition probabilities into stress of 0.10 and 0.85, q = 0.6625. Block the entry. This forecast concerns the latent market state. Estimate the chance of a loss separately.

### Test it as a time series

Compare with no gate and a rule blocking when RV exceeds its prior 126-day 80th percentile and breadth is below 40%. Use that rule as an explicit fallback if the HMM cannot fit. Report fallback dates. Compare next-day RV, next-day downside and five-day outcomes for shadow cohorts by q bucket. Compare actual returns with equal-average-exposure controls. Start all gate comparisons on the first date with sufficient HMM training history. A lower drawdown alone does not establish timing skill.

## 08 / Portfolio / Make it a tradable experiment

### Ranking and orders

At each close, compute all scores on a common eligible sample. Require at least 60 stocks with complete stock scores. Publish the fraction excluded by each input. A diagnostic arm on the broader raw universe shows whether this common sample introduced selection bias.

Rank each stock factor from low to high using average ties. The resulting scores range from zero to one. Restrict entries to positive F1 in its top 30%. Rank that shortlist by the simple average below. Use a stable security identifier to break exact ties.

$$
R_{i,j,t}=\frac{\mathrm{rank}_{i}(F_{j,i,t})-1}{N_t-1},\qquad
S_{i,t}=\frac{1}{4}\sum_{j=1}^{4} R_{i,j,t}
$$

Use one new cohort every fifth exchange session. Fix the first entry at the first open of each evaluation block, using the previous session's signal. Buy up to ten names if F5 permits. Freeze the list at the close. Sell at the open five sessions after entry, or earlier on a stop. A blocked or unavailable slot stays in cash. Record daily HOLD, SELL and STAY OUT reasons. Keep the four other possible start offsets as sensitivity checks only. Sit in cash when coverage fails or no names qualify.

### Proposed simulation settings

| Setting | Treatment |
|---|---|
| Starting equity and target | INR 1,000,000. Target +1% net per full calendar month. Show partial months separately. Cash earns zero. |
| Planned trade risk | 0.50% of previous closing equity including estimated costs. Fixed stop two 14-day ATRs below entry. |
| Capital | No leverage. Cap each new order at 10% of equity and 0.5% of trailing median daily traded value. |
| Whole portfolio | At 8% closing drawdown from peak, cancel pending buys and liquidate at the next tradable open. Halt for the rest of that evaluation block. |
| Cost scenario | 20 basis points per side all-in, then 40. Include both entry and exit. These cost scenarios approximate historical fees [8]. |

Set D to twice the mean of the last 14 true ranges. Daily true range is the larger of the high and previous close less the smaller of the low and previous close. Set the entry price limit L to 1.02 times the signal close. With equity E, traded value V and per-side rate c, reserve only available cash. Use integer quantities.

$$
n=\left\lfloor\min\left(\frac{0.005E}{D+2cL},\frac{0.10E}{L},\frac{0.005V}{L}\right)\right\rfloor
$$

## 09 / Execution / Separate prediction from profit

### One signal, two measurements

Signal at close t. The first possible simulated entry is the opening print of t+1. The scheduled sale is the opening print of t+6. This is five open-to-open intervals. Count trading sessions. Never award the gap from the decision close to the entry open.

$$
y^{(5)}_{i,t}=O_{i,t+6}/O_{i,t+1}-1,\qquad
y^{(5),net}_{i,t}=\frac{O_{i,t+6}(1-c)}{O_{i,t+1}(1+c)}-1
$$

**Prediction panel.** Use the same fixed-horizon outcome for all names before stops and gates. Pair it with future benchmark returns on the same timestamps. Constant proportional costs preserve the ranking of these labels. A positive rank correlation alone says nothing about whether trading covers costs.

**Portfolio ledger.** Fill only at a positive-volume opening print within the precommitted buy limit. Cancel unfilled buys. Process exits before entries, keeping a fixed priority. If actual available cash is insufficient, cancel the lowest-priority unfunded orders without resizing from future prices. Charge both sides of any exit and re-entry, including repeats. Report turnover and check a delayed-fill sensitivity.

### Treat losses honestly

Inspect five-minute bars in time order after entry. If a bar opens through a stop, simulate the first tradable open. Otherwise a touch of the stop fills at the stop in the base model. Skip zero-volume prints. Flag locked or missing prices, defer non-executable exits and reconcile any missing held quote. Record adverse overshoot. Realised loss can exceed the planned stop budget.

Do not take a new cohort whose scheduled exit falls outside the evaluation block. Maintain a ledger for final untradeable holdings and unresolved corporate actions. Report missing future labels by factor group. Never turn a suspension into a fictional sale at the previous close.

### What changes in a sizing experiment?

Start with the same ATR sizing for every factor comparison. HAR-RV can later forecast next-session intraday variance from daily, five-session and 22-session averages [10]. Compare with a trailing 20-day variance forecast using the same measurement target. Account separately for overnight gaps. Keep the daily entry lists fixed when comparing sizing. Black–Litterman is outside this research pass.

> Trace one actual buy, one rejected candidate and one losing position from input bars to the cash ledger. Independent shadow trades explain selection. Their P&L cannot be added to portfolio returns.

## 10 / Prediction tests / Does the stock score add information?

### Step 1 · Compute the daily rank information coefficient

For F1 through F4, correlate today's factor ranking with future five-session return rankings across eligible stocks. Use one observation per formation date. Skip constant scores. Report the mean, median, positive-date fraction, valid dates and an uncertainty interval.

$$
IC_{j,t}=\mathrm{Spearman}_{i}(F_{j,i,t},y^{(5)}_{i,t})
$$

On each date, sort names into five approximately equal-sized buckets. Report mean future return per bucket, the top minus bottom spread and the top bucket versus ordinary momentum. Check that results do not depend on one extreme name. The spread is an analytical diagnostic. The simulated strategy stays long or flat.

### Step 2 · Ask the harder conditional question

A stock can look resilient because its beta is low, or look durable because its volatility is low. Within each date, regress forward returns on centred percentile scores and a small set of contemporaneously known controls. Centre each score by subtracting 0.5. Use coefficients in basis points per unit rank.

$$
y^{(5)}_{i,t}=a_t+\sum_{j=1}^{4}b_{j,t}(R_{i,j,t}-0.5)+\gamma_t^{\top}Z_{i,t}+\epsilon_{i,t}
$$

Controls Z are raw 60-day momentum, prior beta, trailing 20-day volatility and log traded value, each converted to a centred rank. Add documented sector effects only if sample size supports them. Skip rank-deficient fits and report the count. Average the daily slopes with equal date weights. A positive conditional slope is evidence of an association beyond these controls.

### Step 3 · Test the actual decision margin

Inside the common F1 shortlist compare the upper and lower thirds of each candidate F2–F4, requiring at least five names per group. Match on F1 and volatility as a second check. For F1, compare within raw-momentum groups instead. Examine five-session returns and worst intraday excursion from the entry open. Show accepted wins, accepted losses, avoided losses and missed winners.

**F5 exception.** F5 has only one value per date. Its cross-sectional IC is undefined. Score it using the dates it blocks, the shadow cohorts it would have admitted, and the paired portfolio series on the next page.

> A high standalone IC, a positive conditional slope and a positive after-cost contribution are different findings. Show all three beside one another.

## 11 / Portfolio tests / What survives after costs?

### One primary comparison

Mark every strategy to market at each session close. Let D be the full portfolio's daily net return less the F1-only selection portfolio's daily net return. Keep F5, the universe, costs, initial capital and risk rules identical. Regress D on the close-to-close broad market return and the return of a plain raw-momentum portfolio. Use simple returns on a common date grid and assume zero cash yield. The plain portfolio uses raw 60-day log momentum, the same positive top-30% screen applied to raw returns, identical risk rules and no gate.

$$
D_t=r^{F,net}_t-r^{B,net}_t=\alpha_\Delta+\beta_m r_{m,t}+\beta_p r^{plain,net}_t+\varepsilon_t
$$

Report mean D and the intercept in daily basis points with a 95% confidence interval. The intercept is conditional on these benchmarks. It does not rule out every style exposure. Require positive mean D and a lower confidence bound above zero for strong evidence on this primary test. A positive estimate with an interval spanning zero is inconclusive.

### Remove one input at a time

| Comparison | Keep fixed and change only this |
|---|---|
| Full minus F1 | Remove its shortlist condition and its ranking weight. Separately replace F1 with raw momentum to isolate the value of residualising. |
| Full minus F2 | Remove the jump penalty. Compare with simple daily maximum-return concentration. |
| Full minus F3 | Remove resilience. Separately substitute immediate shock response alone. |
| Full minus F4 | Remove the recovery score. Test its two legs and the completion bias. |
| Full minus F5 | Admit every otherwise eligible cohort. Compare with the simple rule and cash-adjusted control. |

Renormalise the surviving ranking weights to sum to one. For each omission, define D as full minus the reduced portfolio, with the same benchmark regression. Report fees, turnover, exposure, trades, drawdown, worst 5% of days and months hitting target for both arms. Show a passive equal-weight buy-and-hold basket from initial eligible names, carrying exits and costs.

### The specific test for F3 and F4

Use the same F1, F2 and F5 in four runs. Add neither, F3 only, F4 only, then both. For mean daily net return v, compare v(both) minus v(F3) and v(both) minus v(F4). Also report v(both) minus v(F3) minus v(F4) plus v(neither). This last contrast includes reranking and weight interactions. If the pair adds no value over one component, do not claim independent evidence for both.

## 12 / Inference / How much evidence is enough?

### Do not count bars as independent bets

Five-session outcomes formed on consecutive days share four intervals. Stocks also react to common market shocks. Aggregate cross-sectional evidence to one coefficient per date before estimating uncertainty. For daily IC, daily slopes and portfolio regression intercepts, use Newey–West heteroskedasticity and autocorrelation consistent standard errors with Bartlett weights and 20 session lags as the default [6]. Check five and 40 lags. Report fragility to the choice. Never select the best t-statistic.

$$
\widehat{\mathrm{SE}}(\bar z)=\sqrt{\frac{1}{T}\left[\hat\gamma_0+2\sum_{k=1}^{L}\left(1-\frac{k}{L+1}\right)\hat\gamma_k\right]}
$$

Here z is a date-level statistic, T the number of dates and gamma its lagged autocovariance using divisor T. For a regression use the full HAC covariance of coefficients. Keep dates in exchange-session order. Do not silently compress missing dates into adjacent sessions.

### Guard against false discoveries

**One primary test.** Freeze the portfolio difference on page 11 before validation. Treat the five individual full-minus-omission intercepts as a secondary family. Use two-sided p-values and Holm adjustment at 5% within that family. Sort the five from smallest to largest, compare in turn with 0.05/5, 0.05/4 and so on. Stop rejecting at the first failure [7]. Additional variants are exploratory.

**Paired robustness.** Resample the same consecutive blocks of dates for all strategies and controls. Use 20-session moving blocks, 2,000 replicates and seed 17. Concatenate to the original length and recompute the net difference. Show the 2.5th and 97.5th percentiles. Preserve entire dates across stocks. Report distinct event days, completed trips and independent portfolio cohorts.

| Result | Honest conclusion |
|---|---|
| Positive paired lift, benchmark-adjusted interval above zero and stable sign | Evidence within this universe, period and cost model |
| Positive point estimate with a wide interval | Promising, statistically inconclusive |
| Lower downside risk with no return evidence | Protection only |
| Benefit vanishes after costs, controls or placebo | Unsupported in this specification |

For F5 compare with no gate scaled by the ratio of average invested exposures. Cap scaling at one and report any mismatch. This is an ex-post diagnostic only. Also permute the gate in blocks of five consecutive rebalance decisions, preserving the number blocked, and rerun the ledger to test whether transition timing mattered.

## 13 / Evaluation plan / Freeze before the reveal

### Select the calendar using coverage alone

Illustrative split for complete history through December 2025. Actual coverage is unknown. Use this example only if the final block is genuinely unseen for this hypothesis. If coverage differs, record exact dates before viewing results. Reserve the latest complete untouched period, with an earlier contiguous validation period and enough preceding history for warm-up. Do not force a complex regime model into insufficient history.

| Block | Example | Permitted work |
|---|---|---|
| Design | 2015–2021 | Audit, definitions, warm-up, hand checks and failure modes |
| Validation | 2022–2023 | Evaluate the predefined choices and all controls. Log changes. |
| Final | 2024–2025 | Run frozen comparisons once. Keep all outcomes. |

Carry only past feature and model history across boundaries. Start each evaluation book in cash. Drop any earlier research row whose t+6 exit crosses into the next block. Drop a cohort if its exit is outside its own block. The held-out backtest may update the fixed monthly model using only data already observed at that date. No manual retuning.

### Priority order for the hackathon

**First.** Build a table for every signal date containing the count eligible, count with F1, F2, F3 and F4, count in their intersection, median shock count, trip triggers and completions, and blocked dates. Run this before a profit chart. Sparse F4 coverage can invalidate the whole comparison.

**Second.** Run F1 versus ordinary momentum. Add the intraday scores one at a time, then the joint ranking. Run the F3/F4 four-way test and the F5 controls. Freeze the cost and sizing assumptions. Only add the optional sizing model after core results reconcile.

**Third.** Report all five omissions, the primary return difference, benchmark-adjusted intercept, active exposure, cost stress, failure examples and conditional risk outcomes. Repeat on other starting offsets as diagnostics. Avoid choosing the offset with the highest return.

### If the plan fails

If event coverage fails, show missingness first. A development-only revision may extend the event lookback from 126 to 252 sessions once, tagged as a new version. If still unusable, reconsider F4 before freezing. Always preserve the original outcome. If the HMM adds no value, keep the transparent stability rule as F5 and explain the comparison. A technical or methodological change made after opening the final block makes revised results exploratory.

## 14 / Verification / Acceptance tests for the handoff

| Check | Expected outcome |
|---|---|
| Mutate all prices and volumes after a cutoff | Scores, decisions, HMM probabilities and quantities through that cutoff stay identical. |
| F1 exposure | For 1.00% stock return, 0.60% market, zero intercept and beta 1.5, residual = 0.10 log percentage points. |
| F2 boundaries | Exactly 70 complete candidate windows on a clean 75-bar day. No overnight window. A 9-point jump on scale 2 gives −4.5. |
| F3 timing | With A = +0.70%, B = −0.90% and m = −1%, event score = −0.20. No contribution until all follow-up bars exist. |
| F4 completion | Market 100 to 99 to 99.8 has not recovered to the stated tolerance. A later move to 100 next day cannot complete it. |
| F5 filtering | Filtered stress mass 0.75 with transition probabilities 0.10 and 0.85 gives 0.6625 next-session stress. Swapping state labels must not change q. |
| Cost accounting | Ten shares at 100 sold at 110 with 20 bp per side cost 4.20 in total. Net profit = 95.80. |
| Gap stop | Stop at 95, first executable open at 90. Simulate 90 before costs. Report any risk-budget overrun. |
| Omission integrity | After fixing the common mask, scrambling an omitted score must leave the reduced decisions unchanged. |
| Cash reconciliation | Ending NAV less initial equity equals realised and unrealised P&L plus distributions less all charges. |

### Send to Codex

Read this protocol and the verified development audit. Implement the data contract and factor coverage report first. Return the timestamp convention, benchmark, event counts, feature coverage, one hand-worked example per factor and failed assertions. Keep the final interval sealed. Flag unavailable inputs and continue independent checks.

### Send to Claude Code

Independently derive the expected values above. Review a small synthetic sample and the specification for look-ahead, incomplete events, stale prices, double counting, cohort overlap and incomparable exposure. Distinguish an actual contradiction from a modelling preference. Report the three largest threats and a falsification test for each.

> All numerical examples in this document are constructed checks. No NSE performance estimate has been calculated from the screenshot.

## 15 / Research notes / Sources and limits of inference

The papers below motivate tests. Their results do not establish an edge in this NSE sample. The specific event rules, cutoffs, lookbacks, exposure limits and score combination are proposed design choices. Click each title to open its source.

### Stock selection and market states

[1. Residual Momentum · Blitz, Huij and Martens, 2011](https://repub.eur.nl/pub/22252/). Ranking on residual returns motivates the baseline. Our daily rolling market model uses different horizons and exposures.

[2. Frog in the Pan · Da, Gurun and Warachka, 2014](https://academic.oup.com/rfs/article-abstract/27/7/2171/1578455). Motivates comparisons of continuous and concentrated return paths. The half-hour deletion statistic is a project hypothesis.

[3. Realized Semibetas · Bollerslev, Patton and Quaedvlieg, 2022](https://public.econ.duke.edu/~boller/Papers/Semibeta.pdf). Distinguishes types of signed market co-movement. It also cautions against assuming defensive behaviour always carries a return premium.

[4. Momentum Crashes · Daniel and Moskowitz](https://www.nber.org/papers/w20439). Motivates state-dependent analysis. Their evidence concerns momentum strategies that differ from this long-only basket.

[5. Inference in Hidden Markov Models · University of Toronto](https://www.cs.toronto.edu/~axgao/cs486686_f21/lecture_notes/Lecture_14_on_Hidden_Markov_Models_1.pdf). Filtering, prediction and smoothing have different information sets.

### Inference and inputs

[6. Newey and West · HAC covariance estimation](https://www.nber.org/papers/t0055). See also the [statsmodels implementation](https://www.statsmodels.org/stable/generated/statsmodels.stats.sandwich_covariance.cov_hac.html) for the equally spaced observation assumption.

[7. Multiple comparisons · R statistics manual](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/p.adjust.html). Holm adjustment. See [Harvey, Liu and Zhu](https://www.nber.org/papers/w20592) for the risk of testing many proposed return factors.

[8. NSE transaction tax circular · effective October 2024](https://nsearchives.nseindia.com/content/circulars/FATAX63809.pdf). A reference point for delivery tax on each side. Verify the full historical schedule for a detailed cost reconstruction.

[9. 360 ONE WAM · FY2023–24 annual report, corporate information](https://www.360.one/Content/Investors/360_ONE_WAM_Annual_Report_FY-2023-24.pdf#page=273). Source for the listing-date exception. The screenshot does not establish why earlier rows appear.

[10. Corsi · A Simple Approximate Long-Memory Model of Realized Volatility](https://doi.org/10.1093/jjfinec/nbp001). Basis for the optional multi-horizon volatility model.
