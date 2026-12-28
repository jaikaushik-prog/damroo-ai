# Fortitude | 90-second demo script

**Position.** Fortitude is portfolio intelligence for evaluating momentum decisions. It shows why a stock was chosen, what the risk rules did, and whether the method has held up historically. It is not presented as a profitable strategy.

The 90-second length comes from [TASKS.md](../TASKS.md). Confirm the official limit on the portal.

## Setup

1. Start the dashboard using the [quickstart](../README.md#quickstart). Click **Reset demo**, then select **Case 02** at **20 bp**.
2. Open the [backtest report](BACKTEST-REPORT.md#primary-result) in a second tab. The dashboard does not show the C3C portfolio result yet.
3. Keep the amber **Synthetic demonstration** label in frame during the case.

## Script

| Time | On screen | Say |
|---|---|---|
| 0–12 s | Desk, Case 02 | "Two stocks, both up twelve percent. One slot left. Momentum alone can't separate them. Fortitude asks how each one got there. This case is synthetic." |
| 12–28 s | Stocks, then **Omit F2** | "Stock A made its gain in one jump. Stock B climbed steadily, so the full ranking picks B. Remove that one factor and the choice flips to A. You can see exactly what drove the decision." |
| 28–45 s | Desk, vote, then **Reveal execution** | "We buy B at one hundred with a stop at ninety-five. It gaps down and sells at ninety-two. The ticket loses seven thousand five hundred and forty-five rupees. The stop cut the position, but it couldn't guarantee the price." |
| 45–57 s | Review, **Reveal decision attribution** | "The whole book loses ten thousand seven hundred and eighty-five. Using F1 alone would have lost only three thousand six hundred. Here, our extra factors made things worse, and the review says so." |
| 57–72 s | **Check history** | "Does that happen in real data? Across 110 measured development decisions, four factors trailed F1 by thirteen basis points on average. The interval includes zero, so it's inconclusive." |
| 72–85 s | Report tab, primary result | "In a separate simulation with costs and assumed fills, the full system lost eight and a half percent. Its drawdown rule stopped trading in September 2018." |
| 85–90 s | Report tab | "Fortitude shows when a momentum idea hasn't earned your capital. The final test period is still unopened." |

## What exists and what is planned

| Status | Item |
|---|---|
| Works now | Five dashboard screens, three synthetic cases, 20 and 40 bp runs, blind vote and reveal, factor omission, stress controls, printable memo, and R3B gross historical diagnostics |
| Works now, outside the dashboard | C3C simulation as a [report](../Fortitude-C3C.md) and [reviewed JSON](../examples/c3c/aggregate.json) |
| Planned, D4 | Showing C3C portfolio results in the dashboard. At `51b166a` its [interface](../dashboard/src/evidence/portfolio.ts) is an empty "Pending" state |
| Not run | Validation and reserved evaluation |

If D4 lands and is checked before recording, show the C3C result there instead of in the report tab. Do not describe it as working before then.

## Lines to avoid

- "Beats the market", "generates alpha" or "proven out of sample".
- "The stop limits the loss to 0.5%". That is a planned budget, and gaps can exceed it.
- "Real trades". Every historical fill is assumed.
- Quoting the +7.78% halt-free diagnostic as a result. F1 alone did better in the same diagnostic.
- Quoting the +31.19% result without F3 on its own. It turned into −7.79% under the other coverage rule.

## Alternative risk example

**Case 03** shows the market gate blocking all orders. At 20 bp it gave up an ₹891 gain. At 40 bp it avoided a ₹2,594.18 loss. Both outcomes are synthetic.

**Sources.** Synthetic figures: [case guide](../examples/dashboard/README.md) and [dashboard guide](../dashboard/README.md). Historical figures: [R3B](../Fortitude-R3B.md) and [C3C](../Fortitude-C3C.md). Spoken rupee amounts drop the paise. The timing has not been rehearsed.
