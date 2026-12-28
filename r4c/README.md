# Reproduce the R4C fixed group experiment

[Premeasurement protocol](PROTOCOL.md) · [Report](../Fortitude-R4C.md) · [Reviewed evidence](evidence.md)

Use the repository root, CPython 3.13 and the standard library. The [C3C protocol](../examples/c3c/PROTOCOL.md) and pinned settings remain unchanged. No command requests market data over the network.

### Synthetic and public checks

```sh
python -B -X utf8 -m unittest tests.test_c3c r4a.test_forensics r4c.test_group -q
```

R4C uses the invented tape helpers in the C3C tests. Its A3E-1 fixture expects the R4C observer to reject a trim followed by a tiny second purchase. The execution code remains frozen. If that case occurs in a real replay the observer stops the comparison.

### Guarded development only

These commands require the existing approved C1B streams, pinned masks, R2 calendar and complete private R3B development archive. Without that environment use the reviewed tables. No replacement data, external price source or override flag is supported.

```sh
python -B -X utf8 -m r4c.replay
python -B -X utf8 -m r4c.checks
python -B -X utf8 -m r4c
```

- [Formation](formation.py) rechecks C3C orders and W0 integer votes first. WG uses the same shortlist. The original request sets include all frozen C3C comparisons. The union adds any missing WG name and formation pair. Coverage is checked against the mask for every requested traded day, plus the next supported day after each expiry. A missing price remains unavailable. The engine continues to handle pending obligations.
- [Ledger](ledger.py) runs all W0 cells first, then B, M and MG, before the new WG ledgers. It compares original metrics, monthly rows and available public daily paths. Each selected order must have exactly one outcome. A top-up can be both a roll and a purchase. An unchanged target counts as an exact hold. Forced sales take precedence. The observer never alters a quantity, gate, price or halt.
- [Selection](selection.py) uses archived opening labels only after decisions have been fixed. The separate completed-close comparison uses the actual C3C quote interface at both endpoints. Calendar and identity gaps follow the frozen rules. The gross comparison is per ten slots. The limited and fee-adjusted views keep unfilled slots in cash. They cannot describe an actual funded book.
- [Replay](replay.py) writes a new private derived trace to temporary storage outside the repository. No raw bars or trade identifiers are exported. [Checks](checks.py) verifies ranks by direct counting and exact fractions, endpoint support against C3C, order identities, two-sided charges, cash and complete monthly compounding. [Reporting](report.py) uses the latest complete matching trace and prints only aggregate Markdown. Keep traces private.
- The [R4A estimators](../r4a/inference.py) use live distances for Bartlett HAC and refit on common moving-block draws. Choice differences use the full 266-slot mature grid with four-slot blocks. Each draw retains its missing slots. Intervals need at least 20 observed points and block limits require at least 1,900 valid replicates. Dropping a month or year for influence never changes actual subsequent holdings. Rankings, prices and fills remain provisional.
