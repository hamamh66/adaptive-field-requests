"""H. Hamam. Exact batch identification with positive integer costs."""
from itertools import combinations,product
from functools import cache
from collections import defaultdict,Counter
from pathlib import Path
import re

def minimal(xs):
    keep=set()
    for x in sorted(set(xs),key=lambda u:(len(u),u)):
        
        if len(x)>8:
            if any(not (Counter(y)-Counter(x)) for y in keep):continue
            keep.add(x)
        elif not any(y in keep for size in range(1,len(x)) for y in combinations(x,size)):
            keep.add(x)
    return sorted(keep)

class Model:
    def __init__(self,rows,cost=None):
        self.r=tuple(rows); self.n=len(rows); self.m=len(rows[0])
        self.c=tuple(cost or [1]*self.m)
        assert self.n>=2 and len(set(rows))==self.n and len(self.c)==self.m and all(len(r)==self.m for r in rows) and all(type(x)==int and x>0 for x in self.c)
        self.cost=[sum(c for i,c in enumerate(self.c) if j>>i&1) for j in range(1<<self.m)]
        self.blocks={}
        for j in range(1<<self.m):
            d=defaultdict(list)
            for i,r in enumerate(rows): d[tuple(x for f,x in enumerate(r) if j>>f&1)].append(i)
            self.blocks[j]=[tuple(a) for a in d.values() if len(a)>1]
        self.D=min(self.cost[j] for j in self.blocks if not self.blocks[j])
    def cert(self,d=None):
        # Return a minimum static witness set and the number of budget constraints.
        d=d or self.D
        edges={frozenset(i for a in self.blocks[j] for i in a) for j in self.blocks
           if self.cost[j]<d and all(self.cost[j]+c>=d for f,c in enumerate(self.c) if not j>>f&1)}
        edges=sorted((e for e in edges if not any(x<e for x in edges)),key=lambda e:(len(e),sorted(e)))
        @cache
        def hit(left):
            if not left:return ()
            return min(((i,)+hit(tuple(k for k in left if i not in edges[k])) for i in sorted(edges[left[0]])),key=len)
        return hit(tuple(range(len(edges)))),len(edges)
    def inverse(self,K,d=None):
        d=d or self.D
        counts=Counter()
        @cache
        def visit(j):
            counts['nodes']+=1
            if self.cost[j]>=d:return [()]
            if not self.blocks[j]:return []
            cur=[(i,) for i in range(len(self.blocks[j]))]
            for f in range(self.m):
                if j>>f&1 or self.cost[j]+self.c[f]>=d:continue
                h=j|1<<f
                owner={r:i for i,a in enumerate(self.blocks[j]) for r in a}
                lift=[owner[a[0]] for a in self.blocks[h]]
                pulled=minimal(tuple(sorted(lift[i] for i in x)) for x in visit(h))
                if not pulled:return []
                # Each positive child requirement already implies nontermination.
                if len(cur)==len(self.blocks[j]) and all(len(x)==1 for x in cur) and len(set(cur))==len(cur):
                    cur=pulled
                else:
                    counts['joins']+=len(cur)*len(pulled)
                    cur=minimal(z for x in cur for y in pulled if len(z:=tuple(sorted((Counter(x)|Counter(y)).elements())))<=K)
                if not cur:return []
            counts['peak']=max(counts['peak'],len(cur))
            return cur
        v=visit(0)
        return (min(map(len,v)) if v else K+1),dict(counts)
    def forward(self,b,cap=True):
        # Ordinary minimax recurrence with memoization and optional size cap.
        @cache
        def parts(a,f):
            z=defaultdict(list)
            for i in a:z[self.r[i][f]].append(i)
            return tuple(tuple(v) for v in z.values())
        @cache
        def dp(state):
            if not state:return 0
            best=sum(self.c)
            for f,c in enumerate(self.c):
                ps=[parts(a,f) for a in state]
                if all(len(p)==1 for p in ps):continue
                children=set()
                for x in product(*ps):
                    y=tuple(sorted(a for a in x if len(a)>1))
                    if cap:y=tuple(a for a,k in Counter(y).items() for _ in range(min(k,len(a)//2)))
                    children.add(y)
                best=min(best,c+max(map(dp,children)))
            return best
        v=dp((tuple(range(self.n)),)*min(b,self.n//2 if cap else b))
        return v,dp.cache_info().currsize

    def decision(self,K):
        # Can the learner finish strictly below D? One memo across batch sizes.
        @cache
        def part(a,f):
            z=defaultdict(list)
            for i in a:z[self.r[i][f]].append(i)
            return list(z.values())
        @cache
        def win(j,state):
            if not state:return True
            for f,c in enumerate(self.c):
                if j>>f&1 or self.cost[j]+c>=self.D:continue
                parts=[part(a,f) for a in state]
                if all(len(x)==1 for x in parts):continue
                seen=set()
                for x in product(*parts):
                    y=tuple(sorted(tuple(a) for a in x if len(a)>1))
                    if y in seen:continue
                    seen.add(y)
                    if not win(j|1<<f,y):break
                else:return True
            return False
        for b in range(1,K+1):
            if not win(0,(tuple(range(self.n)),)*b):return b,win.cache_info().currsize
        return K+1,win.cache_info().currsize

def zones():
    data=[]
    for line in Path(__file__).with_name('zone.tab').read_text().splitlines():
        if not line or line.startswith('#'):continue
        country,coord,name,*_=line.split('\t')
        a,b=re.findall('[+-][0-9]+',coord)
        data.append((country,a[:3],a[3:5],b[:4],b[4:6],a[5:] or '00',b[6:] or '00',name.split('/')[0]))
    return data
