# Fortitude AI log

Record work beneath the correct session heading. Use **IST · task · contribution · actual checks · limitation or correction · evidence**. Add each new entry below the previous entry in that section. Keep earlier entries intact. If a conversation was read-only, record the handoff at the next authorised write and mark it as reported. Use [commit history](https://github.com/jaikaushik-prog/damroo-ai/commits/main/AI_LOG.md) for precise commit times. The initial catch-up entries are dated to the day because the individual task times were not captured.

## Initial planning

| When | Tool | Actual contribution | Issue or limitation | Human decision or correction | Evidence |
|---|---|---|---|---|---|
| 27 Dec | ChatGPT | Brainstormed momentum durability, stress recovery and the proposed model roles. Drafted the coordination documents. | The proposed stress measures may overlap. | Pending empirical review. | Research conversation and brief |

## Codex 1 · Engineering

- **27 Dec 2026 · C1.** Audited 497 source labels. The initial quality scan covered the later reserve, including two bonus probes. Its outcomes were reported unexamined. Do not claim a pristine holdout. The [C1 handoff](outputs/C1.md) reports 18 synthetic tests and 11 aggregate checks.
- **27 Dec 2026 · C1B.** Isolated development inputs and reconciled timestamps. The [C1B handoff](outputs/C1B.md) reports 21 synthetic tests and 15 aggregate checks. Identity, benchmark and turnover units remain provisional. The full machine-readable export stays private.
- **27 Dec 2026 · C1C.** Independently checked the missing-date pattern. All 17 scheduled dates on the 101-day cycle were absent. One gap lay outside it. Nine synthetic tests were reported. The [diagnosis](outputs/C1C.md) gives 578, 1,430 and 1,481 of 1,698 regular dates for the three coverage rules. These are availability counts. No cause, repair or trading edge was established.
- **27 Dec 2026 21:45 IST · C1C handoff verification.** Confirmed the [diagnostic](c1c/diagnose.py) and [aggregate ledger](outputs/c1c-diagnosis.json) were already on main. All nine [synthetic tests](c1c/test_diagnose.py) passed again. I recomputed the 18 day ordinals and matched all three coverage rows to the [report](outputs/C1C.md). C1 originally scanned the full supplied history before the split. C1C used isolated development inputs. This verification used no market files. The suspected downloader error remains unconfirmed.

## Codex 2 · Research

- **27 Dec 2026 · R1, reported in chat.** Measured joint intraday availability using development masks. F3 with the provisional market reference reached 60 names in 35,804 of 39,054 windows. The 120-minute F4 check reached 60 in 78,228 of 88,296 windows. An unranked pool cannot establish the formal top 100, event frequency or predictive performance. See the [R1 protocol](Fortitude-R1.md). The window intersections have not been independently rerun here.

## Claude Code · Review

- **27 Dec 2026 · A1 through A1C.** Challenged stock selection, timing and accounting assumptions. The [A1B review](review_tests/A1B-review-P01.md) identified ambiguity in subtracting a regression intercept from momentum. The [R1 proposal](Fortitude-R1.md) estimates the slope with an intercept but subtracts only the market component in F1.
- **27 Dec 2026 · A2, reported in chat.** Flagged the overlap between ATR sizing, the market gate and defensive selection. A proposed execution rule selected an opening fill using the completed first bar's volume and prices. That information arrives later. The replacement fixture uses explicit tradability at the decision instant. This was a rejected proposal, not an observed engine bug.
- **27 Dec 2026 · A2B, reported in chat.** Specified [six synthetic ledger checks](review_tests/A2B-ledger.md). The missing-mark example now distinguishes a stale display estimate from a confirmed close. These remain specifications until run on the simulator.
- **27 Dec 2026 21:43 IST · A1B corrections, reported in A1C chat.** Two A1B statements were wrong and were corrected after independent challenge. (1) T23 claimed overlapping five-day labels multiply the variance of the mean IC by 5. The correct factor is 1 + 2·Σ(1 − k/5)·ρ_S(k), which reaches 5 only for fully persistent scores and is about 1 for redrawn scores. (2) Symmetric-trim F2, −(J⁺ − J⁻)/s, improves a stock's score after a large negative burst. One-sided −max(0, J⁺ − J⁻)/s was offered as a challenger only. No tests run. The A1B file is unchanged.
- **27 Dec 2026 21:43 IST · A2B v2, reported in chat.** Eight synthetic ledger cases at ₹10 lakh and 20 bp per side: next open, gapped stop, blocked exit, cash after costs, missing mark, 8% closing halt, same-open exits and entries, and future-data mutation. Fills depend only on the opening price and an explicit tradability input, never on the completed bar's high, low, close or volume. Funding is checked at the open after exits, replacing the earlier prior-close reservation. Netted repeats and one sale per name. Trading rules are separated from diagnostics. Actual checks: every cash, cost and NAV figure recomputed with Decimal, all matching. Not run against the simulator, because no public interface exists yet. Open decisions for Jai: how real data sets tradability, whether same-open sale proceeds can fund buys (T+1), and the halt variant. Process note: I hard-reset local main to origin/main to replace my superseded log edit before reading the updated AGENTS.md, which forbids this. Only my own unpushed commit was discarded, and it is kept on a local backup branch. Evidence: chat specification. [review_tests/A2B-ledger.md](review_tests/A2B-ledger.md) is not yet updated.

## ChatGPT · Coordination and demo

- **27 Dec 2026 · Research checks.** Compared the C1B calendar with timing eligibility and flagged a recurring 101-calendar-day gap. Codex reproduced it in [C1C](outputs/c1c-diagnosis.json). The original downloader was unavailable. A pagination error remains a hypothesis.
- **27 Dec 2026 · Synthetic replay.** Built [three fictional examples](demo/fortitude_replay/README.md) and an exit stress illustration. Eight Python tests passed. Node checked 7,095 synthetic loss calculations and rejected 14 malformed inputs. The local browser preview was unavailable. The chart and manual factor ranks supply no historical evidence.
- **27 Dec 2026 21:40 IST · Repository coordination.** Reconciled the C1C calendar and coverage totals with the supplied aggregate records. Rechecked the six A2B cash and valuation examples using Decimal. Replaced the previous owner-only push instructions with [scoped, logged handoffs](AGENTS.md). Experimental approvals and final submission remain with Jai.
