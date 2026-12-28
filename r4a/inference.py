"""Daily simple bp with paired, uncompressed HAC and moving blocks."""
from functools import lru_cache
from itertools import accumulate
from math import fsum, sqrt
from random import Random
from statistics import mean, stdev


def observed(x):
    return [v for v in x if v is not None]


def avg(x):
    ys = observed(x)
    return mean(ys) if ys else None


def returns(nav):
    return [None]+[(v/u-1)*10000 if u is not None and v is not None else None
                   for u,v in zip(nav,nav[1:])]


def delta(a,b):
    return [x-y if None not in (x,y) else None for x,y in zip(a,b,strict=True)]


def moment(row):
    if row is None:
        return (0,)*9
    m,p,y = row
    return 1,m,p,y,m*m,p*p,m*p,m*y,p*y


def total(rows):
    return tuple(map(fsum,zip(*(moment(r) for r in rows))))


def solve(s):
    """Two centered slopes, intercept and full inverse normal matrix."""
    n,m,p,y,mm,pp,mp,my,py = s
    if n<=3:
        return None
    a,b,c = mm-m*m/n,pp-p*p/n,mp-m*p/n
    det = a*b-c*c
    if min(a,b)<=0 or det<=1e-12*a*b:
        return None
    u,v,w = b/det,-c/det,a/det
    g,h = my-m*y/n,py-p*y/n
    bm,bp = u*g+v*h,v*g+w*h
    x,z = -(m*u+p*v)/n,-(m*v+p*w)/n
    inv = ((1/n-(m*x+p*z)/n,x,z),(x,u,v),(z,v,w))
    return ((y-m*bm-p*bp)/n,bm,bp),inv,c/sqrt(a*b)


def influences(rows,fit):
    coef,inv,_ = fit
    scores = []
    for row in rows:
        if row is None:
            scores.append((0.,0.,0.))
            continue
        m,p,y = row
        e = y-coef[0]-m*coef[1]-p*coef[2]
        scores.append(tuple(e*(a+b*m+c*p) for a,b,c in inv))
    return scores


def covariance(scores,lag):
    """Bartlett covariance of influence sums. Null rows still consume time."""
    cols = list(zip(*scores))
    cov = [[0.]*len(cols) for _ in cols]
    for j,x in enumerate(cols):
        for k,y in enumerate(cols[:j+1]):
            value = fsum(a*b for a,b in zip(x,y))
            for l in range(1,lag+1):
                value += (1-l/(lag+1))*fsum(x[t]*y[t-l]+y[t]*x[t-l] for t in range(l,len(x)))
            cov[j][k] = cov[k][j] = value
    return cov


def mean_ci(series, lag):
    v = observed(series)
    if len(v)<20:
        return None
    m = mean(v)
    scores = [((x-m)/len(v) if x is not None else 0.,) for x in series]
    s = sqrt(max(0.,covariance(scores,lag)[0][0]))
    return (m-1.96*s,m+1.96*s)


@lru_cache(maxsize=2)
def draws(n):
    """All fits use the same starts and final partial block."""
    rng = Random(17)
    return [[rng.randrange(n-19) for _ in range(0,n,20)] for _ in range(2000)]


def block_refits(rows):
    # Blocks add their X'X and X'y. This exactly refits the sampled data.
    n = len(rows)
    sums = [list(accumulate(v,initial=0.)) for v in zip(*(moment(r) for r in rows))]
    def windows(k):
        return [tuple(col[i+k]-col[i] for col in sums) for i in range(n-19)]
    blocks,tail = windows(20),windows(n%20 or 20)
    estimates = []
    for starts in draws(n):
        chosen = [blocks[i] for i in starts[:-1]]+[tail[starts[-1]]]
        fit = solve(tuple(map(fsum,zip(*chosen))))
        if fit:
            estimates.append(fit[0][0])
    return estimates


def quantiles(x):
    if len(x)<1900:
        return None
    xs = sorted(x)
    def q(p):
        i,t = divmod((len(xs)-1)*p,1)
        j = int(i)
        return xs[j]+t*(xs[j+1]-xs[j])
    return q(.025),q(.975)


def adjusted(y,market,control):
    rows = [None if None in (m,c,v) else (m,c,v)
            for m,c,v in zip(market,control,y,strict=True)]
    clean = observed(rows)
    out = dict(n=len(clean),raw=avg(y),raw_n=len(observed(y)),
               raw_ci=mean_ci(y,20),common=avg(r[2] for r in clean),
               active=sum(r[2]!=0 for r in clean),rank=False)
    fit = solve(total(rows))
    if not fit or len(clean)<20:
        return out
    (alpha,bm,bp),_,corr = fit
    scores = influences(rows,fit)
    se = {lag:sqrt(max(0.,covariance(scores,lag)[0][0])) for lag in (5,20,40)}
    boot = block_refits(rows)
    m,c,_ = zip(*clean)
    out.update(rank=True,alpha=alpha,bm=bm,bp=bp,correlation=corr,
               se=se,hac=(alpha-1.96*se[20],alpha+1.96*se[20]),
               blocks=quantiles(boot),draws=len(boot),m=mean(m),c=mean(c),
               ms=stdev(m),cs=stdev(c),moves=sum(x!=0 for x in c))
    return out
