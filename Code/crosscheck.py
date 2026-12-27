"""Recompute the census with the inverse algorithm for an aggregate check."""
from study import *
def verify():
    for shape in [(2,2,2),(2,2,2,2),(2,3,3)]:
        cube=list(product(*map(range,shape)))
        hist=Counter()
        for n in range(2,len(cube)+1):
            for a in combinations(cube,n):
                m=Model(a)
                b=m.inverse(2)[0]
                assert b<=2
                hist[b]+=1
        print(shape,sorted(hist.items()),flush=True)
if __name__=='__main__':verify()
