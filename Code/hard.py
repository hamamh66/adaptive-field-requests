"""Backward, forward and type-based search on the survey tables whose threshold exceeds one.
H. Hamam, MIT.   python hard.py PATH_TO_CSV_FOLDER     (20 s limit per solver and table)"""
import csv,sys,signal,time,resource
from pathlib import Path
from frontier import Model
from survey import load,late,Late,isolated
from compress import TypeSolver
LIMIT=20;K=12
def one(job):
    name,path,key=job; R=load(path)[1]; signal.signal(signal.SIGALRM,late); resource.setrlimit(resource.RLIMIT_AS,(3*2**30,)*2)
    try:
        if key=='type':T=TypeSolver(R);fun=lambda:T.threshold(K)[0]
        else:
            M=Model(R);fun=(lambda:M.inverse(K)[0]) if key=='back' else (lambda:M.decision(K)[0])
        signal.alarm(LIMIT);t=time.perf_counter();v=fun();ms=round(1e3*(time.perf_counter()-t),2);signal.alarm(0)
        return name,len(R),key,v,ms
    except (Late,MemoryError):return name,len(R),key,'',''
if __name__=='__main__':
    files={p.parent.name+'/'+p.stem:p for p in Path(sys.argv[1]).rglob('*.csv') if not p.name.startswith('._')}
    todo=[r for r in csv.DictReader(open('survey.csv')) if r['threshold'] and int(r['threshold'])>1]
    jobs=[(r['table'],files[r['table']],k) for r in todo for k in ('type','back','fwd')]; want={r['table']:int(r['threshold']) for r in todo}; out={}
    for name,n,key,v,ms in isolated(one,jobs,lambda j:(j[0],'',j[2],'','')):
        assert v in ('',want[name]); rec=out.setdefault(name,dict(table=name,records=n)); rec[key]=ms
        if len(rec)==5:print(rec,flush=True)
    with open('hard.csv','w',newline='') as f:
        w=csv.DictWriter(f,['table','records','type','back','fwd'],lineterminator='\n');w.writeheader();w.writerows(out.values())
