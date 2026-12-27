# R3C · Research reproduction

[Plan frozen before R3C measurement](PROTOCOL.md) · [Findings](../Fortitude-R3C.md) · [Full tables](evidence.md)

This study uses the Python 3.13 standard library and the code at the R3C results revision. Run from the repository root. The test commands use invented observations.

```powershell
python -X utf8 -B -m unittest discover -s r3c -t . -v
python -X utf8 -B -m unittest discover -s r3b -t . -q
python -X utf8 -B -m unittest discover -s tests -p "test_c3a*.py" -q
```

The following commands require authorization and the existing private, completed R3B decimal replay and pinned C1B development installation. They accept no input paths. They do not fetch data. The first takes several minutes.

```powershell
python -X utf8 -B -m r3c.replay
python -X utf8 -B -m r3c.checks
python -X utf8 -B -m r3c
```

- [replay.py](replay.py) checks the R3B archive, uses the R3B development reader and verifies every archived four-score row. It regenerates lagged slopes and common clocks while retaining gaps and member removal. It records additional historical columns, the P01 samples for frozen shortlists and synchronous F basket minima in a new private system temporary directory outside the checkout. The completion marker binds the derived columns to the plan and source digests. These files must remain private.
- [decisions.py](decisions.py) recreates the local ranks, verifies the original choices and freezes each new comparison using formation inputs alone. [The entry point](__main__.py) then reads the original separate labels. It checks the derived archive and never opens a market stream. [checks.py](checks.py) checks adjacent turnover via retained capital and bounds every measured synchronous minimum by the archived individual lows and endpoint. Rerunning only the last command reuses the latest completed diagnostic cache.
- [measures.py](measures.py) uses observed price ratios and the existing R3B rank, regression and uncertainty helpers. The original 267 slots include one right-boundary exclusion. Every reported series keeps 266 positions even when a hypothesis has much less support. Matched tables can have different counts because each requires its own observed baskets.
- [risk.py](risk.py) implements the ex-post exposure comparison, circular shifts and adjacent-cohort target turnover. [tables.py](tables.py) renders the aggregate tables to standard output. No per-stock or dated records are public. A successful command prints the figures for review and leaves the published files unchanged.

If a private prerequisite is absent, the associated diagnostics are unavailable. Keep the frozen archive and development boundary intact. This code supplies no fills, INR turnover, cost calibration, equity curve, ledger, portfolio sizing or HMM.
