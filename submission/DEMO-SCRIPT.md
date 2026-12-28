# Fortitude | Two-minute demo script

**Position.** Fortitude is portfolio intelligence for evaluating momentum decisions. It shows why a stock was chosen, what the risk rules did, and whether the method has held up historically. It is not presented as a profitable strategy.

The brief asks for "a short demo" and sets no length. The script follows the dashboard's [ten-step, 90-second tour](../dashboard/README.md#90-second-presenter-guide), then adds the [Weighting screen](../dashboard/README.md#group-weighting-and-coverage) and ends at just under two minutes. **The recording is pending.**

## Setup

1. Start the dashboard with the [quickstart](../README.md#quickstart) and open <http://127.0.0.1:5176/#tour>. On Windows you can double-click `Start-Fortitude.cmd` in `dashboard/dist` after a build instead. It opens the tour for you.
2. Check for `90s · 01/10` at the top right. If it is missing, choose **Guide → Start 90-second tour**.
3. Record at 1440×900 or 1920×1080, full screen, 100% zoom.
4. Move on with the highlighted button at the top right. Nothing advances by itself. After step 10, open **Weighting** in the row of tabs. This leaves the tour, so the timer and progress bar disappear. That is expected. Keep the **Synthetic** and **Simulation** labels in frame.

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
| 83–90 s | 10 · **See verdict** | "Our system lost money in all forty-eight settings. We claim no trading edge." |
| 90–105 s | 11 · **Weighting** tab. Point to the four returns | "Could different weights fix it? One experiment made twenty-four percent under strict data rules, and lost nine percent under slightly looser ones. The stock picks weren't clearly better either." |
| 105–119 s | 12 · Stay here. Point to **Reserved evaluation: Sealed** | "So we kept equal weights. In validation, our system lost one point seven percent. The experiment gained two point six, but that lead could still be chance. The final test stays sealed." |

**Why the Weighting screen comes last.** The tour asks whether the system worked. This screen shows how we treat a result that looks good: test it under both data rules, check the stock picks separately, and don't switch to it. On screen, **W0** is our original, submitted system, which other development screens call **F**. **WG** is the experiment.

If time is short, stop after step 10 and add the step 12 line there.

## What exists and what is pending

| Status | Item |
|---|---|
| Works now | Five dashboard screens, three synthetic cases, the ten-step tour, the historical stock-choice study, the historical portfolio simulation with all 48 settings, the loss diagnosis and the Weighting comparison |
| Validation screen | **Research period → Validation 2022–2023** shows the status page until the approved figures are connected. Its synthetic preview uses invented numbers, so don't show it as a result |
| Not in the dashboard | The recovery policy, which is marked as disabled |
| Pending | The demo recording |
| Published | [Validation results](BACKTEST-REPORT.md#validation-results-20222023) (2022–2023), run once |
| Sealed | Reserved evaluation (2024–2025) |

## Lines to avoid

- "Beats the market", "generates alpha" or "proven out of sample".
- "The stop limits the loss to 0.5%". That is a planned budget, and gaps can exceed it.
- "Real trades". Every historical fill is assumed.
- "+24.29%" without "−9.17%" in the same sentence. Both belong to an experiment, not to our submitted system.
- Any gain from removing F3 or F4 on its own. F3's omission reversed with the coverage rule, and F4's with a five-minute timing change.
- "+7.78%" without the halt, as if it were a result. F1 alone did better in the same diagnostic.
- "Validation passed" or "validated strategy". Our submitted system lost money. Only the experiment gained, and the main interval includes zero.
- "+2.65%" without saying that it is the experiment and that W0 lost 1.73%.
- "The halt caused the experiment's gain". The screen shows when the gap grew, not why.
- Any claim that restarting after a halt would have helped. That policy has only been run on invented prices.

**Sources.** Synthetic figures: [case guide](../examples/dashboard/README.md) and [dashboard guide](../dashboard/README.md). Validation figures: [published export](../examples/c5b/README.md). Development figures: [R3B](../Fortitude-R3B.md), [C3C](../Fortitude-C3C.md), [R4A](../Fortitude-R4A.md), [R4C](../Fortitude-R4C.md) and [R4D](../Fortitude-R4D.md). The exact book loss is ₹10,785.60. The timing has not been rehearsed.
