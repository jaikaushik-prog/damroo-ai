"""Statistical diagnostics. S3B owns presentation and submission reporting."""
from .contrasts import compare, gap
from .inference import BLOCK, DRAWS, SEED, starts, unavailable
from .schema import (CLOCKS, GRID, KEYS, MATCHED, PAIRS, POLICIES, REFERENCE,
                     count, decode, number, require)

# Changing one coordinate at a time preserves all other conditions.
STRESSES = (("coverage", 0, 60, 58), ("clock", 1, "09:20", "09:25"),
            ("fees", 2, 20, 40), ("slippage_5", 3, 0, 5), ("slippage_10", 3, 0, 10))


def matched(doc, audit):
    out = {}
    for clock in CLOCKS:
        row = audit["matched"][clock]
        n, missing = row["complete"], row["missing"]
        require(count(n) and count(missing) and n+missing == audit["gates"]["ADMIT"])
        means = {arm: dict(zip(doc["matched_columns_bp"], values, strict=True))
                 for arm, values in row["means_bp"].items()}
        require(set(means) == {"WG", "W0", "B", "M"})
        require(all(number(v) if n else v is None for vals in means.values() for v in vals.values()))
        out[clock] = dict(complete=n, missing=missing)
        if not n:
            out[clock].update(unavailable("no_complete_endpoints"))
            continue
        out[clock].update(status="descriptive", differences_bp={
            a+"-"+b: {k: gap(means[a][k], means[b][k]) for k in MATCHED} for a, b in PAIRS})
    return out


def support(doc, q):
    audit = doc["audit"]
    d = audit["coverage"][str(q)]
    possible = audit["scheduled"] - audit["rejected_boundary"]
    keys = ("panels", "in_bounds", "wg_slots", "added", "changed_sets", "reordered_only")
    require(all(count(d[k]) for k in keys))
    require(d["in_bounds"] <= possible and d["in_bounds"] <= d["panels"] <= audit["scheduled"])
    require(d["panels"]-d["in_bounds"] <= audit["rejected_boundary"])
    require(d["added"] <= d["wg_slots"] <= 10*d["in_bounds"])
    require(d["changed_sets"]+d["reordered_only"] <= d["in_bounds"])
    gates = d["gates"]
    require(set(gates) == {"ADMIT", "DISCRETIONARY_BLOCK", "INSUFFICIENT_HISTORY",
                           "MISSING_CURRENT_MARKET"})
    require(all(count(v) for v in gates.values()) and sum(gates.values()) == d["in_bounds"])
    return {k: d[k] for k in keys} | dict(
        gates=gates, in_bounds_signals=possible, panel_rate=d["in_bounds"]/possible if possible else None,
        matched=matched(doc, d))


def robustness(rows):
    """Count sign failures without treating unavailable contrasts as losses."""
    result = {}
    for outcome in ("left_profitable", "right_profitable", "positive_lift", "profitable_improvement"):
        values = {key: row[outcome] for key, row in rows.items()}
        positive = sum(v is True for v in values.values())
        missing = sum(v is None for v in values.values())
        failed = len(rows)-positive-missing
        changes = {}
        for label, position, old, new in STRESSES:
            pairs = []
            for key, original in values.items():
                if key[position] == old:
                    changed = key[:position]+(new,)+key[position+1:]
                    pairs.append((original, values[changed]))
            valid = [(a, b) for a, b in pairs if None not in (a, b)]
            changes[label] = dict(possible=len(pairs), paired=len(valid),
                                  lost=sum(a and not b for a, b in valid),
                                  gained=sum(not a and b for a, b in valid))
        result[outcome] = dict(primary=values[(60, *REFERENCE)], positive=positive,
                               failed=failed, missing=missing, transitions=changes,
                               all_settings=False if failed else None if missing else True)
    return result


def _analyze(doc, *, authorization=None):
    cells, splits, calendar = decode(doc, authorization=authorization)
    draws = starts(len(doc["calendar"]))
    rows, checks = [], {}
    for a, b in PAIRS:
        pair = a+"-"+b
        group = {}
        for key in GRID:
            split = splits[key, b] if a == "WG" else None
            group[key] = compare(doc, cells[key][a], cells[key][b], draws, split)
            rows.append(dict(zip(KEYS, key)) | {"pair": pair} | group[key])
        checks[pair] = robustness(group)
    strict, relaxed = (cells[q, *REFERENCE]["WG"] for q in POLICIES)
    coverage = {str(q): support(doc, q) for q in POLICIES}
    coverage["WG_60_minus_58"] = compare(doc, strict, relaxed, draws)
    return dict(schema="fortitude.r5b.diagnostics.v1", source=doc["provenance"]["source"], block=doc["block"],
                sessions=len(doc["calendar"]), scheduled=doc["audit"]["scheduled"],
                rejected_boundary=doc["audit"]["rejected_boundary"], calendar_audit=calendar,
                bootstrap=dict(seed=SEED, draws=DRAWS, block_sessions=BLOCK),
                coverage=coverage, comparisons=rows, robustness=checks,
                unsupported=dict(
                    adjusted_alpha=unavailable("no_daily_market_control"),
                    statistical_superiority=unavailable("no_adjusted_intercept"),
                    matched_intervals=unavailable("no_dated_matched_differences"),
                    equal_exposure=unavailable("no_daily_exposures"),
                    membership_overlap=unavailable("no_security_membership")))


def analyze(aggregate):
    """Return JSON-ready diagnostics for one synthetic C4C aggregate or raise ValueError."""
    try:
        return _analyze(aggregate)
    except (TypeError, KeyError, IndexError, ArithmeticError, AttributeError) as exc:
        raise ValueError("invalid C4C aggregate") from exc
