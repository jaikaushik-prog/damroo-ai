# C4D | Validation release preparation

**Prepared for owner review only. No approval or performance run.** The validation envelope is 1 January 2022 through 31 December 2023 IST. [C4C at aeff739](https://github.com/jaikaushik-prog/damroo-ai/commit/aeff7399f03f92a0f964b16c9f87300b48092246) remains the code baseline. The [R5A protocol](Fortitude-R5A.md) preserves W0, WG, B, M and MG and all 24 fixed settings. C4D changes documentation only. No reserved partition access.

## Independent cash-market calendar

Build the scheduled dates from exchange notices before comparing timestamp coverage. Use the [NSE normal equity session](https://www.nseindia.com/static/market-data/market-timings) from 09:15 to 15:30 IST, with five-minute starts 09:15 through 15:25. Exclude pre-open, block deals, closing auctions and trade modification periods.

| Year | Weekdays | Weekday holidays | Special sessions added | Ordinary | Live |
|---|---:|---:|---:|---:|---:|
| [2022 · CMTR 50560](https://nsearchives.nseindia.com/content/circulars/CMTR50560.pdf) | 260 | 13 | 1 | 247 | 248 |
| [2023 · CMTR 54757](https://nsearchives.nseindia.com/content/circulars/CMTR54757.pdf) | 260 | 15 | 1 | 245 | 246 |

- Apply the [CMTR 57285 circular copy](https://geplcapital.com/fundamental-research/649a873a2dbe6.1687848762.CMTR57285.pdf) confirmed by [NSE Indices on 27 June 2023](https://www.niftyindices.com/Press_Release/ind_prs27062023.pdf). Restore 28 June and close 29 June 2023. The NSE-hosted amendment PDF was unavailable during preparation.
- Restore Monday [24 October 2022 · CMTR 54023](https://nsearchives.nseindia.com/content/circulars/CMTR54023.pdf) once as a short session. Add Sunday [12 November 2023 · CMTR 59124](https://nsearchives.nseindia.com/content/circulars/CMTR59124.pdf). Both normal markets ran 18:15–19:15 IST, giving twelve starts 18:15 through 19:10. Retain both on the live clock and exclude them from regular-session windows.
- The [7 March 2022 exchange statement reported by PTI](https://timesofindia.indiatimes.com/nse-says-indices-updating-normally-now/articleshow/90045999.cms) distinguished an index broadcast issue from equity trading availability. Keep ordinary hours. Missing timestamps alone cannot establish a market halt.

The calendar contains **494 live sessions and 36,924 scheduled starts**, including all 492 ordinary dates. The C4C grid starts with the unchanged 1,713-session prefix. The first target date is 3 January 2022. The first signal is 4 January. Of 99 scheduled decisions, 98 fit. The last permitted signal on 19 December 2023 can exit on 28 December. Reject the 27 December signal before accessing endpoints. The block ends on 29 December. These are calendar counts only.

## Controls applied

1. In the authorised preparation environment, run `python -B -m fortitude.c4c preflight` and compare with [the frozen reference](examples/c4c/checks.json). Check a 64-bit CPython 3.13.14 runtime, source hashes, the full grid and empty C4B and C4C registries.
2. Derive the validation-only manifest from the existing C1B routing receipt, in original order, including header-only streams. Verify guarded installation, prefix projection, regular-file identity, byte hashes, counts, header, strict timestamp order and IST envelope. Hash opaque bytes and interpret only the timestamp field. Keep original files and all existing guards unchanged.
3. Independently enumerate the calendar by calendar month and compare it to the daily construction. Reconcile timestamp unions in both directions, preserving all missing dates and slots. Never derive the scheduled clock from coverage. Timestamp presence cannot establish tradability.
4. Bind the private manifest and calendar to the [C4C release format](Fortitude-C4C.md#owner-release-checklist). Verify the outer record, C4B input descriptor, exact file hashes and original routing agreement in a fresh process without starting the reader or claiming a run. Sixteen negative checks covered calendar ordering, bounds and duplicates, incorrect fields, history, versions, fingerprints, manifests, calendar hashes and key order. All were rejected.
5. Keep the record, release ID and digest, validation coverage, resource observations and draft approval outside Git. No release entry, start marker, private aggregate or strategy output was generated.

## Before any run

Jai must record fresh-extension provenance or unavailability under [P02](Fortitude-P02.md), review the private reconciliation and accept the exploratory scope. Follow the [C4C one-run procedure](Fortitude-C4C.md#owner-release-checklist) only after separate written approval. Preserve every receipt. Recheck free memory immediately before use. The preparation checks were below the 4 GiB planning minimum. Prefer 8 GiB available and allow 45–90 minutes on local storage. This estimate uses synthetic throughput and includes a full feature rebuild.

[R5A](Fortitude-R5A.md) treats validation as descriptive. C4C v1 omits daily market controls, dated matched differences and daily exposures. Adjusted superiority, matched intervals and equal-exposure analysis remain unavailable from this export alone. No strategy changes or extra exports are part of this preparation.
