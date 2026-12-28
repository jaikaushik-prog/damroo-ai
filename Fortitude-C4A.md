# C4A | Chronological evaluation rehearsal

**Synthetic only. Validation and reserved evaluation remain sealed.** The baseline is [51b166a](https://github.com/jaikaushik-prog/damroo-ai/commit/51b166a842517283eacf32ed55214f3b6d771aa5). The [C3C implementation](fortitude/c3c), [specification](examples/c3c/PROTOCOL.md), configuration, tests and published results are unchanged. This separate runner exercises the factor, gate, selection and accounting path on invented bars. It cannot load a historical partition. No historical run, performance inference, parameter choice or model fitting is part of C4A.

## Reproduce from the repository root

Use a clean checkout of the C4A commit. The rehearsal uses the standard library, Python 3.11 or newer. Reference outputs were produced with CPython 3.13.14. Use that runtime for byte comparisons.

```sh
python -B -m fortitude.c4a preflight
python -B -m fortitude.c4a synthetic --block alpha --check
python -B -m fortitude.c4a synthetic --block beta --check
python -B -m unittest discover -s tests -p "test_c4a*.py" -v
python -B -m unittest tests.test_c3c.Freeze tests.test_c3c.Accounting tests.test_c3c.Reader r3b.test_study r3a.test_features r3a.test_policy -q
python -B -m unittest discover -s tests -p "test_c3a*.py" -q
```

Omit `--check` to print the complete JSON for either invented block. No input files, vault, network, archive, fitted model or environment variables are needed. The full suite replays the feature prefix several times and can take several minutes.

[Preflight](fortitude/c4a/contract.py) verifies the [plan](config/c4a.json) by SHA-256, checks 31 named baseline sources and specifications, invokes C3C's own settings check, and verifies six C4A modules against the [reference](examples/c4a/reference.json). The source fingerprint hashes sorted relative UTF-8 names, each followed by NUL and the binary SHA-256 of its LF-normalized UTF-8 contents. The report hash covers compact, sorted-key, finite JSON without the trailing newline. These are drift checks. Verify the trusted Git revision separately. Do not regenerate pins to clear a failure.

| Exit | Meaning and response |
|---|---|
| 0 | Preflight succeeded or a synthetic run completed. Only `--check` compares the report to its frozen hash. |
| 1 | Source, configuration, version, data, reconciliation or output mismatch. Discard the run and reproduce from the pinned revision. |
| 2 | Invalid CLI, including path, release or date overrides. |
| 3 | Historical request denied before importing readers. There is no enabling flag. |

## Block contract

[Block](fortitude/c4a/contract.py) takes an ordered prefix of exchange sessions, a first portfolio index and an exclusive end given by the prefix length. The public CLI constructs only the two built-in blocks. Calendar positions are zero-based from the common origin. A scheduled outage stays on the clock. A special live session advances the live clock only. Unresolved hours cannot supply executions.

| Invented interval | Global indices | Eligible timing at close t | Rejected t |
|---|---|---|---|
| Feature warm-up | [0, 380) | None traded | — |
| alpha | [380, 398) | 379, 384, 389 | 394 |
| beta | [398, 416) | 399, 404, 409 | 414 |

- [Formation](fortitude/c4a/formation.py) requests each session once in order through the selected endpoint. It checks the returned date before consuming the row mapping. The 62 fictional C3A series use generated five-minute extrema and recomputed ATR14. Index 44 is short and 92 is absent. The prefix supplies feature history. No prior book, execution tape, saved decision or label is imported.
- Replay starts at the common origin. Preserve the R2 warm-up and `t % 5 == 4` on live indices, independent of coverage, prior trades or the new block start. Assign by entry. A previous close can supply a fresh decision for the first session, using starting cash. Require `lo <= t+1` and `t+6 < stop` before orders or forward quotes. A seam-straddling cohort belongs to neither block. The last valid beta exit is 415. Endpoint diagnostics run after selection, with the same fence.
- Use the R2 provisional unranked prior universe and leave-one-out support. Reuse R3B Stock and C3A event arithmetic for aligned F1, F2 burst dependence and 126-regular-step F3/F4 with 12/8 events. Require at least 60 matched names under 60/60 and independently 58/60. Apply R3B ranks and C3C's C2B cross-check, including O1. Feed the same market intervals and prior membership to the R3A simple gate. Missing current evidence blocks all new risk. M, U, O5 and passive context can ignore insufficient simple history or a veto. Mandatory exits survive.
- [BlockBook](fortitude/c4a/ledger.py) adapts the calendar-dependent freeze and execution loops. It calls C3C's sizing function and inherits buy, sell, stop monitoring and confirmed close accounting. Each independent book starts at 100 cash and peak with no holdings, plan, costs or halt. Retain the 10-slot cap, fractional 10% capital and 0.5% planned risk limits, two ATR stop, 102% limit, EW control and 8% confirmed closing halt. No restart, leverage or simultaneous sale funding.
- Use traded 09:20 or 09:25 bar closes at t+1 and t+6. Respect netting, deferred sales, next traded close after a subsequent-bar touch, the stale-mark freeze and identity breaks. No terminal liquidation or search beyond the cutoff. A blocked terminal sale stays unresolved even with a closing mark. BH10 holds the first ten stable eligible keys from its single attempt and can end marked. It is a passive illustration.

## Aggregate interface

[JSON Schema 2020-12](examples/c4a/aggregate.schema.json) describes `fortitude.c4a.aggregate.v1`, restricted to `source=synthetic`. Read [report.py](fortitude/c4a/report.py) for the calculations. Do not infer position by sorting the rows.

| Field | Interpretation |
|---|---|
| `first_index`, `calendar`, `signals`, `rejected`, `coverage` | Portfolio dates only, absolute signal and rejected indices, then scored panels, owned panels and gate counts by minimum. A scored panel can be rejected at the boundary. |
| `columns`, `books` | Zip each row with the column names. Independent runs cross 60/58, two clocks, 20/40 bp per side, 0/5/10 bp adverse slippage and ATR/EW. Eleven active arms give 528 books, plus 24 EW BH10 contexts. |
| `months`, `monthly`, `primary_nav` | Month returns by book row and month index, including partial edge months. Eight NAV paths for F, M, B, U at 09:20, 20 bp, zero slippage, ATR and both minima, keyed by decimal book row index and aligned to the calendar. |
| `comparison_columns`, `differences` | 48 rows of F minus B, M, U and O1–O5 in percentage points. Require F/R and U/O5 accounting and history equality in each setting. |
| `endpoints` | 22 separate ten-slot complete-cohort diagnostics at primary execution settings, with missing counts and limit rejections. No feedback to decisions or ledger. |

Returns, drawdown, win rate and exposure are fractions. Fees, slippage and shortfalls are NAV units. Turnover is cumulative two-sided reference notional divided by 100. Use adjacent confirmed returns starting from cash, sample volatility and zero-rate Sharpe annualized with 252 sessions. The win denominator is all sales including trims. Count months reaching 1% over measurable months. A missing mark is null and breaks both adjacent return pairs. `partial_marks` flags incomplete risk observation. `unresolved` suppresses terminal return and affected spreads. Treat remaining marks and interval statistics as diagnostics only. No security identifiers, raw bars, manifests or transactions appear in the export.

## Development coupling inventory at 51b166a

The following constants and files explain why the original runners cannot be pointed at another period. Counts are development assertions or published reconciliations from the baseline. No input inventory was queried for C4A.

| Layer | Dependency and required isolation |
|---|---|
| C1B custody | [custody.py](c1b/custody.py) binds START/END to 2015-02-02 through 2021-12-31 IST. BLOCKS and the date router encode all three inclusive envelopes. The one-time router is tied to the C1 dialect, 497 files, 79,259,890 rows and 4,520,167,780 bytes. The private manifest, job parent, key order, header, date-before-payload checks, path/link restrictions, row count and digest at exhaustion protect development. Never rerun routing, replace those constants or select a different parent. |
| C1B observation and calendar | [observe](c1b/observe.py), coverage, units, sessions, run and render depend on `support-v1` per-key masks, input digests, C1 calendar reconciliation (389,961 rows), development holiday/poll/budget lists, dated action probes and the 17,235-row prelisting quarantine before 2019-09-19. Distinguish seen, valid and positive volume. [C1C](c1c/diagnose.py) pins the mask inventory, eight special and seven review sessions, 18 missing dates and the source-cycle investigation. Never extrapolate the 101-day pattern. [C3B installation](fortitude/c3b/guarded.py) checks its fixed config, floor, temporary vault, consent, mask pin, 497 jobs and 47,913,984 rows. |
| R2 | [clock.py](r2/clock.py) builds DAYS, LIVE, REG, REG_SET, LAST, SIGNALS and warm-up positions from C1C at import. It checks 1,713 live and 1,698 regular dates, first event 2016-02-04, 126 floor 2016-08-08 (1,327 regular, 267 decisions) and closed 252 floor 2017-02-10 (1,201, 242). Inputs fix the installation, date index, 446 retained keys, 75 intervals and 76-price stride. Engine and summaries index that panel, months and rolling masks. Summaries reconcile C1C totals, 18 outages, 23 shock starts, 1,620 pool dates, 118,709 intervals, 16 removal losses, 1,474 RV grids and 744 vectors. Only the numerical support routines are reused. |
| R3A | [Features](r3a/features.py) and [policy](r3a/policy.py) have no dated installation. The caller supplies the vintage, daily support and exact common path. Keep 75 regular moves, 50 consecutive live closes on at least 60 prior members and at least 100 valid RVs in the preceding 126 scheduled regular slots. Retain holes and exclude today from P80. Veto on RV above P80 **and** breadth below 40%. Historical coverage counts are evidence only. No HMM path is run. |
| R3B inputs and archive | [Source](r3b/source.py) fixes the same calendar, first/last slots, review exclusions, masks, manifest order, 497 streams and 446-key anonymous panel after empty files. [Archive](r3b/archive.py) checks the R2 clock, discovers the latest completed private pilot by modification time, and checks version `0e71fac59953e9c1d968be37136e996e19ed6c9a` and compressed decision/label digests. Anonymous indices require a separate ordering commitment for future runs. No pilot discovery, archive read or imported labels in C4A. |
| R3B formation and study | [Factors](r3b/factors.py) binds FIRST, DATES, LIVE and 267 frames, choices uses REG_INDEX and development controls. Study and checks use global t+6, review endpoints and next regular lookup. Stats, panels, detail, tables and reporting depend on the 266 mature slots, FIRST-relative resampling and development comparisons including 117/115/100, 263/139/121 and R2 event counts 771/423. Never extend endpoints, next-regular targets or resampling across a seam. The rehearsal computes only the fenced C3C endpoint diagnostic. |
| C3C | [Settings and choices](fortitude/c3c/choices.py) pin the archive, config, ordered frames, both file digests, 446 key positions and 117/263 panels. Source binds DATE_INDEX, EXPECTED, TRADE, TIMES, LAST, 18 outages and raw-score/beta checks. Its retention search can reach beyond t+6. Engine uses FLOOR, DAYS and slot globals. Report uses development calendar, month ends, elapsed span, BH10, endpoint bounds and 552/48 grid counts. The original CLI compares against the published development JSON. C4A imports definitions but never invokes the development loaders or rewrites module globals. |

## Acceptance and release checklist

- [x] [16 C4A tests](tests/test_c4a.py) passed. A read fence fails on any attempt to request beta during alpha. Removing all bars from index 389 changes later outcomes and leaves earlier scores, gates, picks and ledger history identical. Both blocks produced three in-bounds panels and rejected one per minimum. Tests cover prefix carry, independent cash and halt reset, exit deferral, missing gates, malformed inputs, digest drift and refusal of both historical requests.
- [x] Compared eight invented books with the original C3C ledger on matching regular slots. Both complete grids reproduced their reference hashes. The listed 98 C3A, C3C, R3A and R3B regression tests passed. No production calendar, historical archive, large-panel resource profile or released-custody integration was tested.
- [ ] **Before validation**, Jai records fresh-extension availability and provenance under [P02 §2](Fortitude-P02.md), then freezes the comparison matrix, parameters, clock origin, entry ownership, exposure and cost assumptions, allowed outputs, code, runtime and source versions under [P03](Fortitude-P03-Five-Factor-Protocol.md). The C3C proxy still lacks verified identities, adjustments, liquidity ranking and executable quotes. Explicitly accept its exploratory scope or withhold claims requiring those inputs.
- [ ] **Separate custody work is required.** Implement and review a new reader with an immutable owner-approved release record for exactly one target and its allowed feature prefix. Require a private split-specific allowlist, per-file counts and digests, support masks, ordered stable keys and reset rules, signed-off IST session/exception calendar and expected dimensions. Preserve scheduled gaps and the development phase. Reject unexpected keys, links, parents, duplicate slots, invalid dates before OHLCV decoding, incomplete reads and digest mismatches. No mixed files, directory discovery, cross-block cache or override. Leave C1B and C3C guards intact.
- [ ] Replace fixture-only key allocation and synthetic date limits **in the separate future adapter**. Verify prefix replay or a feature-only checkpoint against its source hashes. Bind any new archive to block, code, calendar, key order, masks and separate decision and label digests. Check memory use at full size. Add a distinct historical export version with release provenance and private audit trail. Retest fences, ledger parity and aggregate reconciliation before any release. Keep private material outside Git.
- [ ] **Validation requires explicit written permission from Jai** for 2022-01-01 through 2023-12-31 IST inclusive and development feature history only. Freeze outputs, record failures and any subsequent changes. Keep the reserve closed.
- [ ] **Reserved evaluation requires a later independent release from Jai** after validation review and a final code, data and comparison freeze. Authorize 2024-01-01 through 2025-08-26 IST inclusive and explicitly permitted development and validation features only. Start in cash, run once, preserve all results, record any failure and obtain approval before any rerun. No tuning or diagnosis on the reserve. C1 already inspected quality and two bonus windows. At most describe this as outcome-blind. If a fresh extension is secured, keep it separately locked and treat the supplied reserve as secondary replication.

### Proposed commands after the respective releases

At the separately approved revision, run preflight first and stop on any error. These invocations are reserved interface names. **Both historical commands currently return 3** even if files exist. A release alone cannot enable them in this revision.

For the validation release only

```sh
python -B -m fortitude.c4a preflight
python -B -m fortitude.c4a run --block validation
```

For the later reserved release only

```sh
python -B -m fortitude.c4a preflight
python -B -m fortitude.c4a run --block reserved
```
