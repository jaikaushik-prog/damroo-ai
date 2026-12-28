# Fortitude R5A · Pre-validation protocol

**Both blocks remain sealed. This protocol grants no access or execution authority.** W0 remains the original baseline. The primary comparison is fixed challenger WG minus W0 after costs.

| Inclusive IST block | Prefix for features only | Purpose |
|---|---|---|
| Validation · 2022-01-01 through 2023-12-31 | Development | Report every comparison, including losses. No model selection. |
| Reserved · 2024-01-01 through 2025-08-26 | Development plus identical approved validation history | Separate replication after validation review and final freeze. No tuning or follow-up diagnosis. |

Before validation, record the source or unavailability of a fresh extension under [P02](Fortitude-P02.md). C1 inspected quality and two bonus windows, limiting the supplied reserve to an outcome-blind claim. Each block requires Jai's separate preparation and one-run approvals under [C4C](Fortitude-C4C.md). Preserve failures and receipts. Never pool blocks or promote sensitivities. Disclose deviations and withhold replication claims if rules change.

## Frozen comparison

Use C4C at `aeff7399f03f92a0f964b16c9f87300b48092246`, [R4C](r4c/PROTOCOL.md) ranking and [C3C](examples/c3c/PROTOCOL.md) execution with C4B's trim correction. Bold settings are primary.

- Keep the provisional prior-basket reference, unranked pool and ≥60 joint names. Use **60/60** for F1 with 58/60 sensitivity. F2 keeps 54/60. Require ≥12 F3 and ≥8 F4 observations in 126 regular sessions.
- Keep positive F1 among the top ⌈0.30N⌉. Select up to ten by local midrank votes in F1–F4 order. W0 uses (1,1,1,1) and WG (2,2,1,1). B takes the highest F1 scores. Break ties by ascending stable key. M and MG use positive raw momentum. Only M bypasses simple F5 veto or insufficient history. Missing current evidence blocks all new risk. Preserve exits.
- Reset each book to 100 cash without inherited positions or halt. Preserve warm-up, outages and the absolute signal phase `i % 5 = 4`. Allow a prior-close signal with t+1 entry and t+6 exit both inside the block. No forced terminal sale. Cross completed closes **09:20** and 09:25 with **20** and 40 bp fees and **0**, 5 and 10 bp adverse slippage per executed side.
- Retain fractional ATR14 sizing, 0.5% risk, 10% cap, 102% limit, priority and netting. Same-instant sales cannot fund buys. Cancel missing entries, defer missing exits. Two-ATR stops sell at the next traded close after a subsequent-bar touch. Confirmed NAV ≤92% of peak permanently blocks new risk. Begin liquidation at the next session's designated time. Retain cash days.

## Codex 1 · Required tables per block

Reconcile private [`fortitude.c4c.aggregate.v1`](fortitude/c4c/report.py) against the receipt and approval record. Verify historical provenance, block, prefix, revision, runtime, release, engine and aggregate digests, calendar, first index, coefficients and starting NAV. Join by column labels and row index. Compare at export precision and retain nulls. Publish reviewed summaries only.

| Table | Required fields and checks |
|---|---|
| Coverage | Scheduled signals, boundary rejections, panels and in-bounds panels by policy. Gates sum to in-bounds panels. Each book's decision reasons sum to scheduled signals. Orders equal selected less missing ATR and pending skips. Reconcile one outcome per order, separating trims from exact rolls. |
| Books | 24 settings × 5 arms (W0, B, M, MG, WG) = 120 unique ATR books. Status, invested cohorts, fills, rejections, stops, stale days, daily pairs, unresolved holdings, halt date, ending NAV and net return. For settled books check gross − fees − slippage = ending NAV − 100. |
| Risk and months | Worst confirmed peak-to-trough drawdown, mean marked exposure, two-sided turnover per starting 100, annualized sample volatility (√252), zero-rate Sharpe. Monthly P&L, returns, positive months and ≥1% hits per measured month including flat cash months. Show missing counts, full-month rates and partial August 2025 separately alongside C4C's overall rate. |
| Matched selection | Pre-gate WG versus W0 changed sets and pure reorders per in-bounds panel, additions per WG slot. Per policy and clock, complete + missing = simple admits. Compare WG with W0, B and M on identical complete four-basket dates including unchanged choices. Subtract equal-date means in bp per ten slots for `gross`, `limit`, `net_20` and `net_40`. Empty and limit-rejected slots earn zero where applicable. No extra slippage, sizing, stops or halt. |
| Contrasts | Reconcile 24 difference rows and 72 halt splits. Also derive W0−B and W0−M. Pair within setting. Show differences in returns, costs, risk, activity and hit rates with both denominators. |

## Decision rules

**Economics.** Profit requires terminal NAV / 100 − 1 > 0. Zero is flat. Positive WG minus comparator in percentage points means lift even if both lose. Profitable improvement requires both profit and lift over W0. Report B and M separately. Positive matched gross lift indicates better observed choices. Check persistence after limits and fees. No complete dates means unavailable. Endpoints alone cannot establish fills or skill.

**Fragility.** Show both policies side by side. Flag loss of profit or lift across coverage, costs or clocks. Following [R4D](Fortitude-R4D.md), show the NAV gap through the first confirmed halt close before liquidation and the remaining change. Flag leads emerging only afterward, ties, absent triggers and missing splits. Repeat for WG 60/60 minus WG 58/60 at reference execution. Timing cannot establish causation. Compare exposures and flag a lead erased by subtracting the signed monthly P&L difference with greatest magnitude on fixed paths.

**Uncertainty.** Follow [P03 §§11C–12](Fortitude-P03-Five-Factor-Protocol.md) and [R4C inference](r4a/inference.py). Use `primary_nav` by book index, five reference paths per policy. Pair adjacent confirmed daily simple returns in bp. Count usable and nonzero differences. Exclude the initial cash-to-close step from daily inference. Report mean and two-sided 95% Bartlett HAC interval at 20 live lags (5/40 checks). Preserve gaps. Use 2,000 paired bootstrap replicates with moving blocks of 20 live sessions, seed 17, truncating to sample length. Resample controls jointly, refit and report 2.5/97.5 percentiles.

**Statistical superiority.** Validation is descriptive. For the reserved primary setting, test WG−W0, then WG−B, then WG−M. Stop formal claims at the first failure or unavailable test. Publish all estimates. Require positive terminal lift, positive mean daily lift and a positive lower 95% HAC bound for the intercept regressing the difference on daily prior-basket market returns and net MG (net M against M). Use full covariance.

**C4C v1 lacks the daily market control, dated matched differences and daily exposures.** Adjusted superiority, matched intervals and equal-exposure comparisons are unavailable from v1 alone. Raw intervals cannot substitute. Dated selection inference would require four-cohort HAC lags and paired four-cohort blocks on the scheduled grid.

Withhold intervals below 20 usable observations and bootstrap bounds below 1,900 valid draws. Flag singular controls, sparse investments, long halts and single-episode dominance as insufficient evidence. Treat `partial_marks` as provisional. Suppress unresolved terminal outcomes and dependent comparisons. Never bridge gaps or infer common membership across policies. Identity, actions, survivorship, liquidity units and assumed fills limit economic interpretation.
