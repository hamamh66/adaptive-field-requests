"""Agreement of the type-based solver with backward search and full minimax.  H. Hamam, MIT."""
from frontier import Model
from compress import TypeSolver
from collections import Counter
import random
def check(trials=3000,seed=5):
    rng=random.Random(seed);h=Counter()
    for t in range(trials):
        m=rng.randint(3,6);q=rng.choice([2,3,4]);N=rng.randint(4,min(14,q**m));R=set()
        while len(R)<N:R.add(tuple(rng.randrange(q) for _ in range(m)))
        R=sorted(R);c=[1]*m if t%2 else [rng.randint(1,5) for _ in range(m)]
        a=Model(R,c);b=TypeSolver(R,c);x=a.inverse(N//2)[0];d=rng.randint(1,a.D)
        assert a.D==b.D and x==b.threshold(N//2)[0] and b.cost_one()==a.forward(1)[0]
        assert a.inverse(N//2,d)[0]==b.threshold(N//2,d)[0]
        h[x]+=1
        if (t+1)%1000==0:print(t+1,'tables agree',flush=True)
    print('thresholds',dict(sorted(h.items())))
if __name__=='__main__':check()
