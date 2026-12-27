# FORTITUDE · Portfolio Intelligence

Understand what drives momentum. Decide where to allocate capital. Measure what your decisions actually delivered.

Manage a synthetic ₹10 lakh portfolio over a five-session rebalance. Nine names are agreed. Two stocks gained 12% over 60 sessions. Give the last slot to A or B, or keep it in cash. Your vote opens the strategy’s decision memo. Only an explicit reveal opens the simulated results.

Open **Review → Historical Evidence** at any point to see how four-factor selection compared with F1 alone across the historical development sample. This view has no case, fees, cash balance or synthetic trades. Opening it leaves the vote and reveal state intact.

![Portfolio Desk with the signal and blind choice visible](docs/decision.png)

## Run from a fresh checkout

Use Node 22.18 or newer with npm and Python 3.13 with the standard library. The Windows generator uses `py -3.13` and other systems use `python3`. To use an existing interpreter, set `PYTHON` to its executable without arguments. Install dependencies once with registry access. After installation the fixtures, app and tests run locally.

From the repository root in PowerShell, run these commands in order.

```powershell
Set-Location dashboard
npm.cmd ci
npm.cmd run fixtures
npm.cmd run dev -- --port 5175 --strictPort
```

Open [the local desk](http://127.0.0.1:5175/) or jump directly to [Historical Evidence](http://127.0.0.1:5175/#historical-evidence). The link carries no vote or receipt. Use Ctrl+C to stop it. For subsequent launches from `dashboard` repeat the last command. If a preview already uses that port, choose another unused port and open the loopback URL Vite prints. On macOS or Linux use `cd dashboard` and `npm` in place of `npm.cmd`.

## Test and build

From `dashboard` after generating fixtures, run the following commands.

```powershell
npm.cmd test
npm.cmd run build
npm.cmd run browser
npm.cmd run preview
```

- The unit tests cover both fee runs, input errors, future mutations, gross versus net attribution, event timing, missing paths, paise and risk boundaries. [Development tests](tests/development.test.mjs) read the published Markdown in this repository and check the displayed estimates, both sets of intervals, coverage branches, gate denominators and verdicts. Keep the dashboard in its repository for these checks.
- The build runs the adapter checks and TypeScript, then creates `dist/`. Serve that directory locally over HTTP. The default [preview URL](http://127.0.0.1:4173/) uses only bundled code, icons and fonts. No Python process or internet connection is needed for the built viewer.
- Browser checks use Playwright Core with installed Microsoft Edge. For a different installed Chromium executable set `BROWSER_PATH`. The test starts an ephemeral loopback server, rejects external requests and writes captures to ignored `.browser/`. It checks all five screens, switching between historical and synthetic views before and after reveal, both F1 policies and interval methods, switches, chart cursors, handling of missing observations, lab views, stress controls, failed receipt loading, one-page A4 output and layouts from 360 to 1440 CSS pixels.
- Run `npm.cmd run fixtures` again after changing the supplied generators or engine. A missing file or failed validation stops startup and build. No file upload or historical input route is available.

## 90-second presenter guide

Start with **Reset demo** at 20 bp per side. Use the guided arrows, or open any screen directly in the top navigation.

| Time | Action and talking point |
| --- | --- |
| 0–15 s | [Portfolio Desk](docs/laptop.png) · Ask who gets slot ten. Pick Stock B. Show the [frozen ticket](docs/ticket.png) and click the **Stock B · Memo** shortcut. Close it without revealing. |
| 15–30 s | [Stock Intelligence](docs/compare.png) · Select **Check ranking** then [Omit F2](docs/reversal.png). B’s 13.75-point advantage flips to A by 3.33 points. Restore **Equal weights**. F5 has zero ranking weight. |
| 30–45 s | [Intraday Evidence](docs/paths.png) · Choose **Inspect paths** then **F3 · Shock**. Click both checkpoints. A leads by 3 bp at the shock. B leads by 57 bp after the follow-up. These are independent paths. |
| 45–60 s | [Risk Management](docs/risk.png) · Select **Assess risk**. The smallest share ceiling binds. Move the hypothetical sale below ₹95, then try [reverse stress](docs/reverse.png) and explain the confirmed 8% closing halt. |
| 60–75 s | [Decision Review](docs/review.png) · Choose **Review decision** then **Reveal decision attribution**. Stock B earns ₹4,131, the other nine lose ₹3,240 to fees and the book nets ₹891. Full beats F1 only by ₹4,491. |
| 75–90 s | Select **Check history**. [Historical Evidence](docs/historical-laptop.png) asks whether reranking helped beyond the illustration. On 110 measured dates, four factors trailed F1 by 13.40 bp on average. The 95% interval includes zero. Switch to **58/60 Sensitivity** and show that the additional dates change the sign. |

### Additional checks for judges

- In Case 01, switch the case fee to 40 bp. The independently sized ticket shrinks from 900 to 859 shares. It remains profitable while the portfolio loses ₹2,594.18.
- [Case 02](docs/loss.png) has the same signal as Case 01. The ₹95 stop fills at ₹92. At 20 bp the ticket loses ₹7,545.60 and the [portfolio loses ₹10,785.60](docs/review-loss.png). The gross five-session label still favours B.
- [Case 03](docs/veto.png) admits no orders. The [gate comparison](docs/review-veto.png) shows a foregone ₹891 gain at 20 bp and a loss avoided at 40 bp. Realised portfolio net stays at zero.
- The strategy’s full book always follows Python. If you vote A, the review shows A’s ticket separately when available in the F1-only book. Cash records your preference. Neither choice creates a new simulated portfolio. On the desk, use D1–D6 for the closing ledger and expand ranked decisions below it.
- **Guided** toggles next and previous steps. Navigation preserves the case, vote, fees and reveal state. Switching the case fee uses the matching Python report and preserves an existing reveal. **Hide execution** reseals it. A different case clears the vote. **Reset demo** restores Case 01, guided mode and all three 20 bp settings.
- Use the **Memo** shortcut after voting, then **Print memo**. Print locally or save a PDF. The [signal-only memo](docs/memo.png) gains execution and matched books only after reveal. Print output is designed for one A4 portrait page at default scale.
- Inspect the [burst](docs/burst.png) and [recovery](docs/recovery.png) using playback or the arrow keys. Try missing bars and incomplete recovery. The [Synthetic Research Lab](docs/research.png) under Review contains separate matched, omission and coverage views. The lab uses only the 31-session fixture. Historical coverage has its own view.

## Historical Evidence

The teal **Historical development diagnostics** label distinguishes this section from the amber **Synthetic demonstration**. **Previous step** restores decision attribution. Reopening history starts on 60/60 with the primary HAC interval. The **F1 pairs** switch changes the valid-pair requirement in the fixed 60-session window. **Block** shows the published alternative intervals. Neither control changes the committee case or recomputes a research result.

![Strict five-session comparison with 95% intervals and the sample split](docs/historical.png)

| View | Interpretation |
| --- | --- |
| [Strategy](docs/historical.png) | F averages four local ranks. B uses F1 only. M uses conventional momentum. R3B compares gross price changes between the scheduled t+1 and t+6 opens. The primary F−B estimate is −13.40 bp, with a 95% HAC interval from −57.07 to +30.27 bp. All three baskets use common complete dates. |
| [Sensitivity](docs/sensitivity.png) | The 58/60 mean is +6.70 bp over 255 dates. It is −20.45 bp on the 110 shared dates and +27.29 bp on 145 additional dates. This split was calculated after the primary result. Eligibility and ranks can also change on shared dates. |
| [Factor IC](docs/factors.png) | Select a ranking to compare the full panel and positive F1 shortlist. F1 defines the shortlist. Its predeclared B−M endpoint includes one extra zero per policy, distinct from the common-date spread. All five predeclared verdicts are inconclusive. |
| [Market gate](docs/gate-history.png) | Compare admitted and vetoed gross F baskets. The variance observations have their own denominators. Only 11 strict vetoes occurred and nine had complete basket outcomes, including four missed rebounds. Both veto samples fall below the 20-cohort inference threshold. |
| [Coverage](docs/coverage.png) | Of 267 scheduled signals, 117 met the strict four-factor cutoff. The market branch had 115 current inputs and 100 with simple history. The separate pre-gate branch has 110 measurable F/B choices. Only 93 met both tests. |
| [Method](docs/methodology.png) | The unranked development pool had 446 retained provider labels across 2 February 2015 to 31 December 2021 IST. Eighteen missing sessions break 36 adjacent pairs. Dated identity, survivorship, adjustments, distributions, units, liquidity and executable prices remain unresolved. |

[Published estimates](src/evidence/development.ts) are a typed transcription of [R3B](../Fortitude-R3B.md), the [aggregate tables](../r3b/evidence.md) and [C3B readiness findings](../Fortitude-C3B.md) at `a51203b`. They support gross development diagnostics only. Costs, funding, stops and fills are outside these comparisons. No daily series is reconstructed and the app makes no claim of a trading edge.

**Modelled portfolio simulation — pending.** The [dashboard draft](src/evidence/portfolio.ts) uses `fortitude.dashboard.c3c.aggregate.v1`. Its row type follows the [C3C protocol](../examples/c3c/PROTOCOL.md) dimensions and uses fractional performance and NAV-unit costs. The only enabled state has an empty frozen array and no review revision. No importer, synthetic fallback or simulation output is enabled.

**Reserved evaluation — sealed.** Only the status is displayed. There is no data path into this view.

## Synthetic data boundaries

- [Fixture generation](scripts/fixtures.mjs) runs the three [dashboard scenarios](../examples/dashboard/README.md) and the longer [C2B example](../examples/c2b/README.md) at 20 and 40 bp per side. Each run requests all eleven arms and excludes same-open proceeds. Raw scenarios, full reports and generated views stay in ignored `.generated/`.
- [Contract checks](src/engine/contract.ts) accept the synthetic all-arm profile of `fortitude.c2b.report.v1`. They validate dates, screens, weights, percentiles, money strings, fee units, reconciliation and matched calendars. Compact summaries lack the required trace. The [projection](scripts/project.mjs) checks that Cases 01 and 02 have identical decision views. Signal data exclude case titles, future marks, outcome labels and execution events. The app requests a case’s receipt module only on reveal. This UI separation prevents accidental spoilers. The static files are inspectable.
- The [Python ledger](../examples/c2a/README.md) supplies decisions, orders, fills, stop prices, cash, fees and portfolio performance. The [case audit](src/engine/attribution.ts) pairs executed trades and checks fill cash, charges and net contributions in integer paise against M, B, F and U. For the case fixture, the second cohort is a block boundary. The browser displays projections and never re-sizes the ledger. Event cash includes earlier portfolio fills. Section 10 choice spreads use the fixed-horizon gross labels before gates, fees and stops. Arm B means F1 only. Security B means the second candidate.
- [Illustrative paths](src/math/paths.ts) interpolate the 13 supplied five-session knots with invented daily detail. The inspector has its own five-minute examples in log basis points, with β = 1, a common reference and a fixed illustrative shock percentile. Its 76 levels run from 09:15 through 15:30 IST. Date-level eligibility, prior risk and rolling factor scores cannot be established by one day. No sketch drives a ticket.
- [Stress calculations](src/math/stress.ts) use a separate stipulated ₹100 entry, ₹10 lakh peak, ₹102 limit, ₹2.50 ATR, ₹1,83,60,000 turnover input and up to ten equal positions. They illustrate gaps and the confirmed 8% closing boundary. The blocked-sale controls do not rewrite a ledger.
- [Standalone R3A](../r3a/README.md) examples use the supplied synthetic snapshot and independent in-memory copies with missing intervals, short history or a simple-rule veto. They never update the C2C presets. The gate panel preserves source, fallback and missing reason. An abstention with current evidence cannot be encoded as a C2B v1 boolean. No HMM is fitted. The separately tested [C3A factors](../examples/c3a/README.md) did not generate the dashboard tickets.
- [P03 revision 1.1](../Fortitude-P03-Five-Factor-Protocol.md), its [independent review](../Fortitude-P03-Review.md), the [event conventions](../Fortitude-DECISIONS-AS1-AS6.md) and [AS7–AS9](../DECISIONS.md) guide the explanations. The cases use predetermined gates. No fitted HMM, ICIR, HAR-RV, significance estimate or trading edge is inferred. Market identity, input quality and execution realism remain outside this demonstration.
