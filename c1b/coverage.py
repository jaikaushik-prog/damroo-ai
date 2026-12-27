"""Boolean input support only. No prices, returns, scoring, ranking or event detection."""
from collections import Counter, defaultdict, deque
from dataclasses import dataclass, field
from statistics import median

from .observe import EMPTY, FULL, NORMAL
from .custody import require

ALIGNED = sum(1 << i for i in range(0, 67, 3))
STAGES = ("label", "history", "liquidity", "timing", "capped")
LIMIT60 = (1 << 60) - 1
LIMIT126 = (1 << 126) - 1


def intervals(positive):
    # Slot zero has a same-bar opening boundary. Every later slot also
    # requires the previous traded close. An interior hole breaks two bits.
    return positive & ((positive << 1) | 1) & FULL


def spans(bits, length):
    result = bits
    for shift in range(1, length):
        result &= bits >> shift
    return result


def endpoints(obs, expected):
    return bool(obs.positive & (expected & -expected)), bool(
        obs.positive & (1 << (expected.bit_length() - 1)))


def quality(obs):
    p = obs.slots()
    first, last = endpoints(obs, NORMAL)
    mask = intervals(p)
    six, nine = spans(mask, 6), spans(mask, 9)
    return first, last, p.bit_count(), six.bit_count(), nine.bit_count(), (nine & ALIGNED).bit_count()


def floor90(n):
    return (9 * n + 9) // 10


def membership(n, available):
    """Common mask and leave-one-out counts over all n possible removals."""
    require(0 <= available <= n and n >= 2)
    need = floor90(n - 1)
    removed_present = available - 1 >= need
    removed_absent = available >= need
    passed = available * removed_present + (n - available) * removed_absent
    return available >= floor90(n), passed, available * removed_present


def coverage_summary(counts):
    if not counts:
        return None
    return {"minimum": min(counts), "median": median(counts), "maximum": max(counts),
            "dates_ge60": sum(n >= 60 for n in counts),
            "pct_ge60": round(100 * sum(n >= 60 for n in counts) / len(counts), 2)}


def stage_summary(rows):
    return {col: coverage_summary([r[col] for r in rows]) for col in STAGES}


def longest_run(values):
    run = best = 0
    for value in values:
        run = run + 1 if value else 0
        best = max(best, run)
    return best


def history_support(days, flags):
    valid = [str(d) for d, ok in zip(days, flags) if ok]
    return {"available": len(valid), "unavailable": len(days) - len(valid),
            "first": valid[0] if valid else None, "last": valid[-1] if valid else None,
            "longest_consecutive": longest_run(flags),
            "longest_gap_after_start": longest_run(not x for x in flags[flags.index(True):]) if valid else None,
            **{f"observation_{n}": valid[n-1] if len(valid) >= n else None for n in (252, 504)}}


@dataclass
class History:
    # Histories are advanced even on missing dates, and never reach past
    # the current date. Membership is read before advance() runs.
    live: int = 0
    regular: int = 0
    paired: int = 0
    streak: int = 0
    complete: int = 0
    usable: int = 0
    windows: deque = field(default_factory=deque)
    total: int = 0
    fresh: bool = False
    closes: int = 0
    missing: int = 0

    def prior_pool(self):
        return self.fresh and self.turnover_support()

    def turnover_support(self):
        return self.regular >= 60 and self.complete.bit_count() >= 54

    def advance(self, fresh, regular, whole, good, windows):
        paired = self.fresh and fresh
        prior_history = self.live >= 126 and self.paired.bit_count() >= 110
        prior_turnover = self.turnover_support()
        self.streak = self.streak + 1 if paired and prior_history else 0
        self.closes = self.closes + 1 if fresh else 0
        self.paired = ((self.paired << 1) | int(paired)) & LIMIT126
        self.fresh = fresh
        self.live += 1
        if regular:
            self.regular += 1
            self.complete = ((self.complete << 1) | int(whole)) & LIMIT60
            self.usable = ((self.usable << 1) | int(good)) & LIMIT60
            if len(self.windows) == 60:
                self.total -= self.windows.popleft()
            self.windows.append(windows if good else 0)
            self.total += self.windows[-1]
        timing = (regular and good and self.streak >= 60 and self.regular >= 126
                  and self.usable.bit_count() >= 54)
        return prior_history, prior_turnover, timing, paired


def mask_check(n, masks, daily_ok, is_regular, acc):
    """Counterfactual all-label pool only. No use of end-of-day filters in intervals."""
    if n < 60:
        return False, False
    acc["dates_with_pool"] += 1
    common_daily, loo, aligned = membership(n, daily_ok)
    acc["daily_pass"] += common_daily
    acc["daily_loo_possible"] += n
    acc["daily_loo_pass"] += loo
    acc["daily_loo_with_stock"] += aligned
    if not is_regular:
        return common_daily, False
    acc["regular_dates_with_pool"] += 1
    acc["intervals"] += 75
    acc["loo_possible"] += 75 * n
    # Sum 75 independent bit columns. A count of 75 bits is not a day-level
    # test at the open. Each bit uses only evidence at its own interval end.
    all_good = True
    missed = [0] * 75
    for mask in masks:
        m = FULL ^ mask
        while m:
            missed[(m & -m).bit_length() - 1] += 1
            m &= m - 1
    k = min(n, 100)
    for count in missed:
        common, loo, aligned = membership(n, n - count)
        all_good &= common
        acc["common_pass"] += common
        acc["loo_pass"] += loo
        acc["loo_with_stock"] += aligned
        acc["common_but_some_loo_fail"] += common and loo < n
        acc["every_subset_size_k_passes"] += max(0, k - count) >= floor90(k)
        acc["some_subset_size_k_could_pass"] += min(k, n - count) >= floor90(k)
    acc["full_common_days"] += all_good
    return common_daily, all_good


def investigate(panel, days, regular, clocks):
    histories, gaps, rows = {}, [], []
    pending = set()
    monthly, live_monthly = defaultdict(list), defaultdict(list)
    totals, proxy = Counter(), Counter()
    checks = {n: Counter() for n in (75, 72, 70)}
    history_flags, training_flags, daily_flags, pooled = [], [], [], []
    full_support, training_months = [], {}
    for i, d in enumerate(days):
        regular_day = d in regular
        observations = panel.get(d, {})
        clock = clocks.get(d, NORMAL)
        month = str(d)[:7]
        if month not in training_months:
            prior = training_flags[-504:]
            training_months[month] = {"elapsed_live": len(prior), "supported_in_last_504": sum(prior),
                                      "supported_in_last_252": sum(prior[-252:])}
        # Only prior information determines membership, including prior absences.
        pool = {s for s, h in histories.items() if h.prior_pool()}
        for s in observations:
            histories.setdefault(s, History())
        stages = dict.fromkeys(STAGES, 0)
        tally = Counter()
        mask_list, usable_windows = [], []
        for symbol, h in histories.items():
            obs = observations.get(symbol, EMPTY)
            if obs.seen or obs.odd:
                if h.missing >= 20:
                    gaps.append((symbol, days[i-h.missing], d, h.missing))
                    pending.add(symbol)
                    histories[symbol] = h = History()
                h.missing = 0
            else:
                h.missing += 1
            first, final = endpoints(obs, clock)
            # A daily close pair only needs two final prints. Opening quality
            # is a separate constraint for intraday day eligibility.
            fresh = final
            tally["daily_prints"] += first and final
            tally["closing_prints"] += final
            whole = obs.slots("valid") == FULL
            good = False
            six = 0
            if regular_day and obs.slots("seen"):
                op, cl, count, six, nine, aligned9 = quality(obs)
                good = count >= 72 and op and cl and six > 0
                tally["seen"] += 1
                tally["open"] += op
                tally["last"] += cl
                tally["both"] += op and cl
                tally["complete_valid"] += whole
                totals["unchanged_adjacent_traded"] += obs.unchanged
                totals["traded_run_ge6"] += obs.run >= 6
                totals["max_equal_traded_run"] = max(totals["max_equal_traded_run"], obs.run)
                totals["all_observed_six"] += six
                totals["all_observed_nine"] += nine
                for threshold, c in checks.items():
                    if count >= threshold:
                        c["count_only"] += 1
                        if op and cl:
                            c["with_endpoints"] += 1
                            c["six"] += six
                            c["nine"] += nine
                            c["aligned_nine"] += aligned9
                            c["days_with_six"] += six > 0
                            c["days_with_nine"] += nine > 0
            history, liquid, timing, pair = h.advance(fresh, regular_day, whole, good, six)
            if symbol in pool:
                tally["pairs_in_pool"] += pair
                tally["fifty_in_pool"] += h.closes >= 50
                if regular_day:
                    mask_list.append(intervals(obs.slots()))
            if regular_day:
                tally["quality72"] += good
                if h.regular >= 60 and h.usable.bit_count() >= 54:
                    tally["usable54"] += 1
                    usable_windows.append(h.total)
                tally["turnover_support_prior"] += liquid
                tally["prior110_current_pair"] += history and pair
                tally["consecutive60"] += h.streak >= 60
            if obs.seen & clock:
                stages["label"] += 1
                if history and pair:
                    stages["history"] += 1
                    if liquid:
                        stages["liquidity"] += 1
                        if timing:
                            stages["timing"] += 1
                            tally["timing_pending_renewal"] += symbol in pending
        stages["capped"] = min(100, stages["timing"])
        live_monthly[month].append(stages)
        daily_ok, all_ok = mask_check(len(pool), mask_list, tally["pairs_in_pool"], regular_day, proxy)
        possible = bool(all_ok and daily_ok and tally["fifty_in_pool"] >= 60)
        training_flags.append(possible)
        daily_flags.append(daily_ok)
        history_flags.append(len(pool) >= 60)
        if regular_day:
            pooled.append(all_ok)
            full_support.append(stages["timing"] >= 60)
            monthly[month].append(stages)
            for name in ("seen", "open", "last", "both", "complete_valid"):
                totals[name] += tally[name]
        rows.append({
            "date": str(d), "regular": regular_day, "daily_endpoints": tally["daily_prints"],
            "daily_closes": tally["closing_prints"],
            "pool_size_prior": len(pool), "daily_pairs_in_pool": tally["pairs_in_pool"],
            "all_intervals_90": all_ok if regular_day and len(pool) >= 60 else None,
            "input_support": possible,
            "sequential_upper": list(stages.values()) if regular_day else None,
            "daily_stages": list(stages.values())[:3],
            "timing_if_unresolved_resumptions_excluded": stages["timing"] - tally["timing_pending_renewal"]
            if regular_day else None,
            "support_only": [tally[k] for k in ("quality72", "prior110_current_pair", "consecutive60",
                                                 "turnover_support_prior", "usable54")] if regular_day else None,
            "windows_last60": [min(usable_windows), median(usable_windows), max(usable_windows)]
            if usable_windows else None,
        })
    # Open spells at the development cutoff have no known resumption.
    open_runs = [(s, days[-h.missing], None, h.missing)
                 for s, h in histories.items() if h.missing >= 20]
    regular_dates = sorted(regular)
    by_month = {k: {"dates": len(v), **stage_summary(v), "verified": None} for k, v in monthly.items()}
    for n, c in checks.items():
        c["pct_of_observed_with_endpoints"] = (round(100 * c["with_endpoints"] / totals["seen"], 3)
                                               if totals["seen"] else None)
    gap_review = {
        "closed_runs_ge20": len(gaps), "labels_resuming": len({g[0] for g in gaps}),
        "missing_live_steps": sum(g[3] for g in gaps), "maximum_closed": max((g[3] for g in gaps), default=0),
        "restarts_by_year": Counter(str(g[2].year) for g in gaps),
        "unresolved_open_runs_ge20": len(open_runs), "resumptions_with_renewed_evidence": 0,
    }
    prior_counts = [v["supported_in_last_504"] for v in training_months.values()]
    summary = {
        "regular_quality": dict(totals), "positive_thresholds": {str(n): dict(c) for n, c in checks.items()},
        "gap_review_live": gap_review,
        "sequential": {"verified": None, "upper_all_regular": stage_summary(
            [x for v in monthly.values() for x in v]), "monthly": by_month,
            "first_60_timing_and_gaps": history_support(regular_dates, full_support),
            "without_unresolved_resumptions": coverage_summary([
                r["timing_if_unresolved_resumptions_excluded"] for r in rows if r["regular"]]),
            "monthly_live_steps": {k: {"dates": len(v), **stage_summary(v), "verified": None}
                                   for k, v in live_monthly.items()},
            "daily_stages_order": list(STAGES)[:3],
            "monthly_note": "monthly uses comparable-clock steps including scheduled missing dates. monthly_live_steps also counts exceptional dates with no intraday opportunity.",
            "stage_order": list(STAGES),
            "support_only_order": ["eligible72", "prior110_and_pair", "consecutive60_inputs",
                                   "prior_turnover_grid54", "window_days54"],
            "windows_last60": "min, median, max of actual six-span counts out of 4200 across labels with 54 qualifying days",
            "rows": rows},
        "pool_experiment": {
            "status": "Provisional all-label mask only. Formal top-100 membership unavailable.",
            "counts": dict(proxy), "pool_ge60": history_support(days, history_flags),
            "daily_90": history_support(days, daily_flags), "regular_75_of_75": history_support(regular_dates, pooled),
            "training_input_opportunity": history_support(days, training_flags),
            "prior_month_starts_ge252_in_last504": sum(n >= 252 for n in prior_counts),
            "prior_month_starts_with504": sum(n == 504 for n in prior_counts),
            "monthly_trailing": training_months,
        },
    }
    return summary, gaps + open_runs
