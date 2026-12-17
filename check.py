"""Exact shared-field identification. H. Hamam. Python 3.9+."""
from functools import lru_cache
from itertools import product, combinations
from collections import defaultdict

def instance(k, shared_zero=False):
    # Column 0 selects a group. Other columns are private.
    labels = range(2) if shared_zero else range(1,k+2)
    return [(g,)+tuple(v if g==j else 0 for j in range(k))
            for g in range(k) for v in labels]

def solve(rows,b,cost=None):
    n,m=len(rows),len(rows[0])
    cost=cost or [1]*m
    assert b>0 and len(set(rows))==n and len(cost)==m and min(cost)>0
    F=range(m)
    def parts(S,f):
        d=defaultdict(list)
        for r in S: d[rows[r][f]].append(r)
        return tuple(tuple(v) for v in d.values())
    @lru_cache(None)
    def width(S):
        if len(S)<2: return 0
        return max([1]+[sum(map(width,P)) for f in F
                        if len(P:=parts(S,f))>1])
    @lru_cache(None)
    def dp(state):
        if not state: return (0,None)
        options=[]
        for f in F:
            splits=[parts(S,f) for S in state]
            if all(len(P)==1 for P in splits): continue
            children={tuple(sorted(S for S in a if len(S)>1))
                      for a in product(*splits)}
            options.append((cost[f]+max(dp(a)[0] for a in children),f))
        return min(options)
    fixed=min(sum(cost[f] for f in J) for t in range(m+1)
              for J in combinations(F,t)
              if len({tuple(r[f] for f in J) for r in rows})==n)
    S=tuple(range(n))
    val,first=dp((S,)*b if n>1 else ())
    return val,fixed,width(S),first

def direct(rows,b,cost):
    # Independent oracle on explicit ordered target assignments.
    @lru_cache(None)
    def visit(X):
        if len(X)==1: return 0
        opts=[]
        for j,c in enumerate(cost):
            cells=defaultdict(list)
            for x in X: cells[tuple(rows[r][j] for r in x)].append(x)
            if len(cells)>1:
                opts.append(c+max(visit(tuple(v)) for v in cells.values()))
        return min(opts)
    return visit(tuple(product(range(len(rows)),repeat=b)))

def examples():
    for zero,k in [(True,3),(False,4)]:
        rows=instance(k,zero)
        for b in range(1,k+1):
            a,d,w,f=solve(rows,b)
            assert a==(1+b if zero else min(k,1+b))
            assert d==k+int(zero) and w==k
            print('shared-zero' if zero else 'positive',k,b,len(rows)**b,a,d,w,f)
            if len(rows)**b<=8000:
                assert direct(rows,b,[1]*(k+1))==a
    rows=instance(3,False)
    for costs in [(2,6,3,1),(9,6,3,1)]:
        for b in (1,2,3):
            a,d,w,f=solve(rows,b,costs)
            assert a==min(sum(costs[1:]),costs[0]+sum(sorted(costs[1:],reverse=True)[:b]))
            assert direct(rows,b,costs)==a
    print('Weighted checks passed.')

def audit():
    total,gaps=0,{}
    for n in range(2,9):
        for rows in combinations(list(product((0,1),repeat=3)),n):
            curve=[]
            for b in range(1,n//2+1):
                a,d,w,_=solve(rows,b)
                assert (curve[-1] if curve else 0)<=a<=d and w<=n//2 and (b<w or a==d)
                assert direct(rows,b,(1,1,1))==a
                assert a*(-(-w//b))>=d                  # A_b >= D/ceil(w/b)
                curve.append(a)
                total+=1
            for i in range(len(curve)):                 # subadditivity
                for j in range(len(curve)-i-1):
                    assert curve[i+j+1]<=curve[i]+curve[j]
            bstar=curve.index(d)+1
            assert d<=bstar*curve[0] and bstar<=w      # D/A_1 <= b* <= w
            gaps[w-bstar]=gaps.get(w-bstar,0)+1
    print(total,'binary table/batch checks passed.')
    print('Tables by width minus first saturating batch size:',
          dict(sorted(gaps.items())))

if __name__=='__main__':
    examples()
    audit()
