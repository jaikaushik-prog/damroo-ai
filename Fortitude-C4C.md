# C4C | Guarded WG comparison

**Development replay verified. Validation and reserved evaluation remain sealed.** This extension runs the [R4C experiment at 57e1407](https://github.com/jaikaushik-prog/damroo-ai/commit/57e1407ba85c30975a8c1fd168885abf633e09f7) with the unchanged [C4B adapter and ledger](Fortitude-C4B.md). W0 remains the original baseline. The C4B CLI, 552-book report, pins, approvals, prior evidence and custody checks are untouched.

## What reproduced

[Development receipt and 24 rows](examples/c4c/development.json) · [R4C protocol](r4c/PROTOCOL.md) · [Published tables](r4c/evidence.md) · [R4C interpretation](Fortitude-R4C.md)

Guarded 2015-02-02 through 2021-12-31 IST only. These are exploratory, as-stored prices with assumed fills. Reference execution uses the completed 09:20 close, 20 bp per side and no extra slippage.

| F1 minimum | WG net | W0 net | B net | M net | WG−W0 | WG−B | WG−M |
|---|---:|---:|---:|---:|---:|---:|---:|
| 60/60 | +24.29% | −8.48% | −7.39% | −7.06% | +32.78 pp | +31.69 pp | +31.35 pp |
| 58/60 | −9.17% | −8.69% | −6.94% | −5.44% | −0.48 pp | −2.23 pp | −3.73 pp |

Spreads use unrounded inputs. In the strict run WG led by 6.46 points when W0 triggered its halt. Another 26.32 points accumulated afterward. WG gained in 11 of 12 strict settings, losing 8.69% at 09:20 with 40 bp fees and 10 bp slippage. WG lost money in every 58/60 setting. The primary adjusted interval includes zero. Differences in time invested, stale marks and unresolved market-data assumptions limit the interpretation.

The [parity command](fortitude/c4c/parity.py) uses the pinned R3B development decisions and a fresh guarded read of all 497 streams. It checked 73,413 stock rows, 18 scheduled outages, 267 signals, one crossing exclusion and 1,338 live closes. It independently checked W0 and WG order against exact fractional ranks on all 380 eligible policy-date panels. Required instrument-signal paths increased from 8,938 to 8,966 over 22 histories. The 679 missing slots count requested instrument-signal-days, including overlapping windows.

All 96 ATR controls matched published C3C metrics, monthly returns and available daily paths **before** WG ran. All 24 WG and 96 controls also matched a fresh R4C ledger on metrics, monthly rows, orders, exact rolls, gross P&L, daily NAV and exposure at publication precision. The 21,218 orders reconciled. After simulation, the development-only checks read archived labels and reproduced all 30 R4C tables exactly after LF and outer whitespace normalization. No private R4C trace was required. This verifies ranking and execution against the frozen decisions. A full historical rescore, target input checks and live approval procedure remain untested.

## Reproduce

From a trusted clean checkout use 64-bit CPython 3.13.14 and the standard library. These commands need no market data.

```sh
python -B -m fortitude.c4c preflight
python -B -m fortitude.c4c synthetic --block alpha
python -B -m fortitude.c4c synthetic --block beta
python -B -m unittest discover -s tests -p "test_c4c*.py" -v
python -B -m unittest discover -s tests -p "test_c4b*.py" -q
python -B -X utf8 -m unittest tests.test_c3c r4a.test_forensics r4c.test_group -q
```

[Reference checksums](examples/c4c/checks.json) use SHA-256 over compact sorted-key ASCII JSON without the stdout newline. Both original C4B synthetic outputs matched [their own checksums](examples/c4b/checks.json). The new tests exercise two temporary file releases, 62 invented series, all 120 books per block and both 96-book control comparisons with C4B. Erasing all observations from index 389 changes subsequent results and leaves earlier scores, gates, selection order, NAV and exposure unchanged. Beta starts at 100 with no holdings. Signal 409 can exit on the last permitted day, index 415. Signal 414 is excluded. Tests also cover ties, empty and singleton shortlists, missing evidence, trims, denied releases, digest drift and one-use receipts.

Only on the authorised machine with the original development installation, mask inventory and pinned R3B archive, run the following development replay. Compare parsed JSON with [the reviewed receipt](examples/c4c/development.json). Progress goes to stderr. Stop on any mismatch. Never rebuild a pin or reroute raw files to get a pass.

```sh
python -B -m fortitude.c4c parity
```

## Fixed contract

- [Formation](fortitude/c4b/formation.py) carries permitted observations forward in original manifest order, including empty histories. Keep R2's clock, missing sessions, identity resets, prior membership, common market intervals, F1–F4 and simple F5. A historical target rebuilds features from the permitted prefix. It never loads the development decisions, forward labels, previous holdings or halt state.
- [Ranking](fortitude/c4c/core.py) checks the frozen W0, B, M and MG orders against the same panel. Require at least 60 joint scores under 60/60 or predefined 58/60. Keep positive F1 among the first ⌈0.30N⌉. Apply integer votes to twice the local zero-based average ranks for F1–F4. W0 is F with (1,1,1,1). WG uses exactly (2,2,1,1). Select at most ten, breaking ties by ascending stable key. B uses F1 alone. M and MG use the original raw momentum shortlist. Only M can ignore the discretionary gate or insufficient rule history. Missing current market evidence blocks every new entry.
- Each block restarts at 100 cash. Keep live index modulo five equal to four after the original warm-up. A signal from the last prior close may enter at the first target session. Require both t+1 entry and t+6 scheduled exit in the target before trading or reading diagnostic endpoints. No sale is forced at the boundary.
- Use [C4B Portfolio](fortitude/c4b/engine.py), including its fractional trim correction. Retain ATR14, two ATR stop distance, 0.5% planned risk, 10% capital cap, 102% frozen limit, no simultaneous sale funding, deferred exits, subsequent-bar stops, stale handling and permanent 8% confirmed closing halt. Cross 09:20 and 09:25 completed closes with 20 and 40 bp fees and 0, 5 and 10 bp adverse slippage per executed side independently. No runtime weights or strategy overrides.

## Aggregate contract

The [reporter](fortitude/c4c/report.py) emits `fortitude.c4c.aggregate.v1` for invented blocks and writes the same schema privately for a future historical release. Check provenance, source, release hash, engine hash and block first. `fortitude.c4c.parity.v1` is only a compact development receipt.

| Field | Interpretation |
|---|---|
| `first_index`, `calendar`, `signals`, `rejected`, `audit` | Absolute live indices and target dates. Coverage includes panel counts, in-bound gate decisions, WG slots, additions versus W0, changed sets and pure reorders. |
| `columns`, `books`, `reasons` | Zip columns with each of 120 rows. Key by minimum, time, fee, slippage, ATR and arm (W0, B, M, MG, WG). Reasons at the same row give status, orders, exact rolls excluding trims and mutually exclusive signal counts. Gross is traded reference sales less purchases before fees and slippage, in units per starting 100. |
| `months`, `monthly`, `monthly_pnl`, `primary_nav` | Calendar month returns and normalized P&L by row, including flat months. Target rate uses measured months reaching 1%. Ten daily paths at 09:20/20/0 are keyed by row index as a string. Preserve missing marks. |
| `differences`, `halt_splits` | Use `comparison_columns` for 24 rows of WG minus W0, B and M in percentage points. Use `halt_columns` for 72 pairwise decompositions at the first halt close, before liquidation. Tied and absent triggers are explicit. Missing trigger marks suppress the split. |
| `audit.coverage[q].matched` | Diagnostic for each clock on common admits with all four baskets observed. `matched_columns_bp` gives ten-slot gross, limit-only, net 20 and net 40 bp cases without extra slippage. Rejected slots stay in cash. Keep these means separate from actual simulated returns. |

C4B units and missingness apply. Returns, drawdown and exposure are fractions. Turnover divides two-sided reference notional by 100. Daily risk uses adjacent confirmed closes, sample volatility scaled by √252 and zero risk-free rate. Preserve `partial_marks`. Unresolved final positions suppress terminal returns, gross and net contrasts. The future report covers the fixed ATR comparison. The development-only publication replay additionally checks the original statistical tables.

## Owner release checklist

1. **Freeze before access.** Jai records fresh-extension provenance or unavailability under [P02](Fortitude-P02.md), the approved code revision and runtime, exact comparison grid, outcome policy, data vintage, permitted history and private destination. Record acceptance of the provisional unranked population, possible survivorship and identity breaks, unverified actions, liquidity units, capacity and assumed fills. Prior C1 quality inspection included two bonus windows. The supplied reserve can support at most an outcome-blind claim.
2. **Obtain separate preparation authority.** Only then may the custodian prepare the named partition's private manifests and clock. Keep the existing guarded C1B installation, development allowlist and masks intact. Use one controlled private `Fortitude-C4C/<target>` directory under the same temporary root as C1B, outside Git. No mixed files, replacement data, linked paths, symlinks, junctions or alternative routing. Use UTF-8 JSON without a BOM or duplicate keys. Hash exact file bytes with SHA-256, expressed in lowercase hex.
3. **Verify each permitted part.** Supply `<part>.manifest.json` as the ordered array of `[key, row_count, file_sha256]` for all 497 original C1B keys, including header-only streams. Exclude the header from counts and include it in the byte digest. Each stream must agree with both the allowlist and the original routing receipt. The reader checks the header, exact IST timestamps, strict ordering, part bounds, calendar inclusion and exhaustion. Support masks are rederived from the bound bytes. The development prefix must still pass the existing C1B checks.
4. **Independently approve a complete session list.** Provide `<part>.calendar.json` as a strictly increasing array of `["YYYY-MM-DD", slots, resolved]` within the inclusive IST envelope. Slots are nonempty, unique, increasing integers in 111–287, indexing five-minute starts from midnight. Ordinary days use every slot 111–185 and `true`. Preserve exchange-scheduled outages even with zero records, explicitly specify exceptions and use `false` for unresolved hours, blocking execution. An empty day cannot be discovered from prints. A grid outside the supported range needs review before release.
5. **Bind the private record.** Use precisely the following structure for `release.json`. Each placeholder must be replaced. For the prefix use `projection(jobs, development_clock())` from [C4B](fortitude/c4b/adapter.py), with `jobs` from the guarded [installation](fortitude/c3b/guarded.py). It binds the ordered development file keys, counts and digests, mask pin and R2 calendar. The outer engine digest binds C4B, the R4C reference sources and evidence, and C4C modules. The inner descriptor preserves C4B input validation. Neither registry authorizes the other.

```json
{
  "schema": "fortitude.c4c.release.v1",
  "engine_sha256": "<C4C preflight engine_sha256>",
  "inputs": {
    "schema": "fortitude.c4b.release.v1",
    "owner": "Jai",
    "id": "<unique 1-64 character ASCII alphanumeric or hyphen ID>",
    "target": "validation",
    "history": ["development"],
    "python": "3.13.14",
    "engine_sha256": "<C4C preflight c4b_sha256>",
    "prefix_sha256": "<development projection>",
    "parts": [
      {"name": "validation", "manifest": "<manifest digest>", "calendar": "<calendar digest>"}
    ]
  }
}
```

6. **Obtain a one-run grant.** Jai reviews the record, exact private digests, signed-off clock, preflight hashes, expected runtime, storage and intended outputs. Written approval must identify C4C, one target and date range, permitted history, revision, release ID and exact SHA-256 of `release.json`. In a separate reviewed commit set only the [C4C registry](fortitude/c4c/approvals.py) to `APPROVED = MappingProxyType({"validation": "<approved release SHA-256>"})`. Keep private manifests and market files out of Git. The registry is excluded from the engine digest to avoid a circular reference. Require the reviewed revision and verify that preflight lists exactly the approved target and expected fingerprints before running once.
7. **Preserve evidence.** A successful run writes a private `<digest>.aggregate.json` exclusively beside `<digest>.started`. The marker is claimed before the first market read. Match the stdout receipt's release digest, block, 120 books and aggregate digest before use. Preserve every marker, failed attempt and output, including adverse results. Publish only separately reviewed aggregates. A failure after claiming the marker needs owner review and a fresh ID, digest and approval. Local markers rely on a trusted operator and persistent storage. Never remove them to retry.

### Future commands only

Validation covers 2022-01-01 through 2023-12-31 IST, with development features only. After its own approval use

```sh
python -B -m fortitude.c4c preflight
python -B -m fortitude.c4c run --block validation
```

Reserved evaluation covers 2024-01-01 through 2025-08-26 IST. First finish validation review and freeze the final specification. Repeat the preparation and approval procedure separately. Use a new private root and ID, `target="reserved"`, `history=["development","validation"]` and `parts` in validation then reserved order. Carry the identical approved validation calendar and manifest as history. Replace the prior registry entry with the separately approved reserved digest only. Then use

```sh
python -B -m fortitude.c4c preflight
python -B -m fortitude.c4c run --block reserved
```

Both historical run commands currently refuse historical execution before any target path lookup (exit 3). Invalid arguments exit 2. Integrity or accounting errors exit 1. There is no CLI grant, file path override or automatic progression. No later observations were accessed in C4C.

## Execution planning

The 211-second development parity check used three reader workers and archived scores. Future historical execution uses one process and rebuilds the entire permitted feature history. On invented inputs the reader took 3.844 CPU seconds per 186,750 bars including digest checks. Formation took 9.578 CPU seconds over 62 × 416 instrument-days. The 120 books and report took 0.938 CPU seconds for that 18-session target.

For capacity planning only, assume 500 additional sessions and then another 400, 497 keys, 75 bars per session and a 47,913,984-row development prefix. These are hypothetical loads. No later partition was counted. Linear estimates are about 30 and 36 CPU minutes respectively. Allow **45–90 minutes per run**, local storage for the existing private installation and receipts, a 64-bit interpreter and **at least 4 GiB free RAM**, preferably 8 GiB. The two main numeric grids alone would use about 0.90 and 0.96 GiB, before Python objects, masks, histories and scoring. Full-scale wall time and peak memory remain unmeasured. Do not allocate a one-shot release until the owner has checked resource headroom.
