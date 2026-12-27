"""Synthetic checks only. No development streams or archives are opened."""
from types import SimpleNamespace
import unittest

from c1b.observe import FULL
from r2.clock import REG_SET
from r3b.stats import MATURE
from .decisions import arms, local
from .measures import turnover, nested, durability
from .risk import rotations, gate_lift, matched, gate_arrays, cost_pair, parity
from .tables import selection
from .replay import deletion, event_info, overlap, status3, unchanged, grid_loss


class Diagnostics(unittest.TestCase):
    def test_arms_and_ties(self):
        ids = list(range(61))
        cols = {"F"+str(k):{i:float(i+1) for i in ids} for k in range(1,5)}
        screen,picks = arms(cols,ids)
        self.assertEqual(len(screen),19)
        self.assertEqual(picks["B"],list(range(60,50,-1)))
        self.assertEqual(local(screen,{i:7 for i in screen}),list(range(42,52)))
        self.assertEqual(picks["1234"],picks["12"])
        cols["F2"] = {i:-i for i in ids}
        self.assertEqual(arms(cols,ids)[1]["12"],list(range(42,52)))

    def test_frozen_screen(self):
        cols = {"F"+str(k):{i:10-i for i in range(60)} for k in range(1,5)}
        screen,picks = arms(cols,list(range(60)))
        self.assertEqual(screen,list(range(10)))
        cols["F4"][59] = 1000
        self.assertEqual(arms(cols,list(range(60)))[1],picks)

    def test_clock_aligned_deletion(self):
        hist = [(7.0,tuple([1.5]*35+[-2.0]*35))]*54+[None]*6
        self.assertIsNone(deletion(hist[1:],30,8))
        sample = deletion(hist,30,8)
        self.assertEqual(len(sample),102)
        self.assertEqual(sample[:2],[376.5,371])
        self.assertEqual(set(sample[2:]),{376.5,380})
        self.assertEqual(sample,deletion(hist,30,8))
        self.assertNotEqual(sample,deletion(hist,30,9))

    def test_nonshock_and_interval(self):
        event = lambda s:SimpleNamespace(status=s)
        self.assertTrue(status3(event("no_event")))
        for s in ("ambiguous_missing_move","ambiguous_missing_threshold","missing_followup","warmup"):
            self.assertFalse(status3(event(s)))
        span = lambda i,j:SimpleNamespace(a=i,c=j)
        self.assertEqual(overlap(span(1,5),span(5,8)),0)
        self.assertEqual(overlap(span(1,6),span(3,5)),2)

    def test_age_and_activity(self):
        n,age,flat = event_info([(1,1,7),(8,2,3)],12)
        self.assertEqual((n,age),(2,4))
        self.assertAlmostEqual(flat,.3)
        d = SimpleNamespace(prices=[10,10,9,9,9])
        self.assertEqual(unchanged(d,0,[0,1,3]),2)

    def test_synchronous_path(self):
        i = next(i for i in MATURE if all(i+h in REG_SET for h in range(1,6)))
        def stock():
            return SimpleNamespace(opening=[100.]*(i+8),positive=[FULL]*(i+7),
                                   prices=[100.]*(76*(i+7)))
        a,b = stock(),stock()
        a.prices[(i+1)*76+2] = 80
        b.prices[(i+2)*76+6] = 90
        self.assertAlmostEqual(grid_loss([a,b],[0,1],i),-200)
        b.prices[(i+6)*76+2] = 1
        self.assertAlmostEqual(grid_loss([a,b],[0,1],i),-200)
        b.opening[i+6] = 65
        self.assertAlmostEqual(grid_loss([a,b],[0,1],i),-350)
        b.positive[i+2] -= 1
        self.assertIsNone(grid_loss([a,b],[0,1],i))

    def test_nested_rank(self):
        ids = list(range(15))
        cols = {"a":{j:j for j in ids},"b":{j:14-j for j in ids}}
        y = {j:j for j in ids}
        fits,status,n = nested(cols,ids,y,[["a"],["a","b"]])
        self.assertEqual((fits,status,n),({},"singular",15))
        cols["b"] = {j:j%3 for j in ids}
        y[4] = None
        fits,status,n = nested(cols,ids,y,[["a"],["a","b"]])
        self.assertEqual((status,n),("fit",14))
        self.assertAlmostEqual(fits[1]["a"],14)

    def test_random_mask(self):
        ids = list(range(20))
        y = dict(enumerate(ids))
        more = {i:{"remove":[i,-i]+[i]*100 if i<16 else None} for i in ids}
        cols = {"F2":y,"daily":y}
        out = {}
        durability(out,cols,more,ids,y)
        self.assertEqual(out["half_day"],2)
        self.assertEqual(out["half_rnd"],0)
        more[0]["remove"] = None
        out = {}
        durability(out,cols,more,ids,y)
        self.assertNotIn("half",out)


class GateAndCosts(unittest.TestCase):
    def test_selection_counts_availability(self):
        shared = dict(fb=-10, intersection=-10, same_mask=True, same_picks=True,
                      gate="ADMIT", year=2018)
        extra = dict(fb=50, gate="MISSING_CURRENT_MARKET", year=2020)
        out = []
        selection(out, {"60":[shared,{}], "58":[shared,extra]})
        self.assertIn("| 58 extra | 1 / 50.00 | 0 / NA | 1 / 50.00 | 0 / NA |",out)
        self.assertIn("| Both | 1 | -10.00 | -10.00 | -10.00 |",out)

    def test_gate_status_is_separate(self):
        rows = [dict(gate=g,z={"F":10}) for g in
                ("ADMIT","DISCRETIONARY_BLOCK","INSUFFICIENT_HISTORY","MISSING_CURRENT_MARKET")]
        self.assertEqual(gate_arrays(rows+[{}]),([1,0,None,None,None],[10,10,10,10,None]))

    def test_matched(self):
        pairs = [(1,40),(0,10),(1,10),(0,-20)]
        self.assertEqual(matched(pairs),7.5)
        self.assertEqual(gate_lift([1,0,None,1,0],[40,10,999,10,-20]),(4,7.5,None,None))

    def test_circular_holes(self):
        flags = [1,0,None,1,None]*12
        vals = [4,-2,1,1,2]*12
        cases = rotations(flags,vals)
        self.assertLess(len(cases),len(vals)-1)
        self.assertTrue(any(n==36 and v==0 for n,v in cases))
        self.assertTrue(all(n>=20 for n,v in cases))
        self.assertFalse(rotations([1]*30,[1]*30))

    def test_no_initial_or_missing_trade(self):
        self.assertIsNone(turnover(None,{},[1]))
        self.assertIsNone(turnover([1],{1:None},[2]))
        self.assertEqual(cost_pair([{},{"costs":{"B":None}}],"F","B"),[{},{}])

    def test_one_replacement(self):
        old = list(range(10))
        b,s,t = turnover(old,{j:0 for j in old},old[1:]+[10])
        self.assertAlmostEqual(b,.1)
        self.assertAlmostEqual(s,.1)
        self.assertEqual(t,.1)

    def test_drift_even_without_switch(self):
        old = list(range(10))
        b,s,t = turnover(old,{j:10000 if j==0 else 0 for j in old},old)
        self.assertEqual(t,0)
        self.assertAlmostEqual(s,2/11-.1)
        self.assertAlmostEqual(b,s)

    def test_cash(self):
        b,s,t = turnover([2],{2:0},[2,3])
        self.assertAlmostEqual(b,.1)
        self.assertEqual(s,0)
        self.assertEqual(t,.1)

    def test_cost_difference(self):
        r = dict(z=dict(F=60,B=50),costs=dict(F=(.2,.2,.2),B=(.1,.1,.1)))
        a = cost_pair([r],"F","B")[0]
        self.assertAlmostEqual(a["net20"],6)
        self.assertAlmostEqual(a["net40"],2)
        self.assertAlmostEqual(parity(a["gross"],a["diff"]),50)
        self.assertIsNone(parity(10,0))
        self.assertIsNone(parity(-10,.2))
