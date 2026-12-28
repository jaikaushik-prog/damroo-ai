# A4A · Bounded drawdown recovery: design review, state machine and contract

Claude Code, 28 December 2026, against C3C at `51b166a`. Everything here is experimental and synthetic. I used public source, invented prices and the published C3C aggregate. No private data, historical replay, engine edit or config edit.

## Result

**The mechanics are ready to hand over. The policy is not ready to replay.** The proposal can be implemented exactly, and two separate ledgers agree on it. Its loss allowance, however, makes a return to the old peak almost impossible, so restoring normal size would be close to dead code. Jai should settle RP1, RP9, RP10 and RP12 before any historical run.

## Problems in the proposal

### 1. The allowance runs out long before the peak can be regained

Losses are deducted and gains never restore the allowance. Starting at 92 with a peak of 100, the trial may lose 2 in total while it must make a net 8. Its winning days must therefore add up to **5 times** its losing days. For published F (last NAV 91.52, peak 100.205) the ratio is 5.3.

For normally distributed daily changes, a ratio of 5 needs an annual Sharpe ratio of about 10 while invested, whatever the volatility. An invented simulation (2.9% annual volatility, constant exposure, 1,500 paths) gives:

| Annual Sharpe while invested | Regains the peak | Median invested days | Regains the peak if only net loss below the restart NAV is charged |
|---:|---:|---:|---:|
| 0 | 0.0% | 31 | 14.4% |
| 1 | 0.0% | 33 | 76.3% |
| 2 | 0.0% | 36 | 95.7% |
| 3 | 0.0% | 39 | 99.2% |
| 5 | 0.2% | 46 | 100.0% |
| 8 | 17.5% | 60 | 100.0% |

As written, the policy is a short trial that nearly always ends in a second stop or a stall. That can be a legitimate choice. It should not be described as a route back to normal trading.

### 2. The planned-risk check cannot protect the allowance

The check works for the floor: with no price gap, a full set of planned stop losses stays above it. It fails for the allowance because gains are not credited. A position that gains 1.00 and then falls to its original stop debits its planned 1.92 **plus** the 1.00 it gave back. The allowance is overspent by 0.92 with no gap at all (`test_the_cap_protects_the_floor_but_cannot_protect_a_gross_loss_allowance`). The allowance is a stop trigger, not a maximum loss.

### 3. The 10% floor usually binds first, and sometimes before any restart

The trigger sits at 92% of the peak and the floor at 90%. Only 2% of the peak separates them, before the overnight move and exit costs of the first liquidation. In the published aggregate, 514 of 528 active books halted:

| Halted books | Already down 10% or more, so no restart | Median room left, % of peak |
|---|---:|---:|
| ATR sizing, 250 | 31 | 1.25 |
| Equal-weight control, 264 | 73 | 0.70 |

The 10% drawdown was reached at or after the 8% trigger. Reference O2 is one of these books (−10.09%). Reference M has 0.04 points left. Reference F has 1.33 NAV units, less than its 2.00 allowance.

### 4. Half size does not fit ten slots

A half-size ATR order plans to lose 0.25% of NAV, about 0.23 units, when stop risk sets its size. F's 1.33 units of room fits **five** such orders of ten. At most eight fit in the full 2.00. Each is capped at 5% of NAV, so F's trial would start at most about 25% invested.

### 5. A trial can stall for ever

Once the room falls below one order, nothing can be bought, so NAV cannot move. The book is neither recovered nor halted. In the steady-decline scenario it sits in cash at 90.01 with 0.01 of room.

### 6. Protection changes after recovery

The proposal does not say what follows a regained peak. If the 8% trigger stayed consumed, a recovered book at full size would have only the 10% floor. If it re-arms, a second trigger needs an outcome.

## Proposed state machine

| State | New orders | Leaves when |
|---|---|---|
| `NORMAL` | Full size | Confirmed NAV ≤ 92% of peak → `LIQUIDATING`. NAV ≤ 90% → `STOPPING` |
| `LIQUIDATING` | None | No holdings and no unresolved exits at a close → `COOLDOWN`. NAV ≤ 90% → `STOPPING` |
| `COOLDOWN` | None | 20 complete live sessions after the flat close → `READY` |
| `READY` | Half size, risk-capped | First order frozen → `TRIAL`. This uses the only restart |
| `TRIAL` | Half size, risk-capped | NAV ≥ preserved peak → `RECOVERED`. NAV ≤ 90% of peak or allowance ≤ 0 → `STOPPING` |
| `RECOVERED` | Full size | NAV ≤ 92% or ≤ 90% of peak → `STOPPING` |
| `STOPPING` | None | Flat → `HALTED` |
| `HALTED` | None, permanently | Never |

All tests use confirmed closing NAV and exact arithmetic. Exits run through the original C3C rules at the next session, so each of these losses can exceed its limit. The machine reports the excess and never clips it.

## Decisions for Jai

These are the readings I coded. None is approved. **Bold** items change results materially.

| ID | Question | Coded reading | Alternative |
|---|---|---|---|
| **RP1** | What if NAV reaches 90% before a restart? | Final. No restart | Allow a restart with a lower floor. This breaks the 10% limit |
| RP2 | Does the peak ever move? | Never reset. It rises on new confirmed highs, which only happen after recovery | Freeze it for ever |
| RP3 | Which session is first eligible? | The signal at the 20th close after the flat close. Every live session counts, including outages | Count regular sessions only, or start one session later |
| RP4 | When is the restart used? | When the first order is frozen, even if it never fills | At the first fill |
| RP5 | What counts as recovery? | NAV equal to the peak. Full size applies to a signal on that same close | Require a new high |
| RP6 | What happens when marks are missing? | No debit, trigger, recovery or order. The next confirmed close charges the net change once | Treat a long gap as a stop |
| RP7 | What if triggers coincide? | Any permanent reason wins and all reasons are recorded | None recommended |
| RP8 | How is planned risk measured? | From the confirmed mark to every stop, plus limit-price entries, with fees **and** slippage. It must fit the smaller limit. Whole orders are dropped in priority order and a smaller later one may still fit | Exclude slippage, as C3C sizing does |
| **RP9** | What applies after recovery? | The 8% trigger re-arms and is final. The 10% floor stays. The allowance is no longer charged | Keep charging the allowance |
| **RP10** | How are losses charged? | As written: every negative change, never restored | Charge only net loss below the restart NAV |
| RP11 | Are final exit losses charged? | Yes, and the overspend is reported | None recommended |
| **RP12** | What ends a stalled trial? | Nothing. It is reported as an open trial | End it when no order can fit, or after a fixed number of sessions |

**My recommendation.** Keep RP1 to RP9 and RP11 as coded. For RP12, end the trial when a signal has eligible orders, none fits and the book holds nothing. RP10 is a mandate choice. If the aim is a strict, small second loss, keep the gross rule and call the result a bounded trial. If the aim is a real chance to recover, charge net loss. With a peak of 100 and a restart at 92, the net rule and the 10% floor stop at the same NAV, so the net allowance would add little. Choose before replay and do not test both historically and keep the better one.

## Permanent halt against recovery on the same invented markets

Ten identical names, 20 bp per side, 09:20 execution. In all but the last market, NAV triggers at T+7 and is flat at T+8. The restart signal is T+30.

| Invented market | Permanent halt | Recovery | Final state | Allowance used | Below floor |
|---|---:|---:|---|---:|---:|
| Falls, then climbs 1% a day | 91.42 | 99.08 | Trial open | 0.33 | 0.00 |
| Falls, then climbs with 1% setbacks | 91.42 | 91.93 | Trial open | 1.92 | 0.00 |
| Falls, then keeps falling 1% a day | 91.42 | 90.01 | Trial stalled | 1.41 | 0.00 |
| Falls, then alternates +2% and −2% | 91.42 | 92.13 | Trial open | 1.87 | 0.00 |
| Rebounds during the cooldown only | 91.42 | 90.99 | Trial open | 0.43 | 0.00 |
| Falls, restarts, then gaps down 25% | 91.42 | 84.60 | Halted, both limits | 6.82 | 5.40 |
| First fall gaps straight past 10% | 70.25 | 70.25 | Halted, no restart | 0.00 | 19.75 |

These markets show behaviour. They are not evidence that recovery is profitable. The gap case is the important one: half size still lost 6.8 units against a 2.0 allowance.

## Verification

Files: [`a4a_recovery.py`](a4a_recovery.py) is the state machine. [`a4a_books.py`](a4a_books.py) holds two ledgers and the comparison. [`test_a4a_recovery.py`](test_a4a_recovery.py) is the acceptance suite of 49 tests.

- **Two ledgers agree.** My exact-fraction A3E ledger and a subclass of the unchanged C3C `Book` gave the same NAV, trades and state changes in 160 random invented markets. Those had 77 restarts, 28 recoveries, 72 final stops before any restart and three delayed liquidations. Both ledgers call the same state machine, so this checks integration. The hand-calculated tests check the machine itself.
- **Original behaviour is preserved.** With recovery switched off, the subclass matched the original engine exactly in 30 random books, counters included. With it on, every path equals the permanent halt through the first liquidation.
- **Budget.** The charge was rebuilt from the NAV path alone in every random book that restarted.
- **Future data.** Rewriting all later prices, ATRs, gates, picks and identity breaks changed nothing up to the cut in 24 books.
- **Planted errors.** 22 of 22 wrong policies were caught, and unmodified source passed through the same route.

```
python -B -m unittest discover -s review_tests -p "test_a4a*.py"
python -B review_tests/a4a_books.py
```

## Integration contract for Codex 2

For a later replay that Jai authorises separately.

1. **New package, new config.** Do not edit `fortitude/c3c` or `config/c3c.json`; its digest is pinned and it says `"restart": false`. Freeze the RP choices, the protocol and the rejection rules in a commit before any replay.
2. **Order within each live step.** Execute if anything is held or planned. Close and compute NAV. Call `close(step, nav, holdings, unresolved)`. On a signal, apply every original check, build orders at **normal** size, then call `admit(step, nav, orders, held)` and plan only what it returns.
3. **Inputs.** `nav` is None when any mark is unconfirmed. `unresolved` counts pending or broken holdings. Call `close` once for every live step, outages included. `orders` keep frozen score priority. Limit and distance are C3C's own.
4. **Halt latch.** The machine owns `halt`. It is set in `LIQUIDATING`, `COOLDOWN`, `STOPPING` and `HALTED` and cleared otherwise. `AdapterBook` shows the pattern. C3C's `halt` and `halt_skip` outputs then mean "currently blocked", so report the machine's own dates.
5. **No new prices.** `choices.py` already requests ATR and bars for every in-bounds pick before gates or halts. Use the same picks. Never splice the R4A no-halt path.
6. **Stop unless these pass first.** The full C3C aggregate reproduces. Recovery switched off reproduces every active book. Recovery on matches the original through the first flat close. All A4A tests pass.
7. **Scope.** Apply one policy to every active arm. F with recovery against F with the permanent halt is primary. B and M with recovery are controls. BH10 has no halt and is excluded. Keep both coverage rules, costs and execution times as frozen.
8. **Report per book.** Trigger, flat, restart, recovery and stop dates with reasons. Restarts, allowance used, lowest NAV, both overshoots, dropped orders, stale days, exposure during the trial and whether the trial was still open at the end. List books that could not restart. Do not average over survivors only.
9. **Reject the policy** for any control violation, for no paired net improvement over the permanent halt, or for dependence on one rebound. Report an overspend from a gap as a budget breach. One restart per book is a case study, and books sharing the same dates are not independent.
10. **Known defect.** A3E-1 can count a trim as an extra purchase. Handle it identically in both ledgers or the comparison will differ.

## Readiness

| Part | Status |
|---|---|
| State machine and synthetic tests | Ready |
| Integration with C3C | Pattern tested on invented data |
| Policy | **Blocked** on RP1, RP9, RP10 and RP12 |
| Historical replay | **Not authorised and not run** |

One caution for that decision: R4A has already shown that prices recovered after the halts. Any setting chosen now is chosen with that knowledge, so a development replay cannot confirm it.
