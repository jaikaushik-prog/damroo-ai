"""Fixed C1C schedule and P03 opportunities. Independent of observed data."""
from datetime import date

from c1b.custody import START, END, require
from c1b.observe import NORMAL
from c1b.sessions import window_mask
from c1c.diagnose import SPECIAL, calendar

DAYS, ORDINARY = calendar()
LIVE = range(len(DAYS))
REG = [i for i in LIVE if DAYS[i] in ORDINARY]
REG_SET = frozenset(REG)
SIGNALS = frozenset(i for i in LIVE if (i + 1) % 5 == 0)
CUTS = (60, 58, 54)
LAST = [(window_mask(SPECIAL[d]) if d in SPECIAL else NORMAL).bit_length() - 1
        for d in DAYS]
FIRST_BETA = REG[60] + 126
FIRST_EVENT = next(j for j, i in enumerate(REG) if i >= FIRST_BETA) + 60


def start(length):
    require(length in (126, 252))
    return REG[FIRST_EVENT + length - 1]


def check_clock():
    require(START == DAYS[0] == date(2015, 2, 2) and END == DAYS[-1] == date(2021, 12, 31))
    require(len(DAYS) == 1713 and len(REG) == 1698 and DAYS == sorted(set(DAYS)))
    require(DAYS[REG[FIRST_EVENT]] == date(2016, 2, 4))
    for k, d, n, b in [(126, date(2016, 8, 8), 1327, 267),
                       (252, date(2017, 2, 10), 1201, 242)]:
        require(DAYS[start(k)] == d and sum(i >= start(k) for i in REG) == n)
        require(sum(i >= start(k) for i in SIGNALS) == b)
