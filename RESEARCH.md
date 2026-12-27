# Fortitude | Research brief

**Decision.** Trade NSE cash equities in a historical simulation, long or flat. Aggregate five-minute OHLCV into daily records, retaining intraday features. Compute decisions after a completed session, simulate execution no earlier than the following tradable session. SELL exits a long. Record the reason for every buy, sale and rejection.

**Hypothesis.** Among comparable momentum leaders, stocks whose strength survives a large interval being removed and persists after market shocks may offer better after-cost downside outcomes. The signal can fail. The study must make that failure observable.

### Exactly five decision inputs

| Input | Proposed measurement | Main alternative explanation |
|---|---|---|
| F1 Residual momentum | Accumulated return after removing market exposure using a past-only beta. Include a sector control only with verified historical sector data. | A disguised market or industry bet |
| F2 Momentum durability | Recalculate momentum after deleting its strongest contiguous 30-minute contribution. Keep overnight returns separate. Compare with random interval removal. | Concentrated news can be genuine information |
| F3 Persistent resilience | Follow stock residuals through prior large market declines and the next 30 minutes. Penalise relative gains that quickly disappear. | Stale prices and low beta |
| F4 Recovery asymmetry | Measure stock residual return over previously completed downward market excursions that return near the initial market level. | Rare events and redundancy with F3 |
| F5 Market stability | Estimate the next session's stress probability from a market-level HMM. Compare with a transparent breadth and realised volatility rule. | State instability or a complicated volatility threshold |

Start with a transparent equal-weight average of the four stock scores after aligning direction and cross-sectional scale. Apply F5 to absolute entry eligibility. The same additive number for every stock cannot change their rank. If F3 and F4 repeat the same signal, evaluate one predefined replacement using volume participation on development data only. Keep the final system at five inputs.

### What the models own

- HMM supplies F5. Fit scaling and parameters on past observations, label states consistently, filter through the decision date and forecast one step forward. Never use a future-informed state path. Compare against a simple regime rule first.
- HAR-RV forecasts risk for sizing. Compare against 20-session historical volatility at a common horizon and consistent units. Account for overnight moves. Keep a simple fallback. Sizing, exposure limits and stops apply after the trade signal.
- Black–Litterman is deferred. Consider it only with defensible expected-return views, uncertainties and a working multi-stock portfolio. A raw factor percentile is not an expected asset return.
- No live data, live orders, AI-generated trade decisions or performance claims from synthetic examples.

### Minimum evidence

Use at least two years of daily history in one market and product. Choose chronological design, validation and untouched final periods before assessing performance. Record the source, universe, corporate actions, survivorship limits and exclusion counts. Special sessions, missing bars, duplicate timestamps, pre-listing data and zero-volume observations need explicit handling. The screenshot's headers are date, open, high, low, close, volume. The time convention remains unverified. Quarantine the apparent 2015 history labelled 360ONE pending a vendor explanation. The [issuer's financial statements](https://www.360.one/Content/Investors/360_ONE_WAM_Annual_Report_FY-2023-24.pdf#page=273) report listing on 19 September 2019.

Compare against ordinary momentum and buy-and-hold on common dates and costs. Run five omissions, cost stress, simpler regime and simpler sizing controls. Predefine the primary endpoint and any exposure adjustment so lower exposure alone cannot be sold as selection skill. Report realised exposure, turnover and trade counts. Include monthly net profit and return, win rate, worst drawdown, target attainment, risk overrides and gap losses. Record the target and loss limits before seeing outcomes.

**Hackathon deliverables.** Reproducible code with setup, a historical backtest report, short demo, and one page total on design, limits, omissions and truthful AI use including errors and changes. Prepare to explain and modify code in 15 minutes. The brief allocates 25 points each to decision quality and backtesting, 20 to code, 15 to risk and 15 to explanation.
