"""Fixed development disclosure checks. Only aggregate comparison counts leave this module."""
from collections import Counter
from datetime import date
from math import isclose

from .custody import development, require
from .observe import FIRST, FULL, decode

# Public issuer disclosures, not local tape. TCS letter of offer, section 16.2
# (NSE table, close and shares). Aarti placement document pp. 71ff (NSE table,
# intraday extrema, shares and turnover in millions of INR, plus June closing level).
SOURCES = {
    "TCS letter of offer, section 16.2": "https://www.tcs.com/content/dam/tcs/pdf/discover-tcs/investor-relations/corporate-actions/2020-21/SE-int-TCS-letter-of-offer.pdf#page=25",
    "Aarti placement document, market information": "https://nsearchives.nseindia.com/content/equities/PD_AARTIIND_010721.pdf#page=71",
}
# symbol, ex-date, kind, public NSE notice (for the underlying event only)
EVENTS = [
    ("TCS", "2018-05-31", "bonus_2", 37820),
    ("AARTIIND", "2021-06-22", "bonus_2", 48408),
    ("IRCTC", "2021-10-28", "split_5", 49906),
    ("COALINDIA", "2021-12-06", "dividend", 50470),
]
# Dates are reference probes. They are never used to choose or adjust any history.
PROBES = {
    "TCS": {
        "2018-04-02": ("close", 2909.65, 831494, None, "pre"),
        "2018-05-24": ("close", 3603.70, 1481158, None, "pre"),
        "2018-06-05": ("close", 1721.60, 2449568, None, "post"),
        "2018-10-01": ("close", 2255.55, 3772208, None, "post"),
    },
    "AARTIIND": {
        "2020-04-01": ("low", 768.05, 453572, 362.40, "pre"),
        "2021-03-24": ("high", 1399.40, 3097098, 4193.61, "pre"),
        "2021-06-23": ("close", 864.40, None, None, "post"),
    },
}


def synthetic_conversion(price, shares, factor, *, price_converted=False, volume_converted=False):
    """Fixture-only identity. Never applied to historical observations."""
    if factor <= 0 or price_converted or volume_converted:
        raise ValueError("Mixed or already adjusted units")
    return price / factor, shares * factor


def matches(value, reference, tolerance):
    return abs(value - reference) <= tolerance * reference


def compare(tally, bars, probe):
    kind, ref, shares, millions, phase = probe
    tally["probes"] += 1
    if len(bars) != 75 or any(x is None for x in bars.values()):
        tally["incomplete_grid"] += 1
        return
    tally["complete"] += 1
    traded = [x for x in bars.values() if x[-1] > 0]
    if traded and (kind != "close" or bars[74][-1] > 0):
        price = {"high": max(x[0] for x in traded), "low": min(x[1] for x in traded),
                 "close": bars[74][2]}[kind]
        tally["price_tested"] += 1
        tally["price_raw_scale"] += matches(price, ref, 0.02)
        if phase == "pre":
            tally["price_half_scale"] += matches(price * 2, ref, 0.02)
    if shares:
        volume = sum(x[-1] for x in bars.values())
        tally["volume_tested"] += 1
        tally["volume_exact"] += volume == shares
        tally["volume_raw_scale"] += matches(volume, shares, 0.05)
        if phase == "pre":
            tally["volume_double_scale"] += matches(volume, shares * 2, 0.05)
    if millions:
        value = sum(x[2] * x[-1] for x in bars.values())
        tally["value_tested"] += 1
        tally["value_raw_scale"] += matches(value, millions * 1e6, 0.05)
        tally["value_half_scale"] += matches(value * 2, millions * 1e6, 0.05)


def evidence(jobs, panel, regular):
    checks = {"pre": Counter(), "post": Counter()}
    sources = SOURCES.copy()
    events = Counter()
    for symbol, ex, kind, circular in EVENTS:
        sources[f"{ex} {kind}"] = f"https://archives.nseindia.com/content/circulars/FAOP{circular}.pdf"
        d = date.fromisoformat(ex)
        prior = max(day for day in regular if day < d)
        events["announced_controls"] += 1
        if d in regular and all(symbol in panel.get(day, {}) for day in (prior, d)):
            events["both_dates_present"] += 1
            if all(panel[day][symbol].slots("valid") == FULL for day in (prior, d)):
                events["both_grids_valid"] += 1
    by_name = {job[0].stem: job for job in jobs}
    for symbol, probes in PROBES.items():
        wanted = {date.fromisoformat(k): v for k, v in probes.items()}
        selected = {d: {} for d in wanted}
        if symbol in by_name:
            for stamp, payload in development(by_name[symbol]):
                day = stamp.date()
                if day not in selected or day not in regular:
                    continue
                slot = stamp.hour * 12 + stamp.minute // 5 - FIRST
                if stamp.minute % 5 or stamp.second or not 0 <= slot < 75:
                    continue
                bars = selected[day]
                try:
                    valid = decode(payload)
                    _, hi, lo, close, vol = map(float, payload.split(b","))
                    bars[slot] = (hi, lo, close, vol) if valid and slot not in bars else None
                except (ValueError, OverflowError):
                    bars[slot] = None
        for day, probe in wanted.items():
            compare(checks[probe[-1]], selected[day], probe)
    return {
        "sources": sources, "action_presence": events, "public_probe_counts": checks,
        "price_screen": "2% relative band. Last five-minute close vs disclosed close, or traded high/low vs disclosed extremum.",
        "volume_value_screen": "5% relative band. Sum of grid volumes and sum of close times volume on complete valid grids only.",
        "basis": "Pre/post refer to the respective 2018 and 2021 1-for-1 bonuses. Scale tests are separate, never applied as corrections.",
        "vendor_price_method": None, "vendor_volume_method": None, "panel_action_count": None,
        "inr_ranking_permitted": False, "verified_turnover_days": None,
        "limitation": "No panel-wide daily traded values, adjustment lineage or dated series master. Auctions, closing methodology, distributions and subsequent unit changes may differ.",
    }
