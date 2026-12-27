# Fortitude R3A · F5 availability and market admission

**Keep the simple gate operational.** On the provisional R2 reference it had both four-stock-input coverage and the required market evidence on **100 of 267 scheduled signals** under 60/60 and **121 of 267** under 58/60. The 54/60 diagnostic added no signals. Prioritize verified replacement closes for the 18 market-wide gaps. Keep the approved coverage tests unchanged.

[Implementation, C2B contract and acceptance matrix](r3a/README.md) · [Synthetic example](r3a/example.out.json) · [R2 report](Fortitude-R2.md) · [Published aggregate tables](r2/counts.md)

## What the scheduled counts establish

This is arithmetic on the public R2 tables. The unranked internal reference and prior basket are provisional. The counts measure available inputs, before any gate decisions, ranking, sizing or trading. No historical data was opened in R3A.

From the frozen 8 August 2016 start, there were 267 scheduled signals, including one nonregular close. Three regular signals had fewer than 60 prior members. On **263 of 267** the same 60 or more names met both event minima over 126 regular sessions (12 F3 shocks and eight F4 recoveries). All 263 also met the current stock-day screen. The regular-only denominator is 266. Keep the prescribed 267 for comparisons.

| F1 policy | Both events | Lose stock inputs | All four | Lose current market | Four + X | Lose prior RV support | Four + simple available |
|---|---:|---:|---:|---:|---:|---:|---:|
| 60/60 reference | 263 | 146 | 117 | 2 | 115 | 15 | 100 |
| 58/60 sensitivity | 263 | 0 | 263 | 124 | 139 | 18 | 121 |
| 54/60 diagnostic | 263 | 0 | 263 | 124 | 139 | 18 | 121 |

- **All four** requires at least 60 identical labels across F1–F4. F2 still needs its own 54 usable regular days in 60. The +146 stock-supported signals at 58/60 translate into +24 with X and +21 with simple history. Identical signal counts need not imply identical membership.
- **X** requires current daily market support, a complete 75-interval RV grid and at least 60 prior constituents with 50 consecutive live closes through today. The same constituents supply breadth and sample dispersion. This market sample need not be the same 60 as the stock intersection.
- **Simple available** also requires at least 100 valid RV grids among the 126 preceding regular slots. A grid can enter this history even if that day's breadth was missing. On the 15 or 18 X-supported signals without that history, the simple arm must abstain. The ungated arm clears the market check. F5 can act only with a separately eligible HMM and current posterior. The counts reveal no discretionary vetoes.

## Separating current-market losses

Each row conditions on the four-stock intersection. B denotes availability of the shared SMA50 and dispersion sample. G denotes a complete current grid. Current aligned daily market coverage is already required by F1. Within these rows X is the intersection of B and G.

| F1 policy | Four | B | G | X | B missing alone | G missing alone | Both missing |
|---|---:|---:|---:|---:|---:|---:|---:|
| 60/60 | 117 | 117 | 115 | 115 | 0 | 2 | 0 |
| 58/60 | 263 | 141 | 254 | 139 | 115 | 2 | 7 |
| 54/60 | 263 | 141 | 254 | 139 | 115 | 2 | 7 |

At 58/60 the 122 missing cross-sections and nine incomplete grids overlap on seven signals. Hence 122 + 9 − 7 = **124**. A valid 50-close run supplies the adjacent pair for dispersion. R2 published one shared screen. **A separate dispersion-only loss count is unavailable.** Counting a second dispersion penalty would double-count that screen.

### Why this intersection can be recovered from aggregates

The [monthly R2 tables](r2/counts.md#monthly-detail) report regular / scheduled counts. Use only the second number. Four is a subset of Intra by construction. In each complete month from September 2016 onward their counts agree, so their signal sets coincide **within each policy**. This is what permits use of the published Intra + B and Intra + G counts. The following subtotals give a check on the partial first month.

| Schedule | Policy | Four | With B | With G | X | With simple |
|---|---|---:|---:|---:|---:|---:|
| September 2016 onward | 60 | 115 | 115 | 113 | 113 | 100 |
| August 2016 after warm-up | 60 | 2 | 2 | 2 | 2 | 0 |
| September 2016 onward | 58 or 54 | 260 | 138 | 251 | 136 | 121 |
| August 2016 after warm-up | 58 or 54 | 3 | 3 | 3 | 3 | 0 |

In August the full month had four scheduled closes. The event table includes three. At 58 and 54 every full-month signal passed Intra, B, G and X. At 60 both full-month Intra passes are present in the event table with X. No August signal had simple history. No allocation of unknown dates is needed. For example, at 58 the B-only failure count is 254 − 139 and the double failure count is 263 − 141 − 254 + 139.

## What the 18 outages explain

An isolated missing live close on day d invalidates the pairs ending at d and d+1. With otherwise complete history and today's pair mandatory, 58/60 can recover at d+2. The first complete SMA50 ends at d+50. The pair ending at d+1 finally leaves the strict window at d+61. Breadth leaves at most 11 earlier live dates under 58/60 before considering the schedule and other checks. The 11 dates apply only to an isolated gap. Effects of overlapping outages cannot be added.

R2 identifies 36 broken pairs. On the separate **305-signal** clock after the initial 186 live steps, the outages alone force 187, 15 and four pair failures respectively. A gap in the last 50 closes rules out breadth on 158 signals. These exclusions overlap.

- The 305 − 187 = 118 possible strict pair passes equal all 118 reported strict stock-input signals. The monthly table shows the first strict pass in May 2016, after the 186-step start. Thus every strict stock failure on that clock, including the 146 losses after joint event support, encounters an outage obstruction. Other coexisting exclusions are unknown.
- Across the full 342-signal table the 58-policy Intra count falls from 281 to 146 with B. All 135 losses are also counted in R2's outage column. At 54 the corresponding figures are 291, 146 and 145. The 122 post-warm-up B failures are subsets of those losses. A missing market-wide close is a sufficient obstruction on every one of them.
- The aggregates do not identify which grid failures would disappear with a data repair. The 18 missing dates alone cannot take a fully observed 126-slot history below 100. At least 27 unavailable grids are needed. Earlier pool formation, coverage after a gap and other grid failures can also matter. Their separate contributions are unknown.

## HMM availability and fallback

Only **19 of 83 month starts** had at least 252 valid X vectors in up to 504 prior live steps. The other 64 fail the count test. None had all 504. The 19 are an upper bound before convergence, finite emission variances, mean separation, episode counts and availability of the current filter. No fit was attempted. The number of successful months and their overlap with the 15 or 18 simple-history gaps are **unknown**.

Holding current support fixed, the conditional F5 policy has information on at least the simple-supported signals and at most those with X. That gives **100–115** under 60/60 and **121–139** under 58/60 or 54/60. These bounds include both possible admits and discretionary blocks. No HMM coverage estimate follows from multiplying signal counts by 19/83.

## Minimum repair and a separate future study

1. **Restore the missing closes first.** Seek verified, timestamp-compatible official closes for the affected fixed constituents on all 18 dates, with dated identities, action basis and close definition reconciled to adjacent sessions. Preserve provenance. This targets daily pairs and SMA50. A close alone cannot restore an intraday RV grid, traded path or turnover grid.
2. **Request full same-basis grids where necessary.** For an internal basket, require the actual aligned intraday observations and participation needed to rebuild each reference interval. A compatible independent benchmark would need separate coverage verification and consistent use across the study. A daily index close cannot establish constituent breadth. Avoid interpolation, carry-forward, window extension and switching benchmarks on gap dates.
3. **Quantify only the fixed-input opportunity.** At 58/60, fixing only the B flag could restore at most 115 current vectors among the 263 four-input signals if every other flag stayed fixed. Grid repair alone could restore two. Seven require both. None of these are guaranteed gains. Repairing actual records may change the prior pool, beta, event timing, RV history and which names qualify. Actual net recovery is unknown.
4. **Proposed follow-up, subject to separate release.** On the same frozen development calendar and 267 signals, compare the original input version, verified close repairs and verified full grids. Rebuild affected histories chronologically. Tabulate signed gains and losses on matched dates for daily pairs, stock masks, B, dispersion, daily reference, G, X, valid prior RV counts and the 504-step vector counts at month starts. Cross-tabulate training support against X and simple unavailability. Keep actual HMM eligibility pending a separate model release. No such rerun occurred here.

The [approved conventions](Fortitude-DECISIONS-AS1-AS6.md), [AS7–AS9](DECISIONS.md), [P03 §7](Fortitude-P03-Five-Factor-Protocol.md) and [review](Fortitude-P03-Review.md) govern this implementation. Formal eligibility still needs verified identity, adjustments, INR turnover, point-in-time membership and reference quality. R3A changed no engine, decision or review files and used no private data, fitting, strategy evaluation or sealed period.
