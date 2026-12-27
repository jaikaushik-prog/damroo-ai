"""Synthetic tests only. Never build or open a historical archive here."""
from copy import deepcopy
from math import log1p
from random import Random
from types import SimpleNamespace
import unittest

from c1b.observe import FULL
from examples.c3a.boundaries import compare
from fortitude.factors import events
from fortitude.factors.formation import fit_beta
from r2.clock import DAYS, REG_SET, check_clock
from r2.support import Slope, panel_reference
from .choices import changes, choose, freeze, midranks, Placebo, shortlist
from .factors import DATES, Stock, residuals
from .panels import distribution
from .stats import MATURE, blocks, boot, hac, ols, spearman
from .study import label, basket, comparison
from .report import verdict


class ClockTests(unittest.TestCase):
    def test_phase_boundary(self):
        check_clock()
        self.assertEqual((len(DATES), len(MATURE)), (267,266))
        self.assertEqual(sum(i in REG_SET for i in DATES), 266)
        self.assertTrue(all((i+1)%5 == 0 for i in DATES))
        with self.assertRaises(ValueError):
            label(None, DATES[-1])

    def test_as3(self):
        for x, expected in [("-0.0010","completed"),("-0.0020","ambiguous_missing_threshold"),
                            ("-0.0030","ambiguous_missing_threshold"),
                            (None,"ambiguous_missing_move")]:
            event = events.first_shock([x, "-0.01"]+[0]*21,
                                       [None]+["-0.002"]*22,[0]*75)
            self.assertEqual(event.status, expected)
            if event.status == "completed":
                self.assertEqual(event.a,3)

    def test_boundaries(self):
        cases = compare()["cases"]
        self.assertEqual([cases[k]["reference"] for k in ("F3-17","F4-14","F4-15")],
                         ["completed","completed","incomplete"])
        self.assertTrue(all(c["reference"]!=c["r2"] for c in cases.values()))

    def test_d11_stock_sums(self):
        # Cancellation is exact in decimal, even across the two checkpoints.
        event = events.Event("completed", 0, 3, 9)
        first = [0.01, 0.02, -0.03] + [0.0]*6
        second = [0.01, 0.02, 0.0, -0.03] + [0.0]*5
        for moves in (first, second):
            self.assertEqual(events.defence(event, moves, 0.01).value, 0.0)
            self.assertEqual(events.recovery(event, moves).value, 0.0)

    def test_sufficient_statistics_against_direct_fit(self):
        rng, slope, pairs = Random(44), Slope(), []
        for i in range(400):
            x = rng.gauss()/100
            y = 0.001 + 0.9*x + rng.gauss()/300
            pair = None if i%13 == 0 else (x,y)
            slope.add(pair)
            pairs.append((y,x) if pair else (None,None))
            ref = fit_beta(pairs[-126:]).slope
            if ref is None:
                self.assertIsNone(slope.prior())
            else:
                self.assertAlmostEqual(ref,slope.prior(),places=12)

    def test_reference_removal_and_future_mutation(self):
        stocks = [SimpleNamespace(prices=[100]+[101]*75) for _ in range(61)]
        stocks[0].prices[1] = 105
        ref = panel_reference(stocks,set(range(61)),[FULL]*61,0)
        path = residuals(stocks[0].prices,0,FULL,2,True,ref)
        self.assertAlmostEqual(path[0],log1p(0.05)-2*log1p(0.01))
        stocks[0].prices[-1] = 999
        new = panel_reference(stocks,set(range(61)),[FULL]*61,0)
        self.assertEqual(ref[0][:-1],new[0][:-1])
        self.assertEqual(residuals(stocks[0].prices,0,FULL,2,True,new)[:-1],path[:-1])

    def test_restart(self):
        s = Stock()
        s.shocks.append(1)
        s.trips.append(2)
        s.h.gap = 20
        s.advance(True,42,None,None)
        self.assertFalse(s.shocks or s.trips)
        self.assertEqual(len(s.daily),1)


class Decisions(unittest.TestCase):
    def test_average_ties_ceil_and_positivity(self):
        self.assertEqual(midranks({1:0,2:0,3:2}),{1:1,2:1,3:4})
        self.assertEqual(len(shortlist({j:[1] for j in range(61)},0)),19)
        self.assertEqual(shortlist({0:[0],1:[1],2:[1],3:[-1]},0),[1,2])

    def test_common_mask_and_omission(self):
        scores = {j:[j+1,j+1,100-j,100-j,j+1] for j in range(61)}
        a = choose(scores,0,Placebo())
        for j in scores:
            scores[j][3] = j
        b = choose(scores,0,Placebo())
        self.assertEqual(a["picks"]["124"],b["picks"]["124"])
        self.assertEqual(a["short"],b["short"])
        self.assertNotEqual(a["picks"]["F"],b["picks"]["F"])

    def test_no_future_or_label_selection(self):
        row = dict(i=DATES[0],stocks=[[k,60 if k<59 else 58,k,k,1,1,1,0,1]
                                     for k in range(60)])
        later = dict(i=DATES[1],stocks=[])
        frames = [deepcopy(row),later]
        freeze(frames,60)
        self.assertEqual(list(frames[0]["policies"]),["58"])
        changed = [deepcopy(row),dict(i=DATES[1],stocks=row["stocks"])]
        freeze(changed,60)
        self.assertEqual(frames[0],changed[0])

    def test_seed_paths(self):
        a, b = Placebo(), Placebo()
        for i in range(10):
            x = a.value("N101",17,1,i)
        self.assertEqual(x,b.value("N101",17,1,9))
        self.assertNotEqual(x,b.value("N102",17,1,9))

    def test_cancellation_and_missingness(self):
        y = {j:None for j in range(12)}
        y.update({8:40,9:40,10:140,11:140})
        p = comparison([*range(8),10,11],list(range(10)),y)
        self.assertEqual((p["per_k"],p["per_j"],p["slots"]),(20,100,20))
        self.assertEqual(p["lost_same"],8)
        self.assertEqual(comparison([0],[0],y)["per_k"],0)
        self.assertIsNone(comparison([0],[8],y)["slots"])
        self.assertIsNone(comparison([],[],y)["per_k"])
        self.assertIsNone(basket([0],y))

    def test_incomplete_and_cash_slots(self):
        p = comparison([1,2],[1,3],{1:0,2:-100,3:50})
        self.assertEqual((p["per_k"],p["per_j"],p["slots"]),(-75,-150,-15))
        self.assertEqual(comparison([1],[],{1:-40})["slots"],-4)

    def test_open_label_and_low(self):
        d = SimpleNamespace(opening=[100]*20,low=[90]*20,close=[101]*20,
                            opening_seen=[True]*20)
        d.opening[6] = 80
        y, _, _, ok, low = label(d,0)
        self.assertAlmostEqual(y,-2000)
        self.assertTrue(ok)
        self.assertAlmostEqual(low,y)
        d.close[2] = d.low[3] = 0
        changed = label(d,0)
        self.assertFalse(changed[3])
        self.assertIsNone(changed[4])
        self.assertEqual(changed[0],y)
        d.opening[1] = 0
        self.assertIsNone(label(d,0)[0])


class Inference(unittest.TestCase):
    def test_rank_and_coverage(self):
        self.assertAlmostEqual(spearman([1,1,3],[8,8,2]),-1)
        self.assertIsNone(spearman([1,1],[2,3]))
        scores = {j:j for j in range(20)}
        out = {}
        distribution(out,"x",scores,list(scores),{j:j if j<15 else None for j in scores})
        self.assertNotIn("x",out)
        distribution(out,"x",scores,list(scores),scores)
        self.assertEqual(out["xls"],16)

    def test_singular_and_slope(self):
        x = list(range(8))
        z = [v*v for v in x]
        y = [9+2*a-0.5*b for a,b in zip(x,z)]
        slopes, status = ols([x,z],y)
        self.assertEqual(status,"fit")
        self.assertAlmostEqual(slopes[0],2)
        self.assertAlmostEqual(slopes[1],-0.5)
        self.assertEqual(ols([x,x],y)[1],"singular")
        self.assertEqual(ols([[0,1]],[1,2])[1],"short")

    def test_distance_preserved(self):
        x = [1,-1]*10
        self.assertIsNone(hac(x[:-1]))
        holes = [v for a in x for v in [a,None,None,None,None]]
        self.assertAlmostEqual(hac(holes)**2,1/20)
        self.assertNotEqual(hac(x),hac(holes))

    def test_joint_bootstrap(self):
        self.assertEqual(len(blocks()),2000)
        self.assertEqual(boot([5]*len(MATURE)),(5,5))
        self.assertIsNone(boot([None]*len(MATURE)))

    def test_fixed_verdict(self):
        self.assertEqual(verdict((1,(0.1,2)),1),"supportive")
        self.assertEqual(verdict((-1,(-2,-0.1)),-1),"adverse")
        self.assertEqual(verdict((1,(0.1,2)),-1),"inconclusive")
        self.assertEqual(verdict((None,None),1),"unavailable")
