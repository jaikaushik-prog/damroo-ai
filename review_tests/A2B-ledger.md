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
