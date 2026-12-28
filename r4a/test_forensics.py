"""Invented ledgers, calendars and regression checks. No historical input required."""
from array import array
from copy import deepcopy
from math import fsum
from random import Random
from unittest import TestCase

from fortitude.c3c.engine import Book, FLOOR
from fortitude.c3c.source import Series
from r2.clock import DAYS
from r3b.factors import DATES
from .accounting import aligned, losses, month_pnl, split
from .bridge import endpoint
from .choices import join, partition, worst
from .inference import (adjusted, block_refits, covariance, draws, influences,
                        quantiles, returns, solve, total)
from .trace import Observed

T = DATES[0]
N = len(DAYS)-FLOOR


def series():
    return Series(bytearray(),bytearray(),[100]*len(DAYS),{T:2,T+5:2},{},set())


def bars(s,i,*quotes):
    a = array("d",[0])*150
    for k,x in enumerate(quotes):
        if x:
            a[2*k],a[2*k+1] = x if isinstance(x,tuple) else (x,x)
    s.bars[i] = a


def simulate(panel,disabled=False,base=False,second=True):
    keys = (T,T+5) if second else (T,)
    b = (Book("F","ATR","09:20",20,0) if base else
         Observed("F",disabled,[dict.fromkeys(range(len(panel)),1.2)]*N))
    return b.run(panel,{i:{"gate":"ADMIT"} for i in keys},
                 {i:{"F":tuple(range(len(panel)))} for i in keys})


class Ledger(TestCase):
    def test_halt_only_and_stops(self):
        s = series()
        bars(s,T+1,100)
        bars(s,T+2,(80,79),78)
        bars(s,T+6,100)
        bars(s,T+11,103)
        panel = [s]*10
        p = simulate(panel)
        self.assertEqual(simulate(panel,base=True).history,p.history)
        d = simulate(panel,True)
        self.assertEqual(p.halt,T+2)
        self.assertEqual(p.halt,d.first_trigger)
        self.assertEqual(p.history[:T+3-FLOOR],d.history[:T+3-FLOOR])
        self.assertIsNone(d.halt)
        self.assertEqual((p.c["stop"],d.c["stop"]),(10,10))
        self.assertEqual((p.c["buys"],d.c["buys"]),(10,20))
        self.assertEqual(d.pack()["later"],10)
        self.assertGreater(d.cash,p.cash)
        self.assertGreater(p.stop_shortfall,0)
        self.assertEqual(p.pack()["cohorts"].keys(),{str(T)})

    def test_liquidation_vs_no_latch(self):
        s = series()
        bars(s,T+1,100)
        s.close[T+1] = 90
        bars(s,T+2,101)
        bars(s,T+6,99)
        p,d = [simulate([s]*10,h,second=False) for h in (False,True)]
        self.assertEqual(p.halt,T+1)
        self.assertEqual(p.c["halt_sale"],10)
        self.assertEqual(d.c["halt_sale"],0)
        self.assertEqual(d.c["scheduled"],10)

    def test_roll_and_cash_identities(self):
        s = series()
        bars(s,T+1,100)
        bars(s,T+6,100)
        bars(s,T+11,102)
        b = simulate([s])
        self.assertEqual(b.c["rolls"],1)
        r = b.pack()
        self.assertAlmostEqual(sum(r["cohorts"].values()),float(b.cash)-100)
        self.assertAlmostEqual(sum(r["reason"].values()),float(b.cash)-100)
        self.assertAlmostEqual(r["gross"]-float(b.fees),float(b.cash)-100)
        self.assertAlmostEqual(r["beta"][T+1-FLOOR],1.2*r["exposure"][T+1-FLOOR])
        self.assertEqual(r,simulate([s],True).pack())

    def test_stale_and_future(self):
        s = series()
        bars(s,T+1,100)
        s.close[T+3] = 0
        bars(s,T+6,101)
        p = simulate([s],second=False).pack()
        self.assertIsNone(p["nav"][T+3-FLOOR])
        self.assertIsNone(p["beta"][T+3-FLOOR])
        bars(s,T+6,95)
        t = simulate([s],second=False).pack()
        self.assertEqual(p["nav"][:T+6-FLOOR],t["nav"][:T+6-FLOOR])
        self.assertNotEqual(p["nav"][-1],t["nav"][-1])

    def test_missing_entry_and_limit(self):
        s = series()
        bars(s,T+1,103)
        bars(s,T+6,105)
        self.assertEqual(endpoint([s],T,[0])[1:],[0,0])
        self.assertEqual(simulate([s],second=False).c["over_limit"],1)
        bars(s,T+1,None,100)
        self.assertIsNone(endpoint([s],T,[0]))
        self.assertEqual(simulate([s],second=False).c["missing_entry"],1)

    def test_fees_and_identity(self):
        s = series()
        bars(s,T+1,102)
        bars(s,T+6,110)
        a,b,c = endpoint([s],T,[0])
        self.assertAlmostEqual(a,b)
        self.assertAlmostEqual(c,1000*(110*.998/(102*1.002)-1))
        s.resets.add(T+2)
        self.assertIsNone(endpoint([s],T,[0]))


class Matched(TestCase):
    def test_join_uses_complete_baskets(self):
        x = dict(gate="ADMIT",vsB=2,F=dict(open=7,close=[6,5,4]),
                 B=dict(open=5,close=[5,3,2]))
        y = deepcopy(x)
        y["B"]["open"] = None
        z = dict(x,gate="MISSING_CURRENT_MARKET")
        result = join([x,{},y,z],"B")
        self.assertEqual(result["all"],[2,None,2,2])
        self.assertEqual(result["admit"],[2,None,2,None])
        self.assertEqual(result["fee"],[2,None,None,None])

    def test_partition(self):
        self.assertEqual(partition({},{"i":1}),"58 extra")
        self.assertEqual(partition({"changed":2},{"changed":2}),"Changed names")
        self.assertEqual(partition({"changed":0,"same_order":False},{"i":1}),"Only order changed")

    def test_concentration(self):
        self.assertEqual(losses({"a":3,"b":-6,"c":-4})[-2:],["60.00","100.00"])
        self.assertEqual(worst([5,-9,1])[-1],"3.00")

    def test_missing_month_end(self):
        from fortitude.c3c.report import ENDPOINTS
        nav = [100.]*N
        months = list(ENDPOINTS)
        nav[ENDPOINTS[months[3]]] = None
        nav[ENDPOINTS[months[4]]] = 102
        values = month_pnl(dict(nav=nav))
        self.assertEqual(len(values),len(months)-2)
        self.assertNotIn(months[3],values)
        self.assertNotIn(months[4],values)
        self.assertEqual(values[months[5]],-2)

    def test_split_uses_trigger_close(self):
        a = dict(nav=[100,93,90,90],exposure=[0,.9,0,0],halt=1)
        b = dict(nav=[100,98,95,96],exposure=[0,.5,.5,0],halt=2)
        rows = split(a,b)
        self.assertEqual([r[0] for r in rows],[2,1,1])
        self.assertEqual([r[3] for r in rows],["-5.00","0.00","-1.00"])
        b["nav"][1] = None
        self.assertEqual(split(a,b)[0][3],"NA")

    def test_minimum_exposure_at_prior_close(self):
        a = dict(nav=[100,102,112],exposure=[.8,0,.2])
        b = dict(nav=[100,101,102],exposure=[.4,.1,.2])
        d,both,scaled = aligned(a,b)
        self.assertAlmostEqual(d[1],100)
        self.assertAlmostEqual(scaled[1],0)
        self.assertIsNone(both[-1])


class Inference(TestCase):
    def test_nonbridging(self):
        self.assertEqual(returns([100,None,91,91]),[None,None,None,0.])
        self.assertEqual(covariance([(1.,),(0.,),(1.,)],1),[[2.]])
        self.assertEqual(covariance([(1.,),(1.,)],1),[[3.]])

    def test_known_coefficients(self):
        data = [(i,i%5,4+2*i-3*(i%5)) for i in range(37)]
        fit = solve(total(data))
        for x,y in zip(fit[0],(4,2,-3)):
            self.assertAlmostEqual(x,y)
        self.assertIsNone(solve(total([(i,2*i,1) for i in range(100)])))

    def test_full_sandwich(self):
        data = [(i,i%7,i%3) if i%5 else None for i in range(40)]
        scores = influences(data,solve(total(data)))
        v = covariance(scores,5)
        for j in range(3):
            for k in range(3):
                expected = fsum(x[j]*y[k]*(1-abs(a-b)/6)
                                for a,x in enumerate(scores) for b,y in enumerate(scores)
                                if abs(a-b)<=5)
                self.assertAlmostEqual(v[j][k],expected)

    def test_resampling(self):
        rng = Random(17)
        data = [(i%4,rng.random(),i%3) if i%7 else None for i in range(83)]
        boot = block_refits(data)
        self.assertEqual(len(boot),2000)
        for k,row in enumerate(draws(len(data))[:3]):
            direct = [x for i in row for x in data[i:i+20]][:len(data)]
            self.assertAlmostEqual(boot[k],solve(total(direct))[0][0])
        self.assertIsNone(quantiles(boot[:1899]))

    def test_unidentifiable(self):
        x = list(range(100))
        self.assertFalse(adjusted(x,x,x)["rank"])
