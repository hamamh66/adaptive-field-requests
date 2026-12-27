"""Checks of the address tables, the bounds in the number of answers and the binary reduction.
H. Hamam, MIT."""
from frontier import Model
from compress import TypeSolver
from itertools import combinations
import random
def digits_needed(x,q):
    h=0
    while q**h<x:h+=1
    return h
def address_table(k,q=2,odd=0,one_field=False):
    """k pairs (u,i), base-q address digits of u, and one label field per pair."""
    h=1 if one_field else digits_needed(k+odd,q)
    addr=(lambda u:(u,)) if one_field else (lambda u:tuple(u//q**j%q for j in range(h)))
    return [addr(u)+tuple(i if v!=u else 0 for v in range(k)) for u in range(k+odd) for i in ((0,1) if u<k else (0,))]
def cover_table(h,family):
    """Binary table whose threshold is the cover number of the family on range(h)."""
    L=digits_needed(len(family),2); S=[family[u%len(family)] for u in range(2**L)]
    return [tuple(u>>j&1 for j in range(L))+tuple(i if e not in S[u] else 0 for e in range(h)) for u in range(2**L) for i in (0,1)],L
def cover_number(h,family):
    U=set(range(h)); return next(i for i in range(1,len(family)+1) if any(set().union(*x)==U for x in combinations(family,i)))
def greedy(universe,sets):
    left=set(universe);k=0
    while left:left-=max(sets,key=lambda s:len(s&left));k+=1
    return k
def lists(rows):
    """For each first field, the sets of second fields defeated by a block (unit costs, D=3)."""
    out=[];m=len(rows[0])
    for f in range(m):
        blocks={}
        for r in rows:blocks.setdefault(r[f],[]).append(r)
        out.append([{g for g in range(m) if g!=f and len({r[g] for r in B})<len(B)} for B in blocks.values() if len(B)>1])
    return out
def greedy_threshold(rows):
    m=len(rows[0]);return max(greedy(set(range(m))-{f},L) for f,L in enumerate(lists(rows)))
def check():
    c=0
    for n in range(4,17):
        k,e=divmod(n,2);S=TypeSolver(address_table(k,2,e))
        assert S.D==digits_needed(n,2)+1 and S.threshold(k)[0]==k and S.cost_one()==S.D-1;c+=1
        M=Model(address_table(k,2,e)); assert M.inverse(k)[0]==k
    print('one above the information bound:',c,'tables')
    c=0
    for q,D in [(2,3),(2,4),(2,5),(3,3),(3,4),(4,3),(5,3),(6,3)]:
        S=TypeSolver(address_table(q**(D-2),q)); assert S.D==D and S.threshold(q**(D-2))[0]==q**(D-2);c+=1
    print('answers-per-field bound attained:',c,'tables')
    c=0
    for m in range(3,9):
        for q in range(2,9):
            k=min(m-1,q); R=[r+tuple(r[-1:])*(m-1-k) for r in address_table(k,k,one_field=True)]
            S=TypeSolver(R); assert len(R[0])==m and S.D==3 and S.threshold(k)[0]==k;c+=1
    print('min(m-1,q) attained for D=3:',c,'pairs (m,q)')
    c={}; rng=random.Random(1)
    for h in (2,3,4,5):
        sets=[frozenset(x) for i in range(1,h+1) for x in combinations(range(h),i)]
        fams=[F for k in range(1,len(sets)+1) for F in combinations(sets,k)] if h<4 else [tuple(rng.sample(sets,rng.randint(2,7))) for _ in range(400)]
        for F in fams:
            if set().union(*F)!=set(range(h)):continue
            G=list(F)+[frozenset([h])]; R,L=cover_table(h+1,G); S=TypeSolver(R); t=cover_number(h+1,G)
            assert t==cover_number(h,F)+1 and S.D==L+2 and S.threshold(h+1)[0]==t;c[t]=c.get(t,0)+1
    print('binary reduction:',sum(c.values()),'set systems, thresholds',dict(sorted(c.items())))
if __name__=='__main__':check()
