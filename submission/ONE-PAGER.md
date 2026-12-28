# Fortitude | Design, limits and AI log

**Question.** When NSE stocks show similar momentum, does the five-minute price path show which one is more fragile?

**Design.** Five factors make one decision. **F1** market-adjusted momentum screens the top 30%. **F2** penalises gains made in one half hour, because a single burst may not last. **F3** rewards strength that survives 30 minutes after a market shock. **F4** rewards strength kept after the market falls and recovers. F1–F4 vote equally. **F5**, a volatility and breadth rule, admits or blocks new positions. Up to ten stocks are bought the next session and sold five sessions later. Every BUY, HOLD, SELL or STAY OUT has a recorded reason.

**Targets and limits.** We target 1% a month. Each trade has a 0.5% planned loss budget, a two-ATR stop and a 10% position cap. An 8% portfolio drawdown stops trading permanently.

**Development result, 2016–2021.** Our original system, W0, **lost 8.48%** after costs. Half its sales were profitable, its largest drawdown was 8.67%, and it met the target in 2 of 65 months. F1 alone lost 7.39%, so we have not shown that the other factors help.

**Experiment, not our submitted system.** WG gives F3 and F4 one shared vote. It returned **+24.29%** under the strict data rule and **−9.17%** under the relaxed one. About 80% of its strict lead came after W0 had halted. We kept equal votes.

**Validation result, 2022–2023.** Run once, with rules fixed first. W0 **lost 1.73%** and trailed F1 alone (−0.36%). WG **gained 2.65%**, or 1.27% under the relaxed rule, but the main 95% interval for its lead over W0 includes zero. At double the fee it made money in 1 of 12 settings. Both hit the loss limit by February 2023 and met the target in 3 of 24 months. The 2024–2025 test is sealed.

**Limits.** Fills are assumed, and stock histories, price adjustments and liquidity are unverified. The sample probably favours companies that survived. Some sessions are missing. Gaps can exceed the loss budget, and did on 18 of 172 development sales and 12 of 140 in validation.

**Left out, and why.** A hidden Markov regime model had too little unbroken data to train on. Volatility-forecast sizing and adaptive weights were held back until the simple version was tested. Restarting after a halt has only been tested on invented prices. Black–Litterman needs return forecasts we cannot justify. Live trading was never in scope.

## AI log

**Used for.** ChatGPT helped with factor ideas, research design and coordination. Codex built the engine, studies and dashboard. Claude Code wrote independent tests, audits and these documents. AI also drafted several decisions that Jai then accepted. No AI model makes trading decisions in the product.

**What Jai decided.** Which data to release and when, the equal-vote system and simple F5 rule, the main comparisons, and to keep losing results.

**What it got wrong**
- The factor engine carried a gap in the market index into later valid prices.
- A review said overlapping returns always multiply variance by five. They do not.
- An assistant reset the local `main` branch, against our working rules. A backup was kept.
- An earlier draft of our report said removing F4 made "little difference". An audit showed the result swings from −8.07% to +34.34% with a five-minute change.

**What we changed or rejected**
- Rejected a fill rule that used a bar's final volume to choose its opening trade, which is look-ahead.
- Fixed the index-gap bug and added a regression test.
- Rejected switching to better-looking versions after seeing their gains.
- Jai tightened one event rule that AI had drafted.

Full record: [AI log](../AI_LOG.md) · [Decisions](../DECISIONS.md) · [Backtest report](BACKTEST-REPORT.md)
