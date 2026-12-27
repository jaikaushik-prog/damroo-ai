# R2 · What the calendar allows

Frozen before the historical count on 27 December 2026 IST against [P03](../Fortitude-P03-Five-Factor-Protocol.md) and the [accepted review](../Fortitude-P03-Review.md).

## Clocks and decision rule

- Use C1C's fixed 1,713 live steps, including 1,698 regular dates from 2 February 2015 to 31 December 2021. No post-2021 source. A missing scheduled step still consumes time. Rebalance signals fall on every fifth live close starting 6 February 2015. A nonregular signal remains scheduled and cannot supply regular inputs. Also report the regular-only rebalance subset.
- Use the C1B provisional reference, all labels with a prior live final print and at least 54 complete valid grids in the prior 60 regular steps. Freeze at the previous close, require at least 60 members, no value ranking or substitutions. A resumption after 20 missing live steps restarts history. Continuity remains an assumption. Require the rounded-up 90% common coverage and recompute 90% after removing a tested member. Apply the daily screen only to retrospective stock evidence.
- For the primary event denominator allow 60 regular steps for the first reference, then a full 126 live steps of potential reference history for beta, then 60 regular steps for pre-event risk. The 126-slot shock calibration runs concurrently. The first structurally mature event day is 4 February 2016. Include that date as day one of the event window. Count rolling observations through the decision close. No start depends on empirical success.
- The 126-date denominator starts 8 August 2016 with 1,327 scheduled regular dates and 267 scheduled rebalances (266 regular). Test the same 60 prior-basket labels with 12 F3 and eight F4 observations on at least 80% of those regular dates. Count rolling histories even if today's print is absent. Separately require current quality, F1, F2 and gate evidence for the successive intersections.
- Only if that primary event test fails, also use 252 regular dates for counting events, starting 10 February 2017 with 1,201 regular dates and 242 scheduled rebalances (241 regular). Compare both lookbacks on this common tail. No change to shock calibration, event minima or other inputs.
- R2.1 uses every scheduled regular date, including initial warm-up. Respect today's input and adjacent pairs for 60/60 (reference), 58/60 (sensitivity) and 54/60 (diagnostic). No gap filling or rescaling. A scheduled nonregular rebalance counts as unavailable in comparisons requiring regular evidence.

## Reproduction

From a checkout with the existing guarded development installation, use Python 3.13 and the standard library.

```powershell
python -B -m unittest discover -s r2 -t . -v
python -B -m r2
```

The research command prints aggregates only. The approved C1B vault and pinned development masks must already exist. Never reroute source files. No scores, forecasts, trading rules or portfolio outcomes enter this study.
