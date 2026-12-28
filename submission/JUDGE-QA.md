# Fortitude | Judge questions and answers

Answers reflect evidence at `51b166a`, plus the later [A3E audit](../review_tests/A3E-verification.md), [R4A diagnosis](../Fortitude-R4A.md) and [R4C experiment](../Fortitude-R4C.md). Validation figures come from the [published export](../examples/c5b/README.md). "The system" always means W0, the original equal-weight version, which the development studies call F. Numbers come from the [backtest report](BACKTEST-REPORT.md) unless linked otherwise.

## Results

**1. Does it make money?**
No. The original system lost 8.48% in development and 1.73% in validation, after costs. It lost money in every setting we tested: 48 in development and 24 in validation. An experimental version gained 2.65% in validation, but we don't treat that as proof.

**2. Then why should we value this project?**
It tests a specific idea in a way that could fail, and it did not hide the failure. The rules were committed before results, each factor can be removed, and the losing results are published in full. The product helps someone question a momentum decision before trusting it.

**3. Removing F3 earned 31% and removing F4 earned 34%. Why not submit one of those?**
Neither result is stable. Without F3, the gain became a 7.79% loss under the other coverage rule. Without F4, it exists only with 09:25 fills. At 09:20 the same version lost 8.07%. We saw both after the fact, so choosing one now would be overfitting.

**4. Your repository shows a version that made 24%. Why isn't that your result?**
That is an experiment. It gives F3 and F4 one shared vote instead of two. It returned +24.29% under the strict coverage rule and −9.17% under the relaxed one, where it lost in all 12 settings. A [follow-up](../Fortitude-R4D.md) found that two extra investments pushed the relaxed run close to its loss limit, and the halt then kept it in cash. We designed this version after seeing the main results, so we kept the equal-weight system.

**5. Did that version pick better stocks, or did it just avoid the halt?**
The final returns can't separate the two, but the halt mattered a lot. About 80% of its strict lead came after our system had stopped trading. On 82 shared decisions it beat our system by 25.61 bp after fees, with an interval of −0.32 to +51.54. It was only 0.82 bp ahead of F1 alone. The risk-adjusted test did not pass. The dashboard's [Weighting screen](../dashboard/docs/weighting.png) shows both parts.

**6. Does that mean your factors don't work?**
We haven't shown that they do. On 82 shared decisions, the full ranking trailed F1 alone by 24.80 bp after fees, but the interval includes zero. In validation, W0 trailed F1 alone in all 24 settings. All five factor verdicts from development were inconclusive. F2 looks the most promising and F3 has the most adverse evidence.

**7. Why was the system in cash for so long?**
An 8% drawdown halts trading permanently, and that happened in September 2018. All 39 later months were cash. Average exposure was only 4.77%. The halt rule was fixed in advance. A [later diagnosis](../Fortitude-R4A.md) disabled only the halt: F returned +7.78%, but F1 alone returned +23.49%. The halt explains the cash, not the weak ranking.

## Unseen data

**8. Where is your out-of-sample test?**
We ran validation on 2022–2023 **once**, on 28 December 2026, after Jai's written approval. The rules, settings and main comparison were [fixed first](../Fortitude-R5A.md), and nothing was tuned or rerun. A last period, January 2024 to August 2025, is still sealed.

**9. What did validation show?**
Our original system lost again. W0 returned −1.73%, or −4.38% under the relaxed data rule, and lost money in all 24 settings. The experiment, WG, returned +2.65% and +1.27%. It beat W0 in all 24 settings but made money in only 11. Every portfolio hit its 8% loss limit and stopped by February 2023. This describes two years. It doesn't prove or disprove an edge.

| Don't say | Because |
|---|---|
| "The strategy was validated" | The submitted system lost money |
| "WG beat W0 24 times" as if they were separate tests | The settings share one history |
| "WG picks better stocks" | On the same dates its picks trailed F1 alone and raw momentum |
| "+2.65%" on its own | At double the fee the gain falls to 0.39%, and 11 of 12 such settings lose money |

**10. The experiment made money in validation. Why not submit it?**
Because we said we wouldn't. Jai recorded before the run that W0 stays the baseline and WG is a challenger. The gain is also fragile. Its average lead over W0 was 0.93 bp a day, with a 95% interval of −0.32 to +2.19 bp, which includes no difference at all. It needs new data, not a new label.

**11. How do we know you ran it only once?**
The approval is a [single public commit](https://github.com/jaikaushik-prog/damroo-ai/commit/65e8031) for one release, and the runner creates a start marker that blocks a second run of it. The log also records an earlier launch attempt that stopped before the runner started. The marker, receipt and full output are private, so this rests on our records, not outside proof.

**12. Is the reserved period truly untouched?**
Not completely. An early quality scan read the files and checked two bonus-issue dates there. No strategy has been run on it, and it stays sealed. We call it outcome-unseen, not pristine. No fresher data was available for this competition.

## Validity

**13. How do you prevent look-ahead bias?**
Signals use completed sessions and trade the next session. Percentiles and betas use earlier data only. An [independent audit](../review_tests/A3D-verification.md) tried 13 kinds of future-data change on synthetic inputs and found no leak. A [second audit](../review_tests/A3E-verification.md) of the simulation engine also passed its leakage checks. Neither could rerun the private historical data.

**14. How do you know you didn't overfit?**
We can't rule it out, but the primary comparison, costs and full grid were committed before outcomes, and no setting was changed afterwards. The later weighting experiment was designed after the results, so we label it exploratory. The stronger check is unseen data. We ran validation once, and the original system lost again.

**15. How do you handle survivorship bias?**
We can't correct it. We have no dated membership or delisting records, and only one of 497 stocks ended early, which suggests a survivor-heavy sample. It could flatter every arm. The [verified-input study](../Fortitude-C3B.md) refused to produce a portfolio for this reason.

**16. Are prices adjusted for splits and bonuses?**
They appear to be in the few cases we checked: four of four pre-bonus prices were near half scale. But no share totals matched exactly, and dividends are unresolved. We used prices as stored and say so.

**17. What about the 18 missing sessions?**
Seventeen follow a 101-day pattern, probably a download error, though that is unconfirmed. We never filled them. They are why the strict and relaxed coverage rules differ so much.

## Trading and risk

**18. Are 20 basis points per side realistic?**
We don't know. It is a scenario, not a measured cost, and we have not checked it against actual charges, spreads or market impact. We also tested 40 bp and up to 10 bp of slippage. The original system lost money in every case, in both periods. In validation the experiment made money in 10 of 12 settings at 20 bp, but only 1 of 12 at 40 bp.

**19. Could these trades actually be filled?**
Unknown. We assume a fill at the completed 09:20 bar's close when that bar traded and the price was within the limit. Bar data cannot show depth or queue position, so we make no capacity claim.

**20. How is risk managed, and did it work?**
Position caps, planned risk budgets, stops, a market gate and a drawdown halt. They worked partly. Drawdown ended at 8.67%, close to the 8% trigger, but 27 of 50 stops filled below their level and 18 sales exceeded their budget. In validation every portfolio hit the limit and stopped within 14 months.

**21. Why is the halt permanent? Couldn't it restart?**
Permanent was the rule set in advance. We have since designed a [limited restart](../review_tests/A4B-recovery.md), but it has only been run on invented prices. We know prices rose after our halts, so testing it on that history would not be a fair confirmation. We make no claim that it helps.

**22. Did the market gate add value?**
Not in the portfolio. The ungated version lost 5.52% against 8.48%. In the choice test, vetoes avoided five losses and missed four gains. That is too few to judge.

**23. Why target 1% a month if you rarely reach it?**
We hit it in 2 of 65 development months. It was the profit target set before the results. Validation was no better, at 3 months of 24. We missed it badly and report that. It was never a forecast.

## Real-world use

**24. Who would use this, and for what?**
A portfolio manager comparing two similar momentum trades, a risk team checking size and gap risk, or a research team deciding whether a factor deserves money. The most useful part today is the last one. Our tests stopped us from promoting a +24.29% result that became −9.17% under a slightly different data rule.

**25. What would it take to use it with real money?**
Verified prices and corporate actions, historical index membership, measured costs and fills, and an edge that holds up on new data. We don't have any of these yet. It has never placed an order.

## Design and AI

**26. Are these factors original?**
Partly. F1 adapts published residual momentum research. F2 is our half-hour version of an idea in "Frog in the Pan", which studied smooth against sudden gains. The shock and recovery definitions in F3 and F4 were developed in this project, with ChatGPT helping to brainstorm them. [P01](../Fortitude-P01.md) lists the sources. We have not done a full literature search, so we don't claim they are new. For F2, a simpler daily measure did [about as well or better](../Fortitude-R3C.md).

**27. Your plan mentions a hidden Markov model. Where is it?**
Deferred. The data had few long unbroken stretches for training, so Jai kept a simple volatility and breadth rule. The eligibility and filtering logic exists and is tested on synthetic inputs. No model was fitted.

**28. How much did AI do, and how do you know it's right?**
AI assistants wrote most of the engine, studies, dashboard, tests and documents. Jai decided which data to release, the original system, the main comparisons and the data rules. Some of those decisions were drafted by AI and then accepted, which the [decision record](../DECISIONS.md) shows. One assistant tested another's work through public interfaces, and the [log](../AI_LOG.md) records mistakes, including a rejected look-ahead rule and a gap-handling bug that was fixed. A Claude audit also found errors in our own report, which are now corrected. AI review is not external validation. Jai should be ready to explain and change the code live.
