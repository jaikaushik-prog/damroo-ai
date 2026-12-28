# A4E · NSE equity calendar for 1 January 2024 to 26 August 2025

**Verdict: the calendar is fully determined by public notices, and C4C can represent it.** I found nothing that blocks its use. The two split Saturdays need care when the private file is built, because a first notice was withdrawn and the hours are unusual.

This is a public-date reference only. It gives no authority to open the reserved block, and no private file was read.

## The calendar

| | 2024 | 2025 to 26 August | Total |
|---|---:|---:|---:|
| Ordinary sessions (75 starts) | 246 | 163 | 409 |
| Split Saturdays (21 starts) | 2 | 0 | 2 |
| Muhurat session (12 starts) | 1 | 0 | 1 |
| **Live sessions** | **249** | **163** | **412** |

There are **30,729 scheduled five-minute starts**, **82 scheduled formation decisions and 81 usable**. The first signal is 3 January 2024. The last usable signal is 12 August 2025, with exit on 21 August. The signal on 20 August 2025 is rejected. These dates assume the validation block has the 494 sessions confirmed in [A4D](A4D-calendar.md).

SEBI's trading-day counts for NSE agree in every period I could compare: January to March 2024 (22, 21, 19), 2024–25 as a whole (249), and April to August 2025 (19, 21, 21, 23, 19). August 2025 includes two sessions after the block ends.

## Changes and unusual sessions

| Date | What happened | Notice |
|---|---|---|
| Sat 20 Jan 2024 | **Full ordinary session.** First announced as a split session, withdrawn the day before | MSD60340 replaces MSD59999 |
| Mon 22 Jan 2024 | Closed, added three days before | CMTR60338 |
| Sat 2 Mar 2024 | Split: 09:15–10:00, then 11:30–12:30 from the recovery site | MSD60677 |
| Sat 18 May 2024 | Split, same hours | MSD61893 |
| Mon 20 May 2024 | Closed for elections | CMTR61518 |
| Fri 1 Nov 2024 | Muhurat, **18:00–19:00**, not 18:15 as in 2022 and 2023 | CMTR64628 |
| Wed 20 Nov 2024 | Closed for elections | CMTR64960 |
| Sat 1 Feb 2025 | Budget day, full ordinary session | CMTR65729 |

- **Recovery site days.** Live trading ran from the recovery site on 26–28 March 2024, 30 September and 1 October 2024, and 10–13 March 2025, at normal hours. They are ordinary sessions.
- **Not an equity change.** The September 2024 holiday move applied to currency and debt. The auction market moved to 14:30 from 6 May 2024, with no change to the normal market.
- **Diwali 2025** and every later 2025 holiday fall after the block. 27 August 2025 was closed.

## Fit with C4C's calendar

I tested these with one invented stock on the ledger C4C uses.

| Case | Result |
|---|---|
| Split hours | Accepted as a list of starts with a gap. Trades printed inside the gap are ignored |
| Weekend sessions | Accepted. A Saturday with ordinary hours counts as a regular session, so 1 February 2025 is a normal formation day |
| Entry on a split day | Fills at the 09:20 close as usual |
| Stop touched before the gap | Sells at the 11:30 bar's close, the next traded close |
| Muhurat session | No entry is possible, because 09:20 does not exist. An exit already due sells at the first evening close |
| Formation decisions | None of the 81 usable decisions has its signal, entry or scheduled exit on an unusual session. Unlike validation, no formation day is lost |

**Limits of the format, none blocking:**

1. It has no field for why a session is short. A split day, a Muhurat session and a typing error look alike, so compare with this reference.
2. It cannot record price limits. NSE capped daily moves at 5% on the two split Saturdays. A stop sale there could have been harder to fill than the backtest assumes.
3. The two split days and the Muhurat session are not regular sessions. They add a daily return and a NAV mark, and stops can trigger, but they add nothing to the intraday factors. This is the frozen rule.

## Check a private calendar

```sh
python -B review_tests/a4e_calendar.py <path to reserved.calendar.json>
python -B -m unittest discover -s review_tests -p "test_a4e*.py"
```

The command prints a match, or the public dates and hours that differ. In compact JSON the reference has SHA-256 `b9dcfcfd3365e320ac5580bdd91b3f08ae0c96ffb347c54788149f47807d7234`. Use it only after Jai authorises preparation of that block.

[Reference](a4e_calendar.py) · [16 tests](test_a4e_calendar.py). Any single added or missing day is named, and so are the withdrawn January plan, a missing second window and the older Muhurat hours.

## Sources

| Source | SHA-256 starts |
|---|---|
| [CMTR59722](https://nsearchives.nseindia.com/content/circulars/CMTR59722.pdf), 2024 holidays | `7157229b` |
| [CMTR65587](https://nsearchives.nseindia.com/content/circulars/CMTR65587.pdf), 2025 holidays | `1e0f8561` |
| [MSD59999](https://nsearchives.nseindia.com/content/circulars/MSD59999.pdf), withdrawn plan | `614b965d` |
| [MSD60340](https://nsearchives.nseindia.com/content/circulars/MSD60340.pdf), 20 January 2024 | `6d165b8d` |
| [CMTR60338](https://nsearchives.nseindia.com/content/circulars/CMTR60338.zip), 22 January 2024 | `c70a96e3` |
| [MSD60677](https://nsearchives.nseindia.com/content/circulars/MSD60677.pdf), 2 March 2024 | `04b67f39` |
| [MSD61893](https://nsearchives.nseindia.com/content/circulars/MSD61893.pdf), 18 May 2024 | `2483f60d` |
| [CMTR61518](https://nsearchives.nseindia.com/content/circulars/CMTR61518.pdf), 20 May 2024 | `8f44e5da` |
| [CMTR64628](https://nsearchives.nseindia.com/content/circulars/CMTR64628.pdf), Muhurat 2024 | `dd1b8bc3` |
| [CMTR64960](https://nsearchives.nseindia.com/content/circulars/CMTR64960.pdf), 20 November 2024 | `342b404b` |
| [CMTR65729](https://nsearchives.nseindia.com/content/circulars/CMTR65729.pdf), 1 February 2025 | `84d12e29` |
| [CMTR61813](https://nsearchives.nseindia.com/content/circulars/CMTR61813.zip) and [CMTR67774](https://nsearchives.nseindia.com/content/circulars/CMTR67774.zip), consolidated rules for 2024 and 2025: hours 09:15–15:30 and amended holidays | `d58c836c`, `c75d6812` |
| SEBI bulletins, trading-day column only: [April 2024](https://www.sebi.gov.in/sebi_data/commondocs/apr-2024/Annexure%20Tables-April%202024_p.pdf), [September 2025](https://www.sebi.gov.in/sebi_data/commondocs/sep-2025/September%2025%20Bulletin%20Annexure%20Tables_p.pdf) | `438bbb43`, `0460b020` |

I also screened the titles of all 10,855 NSE circulars from December 2023 to September 2025.

## Remaining uncertainty

- No NSE circular title mentions an equity halt, outage or extension in this window. A short interruption announced elsewhere cannot be ruled out.
- That the split sessions ran exactly as planned rests on the advance notices. I found no later correction, and SEBI counts March 2024 as 19 days, which includes 2 March.
- Whether the supplied data contains these sessions is unknown to me and must stay that way until release.
