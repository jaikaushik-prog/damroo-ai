# FORTITUDE · Portfolio Intelligence

Understand what drives momentum. Decide where to allocate capital. Measure what your decisions actually delivered.

Manage a synthetic ₹10 lakh portfolio over a five-session rebalance. Nine names are agreed. Two stocks gained 12% over 60 sessions. Give the last slot to A or B, or keep it in cash. Your vote opens the strategy’s decision memo. Only an explicit reveal opens the simulated results.

![Portfolio Desk with the signal and blind choice visible](docs/decision.png)

## Run from a fresh checkout

Use Node 22.18 or newer with npm and Python 3.13 with the standard library. The Windows generator uses `py -3.13` and other systems use `python3`. To use an existing interpreter, set `PYTHON` to its executable without arguments. Install dependencies once with registry access. After installation the fixtures, app and tests run locally.

From the repository root in PowerShell, run these commands in order.

```powershell
Set-Location dashboard
npm.cmd ci
npm.cmd run fixtures
npm.cmd run dev -- --port 5174 --strictPort
```

Open [the local desk](http://127.0.0.1:5174/). Use Ctrl+C to stop it. For subsequent launches from `dashboard` repeat the last command. If a preview already uses that port, choose another unused port and open the loopback URL Vite prints. On macOS or Linux use `cd dashboard` and `npm` in place of `npm.cmd`.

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
- Browser checks use Playwright Core with installed Microsoft Edge. For a different installed Chromium executable set `BROWSER_PATH`. The test starts an ephemeral loopback server, rejects external requests and writes captures to ignored `.browser/`. It checks the reveal sequence, switches, chart cursors, handling of missing observations, lab views, stress controls, failed receipt loading, one-page A4 output and layouts from 360 to 1440 CSS pixels.
- Run `npm.cmd run fixtures` again after changing the supplied generators or engine. A missing file or failed validation stops startup and build. No file upload or historical input route is available.

## 90-second presenter guide

Start with **Reset demo** at 20 bp per side. Use the guided arrows, or open any screen directly in the top navigation.

| Time | Action and talking point |
| --- | --- |
| 0–15 s | [Portfolio Desk](docs/laptop.png) · Ask who gets slot ten. Pick Stock B. Show the [frozen ticket](docs/ticket.png) and click the **Stock B · Memo** shortcut. Close it without revealing. |
| 15–30 s | [Stock Intelligence](docs/compare.png) · Select **Check ranking** then [Omit F2](docs/reversal.png). B’s 13.75-point advantage flips to A by 3.33 points. Restore **Equal weights**. F5 has zero ranking weight. |
| 30–45 s | [Intraday Evidence](docs/paths.png) · Choose **Inspect paths** then **F3 · Shock**. Click both checkpoints. A leads by 3 bp at the shock. B leads by 57 bp after the follow-up. These are independent paths. |
| 45–60 s | [Risk Management](docs/risk.png) · Select **Assess risk**. The smallest share ceiling binds. Move the hypothetical sale below ₹95, then try [reverse stress](docs/reverse.png) and explain the confirmed 8% closing halt. |
| 60–80 s | [Decision Review](docs/review.png) · Choose **Review decision** then **Reveal decision attribution**. Stock B earns ₹4,131, the other nine lose ₹3,240 to fees and the book nets ₹891. Full beats F1 only by ₹4,491. |
| 80–90 s | Switch the case fee to 40 bp. The independently sized ticket shrinks from 900 to 859 shares. It remains profitable while the portfolio loses ₹2,594.18. End with the distinction between a ticket and the book. |

### Additional checks for judges

- [Case 02](docs/loss.png) has the same signal as Case 01. The ₹95 stop fills at ₹92. At 20 bp the ticket loses ₹7,545.60 and the [portfolio loses ₹10,785.60](docs/review-loss.png). The gross five-session label still favours B.
- [Case 03](docs/veto.png) admits no orders. The [gate comparison](docs/review-veto.png) shows a foregone ₹891 gain at 20 bp and a loss avoided at 40 bp. Realised portfolio net stays at zero.
- The strategy’s full book always follows Python. If you vote A, the review shows A’s ticket separately when available in the F1-only book. Cash records your preference. Neither choice creates a new simulated portfolio. On the desk, use D1–D6 for the closing ledger and expand ranked decisions below it.
- **Guided** toggles next and previous steps. Navigation preserves the case, vote, fees and reveal state. Switching the case fee uses the matching Python report and preserves an existing reveal. **Hide execution** reseals it. A different case clears the vote. **Reset demo** restores Case 01, guided mode and all three 20 bp settings.
- Use the **Memo** shortcut after voting, then **Print memo**. Print locally or save a PDF. The [signal-only memo](docs/memo.png) gains execution and matched books only after reveal. Print output is designed for one A4 portrait page at default scale.
- Inspect the [burst](docs/burst.png) and [recovery](docs/recovery.png) using playback or the arrow keys. Try missing bars and incomplete recovery. The [Synthetic Research Lab](docs/research.png) under Review contains separate matched, omission and coverage views. Its [Evidence section](docs/coverage.png) separates published historical availability counts from synthetic outcomes.

## Data boundaries

- [Fixture generation](scripts/fixtures.mjs) runs the three [dashboard scenarios](../examples/dashboard/README.md) and the longer [C2B example](../examples/c2b/README.md) at 20 and 40 bp per side. Each run requests all eleven arms and excludes same-open proceeds. Raw scenarios, full reports and generated views stay in ignored `.generated/`.
- [Contract checks](src/engine/contract.ts) accept the synthetic all-arm profile of `fortitude.c2b.report.v1`. They validate dates, screens, weights, percentiles, money strings, fee units, reconciliation and matched calendars. Compact summaries lack the required trace. The [projection](scripts/project.mjs) checks that Cases 01 and 02 have identical decision views. Signal data exclude case titles, future marks, outcome labels and execution events. The app requests a case’s receipt module only on reveal. This UI separation prevents accidental spoilers. The static files are inspectable.
- The [Python ledger](../examples/c2a/README.md) supplies decisions, orders, fills, stop prices, cash, fees and portfolio performance. The [case audit](src/engine/attribution.ts) pairs executed trades and checks fill cash, charges and net contributions in integer paise against M, B, F and U. For the case fixture, the second cohort is a block boundary. The browser displays projections and never re-sizes the ledger. Event cash includes earlier portfolio fills. Section 10 choice spreads use the fixed-horizon gross labels before gates, fees and stops. Arm B means F1 only. Security B means the second candidate.
- [Illustrative paths](src/math/paths.ts) interpolate the 13 supplied five-session knots with invented daily detail. The inspector has its own five-minute examples in log basis points, with β = 1, a common reference and a fixed illustrative shock percentile. Its 76 levels run from 09:15 through 15:30 IST. Date-level eligibility, prior risk and rolling factor scores cannot be established by one day. No sketch drives a ticket.
- [Stress calculations](src/math/stress.ts) use a separate stipulated ₹100 entry, ₹10 lakh peak, ₹102 limit, ₹2.50 ATR, ₹1,83,60,000 turnover input and up to ten equal positions. They illustrate gaps and the confirmed 8% closing boundary. The blocked-sale controls do not rewrite a ledger.
- [Standalone R3A](../r3a/README.md) examples use the supplied synthetic snapshot and independent in-memory copies with missing intervals, short history or a simple-rule veto. They never update the C2C presets. The gate panel preserves source, fallback and missing reason. An abstention with current evidence cannot be encoded as a C2B v1 boolean. No HMM is fitted. The separately tested [C3A factors](../examples/c3a/README.md) did not generate the dashboard tickets.
- The sole historical numbers shown are provisional input-availability counts from [Fortitude-R3A.md](../Fortitude-R3A.md), with 267 scheduled signals as denominator. They establish neither executed trades nor predictive ability. Historical strategy performance is pending.
- [P03 revision 1.1](../Fortitude-P03-Five-Factor-Protocol.md), its [independent review](../Fortitude-P03-Review.md), the [event conventions](../Fortitude-DECISIONS-AS1-AS6.md) and [AS7–AS9](../DECISIONS.md) guide the explanations. The cases use predetermined gates. No fitted HMM, ICIR, HAR-RV, significance estimate or trading edge is inferred. Market identity, input quality and execution realism remain outside this demonstration.
