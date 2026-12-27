# Fortitude research desk

Five interactive views for a local, synthetic demonstration. Two stocks are up 12% over 60 sessions. Choose one for the last slot, or stay in cash. The next step shows the strategy’s frozen decision. A separate reveal opens the execution receipt.

![Decision terminal with the signal and blind choice visible](docs/decision.png)

## Run from a fresh checkout

Use Node 22.18 or newer with npm and Python 3.13 with the standard library. The Windows generator uses `py -3.13` and other systems use `python3`. To use an existing interpreter, set `PYTHON` to its executable without arguments. Install dependencies once with registry access. After installation the fixtures, app and tests run locally.

From the repository root in PowerShell, run these commands in order.

```powershell
Set-Location dashboard
npm.cmd ci
npm.cmd run fixtures
npm.cmd run dev
```

Open [the local desk](http://127.0.0.1:5173/) or the loopback URL Vite prints if the port is busy. Use Ctrl+C to stop it. For subsequent launches from `dashboard` run `npm.cmd run dev`. On macOS or Linux use `cd dashboard` and `npm` in place of `npm.cmd`.

## Test and build

From `dashboard` after generating fixtures, run the following commands.

```powershell
npm.cmd test
npm.cmd run build
npm.cmd run browser
npm.cmd run preview
```

- The unit tests cover both fee runs, input errors, future mutations, gross versus net attribution, event timing, missing paths, paise and risk boundaries.
- The build runs the adapter checks and TypeScript, then creates `dist/`. Serve that directory locally over HTTP. The default [preview URL](http://127.0.0.1:4173/) uses only bundled code, icons and fonts. No Python process or internet connection is needed for the built viewer.
- Browser checks use Playwright Core with installed Microsoft Edge. For a different installed Chromium executable set `BROWSER_PATH`. The test starts an ephemeral loopback server, rejects external requests and writes captures to ignored `.browser/`. It checks the reveal sequence, switches, chart cursors, handling of missing observations, lab views, stress controls and layouts from 360 to 1440 CSS pixels.
- Run `npm.cmd run fixtures` again after changing the supplied generators or engine. A missing file or failed validation stops startup and build. No file upload or historical input route is available.

## Judge walkthrough

| View | Try this |
| --- | --- |
| [Decision](docs/laptop.png) | Pick Stock A, Stock B or cash. Inspect the [frozen ticket](docs/ticket.png) for size, limit, stop distance and risk budget. Reveal the fills and select D1–D6 for the full portfolio at each close. Expand ranked decisions below the ledger. |
| [Compare](docs/compare.png) | Omit F2, then restore equal weights. The local illustration keeps the same positive F1 shortlist. The official O1 ledger in Research also drops the screen. F5 has no ranking weight. |
| [Paths](docs/paths.png) | Inspect the [burst](docs/burst.png), shock and [recovery](docs/recovery.png) from Decision. Scrub the session with the slider, play it or use arrow keys on the chart. Compare a complete recovery with a verified non-recovery and a missing bar. |
| [Research](docs/research.png) | Select a matched book, inspect net returns, exposure, turnover and monthly targets, then toggle fees. Omissions, coverage and pending evidence have separate tabs. |
| [Risk](docs/risk.png) | Move the first executable price below the stop. In reverse stress, adjust delayed sales, switch costs and mark a close unconfirmed to see why a halt needs a confirmed valuation. |

At 20 bp per side, Case 01 shows a ₹4,131 Stock B gain and ₹891 full-book gain after nine peers’ charges. [Case 02](docs/loss.png) keeps the signal and changes a later opening quote. The ₹95 stop fills at ₹92. The ticket loses ₹7,545.60 and the book loses ₹10,785.60. [Case 03](docs/veto.png) blocks entries. The fee switch uses independent Python books with sizes of 900 and 859 shares. A profitable ticket can coexist with a losing portfolio.

## Data boundaries

- [Fixture generation](scripts/fixtures.mjs) runs the three [dashboard scenarios](../examples/dashboard/README.md) and the longer [C2B example](../examples/c2b/README.md) at 20 and 40 bp per side. Each run requests all eleven arms and excludes same-open proceeds. Raw scenarios, full reports and generated views stay in ignored `.generated/`.
- [Contract checks](src/engine/contract.ts) accept the synthetic all-arm profile of `fortitude.c2b.report.v1`. They validate dates, screens, weights, percentiles, money strings, fee units, reconciliation and matched calendars. Compact summaries lack the required trace. The [projection](scripts/project.mjs) checks that Cases 01 and 02 have identical decision views. Signal data exclude case titles, future marks, outcome labels and execution events. The app requests a case’s receipt module only on reveal. This UI separation prevents accidental spoilers. The static files are inspectable.
- The [Python ledger](../examples/c2a/README.md) supplies decisions, orders, fills, stop prices, cash, fees and portfolio performance. The adapter matches B’s buy and sale and subtracts both charges in integer paise for the isolated receipt. Event cash includes earlier portfolio fills. Section 10 choice spreads use the fixed-horizon gross labels before gates, fees and stops. Arm B means F1 only. Security B means the second candidate.
- [Illustrative paths](src/math/paths.ts) interpolate the 13 supplied five-session knots with invented daily detail. The inspector has its own five-minute examples in log basis points, with β = 1, a common reference and a fixed illustrative shock percentile. Its 76 levels run from 09:15 through 15:30 IST. Date-level eligibility, prior risk and rolling factor scores cannot be established by one day. No sketch drives a ticket.
- [Stress calculations](src/math/stress.ts) use a separate stipulated ₹100 entry, ₹10 lakh peak, ₹102 limit, ₹2.50 ATR, ₹1,83,60,000 turnover input and up to ten equal positions. They illustrate gaps and the confirmed 8% closing boundary. The blocked-sale controls do not rewrite a ledger.
- [P03 revision 1.1](../Fortitude-P03-Five-Factor-Protocol.md), its [independent review](../Fortitude-P03-Review.md), the [event conventions](../Fortitude-DECISIONS-AS1-AS6.md) and [AS7–AS9](../DECISIONS.md) guide the explanations. The cases use predetermined gates. No HMM, ICIR, HAR-RV, historical eligibility, significance estimate or trading edge is inferred. Market identity, data quality, execution realism and research release remain outside this demonstration.
