# Fortitude | Judge questions and answers

Answers reflect evidence at `51b166a`, plus the later [R4A diagnosis](../Fortitude-R4A.md) and [A3E audit](../review_tests/A3E-verification.md). Numbers come from the [backtest report](BACKTEST-REPORT.md) unless linked otherwise.

## Results

**1. Does it make money?**
No. The primary development simulation lost 8.48% after costs, and all 48 settings of the full system lost money. We make no claim of alpha.

**2. Then why should we value this project?**
It tests a specific idea in a way that could fail, and it did not hide the failure. The rules were committed before results, each factor can be removed, and the losing results are published in full. The product helps someone question a momentum decision before trusting it.

**3. Removing F3 earned 31% and removing F4 earned 34%. Why not submit one of those?**
Neither result is stable. Without F3, the gain became a 7.79% loss under the other coverage rule. Without F4, it exists only with 09:25 fills. At 09:20 the same version lost 8.07%. We saw both after the fact, so choosing one now would be overfitting.

**4. Does that mean your factors don't work?**
We haven't shown that they do. On 82 shared decisions, the full ranking trailed F1 alone by 24.80 bp after fees, but the interval includes zero. All five factor verdicts were inconclusive. F2 looks the most promising and F3 has the most adverse evidence.

**5. Why was the system in cash for so long?**
An 8% drawdown halts trading permanently, and that happened in September 2018. All 39 later months were cash. Average exposure was only 4.77%. The halt rule was fixed in advance. A [later diagnosis](../Fortitude-R4A.md) disabled only the halt: F returned +7.78%, but F1 alone returned +23.49%. The halt explains the cash, not the weak ranking.

## Validity

**6. How do you prevent look-ahead bias?**
Signals use completed sessions and trade the next session. Percentiles and betas use earlier data only. An [independent audit](../review_tests/A3D-verification.md) tried 13 kinds of future-data change on synthetic inputs and found no leak. A [second audit](../review_tests/A3E-verification.md) of the simulation engine also passed its leakage checks. Neither could rerun the private historical data.

**7. How do you know you didn't overfit?**
We can't rule it out, but the primary comparison, costs and full grid were committed before outcomes, and no setting was changed afterwards. The stronger check is unseen data, which we have not run.

**8. Where is your out-of-sample test?**
It has not been run. 2022–2023 and January 2024 to August 2025 are unopened for performance. The brief asks for a final unseen test, so this is our largest gap. The [evaluation runner](../Fortitude-C4A.md) has been rehearsed on synthetic data only, and the adapter it needs to read historical data is not built.

**9. Is the reserved period truly untouched?**
Not completely. An early quality scan read the files and checked two bonus-issue dates there. No strategy result was computed. We call it outcome-unseen, not pristine.

**10. How do you handle survivorship bias?**
We can't correct it. We have no dated membership or delisting records, and only one of 497 stocks ended early, which suggests a survivor-heavy sample. It could flatter every arm. The [verified-input study](../Fortitude-C3B.md) refused to produce a portfolio for this reason.

**11. Are prices adjusted for splits and bonuses?**
They appear to be in the few cases we checked: four of four pre-bonus prices were near half scale. But no share totals matched exactly, and dividends are unresolved. We used prices as stored and say so.

**12. What about the 18 missing sessions?**
Seventeen follow a 101-day pattern, probably a download error, though that is unconfirmed. We never filled them. They are why the strict and relaxed coverage rules differ so much.

## Trading and risk

**13. Are 20 basis points per side realistic?**
We don't know. It is a scenario, not a measured cost, and we have not checked it against actual charges, spreads or market impact. We also tested 40 bp and up to 10 bp of slippage. The full system lost money in every case.

**14. Could these trades actually be filled?**
Unknown. We assume a fill at the completed 09:20 bar's close when that bar traded and the price was within the limit. Bar data cannot show depth or queue position, so we make no capacity claim.

**15. How is risk managed, and did it work?**
Position caps, planned risk budgets, stops, a market gate and a drawdown halt. They worked partly. Drawdown ended at 8.67%, close to the 8% trigger, but 27 of 50 stops filled below their level and 18 sales exceeded their budget.

**16. Did the market gate add value?**
Not in the portfolio. The ungated version lost 5.52% against 8.48%. In the choice test, vetoes avoided five losses and missed four gains. That is too few to judge.

**17. Why target 1% a month if you hit it twice in 65 months?**
It was the profit target set before the results. We missed it badly and report that. It was never a forecast.

## Design and AI

**18. Are these factors original?**
Partly. F1 adapts published residual momentum research. F2 is our half-hour version of an idea in "Frog in the Pan", which studied smooth against sudden gains. The shock and recovery definitions in F3 and F4 were developed in this project, with ChatGPT helping to brainstorm them. [P01](../Fortitude-P01.md) lists the sources. We have not done a full literature search, so we don't claim they are new. For F2, a simpler daily measure did [about as well or better](../Fortitude-R3C.md).

**19. Your plan mentions a hidden Markov model. Where is it?**
Deferred. The data had few long unbroken stretches for training, so Jai kept a simple volatility and breadth rule. The eligibility and filtering logic exists and is tested on synthetic inputs. No model was fitted.

**20. How much did AI do, and how do you know it's right?**
The log attributes the engine, studies, dashboard, tests and these drafts to AI sessions. Jai owned the research rules, data release and scope. One assistant tested another's work through public interfaces, and the [log](../AI_LOG.md) records mistakes, including a rejected look-ahead rule and a gap-handling bug that was fixed. A Claude audit also found errors in our own report, which are now corrected. AI review is not external validation. Jai should be ready to explain and change the code live.
