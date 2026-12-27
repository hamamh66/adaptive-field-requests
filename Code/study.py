"""Budget audit on three-bit tables and the six catalogue scenarios."""
from frontier import *
import random,csv,statistics,time,sys,platform,os
os.chdir(Path(__file__).resolve().parent)
def save(name,data):
    with open(name+'.csv','w',newline='') as out:
        writer=csv.DictWriter(out,list(data[0]));writer.writeheader();writer.writerows(data)
def timed(fun):
    ts=[]
    for i in range(3):
        t=time.perf_counter_ns(); v=fun();ts.append(time.perf_counter_ns()-t)
    return v,round(statistics.median(ts)/1e6,4)
def audit():
    cases=0
    cube=list(product(range(2),repeat=3))
    for size in range(2,9):
        for R in combinations(cube,size):
            for c in [(1,1,1),(1,2,4)]:
                m=Model(R,c);k=size//2
                vs=[m.forward(b)[0] for b in range(1,k+1)]
                for d in range(1,m.D+1):
                    want=next(b for b,v in enumerate(vs,1) if v>=d)
                    assert m.inverse(k,d)[0]==want<=len(m.cert(d)[0])
                    cases+=1
    print('budget checks',cases)
def catalog():
    r=zones();data=[]
    for name,idx,c in [('geo',[1,2,3,4],[1]*4),('country',[0,1,2,3,4],[1]*5),('region',[7,0,1,2,3,4],[1]*6),('seconds',list(range(7)),[1]*7),('minutes2',[0,1,2,3,4],[1,1,2,1,2]),('country3',[0,1,2,3,4],[3,1,1,1,1])]:
        rows=sorted(tuple(a[i] for i in idx) for a in r)
        m=Model(rows,c); witness,edges=m.cert()
        (b,stats),t=timed(lambda:m.inverse(2))
        v=m.forward(1)[0]
        assert m.decision(2)[0]==b
        assert (v==m.D)==(b==1)
        keys=[j for j in m.blocks if not m.blocks[j] and m.cost[j]==m.D]
        data.append(dict(name=name,n=len(rows),m=len(idx),A1=v,D=m.D,b=b,cert=len(witness),edges=edges,keys=' '.join(map(str,keys)),rows=' '.join(map(str,witness)),nodes=stats['nodes'],peak=stats['peak'],ms=t))
        print(data[-1],flush=True)
    save('catalog',data)
if __name__=='__main__':
    print(sys.version,platform.platform(),platform.machine())
    audit();catalog()
