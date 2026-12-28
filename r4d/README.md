# Reproduce the R4D coverage diagnosis

[Protocol](PROTOCOL.md) · [Findings](../Fortitude-R4D.md) · [Tables](evidence.md) · [R4C](../Fortitude-R4C.md)

Use CPython 3.13 and the standard library from the repository root. All tests below use synthetic or already public inputs.

```sh
python -B -X utf8 -m unittest tests.test_c3c r4a.test_forensics r4c.test_group r4d.test_diagnosis -q
```

### Authorized development environment only

The original pinned development installation, approved masks, frozen R3B archive and matching completed R4C private trace are required. Do not upload the inputs or traces. The two commands have no alternate dates or strategy switches.

```sh
python -B -X utf8 -m r4d.replay
python -B -X utf8 -m r4d
```

[Replay](replay.py) verifies the reviewed R4C tables, uses the original R4C candidate union and C3C verification, and observes the two 09:20 WG books with original 20 bp fees and no added slippage. It rejects any difference from the original metrics, month rows, turnover, NAV or exposure. The derived attribution stays outside Git in a new private temporary directory. The second command checks the trace and prints the aggregate Markdown.

[Trace](trace.py) tracks actual sales, roll transfers, purchases, fees and marks using the original order flow. On renewal, the old cohort receives a credit for the remaining units at the observed execution reference. The new cohort takes an equal debit. Only real trades incur fees. This convention keeps P&L earned before renewal with the older cohort. It does not change stops, basis, quantity or execution. [Attribution](attribution.py) reconciles cash flows plus inventory changes to pooled realized and unrealized P&L. Loss shares group the net effects by anonymous stock or signal before counting losses.

[Selection](selection.py) reads the unchanged masks, positive shortlists, picks and matched R4C endpoint measurements. It keeps missing observations in place and reuses the frozen [R4C uncertainty calculations](../r4c/report.py). The resulting choice spreads have equal weights per date. They cannot be added to portfolio NAV. No security keys, individual trade records or raw data belong in the public output.
