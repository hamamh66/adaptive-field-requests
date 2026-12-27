from study import *
from math import comb
def extremal(m,d):
    return [tuple((k,-1 if i in J else bit) for i in range(m))
            for k,J in enumerate(combinations(range(m),d-1)) for bit in (0,1)]
def triples(rows):
    # Unit cost, D=3. Each first-field block covers the second tests that fail in it.
    model=Model(rows);assert model.D==3 and set(model.c)=={1}
    answer=[];m=model.m
    for f in range(m):
        dp={0:()}
        for a in model.blocks[1<<f]:
            mask=sum(1<<i for i in range(m) if i!=f and len({rows[k][i] for k in a})<len(a))
            for x,v in list(dp.items()):
                if x|mask not in dp or len(dp[x|mask])>len(v)+1:dp[x|mask]=v+(rows[a[0]][f],)
        answer.append(dp[((1<<m)-1)^(1<<f)])
    return answer
def test():
    for m in range(2,9):
        for d in range(2,m+1):
            r=extremal(m,d);model=Model(r)
            k=comb(m-1,d-2)
            assert model.D==d and model.inverse(k)[0]==k
            if d==3:assert max(map(len,triples(r)))==k
            print(m,d,len(r),k,flush=True)
    print('geo',triples(sorted(x[1:5] for x in zones())))
    rng=random.Random(606);base=[x[:5] for x in zones()]
    for n in (32,64,128,256,418):
        for i in range(8 if n<418 else 1):
            r=sorted(rng.sample(base,n));model=Model(r)
            if model.D==3:
                k=max(map(len,triples(r)))
                assert model.inverse(4)[0]==k==model.decision(4)[0]
                print('zone',n,i,k)
if __name__=='__main__':test()
