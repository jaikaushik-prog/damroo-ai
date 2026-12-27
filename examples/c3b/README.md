# C3B | Integration contract

Use Python 3.13 at the repository root. These commands use only invented inputs. JSON goes to stdout. A nonzero exit indicates invalid inputs or a failed invariant.

```sh
python -B -m fortitude.c3b --all
python -B -m fortitude.c3b --fee-bps 20 --minimum 60 --trace
python -B -m fortitude.c3b --fee-bps 40 --minimum 58 --delayed
python -B -m unittest discover -s tests -p "test_c3b*.py" -v
```

### Black-box input

Pass `--stdin` to replace the default synthetic recipe with one JSON object. PowerShell and POSIX shells both support the following example.

```sh
echo '{"schema":"fortitude.c3b.recipe.v1","source":"synthetic","sessions":406,"names":61,"changes":[{"index":399,"symbol":"*","outage":true}]}' | python -B -m fortitude.c3b --stdin --trace
```

- The [generator](../../fortitude/c3b/synthetic.py) reuses C3A's invented prices and turnover. It derives ATR from 14 adjacent daily true ranges with invented daily extrema. The 61-name default exercises complete accounting. Use `names: 62` to include the original SIM061 gap at step 379. That regression retains the holding and suppresses performance on a stale book. The two prescribed opening opportunities at 09:15 and 09:20 have explicit synthetic permissions. The price paths are arithmetic examples.
- Supply 381–520 live steps, zero-based from 2000-01-03. Step 44 is special, 92 is absent. The structural floor is index 372. Signals use indices 374, 379, … through the supplied end. With 406 steps the last admitted window can start at 399 and exit at 405. Signal 404 crosses the boundary. The entire preceding calendar supplies warm-up only.
- Each change selects an `index` and `symbol` (`SIM000` through `SIM060`, also `SIM061` with 62 names, or `*`). Boolean `outage` removes the stock-day, `missing_close` removes only its daily close and mark, `tradable` controls both executable instants. `gap_slot` from 1 to 75 removes one interval's close and volume. `opening` and `low` are positive INR strings or integers for the first print. Apply common edits before name-specific edits. Edits change observations only. No scores or gate outputs can be injected.
- To force a rule-history shortage without losing current breadth, set `gap_slot` to 70 for `*` at indices 260–286 inclusive. These 27 grids fall in the previous 126 regular sessions for signal 374. To remove current evidence instead, use one such edit at 374. All historical orders already scheduled to exit remain due.

### Output contract

`fortitude.c3b.aggregate.v1` identifies the source, frozen settings digest, execution instant, live range, dated signals and results. `--all` requests independent 60/20, 60/40, 58/20 and 58/40 books in that order. Otherwise choose a single minimum and fee pair. All eleven [C2B arms](../c2b/README.md) share one mask per coverage policy. Comparison values are differences in net simple return, in decimal units.

| Path | Interpretation |
|---|---|
| `signals[]` | Frozen schedule index, date, entry and exit or null, market evidence and policy-specific coverage. |
| `market.gates` | [R3A](../../r3a/README.md) per-arm decision, source, missing reason and fallback. No HMM is fitted or supplied under D12. Exact fractions serialize as strings. |
| `coverage[q].panel` | Trace only. `fortitude.c2b.panel.v2` retains the C2B stock fields and nullable admission flags. `Engine.panel_v2` and `freeze_v2` consume the same R3A gates. Existing v1 validation is unchanged. |
| `results[].arms[arm]` | Eligibility, gate and ledger counts, reason counts, paise accounting, monthly returns, targets, overrides, unresolved exposure and risk. `--trace` adds the synthetic daily snapshots and decisions, frozen orders and C2A events. |
| `results[].f_equals_r` | Daily books, pending orders, holdings and planned instructions were compared. Gate provenance stays distinct. |

The simple gate reads C3A's common intervals and frozen IDs. A missing current vector blocks all arms. With a valid vector and insufficient prior RV history the required gate abstains, retaining pre-gate selections. M, U and O5 continue. A discretionary veto uses `F5_BLOCK` or `SIMPLE_BLOCK`. Gate counts include all scheduled signals irrespective of other screens. Eligible counts require current market and stock coverage plus an in-block exit. Admitted cohorts require a positive target accepted by the ledger. They can still fail to fill.

Orders freeze after close. By default the 09:15 instant handles scheduled exits and entries. The 09:20 sensitivity delays both, leaving urgent stops and halts active. A completed bar's low enters only the subsequent stop-touch phase. Intrabar stop execution is assumed. Entry funding excludes same-instant sale proceeds. No automatic restart follows an 8% confirmed closing drawdown. A stale close suppresses aggregate performance for that book, even after eventual resolution.

Money fields ending in `_paise` are integers. Event amounts are C2A INR strings. Gross return adds charges back on actual quantities. Volatility uses sample daily simple net returns times √252. Sharpe assumes zero risk-free return. CAGR uses elapsed calendar days inclusive divided by 365.25. Win rate counts positive days among all scored live dates, including cash. Exposure is the mean closing invested share. Turnover sums both sides' executed notional divided by preceding NAV. Stop breaches compare actual loss on average cost including charges with the most recent purchase cohort's 0.5% NAV budget. Blocked exit counts are deferral events. Target attainment uses complete, confirmed months only. Synthetic end months lack a verified following session and are conservatively partial.

The [frozen protocol](../../config/c3b.json) and [decision log](../../DECISIONS.md) govern development. These synthetic commands cannot read private files or report historical performance.
