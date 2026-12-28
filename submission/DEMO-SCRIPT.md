# Fortitude | 90-second demo script

**Position.** Fortitude is portfolio intelligence for evaluating momentum decisions. It shows why a stock was chosen, what the risk rules did, and whether the method has held up historically. It is not presented as a profitable strategy.

The brief asks for "a short demo" and sets no length. Ninety seconds is our choice. The script follows the dashboard's [ten-step tour](../dashboard/README.md#90-second-presenter-guide). **The recording is pending.**

## Setup

1. Start the dashboard with the [quickstart](../README.md#quickstart) and open <http://127.0.0.1:5176/#tour>. On Windows you can double-click `Start-Fortitude.cmd` in `dashboard/dist` after a build instead. It opens the tour for you.
2. Check for `90s · 01/10` at the top right. If it is missing, choose **Guide → Start 90-second tour**.
3. Record at 1440×900 or 1920×1080, full screen, 100% zoom.
4. Move on with the highlighted button at the top right. Nothing advances by itself. Keep the **Synthetic** and **Simulation** labels in frame.

## Script

| Time | Step and action | Say |
|---|---|---|
| 0–9 s | 1 · Portfolio Desk. Vote **Stock B** | "Two stocks, both up twelve percent, and one slot left. This case is synthetic. We vote for B." |
| 9–18 s | 2 · **Check ranking**, then **Test without F2** | "A made its gain in one jump, so the ranking prefers B. Remove the durability factor and the choice flips to A." |
| 18–27 s | 3 · **Inspect paths**, then **Advance 30 min** | "In a market shock, A looks slightly stronger at first. Thirty minutes later, B is well ahead." |
| 27–33 s | 4 · **Assess risk**. Move the sale price below the stop | "Planned loss caps the size, but a price gap can exceed it." |
| 33–44 s | 5 · **Review decision**, then **Reveal result** | "That happens here. The stop was ninety-five and the sale was at ninety-two. The whole book lost nearly ten thousand eight hundred rupees." |
| 44–55 s | 6 · **Next vote**, **Stock B**, **Reveal result** | "New case. We vote B again, but the market gate blocks every order. The book stays in cash and misses a small gain." |
| 55–62 s | 7 · **Check history** | "Now real history. Before costs, our ranking trailed F1 alone by thirteen basis points. That's inconclusive." |
| 62–70 s | 8 · **View portfolio** | "With costs and assumed fills, the system lost eight and a half percent and halted in 2018." |
| 70–83 s | 9 · **Explain loss** | "Falling prices and fees caused that loss. The halt then kept us in cash. Without it, returns improve, but drawdown gets deeper and we still trail simpler momentum." |
| 83–90 s | 10 · **See verdict** | "We lost in all forty-eight settings. There's no proven edge, and the final unseen test hasn't been run." |

<!-- EVAL demo: change the last spoken line only after a released result. The dashboard label "Reserved evaluation: Sealed" must change with it. -->

## What exists and what is pending

| Status | Item |
|---|---|
| Works now | Five dashboard screens, three synthetic cases, the ten-step tour, the historical stock-choice study, the historical portfolio simulation with all 48 settings, and the loss diagnosis |
| Not in the dashboard | The group-balanced experiment and the recovery policy. The dashboard names both and marks their results as disabled |
| Pending | The demo recording |
| Pending | Validation (2022–2023) and reserved evaluation (2024–2025) |

## Lines to avoid

- "Beats the market", "generates alpha" or "proven out of sample".
- "The stop limits the loss to 0.5%". That is a planned budget, and gaps can exceed it.
- "Real trades". Every historical fill is assumed.
- "+24.29%" without "−9.17%" in the same sentence. Both belong to an experiment, not to our submitted system.
- Any gain from removing F3 or F4 on its own. F3's omission reversed with the coverage rule, and F4's with a five-minute timing change.
- "+7.78%" without the halt, as if it were a result. F1 alone did better in the same diagnostic.
- Any claim that restarting after a halt would have helped. That policy has only been run on invented prices.

**Sources.** Synthetic figures: [case guide](../examples/dashboard/README.md) and [dashboard guide](../dashboard/README.md). Historical figures: [R3B](../Fortitude-R3B.md), [C3C](../Fortitude-C3C.md) and [R4A](../Fortitude-R4A.md). The exact book loss is ₹10,785.60. The timing has not been rehearsed.
