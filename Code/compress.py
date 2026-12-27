"""Forward threshold search on block types.  H. Hamam, MIT.

For a budget d and a set J of fields already read, two unresolved blocks of rows are
interchangeable when they offer the adversary the same continuations.  The type of a block is
  STUCK                      if it is unresolved and no further field fits below d,
  (M_f : f affordable)       otherwise, M_f being the maximal types of its children under f.
Type s is dominated by t when each child type of s is dominated by a child type of t, for all f.
Only maximal types matter, so a table with hundreds of blocks may reduce to a few types."""
from itertools import product, combinations_with_replacement
from functools import cache

class TypeSolver:
    STUCK=0
    def __init__(self,rows,cost=None):
        self.r=[tuple(x) for x in rows]; self.n=len(self.r); self.m=len(self.r[0])
        self.c=tuple(cost or [1]*self.m)
        assert self.n>1 and len(set(self.r))==self.n and min(self.c)>0
        # integer codes make the grouping fast
        self.col=[]
        for f in range(self.m):
            code={}; self.col.append([code.setdefault(x[f],len(code)) for x in self.r])
        self.D=self.fixed()
    def split(self,S,f):
        d={}; col=self.col[f]
        for i in S:d.setdefault(col[i],[]).append(i)
        return [tuple(v) for v in d.values() if len(v)>1]
    def fixed(self):
        """Cheapest separating set, by increasing cost, with refinement of partitions."""
        best=[sum(self.c)]
        order=sorted(range(self.m),key=lambda f:self.c[f])
        def go(k,blocks,paid):
            if not blocks:best[0]=min(best[0],paid);return
            for j in range(k,self.m):
                f=order[j]
                if paid+self.c[f]>=best[0]:break
                go(j+1,[b for B in blocks for b in self.split(B,f)],paid+self.c[f])
        go(0,[tuple(range(self.n))],0)
        return best[0]
    def build(self,d):
        ids={}; self.desc=[None]; self.d=d
        def affordable(J,paid):return [f for f in range(self.m) if not J>>f&1 and paid+self.c[f]<d]
        self.aff=affordable
        @cache
        def below(s,t):
            if s==t or t==0:return True
            if s==0:return False
            return all(all(any(below(x,y) for y in B) for x in A) for A,B in zip(self.desc[s],self.desc[t]))
        self.below=below
        def maximal(ts):
            ts=set(ts)
            if 0 in ts:return (0,)
            ts=sorted(ts); keep=[]
            for i,s in enumerate(ts):
                if not any(below(s,t) and (not below(t,s) or t<s) for t in ts if t!=s):keep.append(s)
            return tuple(keep)
        @cache
        def typ(J,paid,S):
            fs=affordable(J,paid)
            if not fs:return 0
            key=(J,tuple(maximal(typ(J|1<<f,paid+self.c[f],B) for B in self.split(S,f)) for f in fs))
            if key not in ids:ids[key]=len(self.desc);self.desc.append(key[1])
            return ids[key]
        self.root=typ(0,0,tuple(range(self.n)))
        return self.root
    def threshold(self,K,d=None):
        """Smallest b<=K for which d is forced, or K+1.  Also the number of types and states."""
        self.build(d or self.D)
        @cache
        def win(J,paid,state):
            if not state:return True
            if state[0]==0:return False
            for i,f in enumerate(self.aff(J,paid)):
                opts=[self.desc[t][i] for t in state]
                if any(o==(0,) for o in opts):continue
                opts=[o for o in opts if o]
                # equal parents contribute unordered choices
                groups={}
                for o in opts:groups[o]=groups.get(o,0)+1
                seen=set(); ok=True
                for ch in product(*(combinations_with_replacement(o,k) for o,k in groups.items())):
                    y=tuple(sorted(x for g in ch for x in g))
                    if y in seen:continue
                    seen.add(y)
                    if not win(J|1<<f,paid+self.c[f],y):ok=False;break
                if ok:return True
            return False
        b=1
        while b<=K and win(0,0,(self.root,)*b):b+=1
        return b,dict(types=len(self.desc)-1,states=win.cache_info().currsize)
    def cost_one(self):
        """Optimal single-target cost, by testing budgets."""
        best=self.D
        lo=sorted({1+sum(c for f,c in enumerate(self.c) if J>>f&1) for J in range(1<<self.m)}) if len(set(self.c))>1 else range(1,self.D+1)
        for d in lo:
            if d>self.D:break
            if self.threshold(1,d)[0]>1:return d-1   # identified strictly below d
        return self.D
