# R3B · Reproduce the scheduled research pilot

[Specification frozen before the first historical result](PROTOCOL.md) · [Findings](../Fortitude-R3B.md) · [Aggregate tables](evidence.md)

Use Python 3.13 and its standard library from the repository root. Use the event helpers from `c266d2f` or the matching R3B results revision. The `test_d11_stock_sums` check rejects the earlier floating-point stock response sums. Only the first three commands below are synthetic.

```powershell
python -B -m unittest discover -s tests -p "test_c3a*.py" -q
python -B -m examples.c3a.boundaries
python -B -m unittest discover -s r3b -t . -v
```

For the authorized owner with the existing, pinned C1B development installation, run the following commands in order. No replacement paths or market downloads are supported.

```powershell
python -B -m r3b build
python -B -m r3b first
python -B -m r3b.checks
python -B -m r3b report
```

- `build` checks the C1B allowlist, development digests and pinned masks. Each timestamp passes the guard before its payload is decoded. [source.py](source.py) extends R2's in-memory arrays with scheduled open evidence and lows on complete regular grids. It retains the prelisting quarantine and C1C calendar. It never routes the master.
- [factors.py](factors.py) advances in live order. The slope uses R2's rolling statistics with a direct centered check near cancellation. Common and member-removed market observations use R2's ordering. C3A supplies the decimal event clocks, bursts, risk, responses and rolling medians. R3A supplies the current market vector and the simple policy. The gate is descriptive only.
- [choices.py](choices.py) works from eligible scores alone. Twice the zero-based midrank gives integer votes on a common local denominator. Stable label order breaks final ties. Noise streams initialize separately for each seed, key and column. A lazy update consumes one innovation for every intervening regular date even across ineligibility.
- [archive.py](archive.py) creates a new private run directory in system temporary storage outside this checkout. It writes anonymous-key panels, eligibility, choices and differences first. Only then does [study.py](study.py) construct fixed-horizon labels. It stores labels separately and marks a build complete only after both files are written. The two read commands check the latest complete build's version and file digests. Keep the whole archive private. A system temporary cleanup requires a new authorized build.
- `first` repeats the initial per-selected F/B result. [checks.py](checks.py) compares the archived decisions with an independent exact-rank calculation and checks switched differences against basket sums. `report` prints only aggregates using [panels.py](panels.py), [stats.py](stats.py), [tables.py](tables.py) and [detail.py](detail.py). An independent stock cross-section is fit at each scheduled close. Repeating that entire date in a paired block draw repeats the same slope. There is no fitted time-series alpha model here.
- A missing value in a live or regular slot consumes time. An unavailable shared name can cancel algebraically in a switch while invalidating the complete-basket comparison. The reported rates include both views. A scheduled first bar with positive traded volume is retrospective evidence of an observed opening level. The bar's later fields never supply a fill decision.

Do not publish an archive, raw trace or stock-level example. This pilot does not implement C3B's turnover-ranked universe, order processing, portfolio accounting or costs.
