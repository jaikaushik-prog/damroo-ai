# A4B · Revised recovery policy: verification and contract

Claude Code, 28 December 2026, against C3C at `51b166a`. Jai approved this policy **for synthetic implementation and verification only**. Every price here is invented. No historical market data, replay, engine edit or config edit.

This supersedes the policy in [A4A](A4A-recovery.md). The A4A document, code and tests are unchanged and remain the record of the first version.

## Result

**The revised policy works as approved on synthetic data.** The machine, two ledgers and a separate reconstruction of the rules agree. The four A4A policy blockers are settled. A historical replay still needs its own authorisation and a frozen protocol.

**Expect the trial to be short.** The 10% floor, not the 2% allowance, is nearly always the limit that matters, and most failed trials will stop because no order fits.

## What changed

| ID | Approved rule | Where it is tested |
|---|---|---|
| RP1 | NAV at or below 90% of the peak is permanent in every state, including before a restart | `Permanent` |
| RP9 | Recovery restores normal size and re-arms the 8% trigger. A second trigger is permanent. The 10% floor stays. The allowance is no longer charged | `AfterRecovery` |
| RP10 | Used = max(0, restart NAV − current NAV). Remaining = max(0, 2% of initial NAV − used). Restart NAV is captured once, when the first restart order is frozen | `NetAllowance` |
| RP12 | A trial halts permanently when the book is flat, no exit is unresolved, eligible orders exist and none fits | `Stalled` |

RP2 to RP8 and RP11 are as in A4A.

### Defects corrected

Both were mine, in the A4A state machine. Neither affected C3C or any published result.

| Defect | Smallest input | A4A | A4B |
|---|---|---|---|
| Overshoot compared the latest floor with the all-time low | NAV 100, then 120 | Reports 8.00 | Reports 0.00 |
| A missing close could be bypassed by supplying the last confirmed NAV again | Confirmed 92, then an unconfirmed close, then `admit(92)` | Admits the order | Refuses |

The first was not a corner case. The A4A formula would have been wrong in 116 of the 240 random books below. The figures printed in the A4A document are unaffected, because the peak stayed at 100 in those markets.

I also made `admit` refuse a call that does not describe every open position, since the stall rule and the risk cap both depend on it.

## State machine

| State | New orders | Leaves when |
|---|---|---|
| `NORMAL` | Full size | NAV ≤ 90% of peak → `STOPPING`. Otherwise NAV ≤ 92% → `LIQUIDATING` |
| `LIQUIDATING` | None | NAV ≤ 90% → `STOPPING`. Flat and resolved → `COOLDOWN` |
| `COOLDOWN` | None | 20 complete live sessions after the flat close → `READY` |
| `READY` | Half size, risk-capped | First order frozen → `TRIAL`. Restart NAV is captured here |
| `TRIAL` | Half size, risk-capped | NAV ≤ 90%, allowance at zero, or stalled → `STOPPING`. NAV ≥ preserved peak → `RECOVERED` |
| `RECOVERED` | Full size | NAV ≤ 92% or ≤ 90% of peak → `STOPPING` |
| `STOPPING` | None | Flat and resolved → `HALTED`. A rebound changes nothing |
| `HALTED` | None, permanently | Never |

Limits are tested only on confirmed closes, with exact arithmetic. A stop that finds the book already flat reaches `HALTED` on the same close.

### What is recorded

| Field | Meaning |
|---|---|
| `restart_nav`, `used`, `max_used` | The trial's reference level, latest net loss and largest net loss. All three freeze at recovery |
| `floor_overshoot` | Largest value of (90% of that close's peak − that close's NAV) over all confirmed closes |
| `allowance_overshoot` | Largest net loss beyond the 2% allowance, final liquidation included |
| `gap_breach` | Largest fall below the planned worst case during a trial. The plan assumes every stop fills at its price |
| `stop_nav`, `final_nav`, `liquidation_loss` | NAV when stopped, NAV when flat, and the loss between them |

In a trial the planned worst case never lies below either limit. Any trial overshoot therefore also appears as a gap breach: it came from a gap, a late fill or a blocked exit, not from the plan.

## Consequences to know before a replay

1. **The allowance rarely binds.** It stops the trial at restart NAV − 2. The floor stops it at 90% of the peak. The allowance is the higher of the two only when restart NAV exceeds 90% of the peak by more than 2 units. From the published totals I estimate that this holds for about 8 of the 410 halted C3C books that could restart. For reference F the floor is 90.18 and the allowance level 89.52.
2. **The odds are long.** F would restart 1.33 above its floor and 8.69 below its peak. For a driftless path with no costs, the chance of reaching the peak first is 1.33 / (1.33 + 8.69), about 13%. Costs and the stall rule lower it.
3. **Stalling is a common end.** A typical half-size order plans to lose about 0.23 units, so the last 0.23 above the floor cannot be used. In the random markets 32 of 70 trials that failed ended this way.
4. **Open profits use up room.** Planned risk runs from the current mark to the stop, while the room never exceeds 2.00. A trial with large unrealised gains may therefore be unable to add positions. This follows from RP8 and RP10 as written.
5. **After recovery the 2% limit is gone.** A recovered book can lose another 8% from its new peak, plus any gap.

## Readings to confirm

None of these blocks the synthetic work. I coded the narrower reading each time.

| Question | Coded reading |
|---|---|
| Can the book stall before its restart, in `READY`? | No. RP12 names `TRIAL` only. The book waits in cash and is reported as never restarted |
| When does a stall take effect? | On the signal's own close, after every eligible order has been checked |
| What is a gap breach? | Loss beyond the planned worst case, as defined above. It covers late and blocked exits as well as price gaps |
| Does `used` fall if prices rebound during the final liquidation? | Yes, as the formula says. `max_used` keeps the peak and the stop stays latched |

## Permanent halt, A4A and A4B on the same invented markets

Ten identical names, 20 bp per side, 09:20 execution.

| Invented market | Permanent halt | A4A | A4B | A4B final state |
|---|---:|---:|---:|---|
| Falls, then climbs 1% a day | 91.42 | 99.08 | 99.30 | Trial open |
| Falls, then climbs with 1% setbacks | 91.42 | 91.93 | 93.63 | Trial open |
| Falls, then keeps falling 1% a day | 91.42 | 90.01 | 90.01 | Halted, stalled |
| Falls, then alternates +2% and −2% | 91.42 | 92.13 | 93.69 | Trial open |
| Rebounds during the cooldown only | 91.42 | 90.99 | 90.99 | Trial open |
| Falls, restarts, then gaps down 25% | 91.42 | 84.60 | 84.60 | Halted, floor and allowance |
| First fall gaps straight past 10% | 70.25 | 70.25 | 70.25 | Halted, no restart |
| Falls, then climbs 2% a day | 91.42 | 185.80 | 185.80 | Recovered |
| Falls, recovers fully, then falls again | 91.42 | 124.10 | 124.10 | Halted, second 8% trigger |

The 25% gap finished 5.40 below the floor and 4.82 beyond the allowance. No version of this policy can prevent that. These markets show behaviour and say nothing about expected profit.

## Verification

Files: [`a4b_recovery.py`](a4b_recovery.py) is the state machine, [`a4b_books.py`](a4b_books.py) the ledgers and comparison, [`test_a4b_recovery.py`](test_a4b_recovery.py) the suite of 59 tests.

- **Independent reconstruction.** A4A's ledgers shared one state machine, so they could not check its logic. A4B adds an `oracle` that works out every date, reason, kept order and total from the recorded path. It uses none of the machine's code and prices risk by simulated cash flows. It matched exactly in 240 random markets.
- **Two ledgers.** My exact-fraction ledger and a subclass of the unchanged C3C `Book` agreed on NAV, trades and state changes in the same 240.
- **Coverage.** 152 restarts, 57 recoveries and 174 permanent stops, 74 of them before any restart. The stops were 97 floor, 32 stalled, 18 floor with second trigger, 12 floor with allowance, 12 second trigger and 3 allowance alone.
- **Not a stall.** Vetoes, missing market evidence, short history, a missing panel, an empty list, missing ATR and an unavailable session each left the trial open in both ledgers.
- **Original behaviour.** With recovery off, the subclass matched the C3C engine exactly in 30 random books. With it on, every path matched the permanent halt through the first flat close.
- **Future data.** Rewriting everything after a cut changed nothing up to it in 24 books.
- **Planted errors.** 38 of 38 were caught, including the A4A gross-loss rule and both corrected defects. Unmodified source passed through the same route.

```
python -B -m unittest discover -s review_tests -p "test_a4b*.py"
python -B review_tests/a4b_books.py
```

## Integration contract for Codex 2

This replaces the A4A contract. It takes effect only if Jai authorises a development replay.

**Before any replay**

1. Create a new package and a new config. Leave `fortitude/c3c` and the pinned `config/c3c.json` alone.
2. Commit the policy values, protocol, comparisons and rejection rules first.
3. Use `a4b_recovery.py`, never `a4a_recovery.py`. Copy it unchanged or import it, and record its digest.
4. Pass these gates in order: all A4B tests, the full C3C aggregate reproduced, recovery off (`cooldown=10**6`, `hard=99/100`) reproducing every active book, and recovery on matching the original through the first flat close.

**On each live step, outages included**

5. Execute if anything is held or planned. Compute the closing NAV.
6. Call `close(step, nav, holdings, unresolved)` once. `step` rises by one each time. `nav` is None if any holding lacks a confirmed mark. `holdings` counts open positions. `unresolved` counts pending or broken ones.
7. Set the ledger's halt latch when the state is `LIQUIDATING`, `COOLDOWN`, `STOPPING` or `HALTED`, and clear it otherwise.

**On a signal**

8. Run every original check first: boundary, panel, gate, picks, halt, stale NAV, ATR and pending exits.
9. If eligible orders remain, build them at **normal** size in frozen score order. Call `admit(step, nav, orders, held)` once, with every open position in `held`. If none remain, do not call it. **An ineligible name passed as an order could cause a false permanent halt.**
10. Plan only what `admit` returns, at the returned size. Scale the C3C risk budget by the same factor.
11. If `stopped` equals this step after `admit`, the trial stalled. Set the halt latch at once.

**Inputs, scope and reporting**

12. Use the existing picks. Their prices and ATR are already retained for every in-bounds signal. Never splice in the R4A no-halt path.
13. Apply one policy to all active arms. F with recovery against F with the permanent halt is primary. B and M with recovery are controls. Exclude BH10. Do not combine recovery with the R4C group weights.
14. For each book report every date, `reasons`, every field under "What is recorded", dropped orders, trial exposure, and whether the trial was still open or never started.
15. Reject for any control violation, for no paired net improvement, or for dependence on one rebound. Report each overshoot as a breach even when a gap caused it.
16. Run both sides of the comparison on the same engine. C3C can count a trim as an extra purchase (A3E-1) and C4B's engine corrects that, so mixing them would create false differences. I tested the adapter on C3C only.

## Remaining blockers for a historical replay

| Blocker | Owner |
|---|---|
| No authorisation for a development replay. This approval covers synthetic work only | Jai |
| The approved policy is not recorded in `DECISIONS.md`, which I do not edit | Jai or ChatGPT |
| No frozen replay protocol, config or rejection thresholds | Codex 2 |

One limit no protocol removes: R4A and R4C already showed that prices recovered after the halts, and this policy was chosen with that knowledge. A development replay would be a case study, not a confirmation.
