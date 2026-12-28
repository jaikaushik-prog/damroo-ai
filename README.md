# Fortitude

**[Open the interactive dashboard](https://fortitude-jai.tanmandrill64.chatgpt.site)** · **[Watch Jai Kaushik’s demo · 3:29](https://fortitude-demo-jai.tanmandrill64.chatgpt.site)** · [One-page proposal](submission/ONE-PAGER.md) · [Backtest report](submission/BACKTEST-REPORT.md)

**Two stocks are both up 12%. Which gain is more likely to last?**

Fortitude helps a portfolio manager challenge a stock pick before committing capital. Choose A, B or cash before seeing the outcome. Switch off one factor to see why the ranking flips. Then replay the exit and compare the planned risk with the actual loss in the simulation.

The five-factor system uses five-minute NSE data to explain each BUY, HOLD, SELL or STAY OUT decision. In the video, the fictional trade gives way to the historical backtest at **2:32** and the 2022–23 validation at **2:59**.

[![The Portfolio Desk: two stocks with the same 12% gain, one from a single jump and one from a steady climb](dashboard/docs/decision.png)](https://fortitude-demo-jai.tanmandrill64.chatgpt.site)

*The decision screen, with invented prices. You vote before seeing the system's choice.*

## What we found

**In validation on 2022–2023, our experimental weighting, WG, made money and beat both our baseline and ordinary momentum.**

| +2.65% | +4.38 points | 24 of 24 |
|:---:|:---:|:---:|
| WG's return after costs | WG's lead over W0, our baseline | Settings where WG beat ordinary momentum. It also beat W0 in all 24 |

We fixed the rules first and ran validation once. The full picture, after costs of 20 bp per side:

| Period | Data rule | W0, baseline | WG, experiment | Ordinary momentum |
|---|---|---:|---:|---:|
| **Validation**, 2022–2023 | Strict (60/60), main | −1.73% | **+2.65%** | −2.10% |
| | Relaxed (58/60) | −4.38% | +1.27% | −5.68% |
| **Development**, 2016–2021 | Strict (60/60), main | −8.48% | +24.29% | −7.06% |
| | Relaxed (58/60) | −8.69% | −9.17% | −5.44% |
| **Final test**, 2024–2025 | | Sealed | Sealed | Sealed |

**What this does and doesn't show**

- **WG is promising, not proven.** It made money in 11 of 24 settings: 10 of 12 at 20 bp per side, but 1 of 12 at 40 bp. The main 95% interval for its daily lead over W0 includes zero.
- **W0 is still our submitted system, and it lost money in both periods.** In validation it also trailed a simpler version, using F1 alone, in every setting. We designed WG after seeing W0's development loss, so WG stays an experiment.
- **WG reversed under the relaxed rule in development**, where it lost more than momentum did. That is why we show both rules every time.
- **The 8% loss limit stopped every validation portfolio** by February 2023. W0 and WG each reached the 1% monthly target in 3 of 24 months.

*Simulated returns with assumed fills and unverified price data. The 24 settings share one history, so they are not separate tests. Don't add the periods together. We claim no trading edge.*

## What is different here

- **It looks at how a gain was made.** F2 asks if it came from one burst, F3 if it survived a market shock, and F4 if it held after the market recovered.
- **You decide first.** You vote on the last portfolio slot before the system shows its choice or the outcome.
- **It tests its own advice.** Every setting is published, losses included, and a separate AI assistant checked the engine through its public interface.

## See it in 90 seconds

[Launch Fortitude](https://fortitude-jai.tanmandrill64.chatgpt.site) and select **90s tour**. Choose Stock B to follow the video, or vote for A or cash to challenge it. For the historical comparison, [jump to the 2022–23 validation](https://fortitude-jai.tanmandrill64.chatgpt.site/#validation).

You can also preview the validation screens below.

[![Validation screen: WG up 2.65%, W0 down 1.73% and momentum down 2.10%, with monthly returns for five portfolios](dashboard/docs/demo-1080p/15-validation.png)](dashboard/docs/demo-1080p/15-validation.png)

| Screen | What to look for |
|---|---|
| [Validation results](dashboard/docs/demo-1080p/15-validation.png) | WG against W0, momentum and two other portfolios, month by month |
| [Lead in every setting](dashboard/docs/demo-1080p/18-lift.png) | WG minus W0 across all 24 settings |
| [Costs](dashboard/docs/demo-1080p/17-costs.png) | Where WG makes money, and where higher fees remove the gain |
| [Loss limit](dashboard/docs/demo-1080p/19-halt.png) | When each portfolio stopped, and how much of the lead came before |
| [Confidence](dashboard/docs/demo-1080p/20-confidence.png) | The intervals, including the main one that crosses zero |
| [Development loss](dashboard/docs/demo-1080p/12-loss-attribution.png) | Where W0 lost its 8.48% |
| [Why WG is experimental](dashboard/docs/demo-1080p/23-experimental.png) | The limits on what the result means |

[All 33 screens, in demo order](dashboard/docs/demo-1080p/README.md)

**Try it yourself:** you need Python 3.13 and Node 22.18 or newer. On Windows, from the repository root:

```powershell
Set-Location dashboard
npm.cmd ci
npm.cmd run fixtures
npm.cmd run dev -- --port 5176 --strictPort
```

1. Open the tour at <http://127.0.0.1:5176/#tour> and **vote for Stock A or Stock B**.
2. Follow the green button through ten steps, from the decision to the historical verdict.
3. Open the [validation results](http://127.0.0.1:5176/#validation). Try **Robustness**, then **Confidence**.
4. Change **Fee / side** from 20 to 40 bp and see what happens to WG.

The desk uses invented prices. The validation screens use our published historical results. Ignore **Open synthetic preview** there, because its numbers are invented. On macOS or Linux, use `cd dashboard` and `npm`.

**For judges:** [One-page note and AI log](submission/ONE-PAGER.md) · [Backtest report](submission/BACKTEST-REPORT.md) · [Short walkthrough script](submission/DEMO-SCRIPT.md) · [Questions and answers](submission/JUDGE-QA.md) · [Project description](submission/PROJECT-DESCRIPTION.md) · [Readiness](submission/READINESS.md)

Built for Dumroo Problem 1, the five-factor decision challenge. Simulation only, with no live orders.

## Where this could be used

These are possible uses of the approach. None has been tried with real portfolios or money.

| Who | Use |
|---|---|
| **Portfolio manager** | Compare two similar momentum candidates and see which gain came from a single jump |
| **Risk team** | Check position size, planned loss and drawdown limits before a trade, and see how a price gap can break them |
| **Investment committee** | Keep a record of each decision, its reasons and what would have changed it |
| **Research team** | Test whether a new factor survives small changes in data rules, timing and costs before it gets capital |

Real use would first need verified prices and corporate actions, historical index membership, measured trading costs and an edge that holds up on new data.

## Five factors

| Factor | Why it might matter | Role | Did it help? |
|---|---|---|---|
| F1 Market-adjusted momentum | Raw momentum can be hidden market exposure | Screens the top 30% and votes | Not shown |
| F2 Durability | A gain from one half hour may not last | Votes | Most encouraging, inconclusive |
| F3 Persistent defence | Early strength in a market shock can fade | Votes | Adverse, uncertain |
| F4 Recovery strength | Holding a gain through a market round trip may show demand | Votes | Inconclusive, unstable |
| F5 Market stability | New positions may fail in stressed markets | Admits or blocks entries | Inconclusive |

F1–F4 have equal votes. That is W0, the original system and the one we are submitting. The development studies call it F. F5 currently uses a simple rule, and the planned hidden Markov model was deferred. Exact definitions are in the [research protocol](Fortitude-P03-Five-Factor-Protocol.md), and the evidence is in the [report](submission/BACKTEST-REPORT.md#did-each-factor-help).

## How it works

```mermaid
flowchart LR
  A[Five-minute bars] --> B[Past-only factors F1-F4]
  A --> C[Market gate F5]
  B --> D[Rank and shortlist]
  D --> E{Admit?}
  C --> E
  E -->|Yes| F[Size, limits and stops]
  E -->|No| G[Stay out]
  F --> H[Cash and position ledger]
  H --> I[Reports]
```

| Part | Location |
|---|---|
| Factors | [`fortitude/factors`](fortitude/factors) |
| Market gate | [`r3a`](r3a/README.md) |
| Selection and ledger | [`fortitude/decisions.py`](fortitude/decisions.py), [`fortitude/ledger.py`](fortitude/ledger.py) |
| Historical simulation | [`fortitude/c3c`](examples/c3c/README.md) |
| Stock-choice studies | [`r3b`](r3b/README.md), [`r3c`](r3c/README.md) |
| Weighting experiment, not the submitted system | [`r4c`](r4c/README.md) |
| Evaluation runners | [`fortitude/c4c`](Fortitude-C4C.md), used once for validation, and [`fortitude/c4b`](Fortitude-C4B.md), not used |
| Dashboard | [`dashboard`](dashboard/README.md) |
| Tests | [`tests`](tests), [`review_tests`](review_tests) |

The dashboard shows synthetic cases and published historical results. It never reads private data.

## Trading rules

| Rule | Setting |
|---|---|
| Entry | Next session at the 09:20 bar close, no more than 2% above the signal price |
| Exit | Five sessions later, or earlier on a stop or halt |
| Position size | At most ten positions and 10% each, reduced where needed to keep the planned loss within 0.5% before slippage |
| Profit target | 1% a month |
| Maximum loss | 0.5% planned per trade, and a permanent halt at an 8% portfolio drawdown. Gaps can exceed both |

## Quickstart

You need Python 3.13. The Python code uses only the standard library. No market data is required for these commands, run from the repository root:

```sh
python -B -m fortitude.c2a examples/c2a/scenario.json
python -B examples/c2b/fixture.py | python -B -m fortitude.c2b - --arms M,B,F --summary
python -B -m unittest discover -s tests -p "test_c2*.py"
```

On Windows, use `py -3.13` if `python` points to another version. To start the dashboard, follow [See it in 90 seconds](#see-it-in-90-seconds). If port 5176 is busy, choose another. There is also an [offline Windows launcher](dashboard/README.md#offline-judge-demo-on-windows).

## Development findings, 2016–2021

Development data only, using as-stored prices and assumed fills.

| Finding | Result |
|---|---|
| Full system, after costs | −8.48%, maximum drawdown −8.67%, halted September 2018 |
| Against F1 alone and raw momentum | Behind by 1.09 and 1.43 percentage points |
| Across all 48 settings | Every full-system run lost money |
| Profitable sales | 86 of 172, 50% |
| Monthly target of 1% | Met in 2 of 65 months |
| Stock choice before costs | −13.40 bp against F1 on 110 dates, 95% interval −57.07 to +30.27. Inconclusive |
| Later diagnosis with the halt disabled | F +7.78%, F1 alone +23.49%. Exploratory only, and F still trailed |
| Same 82 decisions, after fees | −24.80 bp against F1. The interval includes zero |
| Removing F3 | +31.19% under one coverage rule, −7.79% under the other. Not adopted |
| Removing F4 | −8.07% with 09:20 fills, +34.34% with 09:25 fills. Not adopted |

Most portfolios halted on different dates, so total returns cannot rank the factors. F was 0.38 points ahead of F1 alone when that portfolio hit its halt on 27 September 2017, and 0.92 ahead the next day once it had sold out. F fell behind afterwards.

### Experiment: different factor weights

Giving F3 and F4 one shared vote is an experiment, designed after the results above. **It is not our submitted system, and it does not establish profitability.**

| Coverage rule | Group-balanced (WG) | Equal weights (F) |
|---|---:|---:|
| 60/60, strict | **+24.29%** | −8.48% |
| 58/60, sensitivity | **−9.17%** | −8.69% |

- About 80% of the strict lead came after F had halted and moved to cash.
- The relaxed run lost ground on two extra investments, then halted and stayed in cash. About 90% of the gap between the two WG results appeared after that halt.
- On the same 82 decisions, WG beat F by 25.61 bp after fees, with a 95% interval of −0.32 to +51.54. It beat F1 alone by only 0.82 bp.
- The risk-adjusted test did not pass. See the [Weighting screen](dashboard/docs/weighting.png) or the [full comparison](submission/BACKTEST-REPORT.md#experimental-challenger-group-balanced-weights)

## Validation, 2022–2023

Run once on 28 December 2026. Main setting: strict data rule, 09:20 entry, 20 bp per side.

| Question | W0, original | WG, experiment |
|---|---|---|
| Did it make money? | No, −1.73%. It lost in all 24 settings | Yes, +2.65%. It made money in 11 of 24 settings |
| Did it beat F1 alone (−0.36%)? | No, by 1.37 points | Yes, by 3.01 points |
| Did it beat raw momentum (−2.10%)? | Yes, by 0.36 points | Yes, by 4.74 points |
| Did it reach 1% a month? | In 3 of 24 months | In 3 of 24 months |
| Worst fall | −8.16% | −8.25% |
| When did it stop trading? | 30 January 2023 | 13 February 2023 |
| At double the fee? | −4.18% | +0.39% |

- **WG met the rule we set beforehand:** it made money and beat W0.
- **That is not proof.** Its average daily lead was 0.93 bp, with a 95% interval of −0.32 to +2.19 bp.
- **Its stock choices were not better than simpler ones.** On the same dates, WG's picks trailed F1 alone and raw momentum.

[Full validation tables](submission/BACKTEST-REPORT.md#validation-results-20222023)

## Limitations

- Historical membership, corporate actions, rupee units and executable liquidity are unverified. Survivorship bias is likely.
- A [stricter study](Fortitude-C3B.md) requiring verified inputs could not admit a single trade.
- Eighteen trading sessions are missing from the source data.
- **Validation is two years of one market, and cannot prove an edge.** Every portfolio in it hit its loss limit and stopped by February 2023.
- **The 2024–2025 test is sealed and has not been run.** An early quality scan read those files, so they are not pristine.

## Who did what

Jai Kaushik made every final product and research decision. He designed and built the studies with Codex, drafted and edited the submission documents with AI assistance, and narrated the [demo](https://fortitude-demo-jai.tanmandrill64.chatgpt.site).

| Jai’s decisions | AI contributions |
|---|---|
| Which data to release, and when. Validation and the final test each need Jai's separate written approval | ChatGPT helped develop factor ideas, draft the protocol and edit the narrated demo |
| The original system: equal factor votes, simple market rule, ATR sizing | Codex wrote the engine, ran the studies and built the dashboard |
| The main comparisons, data rules and what counts as an improvement | Claude Code wrote independent tests, audited results and contributed to documentation drafts |
| To keep losing results and leave W0 as the submitted system | AI also drafted several decisions, which Jai then accepted or changed |

No AI model makes trading decisions in the product. [Decision record](DECISIONS.md) · [Full AI log, including mistakes](AI_LOG.md)

## Evidence

| Topic | Link |
|---|---|
| Portfolio simulation | [C3C report](Fortitude-C3C.md), [frozen protocol](examples/c3c/PROTOCOL.md), [results JSON](examples/c3c/aggregate.json) |
| Stock-choice studies | [R3B](Fortitude-R3B.md), [R3C](Fortitude-R3C.md) |
| Diagnosis of the loss | [R4A](Fortitude-R4A.md) |
| Weighting experiment | [R4C](Fortitude-R4C.md), [why coverage reverses it](Fortitude-R4D.md) |
| Validation, 2022–2023 | [Results](submission/BACKTEST-REPORT.md#validation-results-20222023), [published export](examples/c5b/README.md), [run record](Fortitude-C5B.md), [rules fixed beforehand](Fortitude-R5A.md), [decisions D15–D18](DECISIONS.md#changes), [readiness audit](review_tests/A4F-readiness.md), [calendar sign-off](review_tests/A4G-signoff.md), [how figures are produced](submission/EVALUATION-REPORTING.md) |
| Restart after a halt, invented prices only | [A4B](review_tests/A4B-recovery.md) |
| Data quality | [C1](outputs/C1.md), [C1B](outputs/C1B.md), [C1C](outputs/C1C.md) |
| Independent review | [Factors and gate](review_tests/A3D-verification.md), [portfolio simulation](review_tests/A3E-verification.md) |
| Decisions and AI use | [DECISIONS.md](DECISIONS.md), [AI_LOG.md](AI_LOG.md) |

---

## Technical setup and audit

This section keeps the original working instructions for contributors.

### Project entry points

- [Launch the local Portfolio Intelligence dashboard](dashboard/README.md#run-from-a-fresh-checkout) for the five-screen synthetic rebalance demo.
- [Latest commits](https://github.com/jaikaushik-prog/damroo-ai/commits/main/) and [AI log](AI_LOG.md) record what has landed and which checks have run.
- [Task queue](TASKS.md) and [working agreement](AGENTS.md) coordinate the engineering, research and review sessions. Claude Code also reads [CLAUDE.md](CLAUDE.md).
- [Data availability findings](outputs/C1C.md) describe gaps and provisional coverage. [Research decisions](DECISIONS.md) are owned by Jai.

### Compare synthetic portfolios with C2B

The [C2B interface](examples/c2b/README.md) connects predetermined stock and market inputs to independent C2A ledgers. Run `python -B examples/c2b/fixture.py | python -B -m fortitude.c2b - --arms M,B,F --summary` to reproduce the [example comparison](examples/c2b/summary.json). All prices, scores and admission decisions in this example are fictional.

### Run the C2A synthetic simulator

From the repository root with Python 3.13, run `python -B -m fortitude.c2a examples/c2a/scenario.json` for the portfolio trace. The [CLI and trace reference](examples/c2a/README.md) includes the accounting rules, a worked example and the T6 rounding discrepancy. Use `python -B -m unittest discover -s tests -p test_c2a.py -v` for the synthetic execution tests.

### Try the synthetic replay

Open `demo/fortitude_replay/Fortitude-Replay.html` in a browser after cloning or downloading the repo. No installation, server or market files are needed. Compare the three fictional decisions, reveal the fills, and change the delayed exit price under **Exit stress**. The [replay README](demo/fortitude_replay/README.md) explains the JSON interface and test commands. These examples exercise execution arithmetic. They say nothing about historical performance, which is covered in the [backtest report](submission/BACKTEST-REPORT.md).

### C1 development audit

Local diagnostics for five-minute NSE equity files. The audit reads the CSVs without changing them. It emits aggregate counts and review dates. It produces no trades, returns, adjusted bars or filled values.

#### Reproduce C1 in PowerShell

Use Python 3.13 with the standard library. The current workspace has a local environment. On a fresh checkout, create it once with `py -3.13 -m venv .venv`. From the project root, set the path locally and run the audit.

```powershell
$env:FORTITUDE_DEV_DIR = Read-Host "Approved development-only CSV directory"
.\.venv\Scripts\python.exe -m fortitude.audit --dev-dir "$env:FORTITUDE_DEV_DIR" --jobs 3
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Append `--json` for every counter and the dates requiring calendar review. Add `--benchmark TICKER` only for an explicitly designated reference CSV in that directory. The default worker count is one. Each worker groups one file at a time to detect non-adjacent duplicates. The coordinator combines per-session masks and counts. Tests create disposable synthetic bars, including both label conventions.

**Input boundary.** Only designate a directory whose top-level CSVs contain exclusively approved development history. The program does no chronological splitting. It never descends into child directories. It rejects linked inputs, recognized reserved names, workbook files, duplicate tickers and unrecognized headers. A name check cannot identify reserved rows inside an otherwise ordinary CSV. Keep raw inputs and local reports out of Git.

Use one UTF-8 comma-separated file per security with exactly `date,open,high,low,close,volume` in any order. Headers are case-insensitive. Use ISO dates with a time and UTC offset. The uppercase filename stem supplies a provisional ticker, with common suffixes such as `_5min`, `.NS` and `-EQ` removed. An unexpected schema stops the run. Malformed rows are counted.

#### How to interpret the output

- **Time.** The [NSE normal equity session](https://www.nseindia.com/static/market-data/market-timings) gives 75 five-minute intervals. An exact weekday grid from 09:15 through 15:25 supports start labels. A grid from 09:20 through 15:30 supports end labels. The audit converts explicit offsets to UTC+05:30 and shifts end labels back one interval for matching. Offsets alone cannot identify a named time zone. Files with naive times, conflicting full grids or no full grid stay out of alignment.
- **Integrity.** Raw counters precede quarantine and can overlap. Zero volume is counted separately. Valid rows require finite positive prices, low ≤ open and close ≤ high, and finite nonnegative volume. Equal numerical repeats occupy one slot. A conflict or invalid repeat invalidates the slot. Neither zero volume nor an invalid price qualifies for the positive-volume mask.
- **Identity.** Per the [issuer's listing statement](https://www.360.one/Content/Investors/360_ONE_WAM_Annual_Report_FY-2023-24.pdf#page=273), timestamps labeled 360ONE before 19 September 2019 are quarantined before label inference, coverage and jump checks. Other labels lack an effective-dated security master. A reappearance after 20 or more candidate sessions triggers a history review. The cause could be missing data, a suspension or ticker reuse.
- **Calendar.** A weekday needs one intact 75-slot timestamp grid without extra times from a stock or designated benchmark. Weekends and dates with no such grid go to `calendar.review_dates`. A shortened session, halt or feed outage requires separate verification. Dates absent from every input are invisible.
- **Coverage.** Within each aligned stock's first and last observed dates, a candidate session is complete with 75 distinct grid timestamps, partial with 1–74, or absent with zero. A complete grid can contain unusable observations. Partial gaps exclude whole absences. Off-grid observations and the extra opposite endpoint are counted separately. No assumption of continuous listing follows from the span.
- **Alignment.** Breadth counts stocks with a timestamp that day. Common positive slots require every aligned stock to have a valid bar with positive volume in the same interval. A designated benchmark is excluded from stock counts and may have zero volume. Its valid slots are matched to positive-volume stock slots. A null benchmark means alignment with a market index is untested.
- **Price checks.** Screen absolute moves of at least 20% between adjacent five-minute closes or between the last close and next open on adjacent observed regular dates. Both observations must be valid with positive volume. Flag opening ratios within 2% of 1.5, 2, 3, 4, 5, 10 or their reciprocals. These are review counts. A gap alone cannot identify an action.
- **Public controls.** For the 1-for-1 bonuses at [Reliance, 28 October 2024](https://nsearchives.nseindia.com/content/circulars/CMPT64652.pdf) and [HDFC Bank, 26 August 2025](https://nsearchives.nseindia.com/content/circulars/FAOP69840.pdf), compare the opening price with the prior session's last close. Count ratios within 5% of 1 or 0.5. These two examples cannot establish a vendor-wide adjustment policy.

The 20-session, price-move and ratio cutoffs are C1 diagnostics. They have no effect on eligibility or trading decisions. The session grid and first/last dates use the development sample for diagnosis only. Future research needs a dated calendar, point-in-time listings and universe membership including exits, an event ledger for adjustments, a benchmark and separate evaluation boundaries.

#### Recommended storage for repeated research

Keep immutable source files with a private manifest of checksums and vendor metadata. After confirming identifiers and timestamps, write compressed Parquet by year and month, sorted by security ID and interval start within each partition. Keep source labels, quality flags, raw prices and volume, with adjustment factors and effective dates in separate tables. Use [DuckDB partition filters](https://duckdb.org/docs/current/data/partitioning/hive_partitioning) and [column selection](https://duckdb.org/docs/data/parquet/overview) to scan only needed periods and fields. Cache daily quality summaries separately. This design is a recommendation. C1 uses the supplied CSV format directly.
