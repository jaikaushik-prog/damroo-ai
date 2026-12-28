# FORTITUDE · Portfolio Intelligence

Understand what drives momentum. Decide where to allocate capital. Measure what your decisions actually delivered.

Manage a synthetic ₹10 lakh portfolio over a five-session rebalance. Nine names are agreed. Two stocks gained 12% over 60 sessions. Give the last slot to A or B, or keep it in cash. Your vote opens the strategy’s decision memo. Only an explicit reveal opens the simulated results.

For the recording, select **90s tour** on the opening desk or use the [offline launcher](#offline-judge-demo-on-windows). Both start a fresh vote. See the [timed script](#90-second-presenter-guide).

Outside the blind tour vote, select **History** in the top bar to open [the historical portfolio simulation](#historical-portfolio-simulation) in one click. **Review → Historical Evidence** opens the separate [gross selection diagnostics](#historical-evidence). In the simulation, **Weighting** opens the [group weighting comparison](#group-weighting-and-coverage) for both coverage rules side by side. The two development views share a source switch. Neither view uses the committee’s vote, synthetic INR, fees or fills. Returning to the committee preserves its state.

Choose **History → Research period → Historical validation 2022–2023** to open the [approved C5B results](#historical-validation-20222023). The [1920×1080 video stills](docs/demo-1080p/README.md) cover the tour, development evidence, validation and additional examples. Reserved evaluation remains sealed.

![Portfolio Desk with the signal and blind choice visible](docs/decision.png)

## Offline judge demo on Windows

Use Node 22.18 or newer and Python 3.13. From a **fresh checkout**, run these commands once in PowerShell with registry access.

```powershell
Set-Location dashboard
npm.cmd ci --no-audit --no-fund
npm.cmd run fixtures
npm.cmd run build
.\dist\Start-Fortitude.cmd
```

For rehearsal, **double-click Start-Fortitude.cmd inside dist**. The launcher chooses a free local port, prints the address and opens the blind tour in your default browser. Keep the console open. Ctrl+C stops the server. If the browser does not open, paste the printed address into Edge. Avoid opening index.html directly because browsers restrict module loading from disk.

The whole `dist` folder is portable and ignored by Git. Copy it together as a unit to a Windows computer with Node 22.18+ installed. Once built, the demo needs no network, npm install, Python, project checkout or web service. On other systems run `node dist/demo.mjs` and open the printed address. The [server](scripts/demo.mjs) listens only on 127.0.0.1 and serves only built dashboard assets. The tour uses `#tour`, gross diagnostics use `#historical-evidence`, historical performance uses `#portfolio-simulation`, the loss breakdown uses `#why-we-lost`, the weighting comparison uses `#group-weighting` and historical validation uses `#validation`.

## Run from a fresh checkout

Use Node 22.18 or newer with npm and Python 3.13 with the standard library. The Windows generator uses `py -3.13` and other systems use `python3`. To use an existing interpreter, set `PYTHON` to its executable without arguments. Install dependencies once with registry access. After installation the fixtures, app and tests run locally.

From the repository root in PowerShell, run these commands in order.

```powershell
Set-Location dashboard
npm.cmd ci
npm.cmd run fixtures
npm.cmd run dev -- --port 5176 --strictPort
```

Open [the local desk](http://127.0.0.1:5176/), [portfolio simulation](http://127.0.0.1:5176/#portfolio-simulation), [group weighting](http://127.0.0.1:5176/#group-weighting), [gross diagnostics](http://127.0.0.1:5176/#historical-evidence) or [historical validation](http://127.0.0.1:5176/#validation). The links carry no vote or receipt. Use Ctrl+C to stop it. For subsequent launches from `dashboard` repeat the last command. If a preview already uses that port, choose another unused port and open the loopback URL Vite prints. On macOS or Linux use `cd dashboard` and `npm` in place of `npm.cmd`.

## Test and build

From `dashboard` after generating fixtures, run the following commands.

```powershell
npm.cmd test
npm.cmd run build
npm.cmd run browser
npm.cmd run preview -- --port 4176 --strictPort
```

- The unit tests cover both fee runs, input errors, future mutations, gross versus net attribution, event timing, missing paths, paise and risk boundaries. [Development tests](tests/development.test.mjs) read the published Markdown in this repository and check the displayed estimates, both sets of intervals, coverage branches, gate denominators and verdicts. Keep the dashboard in its repository for these checks.
- The build runs the adapter checks and TypeScript, then creates `dist/`. Serve that directory locally over HTTP. The [local preview](http://127.0.0.1:4176/#portfolio-simulation) uses only bundled code, icons and fonts. No Python process or internet connection is needed for the built viewer.
- Browser checks use Playwright Core with installed Microsoft Edge. For a different installed Chromium executable set `BROWSER_PATH`. The test starts an ephemeral loopback server, rejects external requests and writes captures to ignored `.browser/`. It checks all five screens, switching between historical and synthetic views before and after reveal, both F1 policies and interval methods, switches, chart cursors, handling of missing observations, lab views, stress controls, failed receipt loading, one-page A4 output and layouts from 360 to 1920 CSS pixels. The presentation runs end to end at 390×844, 1366×768, 1440×900 and 1920×1080. The checks verify the blind ballot, keyboard controls, gate lock, replay of the first vote, independent fee labels and the main charts fitting desktop viewports.
- Run `npm.cmd run fixtures` again after changing the supplied generators or engine. A missing file or failed validation stops startup and build. There is no file upload or private data route.
- [C3C tests](tests/portfolio.test.mjs) compare every field on every book, monthly returns, paths, peak-relative drawdown, differences and separate endpoint summaries to the checked-in aggregate. The [browser walkthrough](tests/simulation-browser.mjs) selects all 48 settings and checks the book strip, chart presence, unconfirmed dates, halt detail, cost stress, coverage reversal and guided tour. An unsupported module is tested on its own page.
- [Synthetic preview checks](tests/validation.test.mjs) reconcile all displayed C5B fixture books, costs, monthly rows, split timing, interval bounds and coverage. The [browser tests](tests/validation-browser.mjs) switch periods and configurations, assert the sealed option stays disabled, check missing observations and verify the fixture is loaded only on request.

- The [historical reader tests](tests/historical-validation.test.mjs) check publication identity, 120 books, 2,880 monthly return and P&L pairs, 120 paired contrasts, aggregate counts and all available confidence intervals. The [historical browser checks](tests/historical-validation-browser.mjs) compare the rendered numbers directly to the export at every configuration. The browser run regenerates the numbered video stills in `.browser/`.

## 90-second presenter guide

Start from the offline launcher, **90s tour** on the opening desk or **Guide → [Start 90-second tour](docs/tour.png)**. All begin with a blind Case 02 at 20 bp per side. The ten prompts show suggested timings. Advance with the highlighted button, or focus it and press Enter. The tour never runs a timer or reveals a result automatically.

Record at 1440×900 or [1920×1080](docs/desktop.png) with the browser in full screen at 100% zoom. The [1366×768 desk](docs/laptop.png) also fits the key decision. During each blind vote the engine pick, entry gate, shortcuts, memo and other screens stay closed. Vote to unlock them, or choose **Exit tour** to explore freely. The [mobile ballot](docs/mobile-tour.png) comes before the chart. After voting, use Enter on the highlighted action. Pause before each reveal.

| Time | Action and talking point |
| --- | --- |
| 0–9 s | [Portfolio Desk](docs/tour-desk.png) · Ask which of two 12% winners deserves the final slot. Vote B to follow the [ticket](docs/tour-ticket.png). |
| 9–18 s | **Check ranking → Test without F2** · B leads by 13.75 points. [Removing the durability vote](docs/tour-stocks.png) puts A ahead by 3.33. The real order stays frozen. |
| 18–27 s | **Inspect paths → Advance 30 min** · On the [independent shock sketch](docs/tour-shock.png), A leads by 3 bp, then B leads by 57 bp. These paths did not generate the scores. |
| 27–33 s | **Assess risk** · Move the [sandbox sale price](docs/tour-risk.png) below the stop to show how a gap can exceed the risk budget. |
| 33–44 s | **Review decision → Reveal result** · The [adverse case](docs/tour-review.png) has a ₹95 stop and ₹92 exit. The ticket loses ₹7,545.60 and the full book loses ₹10,785.60. |
| 44–55 s | **Next vote** · Pick B again, explain the gate and select **Reveal result**. [Case 03](docs/tour-veto.png) stays in cash. ₹891 of upside was foregone. Realised loss was zero. |
| 55–62 s | **Check history** · [Gross selection](docs/tour-gross.png) trailed F1 by 13.40 bp across 110 measured dates. The interval includes zero. |
| 62–70 s | **View portfolio** · The [historical simulation](docs/tour-simulation.png) starts at 100. F halted in September 2018 and ended down 8.48%. |
| 70–83 s | **Explain loss** · [Trace the result](docs/tour-diagnosis.png) to price losses and fees. The halt kept F out of 65 later admits. Disabling it deepened F’s drawdown and still left it behind B and M. |
| 83–90 s | **See verdict** · [O3 reverses with coverage](docs/tour-verdict.png). O4 reverses with a five-minute change. These results establish no selection advantage. |

### Fee controls and decision terms

- **Case fee** selects the corresponding 20 or 40 bp per-side Python report. The vote reveals the strategy’s [order terms](docs/ticket.png), including the size, entry limit, stop distance and planned budget. SELL appears only where the report supports a sale. With a veto, there is no order. The unused risk budget is a policy limit.
- **Sandbox fee** belongs to the [independent stress example](docs/risk.png). **Lab fee** selects the [31-session research fixture](docs/research.png). Both are per side. Neither changes the case. Historical fees are separate again and only select published C3C settings.
- [Stock Intelligence](docs/compare.png) explains the rank calculation under **How the scores work**. [Intraday Evidence](docs/paths.png) places the immediate response above **Event rules and formula**. The five-minute examples are standalone sketches and generated neither the case tickets nor historical scores.

### Additional checks for judges

- After reset, [Case 01](docs/review.png) nets ₹891 on a ₹4,131 ticket and −₹3,240 elsewhere. Switch the case fee to 40 bp. The independently sized ticket shrinks from 900 to 859 shares. It remains profitable while the portfolio loses ₹2,594.18.
- [Case 02](docs/loss.png) has the same signal as Case 01. The ₹95 stop fills at ₹92. At 20 bp the ticket loses ₹7,545.60 and the [portfolio loses ₹10,785.60](docs/review-loss.png). The gross five-session label still favours B.
- [Case 03](docs/veto.png) admits no orders. The [gate comparison](docs/review-veto.png) shows a foregone ₹891 gain at 20 bp and a loss avoided at 40 bp. Realised portfolio net stays at zero.
- The strategy’s full book always follows Python. If you vote A, the review shows A’s ticket separately when available in the F1-only book. Cash records your preference. Neither choice creates a new simulated portfolio. On the desk, use D1–D6 for the closing ledger and expand ranked decisions below it.
- **Guided** toggles next and previous steps. Navigation preserves the case, vote, fees and reveal state. Switching the case fee uses the matching Python report and preserves an existing reveal. **Hide execution** reseals it. A different case clears the vote. **Reset demo** restores Case 01, guided mode and all three 20 bp settings.
- Use the **Memo** shortcut after voting, then **Print memo**. Print locally or save a PDF. The [signal-only memo](docs/memo.png) gains execution and matched books only after reveal. Print output is designed for one A4 portrait page at default scale.
- Try [reverse stress](docs/reverse.png) for delayed exits. Inspect the [burst](docs/burst.png) and [recovery](docs/recovery.png) using playback or the arrow keys. Try missing bars and incomplete recovery. The [Synthetic Research Lab](docs/research.png) under Review contains separate matched, omission and coverage views. The lab uses only the 31-session fixture. Historical coverage has its own view.

## Historical validation 2022–2023

[Open the historical validation view locally](http://127.0.0.1:5176/#validation) or select **History → Research period → Historical validation 2022–2023**. **Development 2016–2021** returns to the development portfolios. **Reserved evaluation 2024–2025 — sealed** is disabled. There is no reserved route or loader.

**WG beat W0 and conventional momentum in all 24 settings. It made money in 11 and lost money in 13.** The [approved C5B aggregate](../examples/c5b/README.md) covers a single descriptive simulation. All 120 portfolios halted and had missing closing marks. Results are provisional. The 24 configurations share one historical period.

| Configuration | W0 equal weights | WG group weights | M momentum | WG minus W0 |
| --- | ---: | ---: | ---: | ---: |
| Primary 60/60 | −1.73% | +2.65% | −2.10% | +4.38 pp |
| Sensitivity 58/60 | −4.38% | +1.27% | −5.68% | +5.64 pp |

Both rows use 09:20 IST, ATR, 20 bp per executed side and zero additional slippage. Returns cover the whole period. Differences use the exported values before display rounding. W0 remains the original baseline. WG was chosen after development analysis. Its primary comparison requires both a positive net result and a lead over W0. Select **Why experimental?** for the limits on interpretation.

| View | What to inspect |
| --- | --- |
| [Performance](docs/demo-1080p/15-validation.png) | Select a book, year and month. Heatmap details give net returns and P&L on starting NAV 100. Flat, negative, positive and missing months remain separate. Cash months count. |
| [Robustness](docs/demo-1080p/17-costs.png) | Compare net returns and [relative leads](docs/demo-1080p/18-lift.png) at both clocks and both coverage rules. The six cost pairs use independently simulated books. WG was profitable in 10 of 12 settings at 20 bp per side and 1 of 12 at 40 bp. |
| [Drawdown & halt](docs/demo-1080p/19-halt.png) | W0 halted on 30 January 2023. WG led by 4.83 points at that close, then gave back 0.45 points. WG halted on 13 February. The split describes timing. The export provides no daily NAV paths. |
| [Confidence](docs/demo-1080p/20-confidence.png) | The strict WG minus W0 mean was +0.934 bp per paired day. Its primary 95% interval was −0.323 to +2.191 bp, including zero. Compare Bartlett HAC lags 5, 20 and 40 with a 20-session moving-block bootstrap. These intervals cannot establish adjusted alpha. |
| [Coverage](docs/demo-1080p/21-coverage.png) | Loosening eligibility increased in-bounds panels from 35 to 95. Of the latter, 49 lacked current market input. The two policies admitted 31 and 41 signals, respectively. Actual exposure, investment counts and terminal returns depend on portfolio rules and halts. |

**Recording option.** Keep the original tour through the loss diagnosis. For a validation close, use **Weighting → Historical validation 2022–2023 → Robustness → Confidence**. Show WG's 24 relative wins, 11 profitable settings, the fee split and the primary interval crossing zero. The [recording guide](docs/demo-1080p/README.md) includes a timed sequence.

### Data separation

The [historical reader](src/evidence/historicalValidation.ts) checks only [the approved publication at 01b8861](../examples/c5b/dashboard.json). The build and browser verify its SHA-256 against the [publication note](../examples/c5b/README.md), schema, dates, units, primary settings, support, comparisons and robustness totals. A missing or changed export stops the build. A missing or invalid historical asset shows an error in the browser. There is no automatic fallback, interpolated path or historical rerun. Assumed fills, identity, survivorship, corporate actions and investability remain unverified.

**Open synthetic preview** at the bottom of the validation view opens the independent [invented 2001–2002 fixture](docs/validation-preview.png) at `#validation-preview`. Its [reader](src/evidence/validation.ts) requires a synthetic source and fictional block. The amber preview has separate data, controls and error handling. **Back to validation** reopens the approved results at the primary setting. Neither view uses the desk's INR balances or tickets.

## Historical portfolio simulation

**Exploratory historical portfolio simulation.** C3C uses as-stored prices and assumed execution on a provisional development pool. Security identity, adjustments, historical membership, depth, fills and investability remain unverified. No verified alpha claim follows. The historical unit is normalized NAV, starting at 100. No INR conversions or synthetic ledgers enter this view.

![Matched historical NAV and confirmed drawdowns](docs/simulation.png)

- **Performance** starts on the primary 60/60, ATR, 09:20 IST, 20 bp per side, zero slippage run. Select F, B, M or U to focus the chart, halt and monthly table. Drag or hover, use arrow keys for one close, Page Up or Down for 20 closes, and Home or End for the bounds. Circles mark halt closes. Amber stripes mark unconfirmed dates for the focused book. **Next gap** visits them. Each null breaks both lines. Drawdown divides a confirmed close by the highest confirmed NAV through that date and subtracts one.
- [Strategies](docs/strategies.png) includes all 11 active arms and their losses. Select a row for its risk and monthly observations. F minus comparator uses the published percentage-point columns. MG and R have no published difference column. Under EW, open **BH10** separately for the arbitrary passive context and concentration warning.
- [Risk review](docs/risk-review.png) distinguishes 27 stop overruns from 18 loss-budget breaches in primary F. The 8% threshold triggered on 24 September 2018. Liquidation could start only at the next scheduled execution time. Prices and costs could deepen losses. Maximum confirmed drawdown reached 8.67%. The book skipped 65 subsequently eligible panels. Their foregone continuous P&L is unknown. The separate fixed five-session diagnostic includes all measurable cohorts, even after a halt, and cannot estimate that P&L.
- [Cost stress](docs/cost-stress.png) compares the six fee and slippage pairs at the selected coverage rule, time and sizing. Only 20/40 bp fees, 0/5/10 bp slippage, 09:20/09:25 IST, ATR/EW and 60/60 or 58/60 are available. Select a row to open its ledger. A higher fee can coincide with earlier liquidation and lower total charges.
- [Verdict](docs/verdict.png) fixes both coverage rules at the primary time, sizing and costs. O3 returned +31.19% with no halt under 60/60 and −7.79% with a 2017 halt under 58/60. Mean exposure also changed from 17.03% to 2.41%. These overlapping scenarios cannot isolate factor skill. F lost money and halted in all 48 settings.

### Why did we lose?

![Strict F price and fee accounting, loss concentration and paired halt comparison](docs/why-we-lost.png)

[Published R4A diagnostics](../Fortitude-R4A.md) and [tables](../r4a/evidence.md) at `1b64b8d` cover exploratory development results. The top strip stays on strict F. Gross price P&L of −4.6382 NAV and fees of −3.8442 reconcile to −8.4824. September 2018 accounted for 48.22% of the absolute losing-month total. This month, stop shortfalls and later missed opportunities do not enter the sum again. F had 91.53 left at the trigger and finished at 91.52.

Choose **60/60** or [**58/60**](docs/no-halt.png) for the paired comparison only. Select F, B, M or U for the halt date and exposure change. Circles mark the published permanent-halt results. Diamonds mark the diagnostic without that rule. Each comparison holds 09:20, ATR, 20 bp per side and zero slippage fixed. Differences come from R4A before rounding. Only summary results were published for the no-halt books. Their higher exposure could deepen losses. They do not estimate the value of a bounded restart.

The [A3E review](../review_tests/A3E-verification.md) distinguishes B’s 27 September 2017 halt from its last sale on 28 September. F still led by 0.92 points at the latter close. It fell behind while B was in cash. Strict O4 returned −8.07% at 09:20 and +34.34% at 09:25. In the fixed five-session study, F and B had 82 complete admitted cohorts out of 89, whereas M and U had 106 out of 115 including veto and short-history dates. MG supplies the conventional comparison on admitted dates. [R4B](../Fortitude-R4B.md) assessed readiness only. The separate Weighting tab shows the later R4C and R4D findings. Bounded recovery stays disabled.

The [forensic checks](tests/forensics.test.mjs) verify both policies and all four displayed portfolios against the published tables, including dates, exposure, change, return and drawdown. The [offline browser walkthrough](tests/browser.mjs) also checks the two manual reveals, toggles, keyboard controls and source separation.

### Group weighting and coverage

Select **History → Weighting** or **Verdict → Compare equal and group weights**. This optional comparison sits outside the ten timed steps. Opening it leaves presentation mode. The [laptop](docs/weighting-laptop.png) and [mobile](docs/weighting-mobile.png) views show both coverage rules together. Use Tab and Enter to inspect **Extra investments**, **Halt close** and **After liquidation**.

![Equal and group-balanced rankings, portfolio results, paired selection intervals and the WG halt](docs/weighting.png)

**Exploratory development only.** [R4C](../Fortitude-R4C.md) compares the original equal ranking (W0, also called F) with fixed group weights (WG). F1 and F2 each get one third, F3 and F4 one sixth each. F5 remains the simple admission gate. All four portfolios start at NAV 100, with ATR sizing, 09:20 IST assumed fills, 20 bp per executed side, zero extra slippage and a permanent 8% halt. The settings on Performance do not change this comparison.

- **Portfolio returns.** Under 60/60, WG returned +24.29% and W0 −8.48%. Under 58/60, WG returned −9.17% and W0 −8.69%. The predeclared adjusted daily comparison failed to establish superiority. W0 remains the baseline.
- **Selection on the same dates.** [R4D](../Fortitude-R4D.md) matched 82 complete admissions. The five-session WG minus W0 means were +25.61 and +25.32 bp. Both 95% HAC intervals include zero. The 58/60 mean of +17.55 bp in R4C covers 101 dates, including 19 additional observations. This selection test omits portfolio state, stops, sizing and halts.
- **Two WG books.** Both ranked the same names in the same order on all 11 shared admissions through 27 September 2017. Two additional investments cost the sensitivity portfolio 3.46 NAV. It closed below 92 and liquidated the following session. Strict kept trading. About 90% of the 33.47 percentage-point terminal gap arose after the halt. The split describes when the gap grew. It cannot estimate what the halted book would have earned if it had continued.

The [typed summaries](src/evidence/weighting.ts) and [source checks](tests/weighting.test.mjs) use only the published [R4C tables](../r4c/evidence.md) at `57e1407` and [R4D tables](../r4d/evidence.md) at `3da2fa0`, cross-checking W0 against C3C. Displayed spreads use published figures before rounding. No daily WG path or recovery estimate is constructed. Prices, adjustments, identity and execution remain provisional. Reserved evaluation stays sealed.

### Publication and boundaries

[Fortitude-C3C](../Fortitude-C3C.md) and the [contract](../examples/c3c/README.md) describe the [reviewed aggregate](../examples/c3c/aggregate.json) at `51b166a`. The [build check](scripts/portfolio.mjs) verifies `fortitude.c3c.aggregate.v1` and pins the parsed publication by SHA-256 before writing an ignored local projection. Changes to the published payload require review and an explicit pin update. The [adapter](src/evidence/portfolio.ts) maps column names, keeps zero-based book indices and checks the full setting grid, dates, units, nulls, comparisons and path availability. Unsupported data fails explicitly. The browser loads the aggregate and validator from the local build on demand. Missing or invalid data leaves other sources accessible.

There are 528 active and 24 passive books, each with 65 monthly observations. Only eight daily NAV series exist across 1,338 dates, covering F, B, M and U at the primary time, fee, slippage and sizing under both coverage rules. [Other configurations](docs/summary-only.png) show discrete monthly returns and summaries. The app never reconstructs daily paths, orders, fills or missing marks. The 18 full-period outages and any stale portfolio closes have separate meanings. The first month is partial. Months in cash remain in the record.

## Historical Evidence

The **Historical gross selection diagnostics** view contains the published R3B study. **Previous step** restores decision attribution. Reopening gross diagnostics starts on 60/60 with the primary HAC interval. The **F1 pairs** switch changes the valid-pair requirement in the fixed 60-session window. **Block** shows the published alternative intervals. Neither control changes the committee case or recomputes a research result.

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

**Reserved evaluation — sealed.** Only the status is displayed. There is no data path into this view.

## Synthetic data boundaries

- [Fixture generation](scripts/fixtures.mjs) runs the three [dashboard scenarios](../examples/dashboard/README.md) and the longer [C2B example](../examples/c2b/README.md) at 20 and 40 bp per side. Each run requests all eleven arms and excludes same-open proceeds. Raw scenarios, full reports and generated views stay in ignored `.generated/`.
- [Contract checks](src/engine/contract.ts) accept the synthetic all-arm profile of `fortitude.c2b.report.v1`. They validate dates, screens, weights, percentiles, money strings, fee units, reconciliation and matched calendars. Compact summaries lack the required trace. The [projection](scripts/project.mjs) checks that Cases 01 and 02 have identical decision views. Signal data exclude case titles, future marks, outcome labels and execution events. The app requests a case’s receipt module only on reveal. This UI separation prevents accidental spoilers. The static files are inspectable.
- The [Python ledger](../examples/c2a/README.md) supplies decisions, orders, fills, stop prices, cash, fees and portfolio performance. The [case audit](src/engine/attribution.ts) pairs executed trades and checks fill cash, charges and net contributions in integer paise against M, B, F and U. For the case fixture, the second cohort is a block boundary. The browser displays projections and never re-sizes the ledger. Event cash includes earlier portfolio fills. Section 10 choice spreads use the fixed-horizon gross labels before gates, fees and stops. Arm B means F1 only. Security B means the second candidate.
- [Illustrative paths](src/math/paths.ts) interpolate the 13 supplied five-session knots with invented daily detail. The inspector has its own five-minute examples in log basis points, with β = 1, a common reference and a fixed illustrative shock percentile. Its 76 levels run from 09:15 through 15:30 IST. Date-level eligibility, prior risk and rolling factor scores cannot be established by one day. No sketch drives a ticket.
- [Stress calculations](src/math/stress.ts) use a separate stipulated ₹100 entry, ₹10 lakh peak, ₹102 limit, ₹2.50 ATR, ₹1,83,60,000 turnover input and up to ten equal positions. They illustrate gaps and the confirmed 8% closing boundary. The blocked-sale controls do not rewrite a ledger.
- [Standalone R3A](../r3a/README.md) examples use the supplied synthetic snapshot and independent in-memory copies with missing intervals, short history or a simple-rule veto. They never update the C2C presets. The gate panel preserves source, fallback and missing reason. An abstention with current evidence cannot be encoded as a C2B v1 boolean. No HMM is fitted. The separately tested [C3A factors](../examples/c3a/README.md) did not generate the dashboard tickets.
- [P03 revision 1.1](../Fortitude-P03-Five-Factor-Protocol.md), its [independent review](../Fortitude-P03-Review.md), the [event conventions](../Fortitude-DECISIONS-AS1-AS6.md) and [AS7–AS9](../DECISIONS.md) guide the explanations. The cases use predetermined gates. No fitted HMM, ICIR, HAR-RV, significance estimate or trading edge is inferred. Market identity, input quality and execution realism remain outside this demonstration.
