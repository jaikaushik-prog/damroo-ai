# Fortitude decision replay

This is an isolated demo for Dumroo Problem 1. Open Fortitude-Replay.html in a desktop browser. It works offline with no server, libraries, broker connection, credentials or market files. Keep this folder outside the private data directory. It can sit under demo/fortitude_replay/ when the team integrates the demo.

## A 45-second walkthrough

1. Show case 01. Both fictitious stocks gained 12%. The one with the stronger residual momentum loses its lead when we include jump dependence, shock defence and recovery. Hover over the chart or click a factor for context. Open the receipt. A ₹4,500 gross gain falls to ₹4,131 after two charges.
2. Select case 02 with the right arrow. The same close decision and next opening fill face a ₹92 sale below the ₹95 stop. The net loss is ₹7,545.60. The future exit changes no input at the earlier decision.
3. Select case 03. The stock ranks stay fixed, but volatility is at the 91st percentile and breadth is 32%. New buys are blocked.
4. Switch to Exit stress. A synthetic ₹10 lakh portfolio falls through its stops. At ₹92 for immediate exits and ₹85 for delayed exits, changing the number delayed from zero to one crosses the 8% closing threshold. Change the late price to ₹90. The minimum rises to three.

Use these examples to test the explanation and interface. Replace the first part with real development exports only after the engine has been approved and tested. Keep the synthetic stress example labelled. A full historical backtest and the one-page competition note still have to be produced.

## What is real in this package

The Python generator computes position size and a cash ledger on fictional fill instructions. The browser computes average scores from the supplied percentiles, validates receipt arithmetic and recalculates the independent reverse stress scenario. Names, indexed paths, factor ranks, market inputs, selected orders and future prints are invented. The paths show daily levels. They cannot establish intraday jump or recovery measurements. No alpha model was run. No score was inferred from historical bars.

The illustrative size uses ₹10 lakh equity, maximum entry ₹102, ₹5 stop distance, 20 basis points per side and a fictional ₹1,83,60,000 trailing median traded value. The turnover limit binds at 900 shares. The single-ticket cash balance assumes no other holdings. The actual portfolio engine must account for all simultaneous orders.

## Files and commands

- Fortitude-Replay.html is the portable viewer.
- template.html is the editable source with an example-data marker. Open the generated viewer for the working page.
- make_examples.py builds the demonstration and example.json. It reads no user data. Running the generator rewrites only the example export and viewer in this folder.
- example.json is the input contract. The viewer's Load JSON button reads a file locally. Refresh or Reset restores the built-in cases.
- test_replay.py tests the small cash book, sample decisions, costs, gap, blocked exit, missing mark and file consistency.
- test_logic.cjs optionally verifies the calculations and rejection of malformed inputs using Node 18 or newer. It is a logic test of this package's own source. It does not open a browser.

With Python 3.10+ from this folder, run the following. Node is optional.

```text
python -B make_examples.py
python -B -m unittest -v
node test_logic.cjs
```

## How to connect the future engine

Export a separate JSON file following example.json. Use schema fortitude.replay.v1 and source development for approved development evidence. Use synthetic for all fictitious inputs. Avoid mixing them. No validation, reserved or live sources are supported. The source label is a declaration, so the data pipeline still has to enforce dates. Each file must be under 2 MB, with 1 to 100 cases.

| Field | Contract |
|---|---|
| id and asof | A short case name plus the actual completed decision timestamp in IST. Use labels that reveal no outcome. |
| limits | Opening capital of the isolated illustration, assumed cost in bps per side, maximum number of holdings, complete stock count and shortlist size. This version displays at least 60 complete names and at most ten slots. |
| gate | rvPercentile and breadth in percentage points on a 0–100 scale. allowsEntry must be false exactly when the first is over 80 and the second is below 40. This viewer supports the simple rule only. |
| symbols | Exactly two shortlisted names. Each has a stable, display-safe symbol, 61 positive indexed levels beginning at 100 and ending at the signal close, four oriented scores on 0–100, unique one-based shortlist rank, decision and a plain-language why. Use unrounded scores. Neither why nor the curve should include later outcomes. |
| ticket | null for no buy. Otherwise one isolated completed round trip with symbol, quantity, entry price limit, planned stop distance, fills and net INR. Use a single BUY followed by one complete SELL for the same quantity. The two transaction fees and cash balances must reconcile to a paisa. |
| fills | Each has side, qty, price, fee, time without the IST suffix, reason and cashAfter. Cash starts at limits.equity. Apply proportional costs individually and round half up to a paisa. |

Keep a full order and holdings ledger as the source of truth. For a judge-facing trace, preserve the actual selected quantity and prices. Reconstruct the ticket's cash on an isolated starting balance and label it as such. Never add isolated receipts to portfolio profit. Preserve cancelled, partial, unresolved and stale cases in the full report. Never manufacture a completed ticket for this format. If the real interface differs, extend the viewer or add an adapter without changing the engine to suit the demo.

## Scope of verification

The fixture and formula checks are separate from browser layout and historical correctness. No package here identifies point-in-time stocks or verifies corporate actions, data rights, true execution, tax schedules or historical performance. Only the simulator should decide whether a fill was possible. A later high, low, close or completed-bar volume cannot decide an earlier opening action.

## AI log draft

ChatGPT built a local decision replay and cash-ledger tests from fictional examples. Claude highlighted the overlap between sizing and risk exposure. Its suggested use of full first-bar information for an opening fill was rejected because those values were unavailable at the decision time. The team must record any further changes and actual integration separately.
