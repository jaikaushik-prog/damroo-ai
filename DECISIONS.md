# Fortitude | Decisions owned by Jai

Complete each line before the relevant experiment. Preserve earlier decisions and explain changes.

- Data source, adjustment policy, universe eligibility and known survivorship bias —
- Timestamp convention, calendar, missing data and benchmark —
- Design dates, validation dates and unseen dates —
- Primary hypothesis, comparison, endpoint and what would disprove it —
- Five factor formulas, history lengths, event thresholds, overlap and missing-event policy —
- Entry, exit, ranking ties, execution, size and cash constraints —
- Costs per side, slippage, adverse gaps, total and single-position risk limits —
- Profit target, measurement period and denominator —
- HMM and HAR settings, train windows, refit dates, simpler fallbacks —
- Freeze date, commit, configuration, approved final command and result location —

## Changes

| Time IST | Previous choice | Evidence | New choice | Owner |
|---|---|---|---|---|
| 27 Dec 2026 23:34 (time recorded; approval given in the A3C assignment) | AS1–AS6 open. The A3A fixtures used provisional assumptions. | [Fortitude-DECISIONS-AS1-AS6.md](Fortitude-DECISIONS-AS1-AS6.md); A3C fixtures at ed81a6f | Adopt the AS1–AS6 event and market-gate conventions. AS3 amended: an observed move above −0.0020 cannot qualify as a shock, even without Q05. | Jai |
| 27 Dec 2026 23:43 | Event feasibility and overlap treatment pending | [P03 §6](Fortitude-P03-Five-Factor-Protocol.md) and [R2](Fortitude-R2.md) | AS7 · Keep F3 and F4 separate. In 126 regular sessions require at least 12 valid F3 events and eight completed valid F4 events on the same ≥60 eligible names. Retain the 80% development feasibility threshold over scheduled post-warm-up regular dates. Keep the 252-session sensitivity closed. Investigate overlap and incremental value later. | Jai |
| 27 Dec 2026 23:43 | F1 coverage choices pending | [P03 §§2–4](Fortitude-P03-Five-Factor-Protocol.md) and [review](Fortitude-P03-Review.md) | AS8 · Use 60/60 live sessions for F1, 58/60 as the predefined sensitivity and 54/60 for diagnostics only. Require today's aligned pair and identical observed dates for raw and residual momentum. Never bridge, extend or rescale. F2 separately requires 54/60 regular days. | Jai |
| 27 Dec 2026 23:43 | Market fallback and availability pending | [P03 §7](Fortitude-P03-Five-Factor-Protocol.md) and [AS1–AS6](Fortitude-DECISIONS-AS1-AS6.md) | AS9 · Keep the simple F5 rule operational. The HMM remains conditional on P03 stability and availability. Fall back to the simple rule when supported, otherwise abstain. Missing current market evidence blocks new risk across all matched arms. Preserve exits. Report model, fallback, unavailable and discretionary veto separately. | Jai |
| 28 Dec 2026 00:18 | Development scoring and trading unreleased | Jai's C3B assignment and [P02](Fortitude-P02.md) | D10 · Release guarded development only, 2015-02-02 through 2021-12-31 IST inclusive, for factors, historical labels, simulated execution and comparisons. Keep 2022 onward sealed. | Jai |
| 28 Dec 2026 00:18 | Event arithmetic pending | [C3A discrepancies](examples/c3a/README.md) | D11 · Adopt exact decimal fixture literals and shortest round-trip decimals of binary64 log observations. Use exact decimal event sums, percentile interpolation and threshold comparisons without epsilon. | Jai |
| 28 Dec 2026 00:18 | First system pending | [P03](Fortitude-P03-Five-Factor-Protocol.md) and [R3A](r3a/README.md) | D12 · Equal F1–F4 weights, ATR sizing and simple F5. Defer HMM fitting, ICIR, HAR-RV and Black–Litterman. | Jai |
| 28 Dec 2026 00:18 | Development comparison order pending | [Frozen configuration](config/c3b.json) | D13 · Primary F versus B, secondary F versus M. Use identical matched masks and execution rules. Preserve adverse results and parameters. | Jai |
| 28 Dec 2026 00:18 | Development schedule pending | [R2 clock](r2/README.md) and AS7–AS9 | D14 · Preserve AS7–AS9 and the original five-live-session phase. Use strict 60/60, predefined 58/60 sensitivity and 54/60 diagnostic only. | Jai |

## C4F · Draft entries for Jai

**Pending owner review.** These proposals confer no access. Only Jai can adopt them in the change log with an IST timestamp. D10–D14 remain the development record.

| Proposed entry | Evidence | Proposed wording |
|---|---|---|
| D15 · Comparison | [R4C](Fortitude-R4C.md), [R5A](Fortitude-R5A.md) | Keep W0 (1,1,1,1) as the original baseline. WG (2,2,1,1) is a challenger chosen after seeing development evidence. For validation, the primary comparison is after-cost WG minus W0 at 60/60, 09:20 IST, 20 bp per side and zero added slippage. Require positive WG profit and positive lift for profitable improvement. Retain B, M and MG and report losses and sensitivity reversals. |
| D16 · Protocol | [C4C](Fortitude-C4C.md), [R5A](Fortitude-R5A.md) at `6ede9c7` | Freeze C4C `75ee3d93243b317457b5dccdf2904cf000d642c6` on 64-bit CPython 3.13.14 for a descriptive 2022–23 validation only. Use guarded 2015-02-02 through 2021-12-31 for features only. Reset all 120 ATR books to 100 cash each. Keep both coverage rules, both clocks, all costs, the live phase, execution and risk rules unchanged. No tuning, promotion of sensitivities or statistical superiority claim. Withhold unresolved terminal comparisons. Require separate written one-run authority. |
| D17 · Data limitations | [P02](Fortitude-P02.md), [C4D](Fortitude-C4D.md), [C4E](Fortitude-C4E.md) | Accept only exploratory simulation on the original C1B-routed, as-stored histories. The population is provisional and unranked. Survivorship, identities, corporate actions, liquidity units, capacity and fills are unverified. C1 inspected data quality across the supplied history and two bonus windows in the reserve. C4D checked validation hashes and timestamps. Preserve scheduled outages. Keep 2024-01-01 through 2025-08-26 sealed and describe it as outcome-blind at most. |
| D18 · Fresh extension | [P02](Fortitude-P02.md), [A4F](review_tests/A4F-readiness.md) | **Pending Jai’s answer.** Before validation, record whether a previously uninspected extension after 26 August 2025 can be reserved under the same definitions. If available, record dated provenance, actual coverage and prior-access evidence privately and keep it sealed. If unavailable, record that explicitly. |

Keep the private data vintage, destination, release and review hashes, reviewer identity and sign-off time in the separate owner record. See the [C4F checklist](Fortitude-C4F.md).
