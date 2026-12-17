"""H. Hamam. Exhaustive unit-cost audits. Python 3.10+. MIT (LICENSE)."""
import csv,random
from collections import Counter
from itertools import combinations,product
from functools import lru_cache
from pathlib import Path
import sys

from check import solve,direct

def audit(radices,writer):
    name='x'.join(map(str,radices))
    rows=list(product(*map(range,radices)))
    N=len(rows); m=len(radices)
    masks=[[sum(1<<i for i,r in enumerate(rows) if r[j]==x)
            for x in range(q)] for j,q in enumerate(radices)]
    projections=[]
    for size in range(1,m+1):
        for fields in combinations(range(m),size):
            blocks={}
            for i,r in enumerate(rows):
                key=tuple(r[j] for j in fields)
                blocks[key]=blocks.get(key,0)|(1<<i)
            projections.append((size,len(blocks),list(blocks.values())))
    def fixed(S,n):
        return next(d for d,k,blocks in projections
                    if k>=n and all((S&x).bit_count()<=1 for x in blocks))
    # All proper submasks have already been processed in integer order.
    W=bytearray(1<<N); A=bytearray(1<<N)
    @lru_cache(100000)
    def multi(state):
        if not state:return 0
        if len(state)==1:return A[state[0]]
        best=m
        for column in masks:
            parts=[tuple(S&x for x in column if S&x) for S in state]
            if all(len(c)==1 for c in parts):continue
            children={tuple(sorted(x for x in choice if x.bit_count()>1))
                      for choice in product(*parts)}
            worst=0
            for child in children:
                worst=max(worst,multi(child))
                if worst+1>=best:break
            best=min(best,worst+1)
        return best
    sample=set(random.Random(607+N).sample(range(1,1<<N),min(512,(1<<N)-1)))
    count=Counter(); checks=0; direct_checks=0
    for S in range(1,1<<N):
        n=S.bit_count()
        if n<2:continue
        w=1;a=m
        for column in masks:
            if any(S&x==S for x in column):continue
            w=max(w,sum(W[S&x] for x in column))
            a=min(a,1+max(A[S&x] for x in column))
        W[S]=w;A[S]=a
        d=fixed(S,n)
        curve=[a]
        # Search up to n//2. Monotonicity determines all terms after equality.
        while curve[-1]<d and len(curve)<n//2:
            curve.append(multi((S,)*(len(curve)+1)))
        b=len(curve)
        assert curve[-1]==d and curve==sorted(curve) and a*b>=d and b<=w<=n//2
        assert all(x*((w+i-1)//i)>=d for i,x in enumerate(curve,1))
        assert all(curve[i+j+1]<=x+y for i,x in enumerate(curve)
                   for j,y in enumerate(curve) if i+j+1<b)
        # Recheck a seeded subset with two archived solvers.
        if S in sample:
            table=[r for i,r in enumerate(rows) if S>>i&1]
            for t in range(1,min(n//2,b+1)+1):
                value=curve[min(t,b)-1]
                assert solve(table,t)[:3]==(value,d,w)
                checks+=1
                if n**t<=8000:
                    assert direct(table,t,(1,)*m)==value
                    direct_checks+=1
        count[n,d,a,w,b]+=1
    assert sum(count.values())==2**N-N-1
    gaps=Counter();thresholds=Counter()
    for key,num in sorted(count.items()):
        writer.writerow([name,*key,num])
        gaps[key[-2]-key[-1]]+=num;thresholds[key[-1]]+=num
    print(name,sum(count.values()),'gaps',sorted(gaps.items()),'thresholds',sorted(thresholds.items()),'solver checks',checks,'tuple checks',direct_checks,flush=True)

if __name__=='__main__':
    with Path(__file__).with_name('census.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['alphabet','rows','fixed','adaptive_one','width','threshold','tables'])
        for dims in [(2,2,2),(2,2,2,2),(2,3,3)]:
            audit(dims,writer)
