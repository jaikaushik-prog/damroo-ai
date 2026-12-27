# C2C | Three synthetic dashboard cases

[fixture.py](fixture.py) emits one `fortitude.c2b.scenario.v1` JSON object to stdout. It contains predetermined synthetic factors, an explicit calendar, market switches, opening quotes and closing marks. The unchanged [C2B CLI](../c2b/README.md) runs the selection and C2A books. All results are fictional.

## Generate full reports

From the repository root, use Python 3.13 with the standard library. For a single case, pipe the generated scenario directly to C2B.

```sh
python -B examples/dashboard/fixture.py --case 01 | python -B -m fortitude.c2b - --arms all --fee-bps 20
```

For Codex 3, the following PowerShell loop creates one fresh local directory containing the three input files, the label file and six full reports. Run it from the repository root. Keep the resulting copies outside version control. C2B refuses to overwrite an existing output.

```powershell
$destination = Join-Path ([System.IO.Path]::GetTempPath()) ("c2c-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $destination | Out-Null
Copy-Item -LiteralPath examples/dashboard/cases.json -Destination $destination
foreach ($id in "01", "02", "03") {
    $scenario = Join-Path $destination "case-$id.json"
    python -B examples/dashboard/fixture.py --case $id | Set-Content -Encoding ascii -LiteralPath $scenario
    if ($LASTEXITCODE -ne 0) { throw "Fixture generation failed for $id" }
    foreach ($fee in 20, 40) {
        $output = Join-Path $destination "case-$id-$fee.json"
        python -B -m fortitude.c2b $scenario --arms all --fee-bps $fee -o $output
        if ($LASTEXITCODE -ne 0) { throw "Simulation failed for $id at $fee bp" }
    }
}
```

Use `$destination` as the input directory for the dashboard build. Keep same-open proceeds disabled. Omit the C2B summary flag to retain rankings, decisions and fills. Treat 20 bp per side as the main case and 40 bp as a separate stress run. Charges affect frozen size, so read the quantity from each run. In this fixture it changes from 900 to 859 shares.

## Bindings for Codex 3

1. Load [cases.json](cases.json) as `fortitude.dashboard.cases.v1`. Preserve the two-character IDs. Its optional paths are schematic pre-signal illustrations indexed to 100. Keep their illustration label visible. No model, factor, score or receipt is calculated from those sketches.
2. Join `case-{id}.json` to `case-{id}-{fee}.json`. Require `source == "synthetic"`, `report.schema == "fortitude.c2b.report.v1"` and the expected `report.config.fee_bps_per_side`. Use the scenario's first panel date as the key into report panels and arm cohorts. The later `BLOCK_BOUNDARY` row cannot initiate another five-session cohort.
3. Read raw momentum from `scenario.panels[0].stocks` by `id`. Both values are 0.12. Use `report.panels[0].mask` for breadth. In `report.arms.F.cohorts[0].ranking`, find A and B by `id`. Multiply `ranks.f1` through `ranks.f4` and `score` by 100 for display. Each factor's contribution in score points is its displayed percentile times the corresponding `report.config.arms.F.weights` entry.
4. Compare `cohorts[0].selected[9]` across arms `B` (F1 only), `F` (full) and `O2` (omit F2). **Arm B and security B are different keys.** The selection list precedes the gate. Read `reason`, `actions` and `frozen` to distinguish selection from an order. In Case 03 show F5_BLOCK in F and SIMPLE_BLOCK in R. Use U for the ungated counterfactual. A veto has no ticket.
5. For an executed B ticket, match `symbol == "B"` in the chosen arm's `cohorts[0].frozen` and `events`. The order gives `limit` and `stop_distance`. The BUY supplies `quantity`, `price`, `charge` and `stops.B`. The SELL supplies its own price, charge, `reason` and per-share `overshoot`. Require exactly one buy and one matching sale in these fixtures. Compute net paise as sale quantity × sale price less sale charge, entry quantity × entry price and entry charge. Parse money strings in integer paise. Use a missing receipt for absent fills.
6. For portfolio cash, valuation and exposure, use the arm's `daily` snapshots. Read `summary.net_pnl` and `summary.charges` for the complete book. Event cash reflects all prior fills. Never add a ticket gain to the portfolio result. The separate `selection` section uses fixed-horizon gross prices and ignores stops and gates.

## What the cases demonstrate

The raw values produce 21 positive F1 names in a common mask of 70. The first nine shared holdings are X11–X19. Each stays at ₹100, so together they cost ₹3,240 in two-sided fees at 20 bp. The full book uses ₹901,800 at entry including costs, leaving ₹98,200. Candidate A and candidate B score 46.25 and 60.00 respectively. F1 alone and the F2 omission both give the tenth slot to A. F gives it to B.

| Case at 20 bp | Full strategy's B ticket | Full portfolio net P&L |
|---|---|---:|
| 01 | Buy at ₹100, scheduled sale at ₹105. Net +₹4,131.00 | +₹891.00 |
| 02 | Buy at ₹100, gap sale at ₹92 through the ₹95 stop. Net −₹7,545.60 | −₹10,785.60 |
| 03 | F5 veto. No buy or sale. U reproduces Case 01. | ₹0.00 |

Case 02 changes one opening print on the third held session. All earlier instructions and fills are identical. Later prices recover to the same scheduled exit level, so the hypothetical choice spread is unchanged. The stop has already sold B. Case 03 changes only the two admission booleans. Neither gate was fitted.

Run `python -B -m unittest discover -s tests -p test_c2c.py -v` to verify all three cases, both fees and all eleven arms. The [tests](../../tests/test_c2c.py) use the published CLIs and independently check per-fill cash, fees, positions and NAV.
