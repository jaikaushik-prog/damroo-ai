# Fortitude | Design, limits and AI log

**Question.** When NSE stocks show similar momentum, does the five-minute price path show which one is more fragile?

**Design.** Five factors make one decision. **F1** market-adjusted momentum screens the top 30%. **F2** penalises gains made in one half hour, because a single burst may not last. **F3** rewards strength that survives 30 minutes after a market shock. **F4** rewards strength kept after the market falls and recovers. F1–F4 vote equally. **F5**, a volatility and breadth rule, admits or blocks new positions. Up to ten stocks are bought the next session and sold five sessions later. Every BUY, HOLD, SELL or STAY OUT has a recorded reason.

**Targets and limits.** We target 1% a month. Each trade has a 0.5% planned loss budget, a two-ATR stop and a 10% position cap. An 8% portfolio drawdown stops trading permanently.

**Result, 2016–2021 development data.** The system **lost 8.48%** after costs. Half its sales were profitable, its largest drawdown was 8.67%, and it met the target in 2 of 65 months. F1 alone lost 7.39%. We have not shown that the other factors help.

**Experiment, not our submitted system.** Giving F3 and F4 one shared vote returned **+24.29%** under the strict data rule and **−9.17%** under the relaxed one. About 80% of its strict lead over our system came after our system had halted. We kept equal votes.

<!-- EVAL one-pager: replace the first sentence below when Jai has reviewed the validation result. Keep the second. Recheck that it prints on one page -->
**Limits.** Validation on 2022–2023 **has been run once and its result is awaiting review**. The 2024–2025 test is still sealed. Fills are assumed, and stock histories, price adjustments and liquidity are unverified. The sample probably favours companies that survived. Eighteen sessions are missing. Gaps can exceed the loss budget, and 18 of 172 sales did.

**Left out, and why.** A hidden Markov regime model had too little unbroken data to train on. Volatility-forecast sizing and adaptive weights were held back until the simple version was tested. Restarting after a halt has only been tested on invented prices. Black–Litterman needs return forecasts we cannot justify. Live trading was never in scope.

## AI log

**Used for.** ChatGPT helped with research design and coordination. Codex built the engine, studies and dashboard. Claude Code wrote independent tests, audits and these documents. No AI model makes trading decisions in the product.

**What it got wrong**
- The factor engine carried a gap in the market index into later valid prices.
- A review said overlapping returns always multiply variance by five. They do not.
- An assistant reset the local `main` branch, against our working rules. A backup was kept.
- An earlier draft of our report said removing F4 made "little difference". An audit showed the result swings from −8.07% to +34.34% with a five-minute change.

**What we changed or rejected**
- Rejected a fill rule that used a bar's final volume to choose its opening trade, which is look-ahead.
- Fixed the index-gap bug and added a regression test.
- Rejected switching to better-looking versions after seeing their gains.
- Jai amended one event rule, kept the simple F5 rule, fixed F1 alone as the main comparison and required losing results to be kept.

Full record: [AI log](../AI_LOG.md) · [Decisions](../DECISIONS.md) · [Backtest report](BACKTEST-REPORT.md)
