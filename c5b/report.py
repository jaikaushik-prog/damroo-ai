"""Offline owner report. All displayed outcomes come from the shareable projection."""
from html import escape

CSS = """
*{box-sizing:border-box} body{margin:0;background:#f3f5f3;color:#162e37;font:16px/1.55 'Segoe UI',Arial,sans-serif}
main{max-width:1180px;margin:auto;padding:36px 4% 64px} h1,h2,h3,p{margin:0 0 .75em}
h1{font-size:clamp(30px,4vw,48px);font-weight:600;letter-spacing:-1.4px;line-height:1.12}
h2{font-size:25px;letter-spacing:-.5px}h3{font-size:18px;margin-top:1.5em}
header{background:#113641;color:white;border-top:5px solid #25b697;padding:30px}
header p{color:#d5e6e7} header b{font-size:12px;text-transform:uppercase;letter-spacing:2px;color:#8de3cc;display:block;margin-bottom:17px}
section{margin-top:20px;padding:26px;background:white;border:1px solid #dbe4e3}
p{max-width:94ch} small,footer{color:#425d67;font-size:14px;display:block;margin-top:12px}
.warn{border-left:4px solid #bf762b;background:#fff6e7;color:#643609;padding:13px 18px;margin:14px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:18px;margin:25px 0 4px}
.grid strong{display:block;color:#fff;font-size:30px;line-height:1.25;font-variant-numeric:tabular-nums}
.grid span{color:#c4d9da;display:block;font-size:14px;border-top:1px solid #557079;padding-top:10px}
.scroll{overflow:auto;margin:12px 0 18px}table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}
th,td{white-space:nowrap;text-align:right;padding:8px;border-bottom:1px solid #dee6e6}
th{font-size:13px;color:#3b545e;background:#edf2f3}th:first-child,td:first-child{text-align:left;font-weight:600}
tr:nth-child(even){background:#f6f9f9}tr:hover{background:#edf7f4}
.pos{color:#006451}.neg{color:#a03022}details{margin:12px 0;border-top:1px solid #d5deda;padding-top:10px}
summary{cursor:pointer;font-weight:600;color:#125766;padding:6px 0}
.plot{display:grid;grid-template-columns:45px 1fr 88px;align-items:center;gap:6px 12px;font-variant-numeric:tabular-nums}
.track{background:linear-gradient(to right,#f3f5f6 49.85%,#82959d 49.85% 50.15%,#f3f5f6 50.15%);padding:5px 0}
.bar{display:block;height:15px;background:#0c8273}.down{background:#c15a43}.plot b:last-child{text-align:right}
@media(max-width:680px){main{padding:14px 10px}header,section{padding:18px 14px}body{font-size:15px}.grid{grid-template-columns:1fr 1fr}}
@media print{body{background:white}main{max-width:none;padding:0}header,section{break-inside:auto}section{border:0;padding:12px 0}
header,header b,header p,.grid span,.grid strong{color:#162e37;background:white}.scroll{overflow:visible}
tr,h2,h3{break-inside:avoid}h2,h3{break-after:avoid}td,th{font-size:9px;padding:3px}.plot{display:none}}
"""


def fmt(x, digits=2):
    return "—" if x is None else f"{x:.{digits}f}"


def pct(x):
    return "—" if x is None else f"{100*x:.2f}%"


def interval(x):
    return "—" if x is None else f"[{x[0]:.3f}, {x[1]:.3f}]"


def table(headers, rows):
    def row(tag, cells):
        return "<tr>"+"".join(f"<{tag}>{escape(str(c))}</{tag}>" for c in cells)+"</tr>"
    return ('<div class="scroll"><table><thead>'+row("th", headers.split("|"))+
            "</thead><tbody>"+"".join(row("td", r) for r in rows)+"</tbody></table></div>")


def plot(rows):
    values = [b["net_return"] for b in rows]
    scale = max(abs(n or 0) for n in values) or 1
    cells = []
    for b, x in zip(rows, values):
        width = 50*abs(x or 0)/scale
        loss = (x or 0) < 0
        left = 50-width if loss else 50
        cells.append(f'<div class="plot"><b>{escape(b["arm"])}</b><div class="track">'
                     f'<i class="bar {"down" if loss else ""}" style="margin-left:{left}%;width:{width}%"></i>'
                     f'</div><b class="{"neg" if loss else "pos"}">{pct(x)}</b></div>')
    return "".join(cells)


def performance(rows):
    return table("Arm|End NAV|Net|CAGR|Volatility|Sharpe|Max DD|Exposure|Halt|Stale days",
                 [(b["arm"], fmt(b["end_nav"], 3), pct(b["net_return"]), pct(b["cagr"]),
                   pct(b["volatility"]), fmt(b["sharpe"], 3), pct(b["max_drawdown"]),
                   pct(b["mean_exposure"]), b["halt"] or "—", b["stale_days"]) for b in rows])


def activity(rows):
    return table("Arm|Gross|Fees|Slip|Turnover|Cohorts|Sales|Win rate|Breaches|Stops|Up months|≥1% months",
                 [(b["arm"], fmt(b["gross"], 3), fmt(b["fees"], 3), fmt(b["slippage"], 3),
                   fmt(b["turnover"])+"×", b["invested_cohorts"], b["sells"], pct(b["sell_win_rate"]),
                   b["loss_breaches"], b["stop"], f'{b["positive_months"]}/{b["measured_months"]}',
                   f'{b["target_months"]}/{b["measured_months"]}') for b in rows])


def monthly(months, rows):
    return table("Month|"+"|".join(b["arm"]+" %"+"|"+b["arm"]+" P&L" for b in rows),
                 [[month]+[v for b in rows for v in
                           (pct(b["monthly_return"][i]), fmt(b["monthly_pnl"][i], 3))]
                  for i, month in enumerate(months)])


def execution(rows):
    return table("Arm|Orders|Buys|Exact rolls|Trims|Over limit|No bar|Unfunded|No slot|Forced cancels|Exit delays",
                 [[b["arm"], b["orders"], b["buys"], b["exact_roll"], b["trim"], b["over_limit"],
                   b["missing_entry"], b["unfunded"], b["no_slot"], b["forced_cancel"],
                   b["blocked_exit_days"]] for b in rows])


def differences(pairs):
    rows = []
    for c in pairs:
        d = c["delta"]
        rows.append([c["pair"], fmt(c["lift_pp"], 3), fmt(d["fees"], 3), fmt(d["slippage"], 3),
                     fmt(d["turnover"]), pct(d["max_drawdown"]), pct(d["volatility"]),
                     fmt(c["exposure_gap_pp"], 3), d["buys"], d["sells"], pct(d["positive_rate"]),
                     pct(d["target_rate"])])
    return table("Pair|Net pp|Fees|Slip|Turnover|Max DD|Vol.|Exp. pp|Buys|Sales|Up rate|Hit rate", rows)


def render(doc):
    def key(item):
        return tuple(item[k] for k in ("minimum", "execution", "fee_bp", "slippage_bp"))

    def reference(item):
        return key(item)[1:] == ("09:20", 20, 0)

    books = doc["books"]
    groups = {}
    for b in books:
        groups.setdefault(key(b), []).append(b)
    contrasts = [c for c in doc["comparisons"] if reference(c)]
    primary = next(c for c in contrasts if c["pair"] == "WG-W0" and c["minimum"] == 60)
    checks = doc["robustness"]["WG-W0"]
    lift, profit = checks["positive_lift"], checks["left_profitable"]
    n = len(groups)
    halted = sum(b["halt"] is not None for b in books)
    stale = sum(bool(b["stale_days"]) for b in books)
    unresolved = sum(bool(b["unresolved"]) for b in books)
    parts = ['<!doctype html><html lang="en"><head><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width,initial-scale=1">',
             """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">""",
             '<title>Fortitude | 2022–23 validation</title><style>', CSS, '</style></head><body><main>',
             '<header><b>Fortitude &nbsp; / &nbsp; Validation &nbsp; / &nbsp; Owner review</b>',
             '<h1>2022–23 portfolio results</h1>',
             '<p>Frozen R5A comparison · 60/60 coverage · 09:20 IST · 20 bp each side · zero added slippage</p>',
             '<div class="grid">']
    for title, value in (("WG net return", fmt(primary["left_pct"], 3)+"%"),
                         ("W0 net return", fmt(primary["right_pct"], 3)+"%"),
                         ("WG minus W0", fmt(primary["lift_pp"], 3)+" pp"),
                         ("Settings with WG profit", f'{profit["positive"]} / {n}')):
        parts.append(f'<span>{title}<strong>{value}</strong></span>')
    parts += ['</div></header><section><h2>01 &nbsp; What the comparison shows</h2>',
              f'<p>WG beat W0 after costs in {lift["positive"]} of {n} paired settings. '
              f'WG lost money in {sum(b["arm"] == "WG" and (b["net_return"] or 0) < 0 for b in books)} settings. '
              'These settings use the same history and are dependent.</p>',
              plot(groups[(60, "09:20", 20, 0)]),
              '<small>Primary cumulative net returns. The centre line marks zero.</small>',
              f'<div class="warn"><strong>Provisional.</strong> {halted} of {len(books)} books triggered '
              f'the permanent 8% halt. {stale} had a missing closing valuation. '
              f'{unresolved} ended with unresolved holdings. Cash months remain in the results.</div>',
              '<p>W0 uses equal weights. WG doubles the F1 and F2 votes. B ranks by F1 alone. '
              'M uses raw momentum and MG adds the simple market gate. Every book starts at 100 cash, '
              'uses ATR sizing and can hold up to ten names.</p></section>',
              '<section><h2>02 &nbsp; Coverage and decisions</h2>',
              f'<p>{doc["sessions"]} live sessions included {doc["calendar_counts"]["target_unobserved_count"]} '
              f'with no records. Of {doc["scheduled"]} scheduled signals, {doc["rejected_boundary"]} '
              f'crossed the boundary. Of {doc["in_bounds"]} in-bounds decisions, the short Muhurat '
              f'session on 12 November 2023 allowed no new risk. This left at most '
              f'{doc["max_opening_opportunities"]} opportunities before coverage and gate checks.</p>']
    rows = []
    for q, c in doc["coverage"].items():
        g = c["gates"]
        rows.append([q+"/60", f'{c["in_bounds"]}/{c["in_bounds_signals"]}', pct(c["panel_rate"]),
                     g["ADMIT"], g["DISCRETIONARY_BLOCK"], g["MISSING_CURRENT_MARKET"],
                     g["INSUFFICIENT_HISTORY"], c["changed_sets"], c["reordered_only"], f'{c["added"]}/{c["wg_slots"]}'])
    parts += [table("Rule|Eligible|Rate|Admit|Veto|Missing market|Short history|Sets changed|Reorders|WG additions", rows),
              '<small>Admissions count panels before portfolio risk rules. Only M may bypass a veto '
              'or insufficient rule history. Missing current market evidence blocks all new risk.</small></section>']

    parts += ['<section><h2>03 &nbsp; Portfolio outcomes</h2>',
              '<p>Both coverage rules at 09:20 IST with 20 bp fees and zero additional slippage. '
              'The 60/60 rule is primary. The 58/60 rule is the predeclared sensitivity.</p>']
    for q in (60, 58):
        rows = groups[(q, "09:20", 20, 0)]
        parts += [f'<h3>{q}/60 coverage</h3>', performance(rows), activity(rows)]
    parts += ['<small>Gross P&amp;L, fees and slippage use units of starting NAV 100. '
              'Turnover divides total buy and sell notional by 100. Exposure averages measured closes. '
              'Win rate uses sales including trims. Breaches count sales exceeding the risk budget. '
              'Monthly rates include cash periods. The last two columns use measured months.</small>',
              '<small>Volatility and zero-rate Sharpe annualize adjacent confirmed simple returns '
              'using 252 sessions. Missing marks break adjacent pairs. CAGR uses calendar time. '
              'Max DD measures the worst confirmed drawdown. An em dash indicates a missing metric '
              'or no halt.</small></section>',
              '<section><h2>04 &nbsp; How uncertain is the difference?</h2>']
    ci = primary["daily"]["hac"]["20"]["ci95_bp"]
    if ci and ci[0] <= 0 <= ci[1]:
        parts.append('<p>The primary 95% interval includes zero. These paired daily returns '
                     'are compatible with a disadvantage or an advantage for WG.</p>')
    rows = []
    pairs = [(f'{c["minimum"]}/60', c["pair"], c) for c in contrasts]
    for policy, pair, c in [*pairs, ("60 vs 58", "WG", doc["coverage_contrast"])]:
        d = c["daily"]
        rows.append([policy, pair, fmt(c["lift_pp"], 3), f'{d["usable"]}/{d["possible"]}',
                     d["nonzero"], fmt(d["mean_bp"], 3), interval(d["hac"]["20"]["ci95_bp"]),
                     interval(d["bootstrap"]["ci95_bp"])])
    parts += [table("Rule|Pair|Net Δ pp|Days|Nonzero|Mean bp|HAC 95% bp|Bootstrap 95% bp", rows),
              '<small>Net differences use percentage points over the full period. Intervals describe '
              'mean daily spreads in basis points at the reference clock and costs. HAC allows for '
              'serial dependence over 20 sessions. The moving-block bootstrap uses 2,000 draws, '
              '20-session blocks and seed 17. Cash and missing slots preserve calendar spacing. '
              'The JSON also contains 5- and 40-lag checks. Other settings lack daily paths.</small>']
    halt, month = primary["halt"], primary["monthly"]
    if halt["status"] == "available":
        parts.append(f'<h3>Timing of the primary difference</h3><p>At the first halt on '
                     f'{escape(halt["trigger"])} the WG minus W0 spread stood at '
                     f'{fmt(halt["through_pp"], 3)} pp. Its subsequent change was '
                     f'{fmt(halt["after_pp"], 3)} pp through the end of validation.</p>')
    if month["status"] == "available":
        parts.append(f'<p>The largest absolute monthly contribution was '
                     f'{fmt(month["signed_pp"], 3)} pp in {escape(month["month"])}. '
                     f'Subtracting that contribution leaves {fmt(month["remaining_pp"], 3)} pp '
                     'of the observed difference. This is an accounting breakdown.</p>')
    rows = []
    for q, c in doc["coverage"].items():
        for clock, m in c["matched"].items():
            rows.append([q+"/60", clock, m["complete"], m["missing"],
                         *(fmt(m["differences_bp"][p]["net_20"], 3) for p in ("WG-W0", "WG-B", "WG-M"))])
    parts += ['<h3>Separate selection diagnostic</h3>',
              table("Rule|IST|Complete|Missing|WG−W0 bp|WG−B bp|WG−M bp", rows),
              '<small>Mean hypothetical differences per ten slots on common, complete, admitted dates '
              'at 20 bp per side. This comparison excludes portfolio sizing, stops and halts. '
              'Only the continuous books above describe simulated portfolio performance.</small></section>',
              '<section><h2>05 &nbsp; All frozen settings</h2>']
    fees = profit["transitions"]["fees"]
    parts += [f'<p>Raising fees from 20 to 40 bp removed WG profitability in {fees["lost"]} of '
              f'{fees["paired"]} matched settings and gained it in {fees["gained"]}.</p>',
              '<p>Cumulative net returns by coverage, execution time and per-side fees and slippage. '
              'Every setting starts from cash independently.</p>']
    spreads = {key(c): c["lift_pp"] for c in doc["comparisons"] if c["pair"] == "WG-W0"}
    arms = [b["arm"] for b in next(iter(groups.values()))]
    rows = [[f"{q}/60", t, f, s, *(pct(b["net_return"]) for b in group),
             fmt(spreads[q, t, f, s], 3)] for (q, t, f, s), group in groups.items()]
    parts += [table("Rule|IST|Fee bp|Slip bp|"+"|".join(arms)+"|WG−W0 pp", rows), '</section>',
              '<section><h2>06 &nbsp; Monthly results and book details</h2>',
              '<p>Expand a setting to see all five books. Monthly P&amp;L is in NAV units. '
              'The CSV tables retain the exported precision. Differences subtract the right arm from '
              'the left. Percentage columns in difference tables show percentage-point changes. '
              'A positive change in drawdown indicates a smaller loss. Exit delays count blocked exit days.</p>']
    for (q, t, f, s), group in groups.items():
        opened = " open" if (q, t, f, s) == (60, "09:20", 20, 0) else ""
        parts += [f'<details{opened}><summary>{q}/60 · {t} IST · {f} bp fee · {s} bp slippage</summary>',
                  performance(group), activity(group), execution(group),
                  differences([c for c in doc["comparisons"] if key(c) == (q, t, f, s)]),
                  monthly(doc["months"], group), '</details>']
    parts += ['</section><section><h2>07 &nbsp; Limits of the evidence</h2><ul>',
              *['<li>'+escape(s)+'</li>' for s in doc["limitations"]], '</ul></section>',
              '<footer>FORTITUDE · C5B · Validation only · C4C and R5D · For owner review</footer>',
              '</main></body></html>']
    return "".join(parts)
