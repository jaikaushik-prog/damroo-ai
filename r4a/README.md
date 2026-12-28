# R4A · Reproducing the forensic comparisons

[Protocol](PROTOCOL.md) · [Report](../Fortitude-R4A.md) · [Aggregate tables](evidence.md) · [C3C assumptions](../examples/c3c/PROTOCOL.md)

Use Python 3.13 and its standard library from the repository root. These tests use invented observations and the reviewed C3C aggregate.

```powershell
python -X utf8 -B -m unittest discover -s tests -p "test_c3c.py" -q
python -X utf8 -B -m unittest discover -s r4a -t . -v
```

The next commands require authorization, the original guarded development installation and completed R3B archive. There are no date, input-path, portfolio or model switches.

```powershell
python -X utf8 -B -m r4a.replay
python -X utf8 -B -m r4a.checks
python -X utf8 -B -m r4a
```

1. [Replay](replay.py) calls the frozen [C3C reader](../fortitude/c3c/source.py) and full simulation. It compares every character of the serialized output with the reviewed JSON payload, excluding file-edge whitespace. A mismatch stops the run. It writes only a private derived cache in a new system temporary directory outside the checkout. Neither source bars nor security keys go into the cache. The completion marker checks the expected baseline ID, reviewed aggregate digest and derived file digest. Treat all temporary outputs as private. Rebuild if they expire.
2. [Trace](trace.py) uses the same Book class and invokes its orders, executions, stops, funding, valuation and risk checks unchanged. Diagnostic mode clears the halt state immediately after the close check, before freezing new orders. The roll plan is already empty at that point. The peak remains intact. Primary metrics and months must match C3C. The eight published primary paths must match at every close. Each diagnostic must match its original path through the first trigger and match throughout if never triggered. All traced books must end flat and satisfy cash, realized sale, cohort and purchase identities. The provisional market series reuses R2 prior-basket membership and coverage with a daily simple mean. Previous close beta uses R2 rolling slopes available through that close.
3. [Bridge](bridge.py) reads R3B labels only after the ledger pass. Neither opening labels nor later tradability affect execution or membership. It reproduces R3B F−B mean and support and the published C3C endpoint comparisons for all traced arms. [Choice tables](choices.py) distinguish admission from the full set of simultaneous measurements. Clock comparisons are fixed-slot five-session diagnostics. They do not fund or close ledger positions.
4. [Inference](inference.py) fits regressions with an intercept, market and comparator. All three returns use simple daily bp. OLS uses complete rows and checks rank with the centered cross-product determinant relative to the two sums of squares. Lag weights are 1 − lag/(L+1). Missing rows have zero estimating contribution and retain their live positions. Paired blocks sum the sampled cross-products and solve for new coefficients, including the truncated final block. Intervals use normal 1.96 limits or linear bootstrap quantiles. A long all-cash period weakens the stationarity assumption.
5. [Checks](checks.py) independently reconcile turnover, booked proceeds, missing months and matching. [Accounting](accounting.py) and the [entry point](__main__.py) read only the derived cache to render the aggregate tables. The last command prints Markdown for review. No original source, engine, configuration, baseline result or strategy choice is changed.

F and B require a simple admit. F selects on all four local ranks, B on F1. M and U require current market evidence but can enter without a simple decision or after a veto. M selects on raw momentum and U uses F's picks. MG applies the simple rule to M. O3 drops only F3 from the ranking. See [the original research design](../Fortitude-P03-Five-Factor-Protocol.md) for the paired return tests.
