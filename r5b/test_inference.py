"""Independent checks using explicit pairs, the Bartlett kernel and literal block draws."""
import math
from random import Random
from statistics import fmean, quantiles
import unittest

from r5b.inference import bootstrap, differences, paired, starts


class PairedInference(unittest.TestCase):
    def test_units_first_pair_cash_and_gaps(self):
        d = differences([100, 101, None, 103, 103, 103], [100, 99, 98, 97, 97, None])
        self.assertAlmostEqual(d[1], 200)
        self.assertEqual([d[0], *d[2:]], [None, None, None, 0, None])

    def test_support_floor(self):
        for n in (18, 20, 21):
            v = paired([100]*n, list(range(100, 100+n)), starts(n))
            self.assertEqual(v["usable"], n-1)
            self.assertEqual(v["bootstrap"]["attempted"], 0 if n <= 20 else 2000)
            for lag in ("5", "20", "40"):
                self.assertEqual(v["hac"][lag]["ci95_bp"] is None, n <= 20)

    def test_no_common_returns(self):
        v = paired([None]*60, [100]*60, starts(60))
        self.assertEqual(v["usable"], 0)
        self.assertIsNone(v["mean_bp"])
        self.assertEqual(v["bootstrap"]["reason"], "fewer_than_20_pairs")

    def test_hac_matches_full_pairwise_kernel_with_calendar_holes(self):
        x = [100+(i*i % 13) if i not in (9, 10, 24, 25, 46) else None for i in range(63)]
        y = [120+(i % 6) if i != 37 else None for i in range(63)]
        obs = {i: 10000*((x[i]-x[i-1])/x[i-1] - (y[i]-y[i-1])/y[i-1])
               for i in range(1, 63) if all((x[i], x[i-1], y[i], y[i-1]))}
        v = paired(x, y, starts(63))
        m = fmean(obs.values())
        self.assertAlmostEqual(v["mean_bp"], m)
        self.assertEqual(v["usable"], len(obs))
        for lag in (5, 20, 40):
            var = math.fsum((a-m)*(b-m)*max(0, 1-abs(i-j)/(lag+1))
                            for i, a in obs.items() for j, b in obs.items())/len(obs)**2
            actual = v["hac"][str(lag)]
            self.assertAlmostEqual(actual["se_bp"], math.sqrt(var))
            for sign, endpoint in zip((-1, 1), actual["ci95_bp"]):
                self.assertAlmostEqual(endpoint, m+sign*1.96*math.sqrt(var))

    def test_literal_paired_blocks_with_gaps_and_truncation(self):
        x = [100+i%11 if i != 24 else None for i in range(57)]
        y = [100+i%4 if i != 46 else None for i in range(57)]
        rng, means = Random(17), []
        for _ in range(2000):
            indices = []
            while len(indices) < len(x):
                first = rng.randint(0, len(x)-20)
                indices.extend(range(first, first+20))
            means.append(fmean(10000*(x[i]/x[i-1]-y[i]/y[i-1]) for i in indices[:len(x)]
                               if i and all((x[i], x[i-1], y[i], y[i-1]))))
        bounds = quantiles(means, n=40, method="inclusive")
        result = paired(x, y, starts(len(x)))["bootstrap"]
        self.assertEqual(result["valid"], 2000)
        for a, b in zip(result["ci95_bp"], (bounds[0], bounds[-1])):
            self.assertAlmostEqual(a, b)

    def test_valid_draw_cutoff(self):
        v = [1]*20 + [None]*20
        for good in (1899, 1900):
            draws = [(0, 0)]*good + [(20, 20)]*(2000-good)
            out = bootstrap(v, draws)
            self.assertEqual(out["valid"], good)
            self.assertEqual(out["ci95_bp"], [1, 1] if good == 1900 else None)

    def test_identical_arms_with_different_holes(self):
        x = [100+i%11 for i in range(52)]
        y = list(x)
        x[4] = y[35] = None
        result = paired(x, y, starts(52))
        self.assertEqual((result["usable"], result["nonzero"]), (47, 0))
        self.assertTrue(result["constant"])
        self.assertEqual(result["bootstrap"]["ci95_bp"], [0, 0])
