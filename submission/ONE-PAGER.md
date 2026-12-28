# Fortitude | One-page design note

*Draft for Jai's review. Development evidence only. [Full report](BACKTEST-REPORT.md)*

**Question.** When NSE stocks show similar momentum, does the five-minute path show which one is more fragile?

**Design.** Five inputs, each with a stated way to fail. F1 is market-adjusted 60-session momentum. F2 penalises gains concentrated in one half hour. F3 measures defence that lasts 30 minutes after a market shock. F4 measures strength kept over a market fall and recovery. F5 is a market volatility and breadth rule that admits or blocks new entries. F1 screens the top 30%, F1–F4 vote equally, and at most ten names are held for five sessions. Every decision is BUY, HOLD, SELL or STAY OUT with a reason.

**Result.** In the primary 2016–2021 development simulation the full system **lost 8.48%** after costs. It trailed F1 alone by 1.09 points and ordinary momentum by 1.43, met the 1% monthly target in 2 of 65 months, and halted in September 2018. We have not shown that the path inputs improve selection.

**Risk controls.** A 10% position cap, a 0.5% planned risk budget, a two-ATR stop, a 2% entry limit, no leverage, and a permanent halt after a confirmed 8% drawdown. These limit planned risk, not realised loss: 18 of 172 sales lost more than their budget, and maximum drawdown reached 8.67%.

**Assumptions.** Signals use completed sessions and trade at the next session's 09:20 bar close. Costs are 20 bp per side, stressed to 40 bp plus 10 bp slippage. Prices are used as stored, and fills are assumed.

**Limitations.** Historical index membership, corporate-action adjustments, rupee turnover and executable liquidity are unverified, and survivorship bias is likely. Eighteen sessions are missing. With verified inputs required, the stricter C3B study could admit no trades at all.

**Omitted.** The hidden Markov regime model, volatility-forecast sizing, adaptive weights and Black–Litterman were deferred in favour of simple rules. Validation (2022–23) and the reserved period (2024–25) are **unopened for performance**. An early quality scan did read the reserved files, so we do not call them pristine.

**AI use.** ChatGPT helped with research design and coordination. Codex sessions built the engine, studies and dashboard. Claude Code wrote independent tests and this draft. The [AI log](../AI_LOG.md) records each milestone. No AI model makes trading decisions in the product.

**AI mistakes we caught.**
- A proposed fill rule used a bar's final volume to choose its opening fill, which is look-ahead. It was rejected.
- The factor engine carried an index gap into later valid levels. It was fixed with a regression test.
- A review claimed overlapping returns always multiply variance by five. It was corrected.
- An assistant hard-reset local `main`, against our working rules. Only its own unpushed commit was discarded, and a backup was kept.

**Human decisions.** Jai set the event rules and amended one (AS3), chose the coverage standard, kept the simple gate, fixed F versus F1 as the primary comparison, limited work to development data, and required adverse results to be kept. See [DECISIONS.md](../DECISIONS.md).
