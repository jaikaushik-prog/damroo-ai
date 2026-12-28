"""A3E Parts 1 and 3: what reaches the C3C ledger, and how its books are summarised.

Covers the sealed-date guard, ATR and tape reader, arm selection, the archived
F1-F4 formation (r3b.factors), and report.py helpers. Expectations are rebuilt
here from P03 and PROTOCOL.md. All inputs are invented.
"""
from array import array
from collections import Counter
from datetime import datetime
from decimal import Decimal as D
from fractions import Fraction as Fr
from io import BytesIO
from math import fsum, log, sqrt
from random import Random
from statistics import fmean, median, stdev
from types import SimpleNamespace
import unittest
from unittest import mock

from c1b import custody
from c1b.observe import NORMAL, Obs
from fortitude.c3c import report, source
from fortitude.c3c.choices import admitted, settings, verify
from r2.clock import DAYS, REG
from r3b import factors
from r3b.choices import Placebo, choose
import test_a3e_execution as x

T, FLOOR, OPEN = x.T, x.FLOOR, x.OPEN


class Boundary(unittest.TestCase):
    def read(self, *stamps):
        text = custody.HEADER + b"\n" + b"".join(
            s.encode()+b"+05:30,1,1,1,1,1\n" for s in stamps)
        return list(custody.guarded(BytesIO(text)))

    def test_sealed_and_earlier_dates_are_refused_before_payload_use(self):
        self.assertEqual(len(self.read("2015-02-02 09:15:00", "2021-12-31 15:25:00")), 2)
        for bad in ("2022-01-01 09:15:00", "2024-01-01 09:15:00", "2015-02-01 09:15:00"):
            with self.assertRaises(custody.BoundaryError):
                self.read(bad)


class Reader(unittest.TestCase):
    """Fifteen invented days with a gap, zero-volume extremes and later rewrites."""
    def load(self, later=1.0, hole=None):
        g, rows, masks, days = Random(4), [], {}, {}
        for i in range(T-14, T+8):
            px = 100+g.uniform(-9, 9)
            f = later if i > T else 1
            good = NORMAL
            for n, k in enumerate(x.GRID[i]):
                p = round((px+n*.01)*f, 2)
                hi, lo, vol = round(p+g.random(), 2), round(p-g.random(), 2), 10
                if n == 7:
                    hi, lo, vol = 900.0, 1.0, 0          # valid bar without volume
                    good ^= 1 << k
                if (i, n) == hole:
                    continue
                if vol:
                    days.setdefault(i, []).append((k, hi, lo, p))
                stamp = datetime.combine(DAYS[i], datetime.min.time()).replace(
                    hour=k//12, minute=k % 12*5)
                rows.append((stamp, f"{p},{hi},{lo},{p},{vol}".encode()))
            seen = NORMAL
            if hole and hole[0] == i:
                seen ^= 1 << x.GRID[i][hole[1]]
            masks[DAYS[i]] = Obs(seen, seen, good & seen)
        with mock.patch.object(source.observe, "records",
                               return_value=iter([("FAKE", Counter(), masks)])), \
                mock.patch.object(source.custody, "development", return_value=iter(rows)):
            return source.read_task((None, None, {T})), days

    def test_atr_is_the_mean_of_fourteen_adjacent_traded_true_ranges(self):
        s, days = self.load()
        spans = []
        for i in range(T-13, T+1):
            before = Fr(str(days[i-1][-1][3]))
            hi = max(before, *(Fr(str(b[1])) for b in days[i]))
            lo = min(before, *(Fr(str(b[2])) for b in days[i]))
            spans.append(hi-lo)
        self.assertAlmostEqual(s.atr[T], float(sum(spans)/14), places=10)
        self.assertLess(s.atr[T], 60)                   # 900 and 1 never entered

    def test_incomplete_grid_removes_atr_and_later_prices_do_not_move_it(self):
        self.assertIsNone(self.load(hole=(T-5, 20))[0].atr[T])
        a, b = self.load()[0], self.load(later=3.7)[0]
        self.assertEqual((a.atr, a.close[:T+1]), (b.atr, b.close[:T+1]))
        self.assertNotEqual(a.close[T+1], b.close[T+1])

    def test_zero_volume_slot_cannot_fill_an_order(self):
        s, days = self.load()
        k = x.GRID[T+1][7]
        self.assertEqual(s.quote(T+1, k), (0.0, 0.0))
        first = days[T+1][0]
        self.assertEqual(s.quote(T+1, OPEN), (first[3], first[2]))


def percentiles(values):
    """Average-tie percentile numerators by pairwise counting. One name gets half a vote."""
    n = len(values)
    if n == 1:
        return {j: 1 for j in values}
    every = list(values.values())                       # numerator over 2(n-1), kept integral
    return {j: 2*sum(b < a for b in every)+every.count(a)-1 for j, a in values.items()}


def expected_arms(scores):
    def screen(c):
        ids = sorted(scores, key=lambda j: (-scores[j][c], j))
        return [j for j in ids[:-(-3*len(ids)//10)] if scores[j][c] > 0]

    def rank(ids, columns):
        votes = [percentiles({j: scores[j][c] for j in ids}) for c in columns]
        return tuple(sorted(ids, key=lambda j: (-sum(v[j] for v in votes), j))[:10])
    m, f = screen(0), screen(1)
    full = rank(f, (1, 2, 3, 4))
    return dict(M=tuple(m[:10]), MG=tuple(m[:10]), B=tuple(f[:10]), F=full, R=full, U=full,
                O5=full, O1=rank(sorted(scores), (2, 3, 4)), O2=rank(f, (1, 3, 4)),
                O3=rank(f, (1, 2, 4)), O4=rank(f, (1, 2, 3)))


class Selection(unittest.TestCase):
    def test_all_eleven_arms_against_p03_and_the_comparison_matrix(self):
        self.assertEqual(set(settings()["arms"]), set(expected_arms({1: [1]*5})))
        g = Random(9)
        for trial in range(40):
            n = g.randint(60, 140)
            shift = g.choice((0, -2, -4))               # sometimes a short or tiny shortlist
            scores = {j: [round(g.gauss(shift, 2), g.choice((0, 1))) for _ in range(5)]
                      for j in sorted(g.sample(range(446), n))}
            self.assertEqual(verify(scores, choose(scores, 0, Placebo())), expected_arms(scores))

    def test_gate_table(self):
        free = {"M", "U", "O5", "BH10"}
        for arm in settings()["arms"]+["BH10"]:
            self.assertEqual([admitted(arm, g) for g in (
                "ADMIT", "DISCRETIONARY_BLOCK", "INSUFFICIENT_HISTORY", "MISSING_CURRENT_MARKET")],
                [True, arm in free, arm in free, False])


# ---------------------------------------------------------------- F1-F4 and F5
class World:
    """62 invented names to the first C3C signal, with two damaged histories."""
    def __init__(self, seed=3, names=62, last=T):
        g, self.n, self.last = Random(seed), last+1, last
        reg = set(REG)
        self.names, self.panel = range(names), []
        self.reg = [i for i in range(last+1) if i in reg]
        market = [[g.gauss(0, .0013) for _ in range(76)] for _ in range(self.n)]
        for j in self.names:
            beta, px = g.uniform(.5, 1.5), g.uniform(50, 900)
            seen, whole = bytearray(self.n), bytearray(self.n)
            positive, close = [0]*self.n, array("d", [0.0])*self.n
            prices = array("d", [0.0])*(76*self.n)
            for i in range(self.n):
                seen[i] = whole[i] = 1
                for k in range(76):
                    px *= 1+beta*market[i][k]+.0062*(g.random()-.5)
                    prices[76*i+k] = round(px, 2)
                close[i] = prices[76*i+75]
                if i in reg:
                    positive[i] = (1 << 75)-1
            if j == 5:                                  # one absent day loses two pairs
                i = self.reg[-30]
                seen[i] = whole[i] = positive[i] = 0
                close[i] = 0.0
            if j == 7:                                  # an interior untraded slot, repeatedly
                for i in self.reg[-90::6]:
                    positive[i] ^= 1 << 30
                    prices[76*i+31] = 0.0
            self.panel.append(SimpleNamespace(seen=seen, whole=whole, positive=positive,
                                              close=close, prices=prices))

    def run(self):
        with mock.patch.object(factors, "LIVE", range(self.n)), \
                mock.patch.object(factors, "DATES", (self.last,)), \
                mock.patch.object(factors, "require", lambda ok: None):   # 267-date check only
            return factors.pass_one(self.panel)[0][0]

    # ---- independent formation, P03 sections 3-7
    def rebuild(self):
        need = lambda n: -(-9*n//10)                    # noqa: E731
        ln, reg = log, self.reg
        members, stock, market = {}, {}, {}
        for i in range(self.n):
            past = [d for d in reg if d < i][-60:]
            members[i] = {j for j in self.names if i and len(past) == 60 and self.panel[j].close[i-1]
                          and sum(self.panel[j].whole[d] for d in past) >= 54}
            move = {j: self.panel[j].close[i]/self.panel[j].close[i-1]-1 for j in self.names
                    if i and self.panel[j].close[i] and self.panel[j].close[i-1]}
            base = {j: move[j] for j in members[i] if j in move}
            for j, own in move.items():
                rest = [v for q, v in base.items() if q != j]
                size = len(members[i])-(j in members[i])
                if len(members[i]) >= 60 and len(base) >= need(len(members[i])) \
                        and len(rest) >= need(size):
                    stock[j, i], market[j, i] = ln(1+own), ln(1+fmean(rest))

        def beta(j, i):
            pairs = [(market[j, d], stock[j, d]) for d in range(i-126, i) if (j, d) in stock]
            if i < 126 or len(pairs) < 110:
                return None
            mx, my = fmean(p[0] for p in pairs), fmean(p[1] for p in pairs)
            return (fsum((a-mx)*(b-my) for a, b in pairs)/fsum((a-mx)**2 for a, _ in pairs))
        betas = {(j, i): beta(j, i) for j in self.names for i in range(self.last-260, self.n)}

        common, resid = {}, {}
        for i in reg:
            crowd = members[i]
            own = {}
            for j in self.names:
                p, bits = self.panel[j].prices, self.panel[j].positive[i]
                own[j] = [p[76*i+k+1]/p[76*i+k]-1 if bits >> k & 1 and (not k or bits >> k-1 & 1)
                          else None for k in range(75)]
            path = []
            for k in range(75):
                v = [own[j][k] for j in crowd if own[j][k] is not None]
                path.append(ln(1+fmean(v)) if len(crowd) >= 60 and len(v) >= need(len(crowd))
                            else None)
            common[i] = path
            total = [fsum(own[j][k] for j in crowd if own[j][k] is not None) for k in range(75)]
            count = [sum(own[j][k] is not None for j in crowd) for k in range(75)]
            for j in self.names:
                b = betas.get((j, i))
                if b is None or self.panel[j].positive[i].bit_count() < 72:
                    continue
                out = []
                for k in range(75):
                    if own[j][k] is None or path[k] is None:
                        out.append(None)
                        continue
                    inside = j in crowd
                    if count[k]-inside < need(len(crowd)-inside):
                        out.append(None)
                        continue
                    ref = (total[k]-(own[j][k] if inside else 0))/(count[k]-inside)
                    out.append(ln(1+own[j][k])-b*ln(1+ref))
                resid[j, i] = out

        day = {}                                        # best six-bar run and squares per day
        for key, u in resid.items():
            runs = [fsum(u[k:k+6]) for k in range(70) if None not in u[k:k+6]]
            if runs:
                day[key] = max(runs), fsum(v*v for v in u if v is not None)

        def scale_and_burst(j, days):
            found = [day[j, i] for i in days if (j, i) in day]
            usable, squares = len(found), fsum(v[1] for v in found)
            best = max([0.0]+[v[0] for v in found])
            return (sqrt(squares/usable), best) if usable >= 54 else (None, None)

        shocks, trips = {}, {}
        slot = {i: [None if None in common[i][s:s+3] else sum(D(str(v)) for v in common[i][s:s+3])
                    for s in range(0, 67, 3)] for i in reg}
        for n, i in enumerate(reg):
            for q in range(23) if n >= 126 else ():
                m = slot[i][q]
                past = sorted(slot[d][q] for d in reg[n-126:n] if slot[d][q] is not None)
                if m is None:
                    break
                if m > D("-0.002"):
                    continue
                if len(past) < 100:
                    break
                h = D(len(past)-1)/20
                q05 = past[int(h)]+(h-int(h))*(past[int(h)+1]-past[int(h)])
                if m <= min(D("-0.002"), q05):
                    if None not in common[i][3*q+3:3*q+9]:
                        shocks[i] = 3*q
                    break
            level, high, top, low = D(0), D(0), 0, None
            for k, v in enumerate(common[i], 1):
                if v is None:
                    break
                level += D(str(v))
                if low is None and level >= high:
                    high, top = level, k
                elif low is None and level-high <= D("-0.004"):
                    low = k
                elif low is not None and level-high >= D("-0.0005"):
                    trips[i] = top, k
                    break

        rows, window = [], reg[-126:]
        for j in sorted(members[self.last]):
            days = [i for i in range(self.last-59, self.n) if (j, i) in stock and betas[j, i] is not None]
            if len(days) < 54 or self.last not in days or (j, self.last) not in resid:
                continue
            raw = fsum(stock[j, i] for i in days)
            f1 = fsum(stock[j, i]-betas[j, i]*market[j, i] for i in days)
            s, burst = scale_and_burst(j, reg[-60:])
            defence, recovery = [], []
            for i in window:
                u, n = resid.get((j, i)), reg.index(i)
                if u and i in shocks and None not in u[shocks[i]:shocks[i]+9]:
                    a, b = fsum(u[shocks[i]:shocks[i]+3]), fsum(u[shocks[i]+3:shocks[i]+9])
                    prior = scale_and_burst(j, reg[max(0, n-60):n])[0]
                    if prior:
                        defence.append((a+min(0, b))/prior)
                if u and i in trips and None not in u[trips[i][0]:trips[i][1]]:
                    recovery.append(fsum(u[trips[i][0]:trips[i][1]]))
            if s is None or len(defence) < 12 or len(recovery) < 8:
                continue
            rows.append((j, len(days), raw, f1, -burst/s, median(defence), median(recovery),
                         betas[j, self.last]))

        rv = {i: None if None in common[i] else sum(Fr(str(v))**2 for v in common[i]) for i in reg}
        past = sorted(v for v in (rv[i] for i in reg[-127:-1]) if v is not None)
        h = Fr(4*(len(past)-1), 5)
        cut = past[int(h)]+(h-int(h))*(past[min(int(h)+1, len(past)-1)]-past[int(h)])
        above = [self.panel[j].close[self.last] > fmean(self.panel[j].close[self.last-49:self.n])
                 for j in members[self.last] if all(self.panel[j].close[self.last-49:self.n])]
        veto = rv[self.last] > cut and sum(above) < .4*len(above)
        return rows, "DISCRETIONARY_BLOCK" if veto else "ADMIT", len(members[self.last])


class Formation(unittest.TestCase):
    """The factor values C3C consumes, rebuilt from P03 for all 62 names."""
    @classmethod
    def setUpClass(cls):
        world = World()
        cls.frame, (cls.rows, cls.gate, cls.pool) = world.run(), world.rebuild()

    def test_scores_counts_and_beta(self):
        got = self.frame["stocks"]
        self.assertGreaterEqual(len(got), 60)
        self.assertEqual([r[:2] for r in got], [list(r[:2]) for r in self.rows])
        self.assertEqual({r[0]: r[1] for r in got}[5], 58)
        for a, b in zip(got, self.rows):
            for name, u, v in zip(("raw", "F1", "F2", "F3", "F4", "beta"), a[2:8], b[2:8]):
                self.assertAlmostEqual(u, v, delta=1e-9*max(1, abs(v)), msg=f"{a[0]} {name}")

    def test_gate_and_pool(self):
        self.assertEqual((self.frame["gate"], self.frame["pool"]), (self.gate, self.pool))


# ---------------------------------------------------------------- report.py
class Reporting(unittest.TestCase):
    def test_summary_metrics_from_an_invented_history(self):
        b = x.make()
        g, nav, rows, peak = Random(2), D(100), [], D(100)
        for i in range(len(report.CALENDAR)):
            nav = (nav*D(str(1+g.gauss(0, .004)))).quantize(D("1e-12"))
            gap = i in (100, 101, 700)
            peak = peak if gap else max(peak, nav)
            rows.append((None,)*3 if gap else (nav, .25, float(nav/peak-1)))
        b.history = rows
        m, months = report.summarize(b)
        v = [None if r[0] is None else float(r[0]) for r in rows]
        daily = [q/p-1 for p, q in zip(v, v[1:]) if p and q]
        self.assertEqual((m["daily_pairs"], m["stale_days"]), (1337-5, 3))
        self.assertAlmostEqual(m["volatility"], stdev(daily)*sqrt(252), places=8)
        self.assertAlmostEqual(m["sharpe"], fmean(daily)/stdev(daily)*sqrt(252), places=7)
        span = (report.CALENDAR[-1]-report.CALENDAR[0]).days
        self.assertAlmostEqual(m["cagr"], (v[-1]/100)**(365.25/span)-1, places=8)
        total = 1
        for r in months:
            total *= 1+r
        self.assertAlmostEqual(total*100, v[-1], places=5)

    def test_missing_month_end_is_null_twice_and_leaves_the_denominator(self):
        b = x.make()
        k = report.ENDPOINTS["2018-03"]
        b.history = [(D(100), 0.0, 0.0)]*len(report.CALENDAR)
        b.history[k] = (None,)*3
        m, months = report.summarize(b)
        self.assertEqual([q for q, r in zip(report.MONTHS, months) if r is None],
                         ["2018-03", "2018-04"])
        self.assertEqual((m["measured_months"], m["target_months"]), (63, 0))

    def test_cohort_diagnostic_by_hand_and_whole_cohort_exclusion(self):
        a, b, c = (x.steady(100.0, x.SPAN, atr=2.0) for _ in range(3))
        a.bars[T+6][OPEN] = (110.0, 110.0)
        b.bars[T+1][OPEN] = (103.0, 103.0)              # over limit, slot stays in cash
        args = ({T: x.ADMIT}, {T: {"F": (0, 1, 2)}}, "F", OPEN, D("0.002"), D("0.001"))
        got = report.measurable([t.series() for t in (a, b, c)], *args)
        f = Fr(998, 1002)*Fr(999, 1001)
        self.assertEqual(got[:4], [1, 1, 0, 1])
        self.assertAlmostEqual(got[4], float((Fr(110, 100)*f-1+f-1)/10), places=8)
        del c.bars[T+6][OPEN]
        self.assertEqual(report.measurable([t.series() for t in (a, b, c)], *args),
                         [1, 0, 1, 0, None])

    def test_passive_book_has_no_stop_exit_or_halt(self):
        tapes = [x.steady(100.0, range(T, len(DAYS))) for _ in range(3)]
        for t in tapes:
            for i in range(T+3, len(DAYS)):
                t.close[i] = 20.0
        picks = {T: {"BH10": (0, 1, 2)}}
        panel = [t.series() for t in tapes]
        b = x.make(arm="BH10", method="EW").run(panel, {T: {"gate": "DISCRETIONARY_BLOCK"}}, picks)
        want = 100-3*Fr(10, 102)*100*Fr(1002, 1000)+3*Fr(10, 102)*20
        self.assertLess(abs(Fr(b.history[-1][0])-want), x.TOL)
        self.assertEqual((b.halt, b.c["sells"], len(b.held)), (None, 0, 3))
        self.assertAlmostEqual(report.check_passive(b, panel, picks),
                               float(Fr(10, 102)*20/want), places=8)


if __name__ == "__main__":
    unittest.main()
