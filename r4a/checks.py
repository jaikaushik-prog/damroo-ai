"""Cross-check derived observations without reopening any historical source."""
from math import fsum
from r4a.replay import read
from r4a.inference import returns
from r4a.trace import ARMS
from r4a.accounting import month_pnl
from r4a.choices import join
from fortitude.c3c.report import CALENDAR
from c1b.custody import require


def check():
    data=read()
    n=matched=0
    for q in ("60","58"):
        for mode in ("primary","diagnostic"):
            for arm in ARMS:
                b = data[mode][q][arm]
                m = b["m"]
                require(len(b["nav"])==len(CALENDAR))
                require(abs(fsum(b["reason"].values())+100-b["nav"][-1])<1e-8)
                require(abs(fsum(b["cohorts"].values())+100-b["nav"][-1])<1e-8)
                require(abs(b["sales"]+b["buys"]-100*m["turnover"])<1e-6)
                require(abs(m["fees"]-m["turnover"]*.2)<1e-7)
                ms=month_pnl(b)
                if len(ms)==65:
                    require(abs(fsum(ms.values())+100-b["nav"][-1])<1e-8)
                else:
                    print('Gaps',q,mode,arm,len(ms),m["measured_months"],'Unassigned NAV change',round(b["nav"][-1]-100-fsum(ms.values()),6))
                require(m["daily_pairs"]==sum(x is not None for x in returns(b["nav"])))
                require(m["sells"]==sum(m[k] for k in b["reason"]))
                if b["last"] is not None:
                    require(len(set(b["nav"][b["last"]:]))==1)
                require(m["measured_months"]==len(ms))
                n+=1
                if mode=="primary":
                    d=data["diagnostic"][q][arm]
                    idx=b["halt"]+1 if b["halt"] is not None else len(CALENDAR)
                    require(b["nav"][:idx]==d["nav"][:idx])
                    matched+=idx
        for k in ("B","M","O3"):
            s=join(data["opportunities"][q],k)
            require(len(set(tuple(i for i,v in enumerate(s[key]) if v is not None) for key in ("open","close","limit","fee")))==1)
    print('Books checked',n,'prefix NAV comparisons',matched,'opportunity comparisons',6)


if __name__ == "__main__":
    try:
        check()
    except Exception as error:
        raise SystemExit(f"R4A verification stopped ({type(error).__name__})") from None
