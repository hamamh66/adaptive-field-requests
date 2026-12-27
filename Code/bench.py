"""Timing of the exact solvers on generated and catalogue tables.  H. Hamam, MIT.
Solver order is shuffled per table; each entry is the median of three fresh calls (ms)."""
from study import *
from compress import TypeSolver
def race(m,t,K,order,full):
    jobs={'back':lambda:m.inverse(K)[0],'fwd':lambda:m.decision(K)[0],'type':lambda:t.threshold(K)[0]}
    if full:
        def run(cap):
            for j in range(1,K+1):
                if m.forward(j,cap)[0]==m.D:return j
            return K+1
        jobs.update(raw=lambda:run(False),cap=lambda:run(True))
    names=list(jobs);order.shuffle(names);ms={};ans=set()
    for k in names:v,ms[k]=timed(jobs[k]);ans.add(v)
    assert len(ans)==1; return ans.pop(),{k:ms[k] for k in jobs}
def synth():
    rng=random.Random(260606);order=random.Random(1);data=[]
    for arity in (2,3):
        for h in range(4,9):
            universe=list(product(range(arity),repeat=h))
            for i in range(12):
                r=sorted(rng.sample(universe,12));c=[1]*h if i%2==0 else [rng.randint(1,5) for f in range(h)]
                m,prep=timed(lambda:Model(r,c));t=TypeSolver(r,c)
                b,ms=race(m,t,6,order,True);w,_=m.cert()
                data.append(dict(arity=arity,m=h,rep=i,cost=' '.join(map(str,c)),D=m.D,threshold=b,cert=len(w),prep=prep,**ms))
    save('synthetic',data)
def scale():
    rng=random.Random(606);order=random.Random(2);data=[];base=[x[:5] for x in zones()]
    for n in (32,64,128,256,418):
        for i in range(8 if n<418 else 1):
            r=sorted(rng.sample(base,n));m,prep=timed(lambda:Model(r));t=TypeSolver(r)
            b,ms=race(m,t,4,order,False)
            data.append(dict(n=n,rep=i,D=m.D,threshold=b,prep=prep,types=len(t.desc)-1,peak=m.inverse(4)[1]['peak'],**ms))
    save('scaling',data)
if __name__=='__main__':
    print(sys.version,platform.platform(),platform.machine());synth();scale()
