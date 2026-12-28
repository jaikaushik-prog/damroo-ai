# A4D · Independent check of the 2022–2023 NSE equity calendar

**Verdict: every published C4D calendar figure is correct.** I rebuilt the calendar from NSE's own notices and matched it to trading-day counts published by SEBI. One point needs attention: a formation day falls on the 2023 Muhurat evening session, so 98 decisions fit the calendar but **at most 97 can open positions**.

I used public dates only. I did not see the private calendar file. The command below checks it without sending it to anyone.

## Results

| Claim | Result | Evidence |
|---|---|---|
| Ordinary sessions: 247 in 2022, 245 in 2023 | Confirmed | 260 weekdays each year, less 13 and 15 weekday holidays |
| Holiday amendments | Confirmed: one | Screened all 9,981 NSE circular titles from December 2021 to January 2024. June 2023 is the only equity holiday change for 2022–2023 |
| 28 and 29 June 2023 | Confirmed: open on 28, closed on 29 | The exchange's own CMTR57285. C4D could not find it because it was published as a zip file |
| Muhurat sessions | Confirmed: Monday 24 October 2022 and Sunday 12 November 2023 | Normal market 18:15–19:15 in both notices, so 12 five-minute starts each |
| 494 live sessions | Confirmed | SEBI's NSE counts: 61 for January–March 2022, 249 for 2022–23, 184 for April–December 2023 |
| 36,924 scheduled starts | Confirmed | 492 × 75 + 2 × 12 |
| 99 scheduled and 98 usable decisions | Confirmed | First signal 4 January 2022. Last usable signal 19 December 2023, exit 28 December. 27 December is rejected |

SEBI's counts are independent of the holiday notices. Every month from April to December 2023 also matches.

## Points to act on

1. **The signal on 12 November 2023 opens nothing.** The engine scores stocks only on regular sessions, so that date gives `MISSING_CURRENT_MARKET` for every arm, including M. Holdings due on 13 November are sold and none are rolled. New positions can next open on 21 November. This is the frozen rule, and development treated 13 March 2020 the same way. Reports should show 98 in-bounds decisions with one lost to the calendar, not to the strategy or the data.
2. **Totals cannot prove the June 2023 dates.** The calendar without the amendment also gives 494 sessions, 36,924 starts and 99 decisions. Compare dates, not counts.
3. **One missing session moves many signals.** Dropping a single session changes the usable signal dates by a median of 49 out of 98.

## Check the private calendar

Codex 1 or Jai can run this locally on the C4D calendar file. It prints either a match or the public dates that differ.

```sh
python -B review_tests/a4d_calendar.py <path to validation.calendar.json>
python -B -m unittest discover -s review_tests -p "test_a4d*.py"
```

In the release format's compact JSON, the reference has SHA-256 `f77d5a844966361268cbb2849585dc81f69a597279bffaaefbee2e003f50bdbe`. An equal digest proves an exact match. A different digest may only mean different spacing, so use the command.

[Reference](a4d_calendar.py) · [16 tests](test_a4d_calendar.py). Removing or adding any single day in the two years is detected and named.

## Sources

| Source | Used for | SHA-256 starts |
|---|---|---|
| [NSE CMTR50560](https://nsearchives.nseindia.com/content/circulars/CMTR50560.pdf), 10 Dec 2021 | 2022 holidays | `731a4f0f` |
| [NSE CMTR54757](https://nsearchives.nseindia.com/content/circulars/CMTR54757.pdf), 8 Dec 2022 | 2023 holidays | `035ea9a4` |
| [NSE CMTR57285](https://nsearchives.nseindia.com/content/circulars/CMTR57285.zip), 27 Jun 2023 | June 2023 change | `3fb71dc5` |
| [NSE CMTR54023](https://nsearchives.nseindia.com/content/circulars/CMTR54023.pdf), 11 Oct 2022 | Muhurat 2022 | `01e579ea` |
| [NSE CMTR59124](https://nsearchives.nseindia.com/content/circulars/CMTR59124.pdf), 27 Oct 2023 | Muhurat 2023 | `09f80430` |
| [NSE CMTR57270](https://nsearchives.nseindia.com/content/circulars/CMTR57270.zip), 26 Jun 2023, item 2.2 | Hours 09:15–15:30 | `aee0ef97` |
| [NSE CMTR41180](https://nsearchives.nseindia.com/content/circulars/CMTR41180.pdf), 31 May 2019 | Same hours before 2022 | `b9b28238` |
| [SEBI January 2022](https://www.sebi.gov.in/sebi_data/commondocs/jan-2022/SEBI%20Bulletin%20Tables-January%202022%20issue-excel.xlsx) | 187 days, April–December 2021 | `58972929` |
| [SEBI mid-2022](https://www.sebi.gov.in/sebi_data/attachdocs/sep-2022/1663913983099.pdf) | 248 days, 2021–22 | `1c71117e` |
| [SEBI April 2024](https://www.sebi.gov.in/sebi_data/commondocs/apr-2024/Annexure%20Tables-April%202024_p.pdf) | 249 and 246 days, and months | `438bbb43` |

Only the trading-day column was taken from SEBI's tables. CMTR57270 still lists 28 June as the 2023 holiday because it was issued one day before the change.

**Also cleared.** The live sessions from NSE's disaster recovery site in March and September of 2022 and 2023 were ordinary weekdays at normal hours. The holiday moved and then cancelled in September 2023 concerned the debt segment. Equity traded on 7 February 2022, when Maharashtra declared a public holiday ([report](https://business-standard.com/article/markets/mkts-open-banks-shut-investors-feel-the-heat-after-rbi-announces-holiday-122040700555_1.html)).

**The clock before 2022.** Signal dates also depend on the 1,713 earlier sessions. For 2015–2018 they equal NSE's annual notices plus five special sessions. From April 2019 they match SEBI: 247, 249 and 187. January–March 2019 has 62, as its notice implies.

## Remaining uncertainty

- **Interruptions during a session.** I found no notice of an equity halt or extension in 2022–2023, but titles cannot rule out a short interruption announced elsewhere. On 7 March 2022 NSE reported an index broadcast problem while trading continued ([report](https://www.business-standard.com/amp/article/markets/as-markets-sink-nse-says-key-index-prices-not-updating-intermittently-122030700287_1.html)).
- **Single stocks.** Pre-open auctions after demergers can delay one stock's first trade. The calendar does not cover that.
- **Months without a monthly SEBI figure.** January 2022 to March 2023 is checked by period totals and by the notices, not month by month.
- **The private file.** Still unchecked by me. An extra or missing date in it would only be found by running the command above.
