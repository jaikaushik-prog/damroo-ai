# Fortitude | 90-second demo script

**Position.** Fortitude is portfolio intelligence for evaluating momentum decisions. It shows why a stock was chosen, what the risk rules did, and whether the method has held up historically. It is not presented as a profitable strategy.

The brief asks for "a short demo" and sets no length. Ninety seconds is our choice, matched to the dashboard's guided tour. **The recording is pending.**

## Setup

1. Start the dashboard with the [quickstart](../README.md#quickstart) and open <http://127.0.0.1:5176/>.
2. Choose **Guide → Start 90-second tour**. It resets to Case 02 at 20 bp and shows `90s · 01/08`.
3. Use the green button at the top right to move on. Keep the **Synthetic demonstration** and **Simulation** labels in frame.

## Script

| Time | Step and action | Say |
|---|---|---|
| 0–10 s | 1 · Desk. Choose **Stock B** | "Two stocks, both up twelve percent, and one slot left. We pick B. This case is synthetic." |
| 10–21 s | 2 · **Check ranking**, then **Omit F2** | "A made its gain in one jump. B climbed steadily, so the full ranking prefers B. Remove that factor and the choice flips to A." |
| 21–30 s | 3 · **Inspect paths** | "After a market shock, A looks stronger at first. Thirty minutes later, B leads." |
| 30–37 s | 4 · **Assess risk** | "Size is capped by planned loss. But a stop can't guarantee a price." |
| 37–50 s | 5 · **Review decision**, then **Reveal result** | "Here's the proof. The stop was ninety-five and the sale was at ninety-two. The book lost nearly ten thousand eight hundred rupees, three times what F1 alone lost." |
| 50–59 s | 6 · **Next vote**, **Stock B**, **Reveal result** | "Next case. We vote B again, but the market gate blocks every order. It stays in cash and misses a small gain." |
| 59–69 s | 7 · **Check history** | "Now real history. Over 110 decisions, our four-factor ranking trailed F1 by thirteen basis points. That's inconclusive." |
| 69–81 s | 8 · **View portfolio** | "With costs and assumed fills, the system lost eight and a half percent. The drawdown rule stopped it in September 2018." |
| 81–90 s | **Verdict** | "It lost in all forty-eight settings, and we show that. The final unseen test hasn't been run." |

## What exists and what is pending

| Status | Item |
|---|---|
| Works now | Five dashboard screens, three synthetic cases, the guided tour, gross historical diagnostics, and the C3C historical portfolio simulation with all 48 settings |
| Pending | The demo recording |
| Pending | Validation (2022–2023), reserved evaluation (2024–2025) and the data adapter both need |

## Lines to avoid

- "Beats the market", "generates alpha" or "proven out of sample".
- "The stop limits the loss to 0.5%". That is a planned budget, and gaps can exceed it.
- "Real trades". Every historical fill is assumed.
- Any gain from removing F3 or F4 on its own. F3's omission reversed with the coverage rule, and F4's with a five-minute timing change.
- The +7.78% diagnostic without the halt as if it were a result. F1 alone did better in the same diagnostic.

**Sources.** Synthetic figures: [case guide](../examples/dashboard/README.md) and [dashboard guide](../dashboard/README.md). Historical figures: [R3B](../Fortitude-R3B.md) and [C3C](../Fortitude-C3C.md). Rupee amounts are rounded when spoken: the exact book loss is ₹10,785.60, against ₹3,600.00 for F1 alone. The timing has not been rehearsed.
