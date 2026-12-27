"""Explicit set-cover instances and checks for the D=3 reduction."""
from sharp import *
def reduce_cover(h,family):
    # Column zero is the selector. Each pair shares only its designated label.
    rows=[]
    for s,S in enumerate(family):
        for g in S:
            for bit in range(2):
                rows.append((('set',s),)+tuple(('pair',s,g) if j==g else ('single',s,g,bit) for j in range(h)))
    for g in range(h):
        for a in range(h):
            rows.append((('aux',g,a),)+tuple(('root',g) if j==g or a==0 or a==j+(j<g) else ('aux',g,a) for j in range(h)))
    return rows
def audit_reduction():
    count=0
    for h in (2,3):
        U=set(range(h)); sets=[set(a) for i in range(1,h) for a in combinations(U,i)]
        for k in range(1,len(sets)+1):
            for F in combinations(sets,k):
                if set.union(*F)!=U:continue
                tau=next(i for i in range(1,k+1) if any(set.union(*x)==U for x in combinations(F,i)))
                rows=reduce_cover(h,F);m=Model(rows)
                assert m.D==3 and max(map(len,triples(rows)))==m.inverse(h)[0]==tau
                count+=1
    print(count,'set systems')
if __name__=='__main__':audit_reduction()
