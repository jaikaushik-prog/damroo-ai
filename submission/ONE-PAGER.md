# Fortitude | Two stocks gained 12%. One slot remains.

**Jai Kaushik** · [Watch the 3:29 demo](https://fortitude-demo-jai.tanmandrill64.chatgpt.site) · [Backtest report](BACKTEST-REPORT.md)

**The decision.** Choose A, B or cash for a ₹10 lakh portfolio before seeing the outcome. In the synthetic example, B wins. Remove the penalty for relying on a single burst of gains and A takes the lead. Replay B’s exit and the ₹95 stop becomes a ₹92 sale. The ₹5,000 risk budget becomes a ₹7,545.60 loss after costs.

**Four factors rank stocks. A fifth can block the trade.** Fortitude uses five-minute NSE equity data. F1 shortlists the top 30% by market-adjusted momentum. F2 penalises dependence on one 30-minute burst. F3 checks relative strength 30 minutes after a market shock. F4 asks how much strength remains when the market recovers to its starting point. F5 checks volatility and breadth before allowing new positions.

**Risk and execution.** Every BUY, HOLD, SELL or STAY OUT has a recorded reason. Enter next session, hold up to ten names at 10% each and budget 0.5% of capital per trade with a two-ATR stop. Exit after five sessions or earlier on a stop. An 8% closing drawdown triggers liquidation and a permanent halt. Gaps can exceed both loss limits.

**The weighting experiment.** My submitted system, W0, gives F1–F4 equal votes. Both F3 and F4 measure resilience, so I tested a variant, WG, that gives them one shared vote. I fixed the rules before a single 2022–23 validation run.

| Net after costs | 2016–21 strict | 2016–21 relaxed | 2022–23 strict | 2022–23 relaxed |
|---|---:|---:|---:|---:|
| Ordinary momentum | −7.06% | −5.44% | −2.10% | −5.68% |
| W0 equal weights | −8.48% | −8.69% | −1.73% | −4.38% |
| WG group weights | +24.29% | −9.17% | **+2.65%** | +1.27% |

The two rules require 60 or 58 paired observations over 60 sessions. Entry at 09:20 IST, 20 basis points per side, no extra slippage.

**Validation.** WG beat both comparators in all 24 settings and made money in 11. Its primary lead over W0 was 4.38 percentage points. The 95% interval for the average daily lead includes zero. W0 and WG each met the 1% monthly target in 3 of 24 months. Their largest drawdowns were 8.16% and 8.25%. All 120 portfolios halted.

**Limits and scope.** We assume fills. Missing prices, survivorship, unverified adjustments and liquidity limit the evidence. The 2024–25 performance reserve remains sealed. We lacked continuous data for a regime model. I deferred adaptive weights and volatility forecasts to test simpler rules first.

## AI log

**My role.** I made every final product and research decision. I chose the factors, risk limits, data releases and benchmarks. I designed and built the studies with Codex, drafted and edited the submission documents with AI assistance, and narrated the demo.

**AI contributions.** ChatGPT helped plan the research and edit the demo. Codex implemented the engine, studies and dashboard. Claude Code audited results, wrote independent tests and assisted with documentation drafts. The trading rules run without a language model.

**Corrections and decisions.** A gap in the market index distorted later scores. We fixed it and added a regression test. I rejected using a bar’s final volume to justify a trade at its open and kept W0 as the submission after seeing WG’s gains. The [full AI log](../AI_LOG.md) and [decision record](../DECISIONS.md) document the other corrections.
