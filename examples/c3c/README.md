# C3C | Run and consume the development simulation

[Results](../../Fortitude-C3C.md) · [Protocol](PROTOCOL.md) · [Frozen grid](../../config/c3c.json) · [Dashboard JSON](aggregate.json)

**Exploratory historical simulation using as-stored prices and assumed execution. Economic adjustments and investability are unverified.** Keep that scope visible with any chart. The [C3B verified-execution result](../../Fortitude-C3B.md) is separate.

## Reproduction

Python 3.13, standard library, repository root. Tests use only invented examples and the reviewed aggregate.

```sh
python -B -m unittest discover -s tests -p "test_c3c.py" -v
python -B -m unittest discover -s tests -p "test_c[23]*.py" -q
python -B -m unittest discover -s r3b -t . -q
python -B -m unittest discover -s r3a -t . -q
python -B -m unittest discover -s review_tests -p "test_a*.py" -q
```

Only authorized development machines with the existing C1B vault and completed R3B build can execute the next commands. Use either command for one full pass. The first compares the entire serialized export with the published file. The second emits the export to stdout. Progress is sent to stderr.

```sh
python -B -m fortitude.c3c --check
python -B -m fortitude.c3c
```

If the private temporary archive expired, the existing authorized [R3B build](../../r3b/README.md) recreates it with `python -B -m r3b build`. Keep the installation, archive and all non-aggregate outputs private. Do not route source CSVs. The CLI accepts no date, file, policy or fill overrides. It stops on failed consent, calendar, digest, selection, source alignment or accounting checks.

## Implementation

1. [choices](../../fortitude/c3c/choices.py) checks the latest complete archive against the protocol version and both recorded digests. It never decodes the label file. It checks row ordering, masks and shortlists and uses C2B exact ranks to check the first ten choices and supply O1. Picks stay in archive priority. A passive cohort is formed once per rule.
2. [source](../../fortitude/c3c/source.py) reuses C3B's installation, R2's schedule and the C1B guard on every record. Workers preserve original order and omit only empty masks. There is no separate archive key-order digest. Every archived stock row must match its reconstructed aligned raw score, pair count, membership and prior beta exactly. All signal pool sizes must agree. Keys without scores cannot be traded.
3. The reader retains all final marks in memory. It decodes intraday closes and lows only for the union of possible holding windows plus the next supported exit day. It computes true ranges only where needed. The storage plan includes all candidate picks before gating, regardless of their eventual results. A session with unresolved hours cannot fill an order. A valid positive last slot still serves as R2's provisional closing mark. No cross-gap identity inference.
4. [engine](../../fortitude/c3c/engine.py) runs each fractional book in chronological order with 36-digit decimal arithmetic. The cash-flow and cost-basis checks allow only decimal summation residue below 1e-18 NAV units. Trade decisions and the drawdown test have no tolerance. Each new purchase uses the slipped price less two ATR as the stop. A scheduled roll resets it from the observed reference. Sell proceeds become available only after that instant. The passive control holds its original fills to the terminal mark. No terminal sale fee.
5. [report](../../fortitude/c3c/report.py) checks all F/R and U/O5 closing paths, metrics and months. It independently recomputes passive cash, initial quantities and terminal wealth. No portfolio trades or security histories leave the process.

## Dashboard contract

Require `schema == "fortitude.c3c.aggregate.v1"`. The JSON uses column arrays to avoid repeated keys. Monetary fields are normalized NAV units. Rates are fractions, with percentage points only in columns ending in `_pp`. Numeric summaries round to nine decimal places. Null means unobserved or undefined. Retain zero cash returns and explicit nulls.

```js
const records = report.books.map((row, index) => ({
  ...Object.fromEntries(report.columns.map((key, i) => [key, row[i]])),
  monthly: report.monthly[index],
  nav: report.primary_nav[String(index)] ?? null
}))
const primary = records.find(r => r.minimum === 60 && r.execution === "09:20"
  && r.fee_bp === 20 && r.slippage_bp === 0 && r.sizing === "ATR" && r.arm === "F")
```

| Field | Interpretation |
|---|---|
| scope, starting_nav, calendar | Warning, initial 100 and all 1,338 portfolio dates after formation. ISO dates in IST. |
| audit | Archive checks, full-period outages, 267 signals and one rejected boundary. Gate counts apply to matched in-bound panels before any portfolio halt. |
| columns, books | One row per minimum, execution time, fee, slippage, sizing and arm. 528 active and 24 passive books. BH10 belongs to EW only. |
| months, monthly | All 65 month labels and net returns per book in the same order, including cash months. No compounding across absent month ends. |
| primary_nav | Object keyed by zero-based book index with one closing NAV or null per calendar date. F, B, M and U at 09:20, 20 bp, zero slippage, ATR, both rules. Never interpolate a stale mark or connect adjacent returns across a gap. |
| comparison_columns, differences | 48 setting rows. F minus comparator terminal net return in percentage points. |
| endpoint_columns, endpoints | Separate 20 bp, 09:20, no-slippage cohort diagnostic. Missing endpoints exclude the entire cohort. Mean net is a ten-slot fraction. |

For each book, `ordered_cohorts` requires at least one frozen target. `invested_cohorts` requires a purchase or roll. Selected counts are after portfolio overrides, before missing ATR. Missing entries include cancelled roll instructions. Rejected top-ups can retain existing units. Blocked exits and unresolved hours are counted per affected holding-day. Missing bars count held slots without a usable trade on resolved grids. Wins use positive pooled net P&L per sell fill, including trims. Each buy contributes its fraction of the frozen position risk budget to pooled cost. A sale consumes the same proportion of pooled budget as pooled cost. Loss breaches exceed that budget. A stop overrun measures an adverse slipped exit relative to the stop before fees. Turnover is cumulative, two-sided and expressed in multiples of 100 initial NAV.

Use confirmed peaks only. Annualized volatility and Sharpe omit pairs with either endpoint missing. The peak-to-current drawdown may miss troughs on stale days. An 8% halt is a decision threshold, with losses possible beyond it before liquidation. Terminal return, cash, open positions, unresolved positions and broken identities are separate fields. The passive maximum end weight is a concentration warning.
