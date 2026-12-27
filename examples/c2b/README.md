# C2B | Synthetic portfolio comparisons

Use predetermined stock values and market decisions to test portfolio plumbing. Every arm runs its own [C2A ledger](../c2a/README.md). No market files, estimates of factor values or fitted models are involved. The [generator](fixture.py) produces 101 invented identifiers, 100 prior members, 31 evaluation sessions, six complete cohorts and one rejected cohort. Synthetic gains and losses test arithmetic only.

## Reproduce from the repository root

Use Python 3.13 with the standard library. These pipelines work in PowerShell or a POSIX shell.

```sh
python -B examples/c2b/fixture.py | python -B -m fortitude.c2b - --arms M,B,F --summary
python -B examples/c2b/fixture.py | python -B -m fortitude.c2b - --arms all -o comparison.json
python -B examples/c2b/fixture.py | python -B -m fortitude.c2b - --arms all --same-open-proceeds --summary
python -B examples/c2b/fixture.py | python -B -m fortitude.c2b - --arms all --fee-bps 40 --summary
python -B -m unittest discover -s tests -p "test_c2b.py" -v
python -B -m unittest discover -s tests -p "test_c2a.py" -v
python -B -m unittest discover -s review_tests -p "test_a2c_blackbox.py" -v
```

The first command reproduces [summary.json](summary.json). Replace `-` with a UTF-8 scenario file for saved fixtures. Without `-o`, JSON goes to stdout. The CLI refuses to overwrite a file. An invalid contract or failed reconciliation exits nonzero. Memory use scales with the traces of the requested arms. The default set is M,B,F. Use a comma-separated subset or `all` for eleven books. The summary option changes only the output.

## Input contract · fortitude.c2b.scenario.v1

The root is a JSON object with six fields. Dates are unique ISO strings within each array. Price, ATR and value inputs are positive INR amounts in numbers or strings with at most two decimals. A verified zero traded value is allowed and gives zero size. Quantities are whole shares. The clock is IST.

| Field | Type and meaning |
|---|---|
| `schema` | Literal `fortitude.c2b.scenario.v1` |
| `source` | Literal `synthetic` |
| `calendar` | Increasing array of all live session dates, including sessions with missing observations. Include adjacent calendar context to establish complete edge months. |
| `block` | Object with `start` and `end`, inclusive live dates for one independent cash-start evaluation. |
| `sessions` | Array of objects with `date`, optional `marks` keyed by stable ID, and optional C2A `prints` array. Use the stable ID as `symbol`. A print requires `instant`, `open`, `symbol` and boolean `tradable`. Use the five-minute 09:15–15:25 grid. High, low, close and volume are optional. No caller-supplied orders. |
| `panels` | Array of decision-close objects with `date`, boolean `market_available`, boolean `f5` and `simple` admission decisions and a `stocks` array. True admits. Gate values may be null only when market evidence is unavailable. |

Each stock row has the following shape. All score directions are higher-is-better. The snapshot date comes from its panel.

```json
{
  "id": "X007", "prior": true, "eligible": true, "missing": [],
  "momentum": 8, "f1": 63, "f2": -93, "f3": 7, "f4": 3,
  "signal_close": 100, "atr": 2, "traded_value": 10200000
}
```

- `id` is the unique stable security key. `prior` is membership frozen through the preceding close, at most 100 true flags. `eligible` records external eligibility at decision close. `missing` lists unavailable input names even if a placeholder value exists.
- `momentum` and `f1`–`f4` are finite predetermined numbers or decimal strings. Supply the decision close, ATR14 and trailing median traded value as `signal_close`, `atr` and `traded_value`. A missing, null or flagged input excludes the row for every arm. A missing mark excludes the security. A conflicting mark fails validation.
- Panels and session records must fall on the calendar. Only the scheduled close can supply that day's instructions. Omitted sessions consume their slot with no quotes or marks. Omitted panels, missing market evidence or fewer than 60 common names block new risk for every arm. The caller is responsible for the point-in-time provenance of the supplied values.

## Selection and execution

For a positive screen, order the common mask by descending screen value then ID, keep the first ceiling of 30% of the mask, then drop nonpositive values. Within the resulting shortlist compute ascending percentiles with average ties, normalized from zero to one. A singleton gets 0.5. Average the indicated columns with equal weights using exact fractions. Sort descending by this mean, then ascending by ID. Freeze up to ten before any discretionary gate. Do not refill failed slots.

| Arm | Screen | Local rank columns | Gate |
|---|---|---|---|
| M / MG | Raw momentum | Momentum | None / F5 |
| B | F1 | F1 | F5 |
| F / U / R | F1 | F1, F2, F3, F4 | F5 / none / simple |
| O1 | Entire common mask | F2, F3, F4 | F5 |
| O2 / O3 / O4 | F1 | Three remaining columns at one third each | F5 |
| O5 | F1 | All four | None, identical to U |

Start in ₹1,000,000 cash. Use the preceding session's signal for the first block open if that session is supplied. Otherwise the first session in the block is the first signal. Advance signals five **calendar entries** at a time. The entry is t+1 and the exit is t+6. Reject a cohort whose exit would cross the end even when more quotes exist. A blocked exit may remain outstanding at the last close. Signals, gates and availability screens never cancel prior exit obligations.

C2A freezes its limit and ATR size using each book's own equity. The chosen 20 or 40 bp charge enters both sizing and each fill, rounded half-up per fill. Same-open proceeds are excluded by default. The ten-position limit includes unsold holdings. Stops and halt exits supersede repeats. Intrabar touches assume a stop-price fill. A stale close blocks new risk, peak updates and a confirmed 8% halt. Block halts have no restart. No dividends, external flows, corporate actions or fill inference from future bars are modeled.

## Output contracts

**Full report** · `fortitude.c2b.report.v1`. All outputs carry `source: synthetic`. Money in the ledger is integer paise rendered as INR strings. Ratios and returns are decimal fractions unless labeled bp. JSON null represents unavailable results.

| Path | Contents |
|---|---|
| `block`, `config` | Inclusive dates, initial cash, proceeds policy, fee, halt policy, per-arm screen, active weights and gate. |
| `panels[]` | Signal, entry and scheduled exit dates, frozen `mask`, prior count, per-ID exclusions, market flags and shared block reason. Out-of-block dates are null. |
| `arms[arm].cohorts[]` | Screen and gate reason, full ordered ranking with local ranks, pre-gate `selected`, C2A `frozen` targets and post-override `actions`. An ADMIT can still be blocked by the ledger. |
| `arms[arm].daily[]` | Date, confirmed and previous NAV, display NAV, holdings, stops, marks, cash, stale flags, pending exits, peak, halt, exposure, drawdown, net return, charges, turnover and BUY/HOLD/SELL/STAY_OUT intentions with reasons. |
| `arms[arm].events[]` | C2A v1 execution events in order. Inspect actual fills, stops, overshoot, fees, cancelled buys, deferred exits, halt and post-event cash here. |
| `arms[arm].risk_breaches[]` | Realized loss beyond the allocated 0.5% equity budget. Average acquisition cost includes fees. Additions allocate budget by added shares over post-buy quantity. Partial sales release basis and budget pro rata. These diagnostic INR values are fractional. |
| `arms[arm].monthly[]` | Month, full/partial, confirmed, net return, INR P&L and 1% target status. |
| `arms[arm].summary` | Reconciliation, ending balances, net results, exposure, worst confirmed drawdown, charge and turnover totals, counts, halt date, unresolved holdings, stale dates and target counts. |
| `comparison` | Paired daily net spreads for available contrasts, matched days and arithmetic means in bp. On common support the F−M difference is checked against F−B plus B−MG plus MG−M. |
| `selection` | Separate hypothetical choice rows and coverage, independent of execution. |

A daily simple net return uses adjacent confirmed closes, starting from initial capital. A stale date and its successor have no return. Drawdown is NAV/peak minus one. Exposure is invested value over confirmed NAV. Turnover is gross buy plus sell notional divided by prior NAV, with `turnover_inr` available separately. Every event and close reconciles to reported cash, quantities, charges and NAV. Block net results are null if any valuation is stale or holdings remain. Individual confirmed observations are retained.

A month needs all adjacent valuations for a net result. Its endpoints must be actual calendar month boundaries or have supplied neighboring sessions in different months to count as full. Only full confirmed months enter the target denominator. The test uses exact paise against 101% of opening equity. Partial months remain visible.

**Section 10** uses F and B before gates, positions, fees, funding and stops. For each non-cash decision, K is the common number selected. Use the t+1 and t+6 tradable opening prints on the same synthetic price basis. Absent and untradable prints have separate failure codes. Sum simple gross returns of the added names and subtract those displaced to get D. The report gives `D_over_K`, `D_over_10` and `per_changed_slot`. Unchanged names cancel algebraically even if their own labels are missing. Joint coverage still flags these gaps. Unchanged portfolios contribute zero. A missing changed name invalidates the spread. K=0 is a separate CASH row with null spreads. The measured fraction uses all planned non-cash decisions, including incomplete switches. Boundary rejections are outside that denominator.

**Compact report** · `fortitude.c2b.summary.v1` contains the same block and config, per-arm summaries, choice coverage and paired contrasts. No hypothetical outcome affects any trade. These comparisons provide no historical evidence or statistical inference.
