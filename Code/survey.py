"""Thresholds on a public collection of tables.  H. Hamam, MIT.

  pip download pydataset==0.2.0 --no-deps && extract resources.tar.gz
  python survey.py PATH_TO_CSV_FOLDER

The rules do not depend on the computed thresholds: every CSV of the collection is read, the
leading row-name column is dropped, every other column is a unit-cost field compared as an exact
string (a missing entry is a value), constant columns and columns inducing the same partition as an
earlier one are removed, and repeated records are kept once.  A table with exactly the same
remaining records as an earlier one is skipped.  Tables with 4 to 5000 distinct records and 3 to 12
remaining fields are eligible.  Each solve is limited to LIMIT seconds
and MEMORY bytes."""
import csv,sys,signal,time,hashlib,resource
from multiprocessing import Process,Pipe
from pathlib import Path
from compress import TypeSolver
LIMIT=240; K=12; MEMORY=3*2**30
class Late(Exception):pass
def late(*_):raise Late
def load(path):
    with open(path,encoding='utf-8',errors='replace',newline='') as f:rows=list(csv.reader(f))
    if len(rows)<2:return [],[]
    head=rows[0][1:]; body=[tuple(x[1:]) for x in rows[1:] if len(x)==len(rows[0])]
    keep=[];seen=set()
    for j in range(len(head)):
        code={}; part=tuple(code.setdefault(x[j],len(code)) for x in body)
        if len(code)>1 and part not in seen:seen.add(part);keep.append(j)
    return [head[j] for j in keep],sorted({tuple(x[j] for j in keep) for x in body})
def work(job):
    name,m,R=job; n=len(R); signal.signal(signal.SIGALRM,late); resource.setrlimit(resource.RLIMIT_AS,(MEMORY,MEMORY))
    rec=dict(table=name,records=n,fields=m,status='excluded',D='',A1='',threshold='',types='',states='',ms='')
    if 4<=n<=5000 and 3<=m<=12:
        signal.alarm(LIMIT); t=time.perf_counter()
        try:
            S=TypeSolver(R); rec['D']=S.D
            if S.D<=2: rec.update(A1=S.D,threshold=1,status='solved')
            else:
                b,info=S.threshold(K); ms=round(1e3*(time.perf_counter()-t),2)
                rec.update(threshold=b,status='solved' if b<=K else 'censored',ms=ms,**info)
                rec['A1']=S.D if b==1 else S.cost_one()
        except (Late,MemoryError):rec['status']='limit'
        signal.alarm(0)
    return rec
def child(fun,job,pipe):pipe.send(fun(job));pipe.close()
def isolated(fun,jobs,failed,workers=2):
    """Yield fun(job) in order, one process per job.  A process that dies yields failed(job)."""
    active=[];jobs=iter(jobs)
    def start():
        for job in jobs:
            here,there=Pipe(False);p=Process(target=child,args=(fun,job,there));p.start();there.close();active.append((job,p,here));return
    for _ in range(workers):start()
    while active:
        job,p,pipe=active.pop(0)
        try:rec=pipe.recv()
        except EOFError:rec=failed(job)
        p.join();start();yield rec
def lost(job):
    S=TypeSolver(job[2])
    return dict(table=job[0],records=len(job[2]),fields=job[1],status='limit',D=S.D,A1='',threshold='',types='',states='',ms='')
def main(folder,out='survey.csv'):
    jobs=[];seen=set();count=[0,0]
    for p in sorted(Path(folder).rglob('*.csv')):
        if p.name.startswith('._') or p.parent.name=='rdata':continue
        count[0]+=1; head,R=load(p); key=hashlib.sha256(repr(R).encode()).digest()
        if key in seen:count[1]+=1;continue
        seen.add(key); jobs.append((p.parent.name+'/'+p.stem,len(head),R))
    print(count[0],'tables',count[1],'duplicates')
    data=[]
    for rec in isolated(work,jobs,lost):
        data.append(rec)
        if rec['D'] and rec['D']>2 or rec['status']=='limit':print(rec,flush=True)
    with open(out,'w',newline='') as f:
        w=csv.DictWriter(f,list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
if __name__=='__main__':main(sys.argv[1])
