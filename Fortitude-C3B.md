# Fortitude C3B | Development readiness and integration results

**Historical portfolio performance is unavailable.** The guarded development scan completed. The approved six-field installation cannot support a formal liquidity-ranked portfolio or verified execution. Under [P02 §§4–6](Fortitude-P02.md) a provider label cannot establish EQ identity and a close-times-volume proxy requires reconciled economic units. The sole declared reference is the prior liquidity basket. No R2 unranked basket was substituted.

[Decision record](DECISIONS.md) · [Frozen settings](config/c3b.json) · [Reviewed aggregate](examples/c3b/development-summary.json) · [Synthetic interface](examples/c3b/README.md)

## Development observations

| Guarded check | Result |
|---|---:|
| Source files and development rows | 497 and 47,913,984 |
| Quarantined prelisting rows | 17,235 |
| Labels with retained observations / no retained observations | 446 / 51 |
| Live dates / regular dates / absent scheduled dates | 1,713 / 1,698 / 18 |
| Label-days with observations | 643,232 |
| Observed opening / final endpoint proxies | 623,089 / 639,698 |
| Daily OHLC with a complete valid grid and endpoints | 609,641 |
| Positive ATR14 observations in provider price units | 444,193 |
| Regular label-days with 72+ positive bars and endpoints | 536,118 |
| Prior 54/60 complete-grid support, before unit checks | 550,551 |
| Long-gap restarts / affected labels | 47 / 21 |
| Verified dated exchange keys / formal eligible securities | 0 / 0 |

The 18 absent dates remain in place. Each missing close breaks both adjacent pairs. Clock time advances even when an entire session is missing. A complete grid means that the pinned valid mask covers the expected slots. The endpoint proxies use positive-volume observations. The source does not establish official settlement prices or executable orders. ATR uses the mean of 14 consecutive live true ranges with an adjacent prior close. Sessions with unresolved hours are excluded from range estimation. No economic-unit conversion is applied. Provisional histories restart at resumption after at least 20 missing live sessions. There is no verified cross-gap identity renewal.

## First historical comparison

The fixed clock starts 2 February 2015. The signal grid starts 6 February 2015. From the 8 August 2016 structural floor there are 1,338 live closes and 267 scheduled decisions from 12 August 2016. The 28 December 2021 cohort would exit beyond the development boundary. The last in-block signal is 21 December 2021. No session beyond 31 December 2021 is consumed.

| F1 coverage | Cost per side | Stock-input screen dates | Formal eligible decisions | Admitted cohorts | F−B | F−M | F−U and omissions |
|---|---:|---:|---:|---:|---|---|---|
| 60/60 | 20 bp | 114/267 | 0 | 0 | N/A | N/A | N/A |
| 60/60 | 40 bp | 114/267 | 0 | 0 | N/A | N/A | N/A |
| 58/60 | 20 bp | 221/267 | 0 | 0 | N/A | N/A | N/A |
| 58/60 | 40 bp | 221/267 | 0 | 0 | N/A | N/A | N/A |

The diagnostic 54/60 count was 221/267. The **stock-input screen** asks whether at least 60 labels have current 72-bar quality, lagged grid support, positive ATR14 and enough adjacent stock pairs in the fixed last 60 live slots, including today's pair. This is an availability count before market alignment, slope validity, event minima, identity and units. It is different from R2's stock and event intersection. No synthetic scores, proxy results or unverified labels enter the historical comparison.

Every registered combination of M, MG, B, F, U, R and O1–O5 was screened out before portfolio simulation. Each book has configured starting capital of ₹10,00,000. There are no measured ending balances, gate decisions, trades, costs, monthly outcomes, risk metrics or paired returns. Missing performance is represented by null. A high percentage of cash days or a 0% return would imply an executed experiment. F/R historical equality is untested.

### Evidence needed for a valid run

1. Dated exchange, EQ series, ISIN and symbol intervals, listing and exit status, plus identity links at resumptions. All 446 retained labels remain unresolved. An inventory of surviving files cannot establish historical membership.
2. Effective-dated corporate actions and a consistent split/bonus signal basis linked to raw contemporaneous execution units. The fixed pre-bonus probes show 4/4 prices near half scale and 4/4 volumes near double scale. The two post-event volume probes were near the disclosed scale. None of the six volume checks matched exactly. These controls cannot prove panel-wide adjustments. The two turnover probes cannot validate the entire panel.
3. Verified INR traded value, or compatible rupee prices and share volumes on complete grids. Lagged daily grid availability alone cannot authorize sorting or sizing. There is no designated synchronized independent index. The chosen top-100 reference cannot be formed and no alternative can be selected from returns.
4. Independently timestamped execution evidence for opening tradability and the separate 09:20 sensitivity. Neither is supplied by the six OHLCV fields. Orders must already be committed. Never infer an earlier fill from the completed bar's volume, high, low or close.

## Synthetic accounting check only

These are deliberately invented inputs. They test integration and preserve the adverse F−B differences. They offer no estimate of investment returns. The example with the extra 62nd name also exercises suppression after a missing held mark.

| Coverage | bp | B | F | M | U | O1 | F−B | F = R |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 60/60 | 20 | 1.7963% | 1.3023% | 1.7963% | 1.3023% | 0.2909% | -0.4940 pp | Yes |
| 60/60 | 40 | 1.3999% | 0.7103% | 1.3999% | 0.7103% | -0.4952% | -0.6895 pp | Yes |
| 58/60 | 20 | 1.7237% | 1.2524% | 1.7237% | 1.2524% | 0.3471% | -0.4713 pp | Yes |
| 58/60 | 40 | 1.2880% | 0.6212% | 1.2880% | 0.6212% | -0.4392% | -0.6668 pp | Yes |

All 44 books reconciled. The F and R portfolios agreed each day even though fallback provenance differs. At strict 20 bp, F executed 69 fills with ₹5,917.91 in charges. B and M each executed 70 with ₹3,962.60 in charges. For all omission contrasts, run the full synthetic command below.

Returns use confirmed closing NAV and include both-side fees. Differences are percentage points. The [interface guide](examples/c3b/README.md) defines every metric, sample and assumption.

## Verification

I consumed the guarded frame iterator once and passed its aggregate counts to the report builder. I checked counts for original rows, invalid observations, zero volume, quarantine, retained labels, complete grids, the 72-bar endpoint screen, late resets, unit probes and missing dates against the existing C1B audit. The wrapper was tested with an invented provider. The commands below combine the two stages.

C3B passed 14 tests. C2A, C2B, C2C, C3A, A2C, A3A and R3A passed 167 regression checks. Two synthetic CLI runs with different hash seeds produced identical JSON. A delayed-fill scenario with insufficient prior RV history admitted M while F and R abstained. No HMM fit, optimization, validation or reserved data access occurred.

## Reproduce

Use Python 3.13 from the repository root. Only the first two commands require the original approved C1B installation. They print aggregate JSON to stdout without writing to the vault. Choose either the compact projection or the full export. Each reads the development streams to exhaustion.

```sh
python -B -m fortitude.c3b.development --summary
python -B -m fortitude.c3b.development
python -B -m fortitude.c3b --all
python -B -m fortitude.c3b --delayed --fee-bps 20 --minimum 60
python -B -m unittest discover -s tests -p "test_c3b*.py" -v
```

The historical reader calls the original C1B consent, date guard, source digests, mask inventory pin and per-label mask checks. It consumes one live day at a time in lockstep using the frozen R2 calendar. The full export carries calendar dates, scheduled opportunities, reasons and per-book availability. Neither command accepts a new source, date override, unit switch or tradability override. A failed custody check exits with no report. The six-field adapter has no dated identity or execution feed. An additional authenticated adapter would be needed to provide those inputs before historical portfolio results could be produced.
