"""Aggregate accounting and concentration. No individual fills or security identifiers."""
from statistics import mean
from math import fsum

from c1b.custody import require
from fortitude.c3c.report import ENDPOINTS, CALENDAR
from r2.clock import DAYS
from .inference import avg, observed, returns, delta, mean_ci, adjusted
from .trace import ARMS, REASONS


def fmt(x,n=2):
    return "NA" if x is None else f"{x:.{n}f}"


def pct(x):
    return fmt(None if x is None else 100*x)


def ci(pair,n=2):
    return "NA" if pair is None else f"[{fmt(pair[0],n)}, {fmt(pair[1],n)}]"


def table(out,heading,header,rows,prose=""):
    out.extend(["### "+heading,""])
    if prose:
        out.extend([prose,""])
    names = header.split("|")
    out.extend(["| "+" | ".join(names)+" |","|"+"---|"*len(names)])
    for row in rows:
        require(len(row)==len(names))
        out.append("| "+" | ".join(map(str,row))+" |")
    out.append("")


def modes(data,q):
    for mode,label in (("primary","P"),("diagnostic","D")):
        for k in ARMS:
            yield label+" "+k,data[mode][q][k]


def month_pnl(book):
    before = 100
    d = {}
    for month,t in ENDPOINTS.items():
        after = book["nav"][t]
        if before is not None and after is not None:
            d[month] = after-before
        before = after
    return d


def losses(series):
    bad = sorted((x,k) for k,x in series.items() if x<0)
    total = -fsum(x for x,k in bad)
    if not total:
        return [len(series),0,"0","NA","NA","NA","NA"]
    return [len(series),len(bad),fmt(total),str(bad[0][1])[:7],fmt(bad[0][0]),
            pct(-bad[0][0]/total),pct(-fsum(x for x,k in bad[:3])/total)]


def span(book, left, right):
    start,end = (100 if left<0 else book["nav"][left]),book["nav"][right]
    if start is None or end is None:
        return None
    return end-start


def split(a,b):
    """Through first trigger, between triggers, after last. No invented boundary mark."""
    t = len(a["nav"])-1
    cuts = sorted(x["halt"] if x["halt"] is not None else t for x in (a,b))
    rows = []
    for lo,hi in zip([-1]+cuts,cuts+[t]):
        if hi==lo:
            rows.append([0,"—","—","—","—","—"])
            continue
        x,y = span(a,lo,hi),span(b,lo,hi)
        e,f = [avg(r["exposure"][lo+1:hi+1]) for r in (a,b)]
        rows.append([hi-lo,fmt(x),fmt(y),fmt(x-y if None not in (x,y) else None),pct(e),pct(f)])
    return rows


def accounting(out,data,q):
    ref = data["primary"][q]
    perf,truth,reasons,entries,loss,weights,scenarios = [],[],[],[],[],[],[]
    market = data["market"]
    for name,r in modes(data,q):
        m = r["m"]
        perf.append([name,pct(m["net_return"]),pct(m["max_drawdown"]),pct(m["mean_exposure"]),
                     pct(m["volatility"]),fmt(m["sharpe"]),fmt(m["turnover"]),
                     fmt(m["fees"]),f"{m['target_months']}/{m['measured_months']}",
                     m["daily_pairs"],m["stale_days"],m["halt"] or "—"])
        truth.append([name,fmt(r["buys"]),fmt(r["sales"]),fmt(r["gross"],4),
                      fmt(m["fees"],4),fmt(m["slippage"],4),fmt(m["end_nav"]-100,4),
                      f"{r['residual']:.1e}"])
        reasons.append([name,*[f"{m[k]} / {fmt(r['reason'][k])}" for k in REASONS],
                        m["stop_overruns"],fmt(m["stop_shortfall"],4),
                        m["loss_breaches"],r["later"],m["blocked_exit_days"]])
        entries.append([name,*[m[k] for k in ("selected","no_atr","missing_entry","over_limit",
                      "unfunded","no_slot","pending_skip","forced_cancel","stale_skip","halt_skip",
                      "ordered_cohorts","invested_cohorts","buys","rolls")]])
        month = month_pnl(r)
        buckets = {str(DAYS[int(k)]):v for k,v in r["cohorts"].items()}
        if len(month)==len(ENDPOINTS):
            require(abs(fsum(month.values())-r["nav"][-1]+100)<1e-8)
        require(abs(fsum(buckets.values())-r["nav"][-1]+100)<1e-8)
        loss.extend([[name,kind,*losses(d)] for kind,d in (("Month",month),("Cohort",buckets))])
        daily = returns(r["nav"])
        valid = [i for i in range(1,len(market)) if daily[i] is not None and market[i] is not None]
        proxy = [(1-r["exposure"][i-1])*market[i]*10000 for i in valid]
        betas = [r["beta"][i-1] for i in valid]
        weights.append([name,r["cash_days"],len(valid),pct(avg(r["exposure"][i-1] for i in valid)),
                        len(observed(betas)),fmt(avg(betas),4),fmt(fsum(proxy)),fmt(avg(proxy),3)])
    for k,a in ref.items():
        b = data["diagnostic"][q][k]
        t = a["halt"]
        if t is None:
            scenarios.append([k,"—","—","—","—","0.00","0.00","0.00"])
            continue
        scenarios.append([k,str(CALENDAR[t]),fmt(a["nav"][t]),fmt(span(a,t,-1)),fmt(span(b,t,-1)),
                          fmt(b["nav"][-1]-a["nav"][-1]),fmt(b["gross"]-a["gross"]),
                          fmt(b["m"]["fees"]-a["m"]["fees"])])
    table(out,"Portfolio outcomes","Book|Net %|DD %|Exp %|Vol %|Sharpe|Traded ×|Fee|Hit|Pairs|Gaps|Halt",perf,
          "P retains the halt. D disables only the permanent halt. DD uses confirmed closing peaks. "
          "Exp is mean confirmed invested share. Vol and Sharpe use adjacent daily observations, "
          "annualized at 252. Hit counts months ≥1% over measurable months, including cash.")
    table(out,"Change after disabling the halt","Arm|Decision|NAV then|P after|D after|D−P net|D−P gross|D−P fee",scenarios,
          "Paths match through each trigger. After columns give changes from that close to the end in NAV units.")
    table(out,"Actual-fill reconciliation","Book|Bought|Sold|Gross|Fees|Slip|Net|Max error",truth,
          "Starting NAV 100. Gross uses the actual quantities and reference closes. All these books ended flat. "
          "Net equals gross less fees and slippage. Error is the largest absolute accounting residual before display rounding.")
    table(out,"Sale counts and pooled net P&L","Book|Stops|Scheduled|Trims|Halt sales|Over n|Over NAV|Breaches|Later fills|Exit delays",reasons,
          "Each of the four sale columns gives count / NAV. Over is positive shortfall from stop to sale price. "
          "Breaches compare realized losses with pooled risk budgets. Later fills are sales after the 09:20 slot. "
          "Exit delays count affected holding-days. These columns overlap the net result.")
    table(out,"Order flow","Book|Slots|No ATR|No print|Limit|Funding|Full|Pending|Forced|Stale|Halted|Ordered|Invested|Buys|Rolls",entries,
          "Slots are names after portfolio overrides. Stale, halted, ordered and invested count cohorts. "
          "A rejected top-up may leave a renewed position. Counts cannot be summed as lost trades.")
    table(out,"Prior-close exposure and cash","Book|Cash dates|Pairs|Prior exp %|Beta n|Prior beta|Cash proxy bp|bp/day",weights,
          "Pairs require an adjacent confirmed book return and supported market. Prior beta sums position weights "
          "times rolling leave-one-out slopes through the preceding close, including zero for cash. Cash dates are flat closes. "
          "Cash proxy is the sum of prior idle weight times same-day market return. Positive means missed market appreciation, "
          "negative means avoided market loss. This is an arithmetic exposure diagnostic outside the NAV identity.")
    table(out,"Loss concentration","Book|Unit|n|Negative|Loss pool|Worst month|Worst NAV|Worst %|Top 3 %",loss,
          "Percentages divide by total absolute negative NAV changes within each view. Calendar months use month ends. "
          "Cohorts group realized net sales by the last assigned signal, including pooled carried basis. "
          "Worst month identifies the month of the worst unit, including signal month for cohorts.")
    rows = []
    for left,right in (("F","B"),("F","M"),("F","U"),("F","O3")):
        for label,row in zip(("Through first","Between","After both"),split(ref[left],ref[right])):
            rows.append([left+"−"+right,label,*row])
    table(out,"Original halt divergence","A−B|Phase|Days|ΔNAV A|ΔNAV B|Gap|Exp A %|Exp B %",rows,
          "The trigger close ends its phase. Liquidation follows. An unhalted arm runs to the last date. "
          "Dash means empty phase. An unconfirmed boundary gives NA.")


def aligned(a,b):
    va,vb = map(lambda r:returns(r["nav"]),(a,b))
    x = delta(va,vb)
    together = [None]*len(x)
    shared = [None]*len(x)
    for i,d in enumerate(x):
        if i==0 or d is None:
            continue
        wa,wb = a["exposure"][i-1],b["exposure"][i-1]
        if min(wa,wb)>0:
            together[i] = d
            shared[i] = min(wa,wb)*(va[i]/wa-vb[i]/wb)
    return x,together,shared


def regression(out,data,q):
    evidence,controls,weights = [],[],[]
    market = [10000*v if v is not None else None for v in data["market"]]
    for mode,tag in (("primary","P"),("diagnostic","D")):
        arm = data[mode][q]
        for key,c in (("B","MG"),("M","M"),("U","M"),("O3","MG")):
            a,b = arm["F"],arm[key]
            d,both,scaled = aligned(a,b)
            y = adjusted(d,market,returns(arm[c]["nav"]))
            label = tag+" F−"+key
            gap = a["nav"][-1]-b["nav"][-1]
            if not y["rank"]:
                evidence.append([label,c,y["raw_n"],fmt(y["raw"]),y["n"],fmt(y["common"]),
                                 y["active"],fmt(gap),*["NA"]*4])
            else:
                evidence.append([label,c,y["raw_n"],fmt(y["raw"],3),y["n"],fmt(y["common"],3),
                                 y["active"],fmt(gap),fmt(y["alpha"],3),ci(y["hac"],3),
                                 ci(y["blocks"],3),y["draws"]])
                controls.append([label,*[fmt(y[p],3) for p in ("m","ms","c","cs")],
                                 y["moves"],*[fmt(y[p],4) for p in ("correlation","bm","bp")],
                                 *[fmt(y["se"][l],3) for l in (5,20,40)]])
            weights.append([label,len(observed(both)),fmt(avg(both),3),ci(mean_ci(both,20),3),
                            fmt(avg(scaled),3),ci(mean_ci(scaled,20),3)])
    table(out,"P03 §11C paired daily tests","Spread|Control|Raw n|Raw bp|Fit n|Common bp|Nonzero|Wealth pp|Alpha bp|HAC 95%|Block 95%|Refits",
          evidence,"The dependent variable is the difference in net daily simple returns. The market is the provisional "
          "prior-basket daily simple reference. MG is gate-matched raw momentum. M uses the ungated rule. "
          "Raw uses both adjacent NAV pairs. Common and alpha also require both controls. Nonzero counts common "
          "dates with a nonzero spread. Wealth uses full-period terminal NAV, independent of regression support.")
    table(out,"Control diagnostics","Spread|Market bp|SD|Control bp|SD|Moving n|Corr|Market slope|Momentum slope|SE5|SE20|SE40",
          controls,"Control moments are on each fit sample. Moving n counts nonzero momentum-control dates. "
          "Corr measures control collinearity. SE columns are intercept standard errors in bp from full Bartlett "
          "sandwich covariances with actual live-step lags. Rank failures omit the corresponding row.")
    table(out,"Both invested at preceding close","Spread|n|Mean bp|HAC 95%|Scaled bp|HAC 95%",weights,
          "Scaled reduces each realized return by the ratio of the smaller prior exposure to its own. "
          "Consequent intraday sales, purchases and gaps still differ. This does not alter any ledger.")
