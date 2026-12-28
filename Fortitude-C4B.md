# C4B | Historical evaluation adapter

**Engineering complete. No historical target released.** [C4B](fortitude/c4b) was built from [ae51120](https://github.com/jaikaushik-prog/damroo-ai/commit/ae511204e502ea347f21e11c791eb0ce9ad8a60b). The original [C3C protocol](examples/c3c/PROTOCOL.md), [C4A rehearsal](Fortitude-C4A.md), source pins and custody code are unchanged. Only the established development partition was used for parity. No validation or reserve data was opened, profiled or evaluated.

## Evidence and reproduction

Use a clean checkout and CPython 3.13.14 from the project environment. C4B needs the standard library including the path junction checks in Python 3.12+. Run these from the repository root.

```sh
python -B -m fortitude.c4a preflight
python -B -m fortitude.c4b preflight
python -B -m fortitude.c4b synthetic --block alpha
python -B -m fortitude.c4b synthetic --block beta
python -B -m unittest discover -s tests -p "test_c4b*.py" -v
python -B -m unittest tests.test_c3c tests.test_c4a.Isolation tests.test_c4a.TerminalRisk -q
python -B -m unittest discover -s review_tests -p "test_a3e*.py" -q
```

The synthetic CLI emits a complete JSON object on stdout. [The fixtures](fortitude/c4b/fixture.py) generate 62 fictional series, temporary CSV partitions, manifests, calendars, an exact release record and a one-use receipt. Both synthetic blocks reproduce the original C4A aggregate checksums when the C4A reporter consumes the adapter's frames, choices and execution tape. Removing all observations from index 389 changes later results while preserving earlier scores, admission, selections and ledger history.

The next two commands are **development parity checks only**. They require the existing private C1B development installation and, for the ledger comparison, the frozen R3B development archive. They emit only aggregate checks. Do not reroute original files or rebuild pins on failure.

```sh
python -B -m fortitude.c4b reader-parity
python -B -m fortitude.c4b parity
```

| Verification | Observed result |
|---|---|
| [New input reader](fortitude/c4b/inputs.py) against R3B and C3C | First three populated streams in manifest order, 1,713 sessions each. Exact matches for seen/valid-grid flags, positive masks, closing prices, 76-point grids, 645 ATR checks and 3,189 retained close/low paths. |
| [Development ledger](fortitude/c4b/parity.py) | C3C's verified reader checked all 497 streams and 73,413 frozen score rows. All 552 C4B books agreed with the original engine on 1,338 closing steps each at nine-decimal publication precision. Money, counts, halt dates and terminal holding keys agreed. |
| Published aggregate | Exact matches for calendar, coverage, book rows, 65 monthly slots, eight primary NAV paths, 48 comparison rows and 22 endpoint rows. The source release remains reproducible. |
| [A3E-1](review_tests/A3E-verification.md) | At constant 100, ATR moving from 1 to 61 reproduced two counted buys in the frozen ledger. C4B counted one buy and one trim. All 48 additional price, fee, slippage and ATR combinations passed. |

The ledger comparison uses the **same frozen decisions and guarded execution inputs** for both engines. The reader sample checks extraction separately. C4B did not independently rescore every historical factor. Full-size feature replay runtime and memory, target inputs, and the live release process remain unverified. [Verification receipts](examples/c4b/checks.json) contain no security rows. All 17 C4B tests, 21 C3C tests and 10 selected C4A tests passed. A3E recorded 78 passes and the one expected failure on C3C. Both C4B CLI report hashes matched under hash seeds 113 and 71. The hashes cover compact sorted-key ASCII JSON, excluding stdout's trailing newline.

## Mechanics that remain fixed

- The [clock](fortitude/c4b/engine.py) starts with the complete R2 development schedule including the 18 outages. Each signed-off later calendar extends it, keeping regular, special, unresolved and missing sessions distinct. The [feature pass](fortitude/c4b/formation.py) uses only observations through each decision. A close or market interval is never bridged. Live index modulo five stays four.
- Keep all ordered routing keys, including empty histories, so a label's first appearance cannot reorder earlier names. Carry only observations, rolling state and identity breaks. Apply the original prelisting quarantine in the C1B prefix. Reset on return after at least 20 absent live sessions. The prefix supplies no execution bars, book, halt, historical targets or forward labels.
- Assign a cohort by entry. A fresh signal at the last prior close can trade on the first target day. Require both t+1 and t+6 inside the same target before orders or diagnostic endpoints. Never look beyond the last target session for a deferred sale. No terminal sale is invented.
- Use the provisional unranked prior universe, R2 references and leave-one-out checks, R3B Stock, C3A decimal events and R3A simple F5 with the same market intervals. Use strict 60/60 and predefined 58/60, 60 simultaneous scores, the C3C choices and C2B rank cross-check. The primary comparison is F versus B (F1 plus gate), then F versus M (ordinary momentum). Keep MG, U, R, all five omissions and separate BH10 context. Current market evidence is mandatory for all entries. Insufficient rule history blocks gated entries. Exits survive.
- Use independent books starting at 100 cash, ten fractional slots, 10% capital cap, 0.5% ATR risk budget, two ATR stop, 102% limit, no simultaneous sale funding and an 8% confirmed closing halt without restart. Preserve EW sizing, completed 09:20 and 09:25 time choices, per-side fees of 20/40 bp and adverse slippage of 0/5/10 bp. Stops use the next supported close after a subsequent-bar trigger.
- After the original sale accounting for a trim, set units to the exact frozen target. Skip purchase processing on equality, including limit and funding checks. Each order must reconcile to exactly one buy, at-target roll or cancellation. A trim must belong to an at-target roll. The [new tests](tests/test_c4b_ledger.py) check exact remaining units and unchanged purchase notional even above the entry limit. The old A3E regression remains an expected failure on the unchanged baseline.

## Aggregate contract for a future consumer

The JSON schema name is `fortitude.c4b.aggregate.v1`. Synthetic runs print it. A separately released historical run writes the aggregate privately and prints only a receipt. Check `schema`, `provenance.source` (synthetic or historical), `block`, release digest, runtime and engine digest before loading. The [reporter](fortitude/c4b/report.py) preserves C3C's table ordering and adds metadata. Bind by column name and row index. Never present invented observations as history.

| Fields | Consumer rule |
|---|---|
| `calendar`, `first_index`, `signals`, `rejected`, `audit` | Use live dates from the cash start and absolute signal indices. Coverage by F1 minimum includes scored panels, in-bound panels and gate counts. |
| `columns`, `books` | Zip the headers with each of 552 rows. The first six values are minimum, execution, fee bp, slippage bp, sizing and arm. All 528 active and 24 passive books are independent. |
| `reasons[j]` | Status, orders, at-target rolls and mutually exclusive per-signal counts for book j. Boundary, insufficient panel, missing market, insufficient rule history, veto, no target, halt, stale, no orders and ordered cohorts partition the schedule. Order failures, pending exits, fees, trades, stops and overrides are in the corresponding book. |
| `months`, `monthly[j]`, `monthly_pnl[j]` | Calendar month ends including partial edge months and cash after halts. Use 100 for the starting mark. A missing endpoint gives null. Target rate divides months reaching 1% by measured months only. |
| `primary_nav` | Eight paths keyed by decimal book row index for F, B, M and U at primary execution, fees, slippage and sizing under both F1 masks. Preserve nulls. |
| `comparison_columns`, `differences` | 48 terminal contrasts in percentage points. A halt changes exposure. Terminal spreads alone do not isolate selection quality. Retain both execution times for every omission. |
| `endpoint_columns`, `endpoints` | Separate ten-slot t+1 to t+6 cohort diagnostic. F and B use admitted dates. M and U may include additional dates. Never merge those means into ledger returns. |

NAV, fees, monthly P&L and slippage use normalized units. Returns, drawdown, exposure, target and sell-win rates are fractions. Sell wins include trims. Turnover uses both sides' reference notional divided by 100. Daily risk statistics follow C3C with adjacent confirmed **closing** marks only, excluding the opening cash-to-first-close pair included in C4A. Use sample standard deviation, 252 sessions and zero risk-free rate. CAGR uses elapsed calendar days. A missing mark breaks adjacent pairs. `partial_marks` identifies incomplete observations. `unresolved` suppresses terminal return, CAGR and related comparisons even if a final mark exists. A marked, unbroken BH10 position can remain open. BH10 is illustrative context only.

## Owner checklist and release contract

The [registry](fortitude/c4b/approvals.py) is empty. Only a separate owner-reviewed commit may register an exact block name and SHA-256 of its immutable private release record. The trusted Git checkout and owner permission form the approval boundary. Hashes detect drift. Local receipts cannot defend against an operator replacing the checkout or deleting files. Keep a single controlled installation and preserve all receipts.

1. Before validation, record fresh-extension provenance or unavailability under P02, the comparison freeze, source revision, runtime, execution assumptions, permitted history, and output location. Confirm the unranked proxy, survivor selection, unresolved adjustments, units and assumed execution limitations. Confirm sufficient local memory and disk. The reader streams one instrument at a time then retains compact arrays for the prefix and the target's close/low paths in memory.
2. After explicit release preparation authority, use the existing routed installation. Do not reroute or alter the raw inputs. Keep a private folder named `Fortitude-C4B/<target>` under the same local temporary root used by C1B. Never commit private records. For each allowed later part supply `<part>.manifest.json` and `<part>.calendar.json`. Use UTF-8 JSON without a BOM. Hash each file's exact bytes.
3. The manifest is an ordered list of `[key, row_count, sha256]` entries including header-only keys. Each file digest covers the header and original bytes. Row counts exclude the header. Match C1B's 497 routing entries in their original order. The calendar is a chronological list of `[YYYY-MM-DD, slots, resolved]` rows. Slots are unique increasing integer five-minute **start** indices since IST midnight. Ordinary sessions use 111 through 185 inclusive. Preserve scheduled outages, extraordinary sessions and unresolved hours. The owner must verify calendar completeness independently. Data presence cannot recover absent scheduled days.
4. Provide `release.json` in the target folder with exactly the fields below. The [adapter](fortitude/c4b/adapter.py) rejects duplicate JSON keys, changed files, version drift, wrong order or unauthorized history. No external target label, outcome archive, fitted model or old book is an input.

| Record field | Required value |
|---|---|
| `schema`, `owner`, `id` | `fortitude.c4b.release.v1`, `Jai`, a unique 1–64 character ASCII alphanumeric or hyphen ID |
| `target`, `history` | `validation` with `["development"]`, or `reserved` with `["development","validation"]` after a later release |
| `python`, `engine_sha256` | Exact C4B preflight values from the approved revision. The fingerprint includes the frozen baseline dependencies, C4A code, plan and reference and C4B engine modules. The approval registry is committed separately to avoid a circular digest. |
| `prefix_sha256` | [projection(jobs, development_clock())](fortitude/c4b/adapter.py) from guarded C3B installation jobs. Commits to the ordered development file keys, counts and digests, C1C mask pin and R2 calendar. Use compact sorted-key ASCII JSON without a trailing newline for this derived hash. |
| `parts` | Ordered list containing validation alone for validation, or validation then reserved for the later run. Each object has exactly `name`, `manifest` and `calendar`. The last two are lowercase SHA-256 hex digests. Retain the approved validation calendar and file vintage for feature history. |

The original C1B date and mask controls remain in force for development. Later stream bytes must agree with **both** the target manifest and original routing record. The reader verifies header, IST dates before price decoding, strict timestamp order, bounds, calendar inclusion, row totals, file identity and digests. It rederives valid and positive support using the frozen C1B decoder. Invalid bars, zero volume and a missing observation provide different evidence. Unsupported slots never create fills. No scan of a sibling partition is needed.

## Future commands, each under a separate release

For **validation only**, 2022-01-01 through 2023-12-31 IST inclusive, after Jai's written authorization and reviewed validation pin

```sh
python -B -m fortitude.c4b preflight
python -B -m fortitude.c4b run --block validation
```

For **reserved evaluation only**, 2024-01-01 through 2025-08-26 IST inclusive, after validation review, the final freeze and a separate written release and pin from Jai

```sh
python -B -m fortitude.c4b preflight
python -B -m fortitude.c4b run --block reserved
```

Stop if preflight fails or the expected authorization is absent. Both historical commands currently exit 3 before reader or path lookup. Invalid arguments exit 2. Integrity, custody and accounting failures exit 1. Successful runs exit 0. At release, an exclusive `<record-sha256>.started` marker is created before market access. A failed or interrupted attempt needs owner review and a separately approved new ID and digest. Never remove a marker to retry. Success writes `<record-sha256>.aggregate.json` once beside the marker. Require a matching stdout receipt and aggregate digest before using it. Keep the file private pending review.

No strategy parameter was selected from these checks. The supplied reserve had prior C1 quality inspection, including two bonus windows. At most it can support an outcome-blind claim. No final or validation result is reported here.
