# C5B validation aggregate

[`dashboard.json`](dashboard.json) covers **1 January 2022 through 31 December 2023 IST**. Jai approved this exact export for publication. [C5B](../../Fortitude-C5B.md) produced it from the single C5A historical simulation with [C4C at 75ee3d9](https://github.com/jaikaushik-prog/damroo-ai/commit/75ee3d93243b317457b5dccdf2904cf000d642c6), following [R5A](../../Fortitude-R5A.md). The saved results passed S3B reconciliation and R5D verification.

## Reading `fortitude.c5b.validation.v1`

- `books` contains W0, WG, B, M and MG across 24 settings. Match by arm, coverage minimum, execution time, fee, slippage and sizing. Index `monthly_return` and `monthly_pnl` by `months`. Returns are fractions and P&L uses starting NAV 100. Nulls mean unavailable.
- `comparisons` gives paired differences and available uncertainty estimates. The primary comparison is WG minus W0 at 60/60, 09:20 IST, 20 bp per side and zero added slippage. `coverage` includes separate hypothetical selection diagnostics.

## Interpretation

All 120 portfolios had missing closing marks and triggered the permanent drawdown halt. Cash months remain included. The primary 95% interval for the daily spread includes zero. Results are provisional and descriptive. Assumed fills, as-stored prices, survivorship and unverified economic adjustments limit interpretation. The export excludes reserved evaluation.

File SHA-256 is `38d145daebfc734b679a402c4a254ae4a396dd3c79628f1ebc448ad6487a00b8`.
