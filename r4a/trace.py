"""Observe C3C books without modifying the frozen order or execution code."""
from collections import Counter
from decimal import Decimal
from math import fsum

from c1b.custody import require
from fortitude.c3c.engine import Book, ZERO, START, FLOOR
from fortitude.c3c.report import summarize, number
from r2.clock import DAYS, REG_SET
from r2.support import History, daily_reference

ARMS = ("F","B","M","U","MG","O3")
REASONS = ("stop","scheduled","trim","halt_sale")


def reference(panel, frames):
    """R2 prior basket, simple daily moves. Closing slopes are for the next day."""
    hist = [History() for _ in panel]
    market, slopes = [], []
    for i in range(len(DAYS)):
        members = {j for j,h in enumerate(hist) if h.member()}
        xs = [d.close[i]/d.close[i-1]-1 if i and d.close[i] and d.close[i-1]
              else None for d in panel]
        ok, pairs = daily_reference(members,xs)
        valid = [xs[j] for j in members if xs[j] is not None]
        if i in frames:
            require(frames[i]["pool"]==len(members))
        beta = {}
        for j,(h,d) in enumerate(zip(hist,panel)):
            if not h.age and not d.seen[i]:
                continue
            h.begin(d.seen[i])
            h.live(d.close[i],xs[j] is not None,pairs[j],h.slope.prior())
            if i in REG_SET:
                h.advance_regular(d.full[i],False,False,False)
            if i>=FLOOR:
                beta[j] = h.slope.prior()
        if i>=FLOOR:
            market.append(fsum(valid)/len(valid) if ok else None)
            slopes.append(beta)
    return market,slopes


class Observed(Book):
    def __init__(self, arm, remove_halt, slopes):
        super().__init__(arm,"ATR","09:20",20,0)
        self.remove_halt = remove_halt
        self.slopes = slopes
        self.by_reason = Counter()
        self.by_cohort = Counter()
        self.active_cohorts = set()
        self.purchases = Counter()
        self.beta = []
        self.exits_later = 0
        self.print_slot = self.slot
        self.cash_days = 0
        self.last_trade = None
        self.first_trigger = None

    def execute(self,i,panel):
        self.now = i
        self.print_slot = self.slot
        before = self.c["invested_cohorts"]
        super().execute(i,panel)
        if self.c["invested_cohorts"]>before:
            self.active_cohorts.add(i-1)

    def monitor(self,j,i,series,slots):
        def observed():
            for k in slots:
                self.print_slot = k
                yield k
        try:
            super().monitor(j,i,series,observed())
        finally:
            self.print_slot = self.slot

    def buy(self,j,order,ref,power):
        before = self.bought
        result = super().buy(j,order,ref,power)
        if self.bought>before:
            self.purchases[self.now-1] += self.bought-before
            self.last_trade = self.now
        return result

    def sell(self,j,quantity,ref,reason):
        cohort = self.held[j].expiry-6
        before = self.realized
        super().sell(j,quantity,ref,reason)
        pnl = self.realized-before
        self.by_reason[reason] += pnl
        self.by_cohort[cohort] += pnl
        self.exits_later += self.print_slot!=self.slot
        self.last_trade = self.now

    def close(self,i,panel):
        # Orders have been consumed. The running peak and risk checks in C3C are
        # retained. Clear only the halt latch before the next signal and execution.
        require(not self.plan)
        nav = super().close(i,panel)
        if self.halt is not None and self.first_trigger is None:
            self.first_trigger = i
        if self.remove_halt:
            self.halt = None
        self.cash_days += int(not self.held)
        b = self.slopes[i-FLOOR]
        beta = None
        if nav and all(b.get(j) is not None for j in self.held):
            beta = fsum(float(p.units*p.mark/nav)*b[j] for j,p in self.held.items())
        self.beta.append(beta)
        return nav

    def pack(self):
        m,months = summarize(self)
        require(not self.held and m["unresolved"]==0 and m["end_nav"] is not None)
        gross = self.sold-self.bought
        errors = [self.cash-START-gross+self.fees+self.slippage,
                  self.cash-START-sum(self.by_reason.values()),
                  self.cash-START-sum(self.by_cohort.values()),
                  self.bought-sum(self.purchases.values())]
        require(max(map(abs,errors))<Decimal("1e-18"))
        require(self.active_cohorts.issuperset(self.by_cohort))
        return dict(m=m,months=months,nav=[float(t[0]) if t[0] is not None else None
                                          for t in self.history],
                    exposure=[t[1] for t in self.history],beta=self.beta,
                    reason={k:float(self.by_reason[k]) for k in REASONS},
                    gross=float(gross),buys=float(self.bought),sales=float(self.sold),
                    later=self.exits_later,residual=float(max(map(abs,errors))),
                    cohorts={str(i):float(self.by_cohort[i]) for i in sorted(self.active_cohorts)},
                    cash_days=self.cash_days,halt=None if self.halt is None else self.halt-FLOOR,
                    last=None if self.last_trade is None else self.last_trade-FLOOR)


def original(baseline,q,arm,data):
    n,row = next((n,r) for n,r in enumerate(baseline["books"])
                 if r[:6]==[int(q),"09:20",20,0,"ATR",arm])
    expected = dict(zip(baseline["columns"],row,strict=True))
    require(all(expected[k]==v for k,v in data["m"].items()))
    require(data["months"]==baseline["monthly"][n])
    if str(n) in baseline["primary_nav"]:
        require([number(v) for v in data["nav"]]==baseline["primary_nav"][str(n)])


def trace(baseline,panel,frozen,policies):
    frames = {f["i"]:f for f in frozen}
    market, slopes = reference(panel,frames)
    result = dict(market=market,primary={},diagnostic={})
    for q,plans in policies.items():
        for mode in ("primary","diagnostic"):
            row = result[mode][q] = {}
            for arm in ARMS:
                book = Observed(arm,mode=="diagnostic",slopes).run(panel,frames,plans)
                data = book.pack()
                if mode=="primary":
                    original(baseline,q,arm,data)
                else:
                    base = result["primary"][q][arm]
                    halt = base["halt"]
                    end = len(market) if halt is None else halt+1
                    require(book.first_trigger==(None if halt is None else halt+FLOOR))
                    for k in ("nav","exposure","beta"):
                        require(data[k][:end]==base[k][:end])
                    if halt is None:
                        require(data==base)
                row[arm] = data
    return result
