"""Uniformly random batches when a minimum key has three unit-cost fields.  H. Hamam, MIT.

After the first field f a target sits in a block B.  A second field g is SAFE for the batch if it is
injective on every occupied block.  Writing rho(G) for the share of rows whose block defeats no field
of G, inclusion-exclusion gives   P(some safe g) = sum_{G nonempty} (-1)^(|G|+1) rho(G)^b.
The guarded policy reads f, then the g most likely to finish among the fields g that are safe
or extend {f,g} to a minimum key, then completes the key.  It never costs more than three."""
from itertools import combinations
from collections import defaultdict
from fractions import Fraction
import random
def group(rows,J):
    d=defaultdict(list)
    for i,r in enumerate(rows):d[tuple(r[j] for j in J)].append(i)
    return d
class Batch:
    def __init__(self,rows):
        self.r=rows; self.n=n=len(rows); self.m=m=len(rows[0]); F=range(m)
        self.keys=[J for J in combinations(F,3) if len(group(rows,J))==n]
        assert self.keys and not any(len(group(rows,J))==n for J in combinations(F,2))
        self.block=[{} for f in F]; self.info=[[] for f in F]   # per block: defeated mask, resolved shares
        for f in F:
            for v,B in group(rows,(f,)).items():
                mask=0; share=[0]*m
                for g in F:
                    if g==f:continue
                    sizes=group([rows[i] for i in B],(g,)).values()
                    if len(B)>1 and max(map(len,sizes))>1:mask|=1<<g
                    share[g]=Fraction(sum(len(x)==1 for x in sizes),len(B))
                for i in B:self.block[f][i]=len(self.info[f])
                self.info[f].append((mask,share,len(B)))
        self.unique={J:Fraction(sum(len(x)==1 for x in group(rows,J).values()),n) for k in (1,2) for J in combinations(F,k)}
    def safe(self,f,b):
        """Exact probability that a safe second field exists, b independent uniform targets."""
        others=[g for g in range(self.m) if g!=f]; ans=0
        for k in range(1,len(others)+1):
            for G in combinations(others,k):
                q=sum(1<<g for g in G); rho=Fraction(sum(s for a,_,s in self.info[f] if not a&q),self.n)
                ans+=(-1)**(k+1)*rho**b
        return ans
    def fixed(self,b):
        """Least expected cost of a fixed minimum key read in a fixed order with early stopping."""
        return min((3-self.unique[(x,)]**b-self.unique[tuple(sorted((x,y)))]**b,(x,y)) for K in self.keys for x in K for y in K if x!=y)
    def guarded(self,f,b,trials,rng):
        ext={g for K in self.keys if f in K for g in K if g!=f}; tot=0;tot2=0
        bl=self.block[f];info=self.info[f]
        for _ in range(trials):
            ids=[bl[rng.randrange(self.n)] for _ in range(b)]
            if all(info[i][2]==1 for i in ids):c=1.0
            else:
                bad=0
                for i in ids:bad|=info[i][0]
                best=0.0
                for g in range(self.m):
                    if g==f:continue
                    if not bad>>g&1:best=1.0;break
                    if g in ext:
                        p=1.0
                        for i in ids:p*=info[i][1][g]
                        best=max(best,float(p))
                c=3-best
            tot+=c;tot2+=c*c
        mean=tot/trials; return mean,(max(0,tot2/trials-mean*mean)/trials)**.5
if __name__=='__main__':
    import csv,sys
    sys.path.insert(0,'.')
    from frontier import zones
    R=sorted(x[1:5] for x in zones()); B=Batch(R); rng=random.Random(2712)
    print('keys',B.keys,'usable first fields',sorted({f for K in B.keys for f in K}))
    out=[]
    for b in (1,2,3,4,5,6,8,10,12,16,20):
        s=B.safe(2,b); e,se=B.guarded(2,b,200000,rng); fx,order=B.fixed(b)
        # Monte Carlo check of the closed form
        hit=0
        for _ in range(50000):
            bad=0
            for _ in range(b):bad|=B.info[2][B.block[2][rng.randrange(B.n)]][0]
            hit+=bad!=0b1011
        out.append(dict(b=b,safe=float(s),safe_mc=hit/50000,guarded=round(e,5),se=round(se,6),fixed=round(float(fx),5),order='%d %d'%order)); print(out[-1],flush=True)
    with open('random_batches.csv','w',newline='') as f:
        w=csv.DictWriter(f,list(out[0]),lineterminator='\n');w.writeheader();w.writerows(out)
