"""Descriptive R5A contrasts. No path restarts, reweighting or synthetic fills."""
from .inference import BLOCK, paired, unavailable
from .schema import agree, number, require


def gap(x, y):
    # On a base of 100, a NAV unit is one percentage point of initial capital.
    return None if None in (x, y) else round(x-y, 9)


def net(book):
    return None if book["net_return"] is None else gap(book["end_nav"], 100)


def concentration(months, left, right, lead):
    changes = [gap(x, y) for x, y in zip(left, right, strict=True)]
    counts = dict(measured=len(changes)-changes.count(None), scheduled=len(changes))
    if lead is None:
        return counts | unavailable("unresolved_terminal")
    if None in changes:
        return counts | unavailable("missing_month_end")
    # Keep the sign of the contribution. In a tie the first calendar month wins.
    biggest = max(changes, key=abs)
    residual = gap(lead, biggest)
    return counts | dict(status="available", month=months[changes.index(biggest)],
                         signed_pp=biggest, tied=sum(abs(x) == abs(biggest) for x in changes),
                         remaining_pp=residual, lead_erased=lead > 0 and residual <= 0)


def timing(days, left, right, lead, published):
    x, y = left["halt"], right["halt"]
    trigger = min((d for d in (x, y) if d), default=None)
    first = ("neither" if trigger is None else "tied" if x == y
             else "left" if trigger == x else "right")
    tail = None if not trigger else len(days)-1-days.index(trigger)
    meta = dict(trigger=trigger, first=first, later_sessions=tail, through_pp=None,
                after_pp=None, lead_only_after=None)
    through = after = None
    if published is not None:
        who = {"left": "WG", "right": "other"}.get(first, first)
        require((trigger, who) == (published["trigger"], published["first"]))
        through, after = published["through_pp"], published["after_pp"]
        require((through is None) == (after is None))
        if through is not None:
            require(trigger and number(through) and number(after))
            agree(through+after, lead)
    if lead is None:
        require(through is None)
        return meta | unavailable("unresolved_terminal")
    if trigger is None:
        return meta | dict(status="not_applicable", reason="no_halt")
    if left["nav"] is not None:
        j = days.index(trigger)
        observed = gap(left["nav"][j], right["nav"][j])
        if published is None:
            through, after = observed, gap(lead, observed)
        else:
            agree(through, observed)
    elif published is None:
        return meta | unavailable("no_daily_paths_or_split")
    if through is None:
        return meta | unavailable("missing_trigger_mark")
    return meta | dict(status="available", through_pp=through, after_pp=after,
                       lead_only_after=through <= 0 < lead)


def compare(doc, left, right, draws, published=None):
    a, b = net(left), net(right)
    lead = gap(a, b)
    if published is not None:
        agree(lead, published["net_pp"])
        lead = published["net_pp"]
    daily = (unavailable("no_daily_paths") if left["nav"] is None
             else paired(left["nav"], right["nav"], draws))
    halt = timing(doc["calendar"], left, right, lead, published)
    month = concentration(doc["months"], left["pnl"], right["pnl"], lead)
    exposure = gap(left["mean_exposure"], right["mean_exposure"])
    invested = [x["invested_cohorts"] for x in (left, right)]
    flags = []
    if min(invested) <= 1:
        flags.append("at_most_one_investment_cohort")
    if daily.get("constant"):
        flags.append("constant_daily_difference")
    if (halt["later_sessions"] or 0) >= BLOCK:
        flags.append("full_block_after_halt")
    if halt["lead_only_after"]:
        flags.append("lead_only_after_halt")
    if month.get("lead_erased"):
        flags.append("lead_erased_by_one_month")
    if "partial_marks" in (left["status"], right["status"]):
        flags.append("partial_marks")
    result = dict(left_pct=a, right_pct=b, lift_pp=lead,
                  left_profitable=None if a is None else a > 0,
                  right_profitable=None if b is None else b > 0,
                  positive_lift=None if lead is None else lead > 0,
                  profitable_improvement=None if lead is None else a > 0 and lead > 0,
                  exposure_gap_pp=None if exposure is None else round(exposure*100, 7),
                  invested_cohorts=invested, flags=flags, daily=daily, halt=halt, monthly=month)
    if lead is None:
        return result | unavailable("unresolved_terminal")
    return result | dict(status="provisional" if "partial_marks" in flags else "descriptive")
