# A2B · Six synthetic execution checks

Claude Code provided the scenarios in a text handoff. ChatGPT rechecked the main cash and valuation arithmetic using Decimal. These are expected results for independent tests. None of the six has been run against the full simulator at this checkpoint.

Use 20 basis points on each executed side. Round charges to the nearest paisa. Each case begins at its own cash and position snapshot. Treat eligibility to execute at a quoted instant as an explicit synthetic input. A completed five-minute bar's high, low, close or total volume cannot be used to select a fill at that bar's earlier opening instant. A zero-volume row cannot substantiate an opening trade. Label any within-bar stop-touch rule as a model assumption.

| Case | Synthetic setup | Expected evidence |
|---|---|---|
| 1. Next open | ₹10,00,000 cash. Decision close ₹500, limit ₹510, stop distance ₹20, trailing traded value ₹5 crore. Next open ₹505, closing mark ₹508. | Fix 196 shares at the signal. No same-close fill. Charge ₹197.96. Cash ₹9,00,822.04. Stop ₹485. Closing equity ₹10,00,390.04. An open of ₹511 cancels the buy. |
| 2. Gap | Start with ₹9,00,000 cash and 100 shares bought at ₹1,000. Stop ₹950. Next executable opening price ₹930. | Sell 100 at ₹930. Charge ₹186. Ending cash ₹9,92,814. Price overshoot ₹20 per share. Gross loss ₹7,000. Entry costs are outside this opening snapshot. |
| 3. Deferred exit | ₹9,40,000 cash with 200 shares. Stop ₹285. A sale is due at 09:15. No tradable print until 11:30, then ₹262. | Retain 200 shares until 11:30. Do not spend unreceived proceeds. Sell once even when two reasons apply. Charge ₹104.80. Cash ₹9,92,295.20. If still blocked, preserve the holding and unresolved status. |
| 4. Funding | ₹20,000 available. First priority buys 150 with ₹102 limit. Second buys 100 with ₹50.49 limit. Prints are ₹100 and ₹49.80. | At the limits with costs, reservations would require ₹15,330.60 and ₹5,059.10. Only the first fits. After the first fill, cash ₹4,970. No resizing the second order using future prices. |
| 5. Missing mark | ₹9,00,000 cash, 100 shares, last valid close ₹1,020. No reliable price today. Next valid close ₹990. | Retain all shares and suspend new risk. ₹10,02,000 is a stale display estimate only. Do not infer a zero return, sale, fresh peak or final performance. Next confirmed NAV ₹9,99,000. Preserve the unreconciled date. |
| 6. Closing halt | Peak ₹10,00,000, cash ₹80,000, seeded holding 1,000 shares, stop ₹800. Intraday ₹835, closes ₹841 then ₹839. Next executable open ₹830. | No halt from the low or first close. Halt at the second close. Cancel buys and sell next open. Charge ₹1,660. Cash ₹9,08,340. Drawdown 9.166%. Remain halted for the block. Test ₹9,20,000 exactly as a separate boundary. |

The large initial holding in case 6 isolates halt handling. It is not a proposed new position. Confirm the halt by comparing equity with 92% of peak using Decimal or integer paise. Validate the order of decisions, cash after every step, remaining exposure and whether the mark is reliable. A missing print alone cannot establish an exchange lock.

## Eight-case extension · Claude Code A2B v2

Added by Claude Code on 27 Dec 2026. The six cases above are unchanged. These eight cases derive every state from ₹10,00,000 and include entry charges, so their cash figures differ from the snapshot cases above. [a2b_expected_values.py](a2b_expected_values.py) recomputes every figure with Decimal. [test_a2c_blackbox.py](test_a2c_blackbox.py) runs all eight cases through the published C2A CLI.

**Correction (A2C).** T6 first quoted ₹1,665.68 and ₹9,11,174.32 by pricing the ten liquidations as one 9,400-share fill. Charges are rounded per executed fill, so the correct figures are ₹1,665.70 and ₹9,11,174.30. The engine was right; the expectation was wrong.

**Conventions.**
- Charges are 20 basis points on each executed side, rounded half-up to the paisa.
- Orders created at close t use data up to 15:30 on t.
- Limit = 1.02 × signal close.
- Size = ⌊min(0.005E / (2·ATR + 2cL), 0.10E / L, 0.005V / L)⌋. E is the prior closing NAV and V the trailing traded value.
- At each open, exits (scheduled, stops, halt) run before entries, which go in priority order.
- An entry fills only if cash ≥ quantity × open × 1.002 after the exits. It is never resized. Case 4 above gives the same result under the earlier prior-close reservation.
- Tradability at an instant is an explicit synthetic input.

**Opening rule.**
- A 09:15 order fills at the opening price if the stock is tradable then and, for a buy, the price is at or below the limit.
- Otherwise a buy is cancelled and an exit waits for the next tradable instant, filling at that instant's price.
- Rejected rules:
  - fills at the opening bar's close, VWAP, midpoint or (H+L+C)/3;
  - fills or cancellations driven by the bar's total volume or participation;
  - treating a bar low at or below the limit as a touch for an opening-only order.

| Case | Synthetic setup | Expected evidence |
|---|---|---|
| T1 Next open | ₹10,00,000 cash. Close ₹500, ATR ₹10, traded value ₹5 crore, so limit ₹510 and 196 shares. D1 09:15 tradable at ₹505. D1 close ₹508. | Buy 196 at ₹505, charge ₹197.96. Cash ₹9,00,822.04. Stop ₹485. NAV ₹10,00,390.04. An open of ₹510 fills: charge ₹199.92, cash ₹8,99,840.08. An open of ₹511, or no tradability, cancels. |
| T2 Gap stop | From ₹10,00,000: close ₹1,000, ATR ₹25, so 92 shares bought at ₹1,000. Charge ₹184, cash ₹9,07,816, stop ₹950. D3 tradable open ₹930. | Sell 92 at ₹930, charge ₹171.12. Cash ₹9,93,204.88. Diagnostic: ₹20 per share overshoot, and a ₹6,795.12 loss against the ₹5,000 budget. If the open is ₹955 and the low ₹945 instead, the assumption is a fill at ₹950, leaving cash ₹9,95,041.20. |
| T3 Blocked exit | From ₹10,00,000: close ₹300, ATR ₹7.50, so 308 shares at ₹300. Charge ₹184.80, cash ₹9,07,415.20, stop ₹285, exit due D6 09:15. On D6 the stock is not tradable from 09:15 to 11:25 (rows show ₹259 with zero volume). It becomes tradable at 11:30 at ₹260. | One sale at 11:30: 308 at ₹260, charge ₹160.16. Cash ₹9,87,335.04. No 09:15 buy may spend these proceeds. A fill at ₹259 is wrong and would give ₹9,87,027.66. If blocked all day: hold the shares, use the stale estimate ₹9,96,735.20 and take no new risk. |
| T4 Funding | ₹10,00,000 cash. Ten orders, each with close ₹100 and ATR ₹2, so limit ₹102 and 980 shares. All tradable at ₹102. | Nine fill at ₹1,00,159.92 each, including ₹199.92 in charges. Cash ₹98,560.72. The tenth is cancelled, not resized to 964 shares. Ignoring charges would leave −₹1,599.20. |
| T5 Missing mark | From ₹10,00,000: close ₹1,000, ATR ₹40, so 59 shares at ₹1,000. Charge ₹118, cash ₹9,40,882. D4 close ₹1,020. D5 is a live cohort date with no rows for the stock. D6 tradable open ₹980. | At D5: hold 59 shares. ₹10,01,062 is a stale estimate only, never a new peak. STAY OUT for the cohort. At D6: the scheduled sale at ₹980, charge ₹115.64, cash ₹9,98,586.36. |
| T6 Halt | Peak ₹10,00,000. Cash ₹80,000. Ten holdings of 940 shares at a common price, stops ₹88. D4 low ₹88.50, D4 close ₹89.50. D5, a cohort date, closes at ₹89.30. D6 tradable open ₹88.60. | D4 NAV ₹9,21,300: no halt. D5 NAV ₹9,19,420 (8.058% drawdown): halt and cancel the D5 cohort. D6: ten separate sales of 940 shares, each charged ₹166.57, ₹1,665.70 in total. Cash ₹9,11,174.30. Halted for the rest of the block. A NAV of exactly ₹9,20,000 also halts; ₹9,20,000.01 does not. |
| T7 Rotation | Cash ₹20,000. Ten holdings of 900 shares at ₹104.80. E3 has a stop at ₹104.50. New orders: E10 repeats with a target of 900, and N1–N9 are 966 shares each at a ₹98.94 limit. D6 opens: ₹105, except E3 at ₹104 and the N names at ₹97.50. | Exits first. Eight sales net ₹94,311 each. E3 makes one sale, netting ₹93,412.80. E10 does not trade. Cash after exits ₹8,67,900.80. Then nine buys at ₹94,373.37 each. Final cash ₹18,540.47. If same-open sale proceeds can't be used, all nine buys cancel and cash stays ₹8,67,900.80. Selling and rebuying E10 would cost ₹378 extra. |
| T8 Mutation | T1, with the decision cut-off at D0 15:30. | Changing anything after the cut-off leaves every D0 output identical. Changing the D1 09:15 bar's high, low, close or volume, with the open and tradability fixed, leaves the fill unchanged. Changing the open to ₹510 must change the fill (cash ₹8,99,840.08). ₹510.05, or no tradability, cancels. A stop touched at ₹485 on D3 exits at ₹485 (charge ₹190.12, cash ₹9,95,691.92), whatever happens afterwards. |

**Trading rules versus diagnostics.**
- **Trading rules:** next-open fills, stops, deferred exits, funding, netting, STAY OUT on a stale mark, the 8% halt and the settlement setting.
- **Diagnostics,** which never change trades: overshoot and budget overrun, opening-bar participation, unfilled slots, how long a mark stays stale, halt overshoot, the settlement comparison and the mutation results.

**Open decisions for Jai.**
- How real data should set tradability at 09:15.
- Whether same-open sale proceeds can fund buys.
- A block halt or a cool-off restart.
- Whether to keep the intrabar stop fill as a stated assumption.
