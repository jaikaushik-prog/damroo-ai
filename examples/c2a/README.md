# C2A | Synthetic execution interface

This simulator accepts predetermined targets and invented prints only. It never loads a price history or computes factors. Use the portfolio ledger for accounting. The [demo replay](../../demo/fortitude_replay/README.md) has a separate display format.

## Run from the repository root

Use Python 3.13 and the standard library. The first command writes JSON to stdout. The second creates a new file and refuses to replace an existing one.

```sh
python -B -m fortitude.c2a examples/c2a/scenario.json
python -B -m fortitude.c2a examples/c2a/scenario.json -o c2a-run.json
python -B -m unittest discover -s tests -p test_c2a.py -v
```

For black-box checks, pass `-` as the scenario and pipe one JSON object to stdin. On success the exit code is 0. Bad inputs, broken ledger invariants and file errors produce a nonzero exit with a diagnostic on stderr. No trace is emitted on a simulation error.

In the [example scenario](scenario.json), Friday's signal freezes 196 shares with a ₹510 limit. Monday's ₹505 fill costs ₹98,980 plus ₹197.96. Cash becomes ₹900,822.04. A ₹508 mark gives ₹1,000,390.04 at the close. Tuesday's ₹480 gap through ₹485 brings in ₹94,080 less ₹188.16, leaving ₹994,713.88. Compare the [expected trace](trace.json).

## Scenario v1

The root requires `"schema": "fortitude.c2a.scenario.v1"`, `"source": "synthetic"` and a nonempty `sessions` array. Use unique keys. All money inputs are INR strings or JSON numbers with at most two decimals. Quantities are whole shares. Symbols use uppercase letters, digits and optionally `&._-`. The simulator uses integer paise.

| Field | Contract |
|---|---|
| `config` | Optional. `initial_cash` defaults to 1000000. `initial_peak` defaults to cash plus initial marked holdings and cannot start below that NAV. `same_open_proceeds` is a boolean, default false. Only `halt_mode: "block"` is accepted. |
| `positions` | Optional symbol map of opening snapshots. Each value has positive `quantity`, `mark`, optional absolute `stop` and `remaining_sessions` from 0 to 5, default 5. Zero requests an exit at the first open. One schedules the second open unless renewed at the first close. |
| `sessions[].date` | Strictly increasing ISO dates. Each record advances the exchange clock once, including a session with no prints. Supply the calendar explicitly. No weekday assumptions. |
| `prints` | Optional session array. Each row has `symbol`, `instant` as HH:MM IST on the 09:15–15:25 five-minute grid, `open` and a required boolean `tradable`. Optional `high`, `low`, `close` default to open. Optional `volume` is a nonnegative integer. One row per symbol and instant. |
| `marks` | Optional symbol map of reliable 15:30 closes. Null or absent means unavailable. A bar close does not supply a missing official mark. A buy requires a signal mark. |
| `orders` | Optional array at the session close. Each row has `symbol` and one target specification below. `cohort_date` defaults to the session date and must match it. Lower integer `priority` goes first, default 0. Ties use ascending symbol. Duplicate symbols are rejected. |

**Two ways to set a target.** Supply `quantity` as the desired total holding, including zero to exit. You can give a fixed `stop` or `stop_distance` below the eventual fill. Neither means no new stop. Alternatively supply positive `atr` and nonnegative `traded_value`. This sizes once from closing equity and sets a stop two ATRs below entry. The optional `limit` must match 102% of the signal close rounded down to an executable paisa. This prevents a rounded limit from exceeding the cap. A fixed quantity is a pre-sized instruction and still faces funding and execution checks.

```text
L = floor_to_paisa(1.02 × signal close)
quantity = floor(min(0.005 × NAV / (2 × atr + 0.004 × L),
                     0.10 × NAV / L, 0.005 × traded_value / L))
```

## Processing rules

1. At 15:30 on session t, freeze quantities and limits. Enter at 09:15 on t+1 only. Schedule a sale at the t+6 open. Unmentioned holdings retain their due dates. A repeated target rolls the retained shares to the new expiry. Trade only the difference and keep the tighter stop if adding shares.
2. At every instant process exits before opening buys. A stop or halt overrides a repeat. A nontradable opening quote at or below a stop can queue an exit. Only an explicitly tradable print can fill it. A blocked exit waits across bars and sessions. Simultaneous reasons produce one sale. No forced same-open buyback.
3. At 09:15 an absent, untradable, above-limit or unfunded buy cancels in full. There is no retry or resizing. Check `500 × buying_power ≥ 501 × quantity × open`. Round each 20 bp charge half-up to one paisa. By default same-instant sale proceeds increase ledger cash but become buying power only at a later instant. When enabled they are available after exits at that open.
4. A gap through or exactly to a stop sells at the executable open. Only after processing all opens use the low of an explicitly tradable bar. A touch fills at the stop by assumption and is recorded at bar end, before the next opening at that timestamp. The completed high, low, close and volume cannot select an earlier opening fill.
5. For a missing held mark, retain the last confirmed valuation or the initial fill as a stale estimate. Suppress new risk. Scheduled and forced exits remain active. Only complete closing valuations update the peak or count toward a halt. At `100 × NAV ≤ 92 × peak`, cancel buys, queue full liquidation and remain halted for the block. There is no restart.

## Reading the trace

`fortitude.c2a.trace.v1` contains `source`, the effective `config`, ordered `events` and one `closes` snapshot per session. Every money output is a two-decimal INR string or null. Timestamps carry the IST offset. Preserve array order on ties.

- Events include `instant`, `action`, `reason`, `symbol`, `cohort_date`, `quantity`, `price` and `charge`. The actions are BUY, SELL, CANCEL, DEFER, STAY_OUT and HALT. Only fills have prices. A sale reports per-share `overshoot` and `assumed_intrabar`. DEFER records an outstanding exit at the open or a new stop block. It need not repeat on every blocked bar.
- State after each event includes `cash`, `buying_power`, `charges_total`, `holdings` by symbol, `stops`, `marks`, `nav`, `peak`, `stale`, `stale_symbols` and `halted`. Intraday NAV is indicative, using executable opening quotes seen so far and carried marks. The halt uses only `closes[].confirmed_nav`, which is null while stale.
- Each close also exposes `orders` with frozen target, signed delta, priority, limit, stop terms and decision reason, plus `pending_exits`. Use the final snapshot for unresolved exposure. Ending a fixture never creates a fill.

## Handoff for independent review

The [eight A2B v2 cases](../../review_tests/A2B-ledger.md) drive the [engineering tests](../../tests/test_c2a.py) through the CLI. T6 and T7 can start from seeded positions. For T7 use one remaining session for the old cohort and provide the new targets at that close. For T3/T5 include every session D0 through D6, even if a session is empty. T8 compares the decision snapshot separately from the opening fill.

**T6 rounding discrepancy.** Ten separate sales of 940 shares at ₹88.60 each incur ₹166.568 before rounding and ₹166.57 after. The trace therefore charges ₹1,665.70 and ends with ₹911,174.30. The original expected-value script rounds a single sale of 9,400 shares, giving ₹1,665.68 and ₹911,174.32. The two-paisa difference follows from the required per-fill rounding. Claude's files are unchanged.

**Scope relative to [P01](../../Fortitude-P01.md).** A2B v2 checks funding at the open instead of reserving cash at signal time. Jai's explicit tradability flag controls execution even when completed volume is zero. Only the 20 bp setting is in scope. Fixed targets and seeded positions allow isolated execution tests. The caller supplies cohort dates, calendar and signals. A partial fixture can end before t+6 so earlier decisions remain independent of later records. A future evaluation would need separate end-of-block admission rules. No historical tradeability, settlement practice, cost calibration or performance has been verified.
