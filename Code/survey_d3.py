"""Survey tables with D=3 and a threshold above one: greedy switching point and random batches at b*.
H. Hamam, MIT.   python survey_d3.py PATH_TO_CSV_FOLDER"""
import csv,sys,random
from pathlib import Path
from survey import load
from extremes import greedy_threshold
from random_batches import Batch
files={p.parent.name+'/'+p.stem:p for p in Path(sys.argv[1]).rglob('*.csv') if not p.name.startswith('._')}
out=[]
for r in csv.DictReader(open('survey.csv')):
    if r['D']!='3' or not r['threshold']:continue
    R=load(files[r['table']])[1]; b=int(r['threshold']); g=greedy_threshold(R); assert g>=b
    rec=dict(table=r['table'],records=len(R),fields=len(R[0]),threshold=b,greedy=g,safe='',guarded='',fixed='')
    if b>1:
        B=Batch(R); usable=sorted({f for K in B.keys for f in K}); rng=random.Random(2712)
        rec['safe']=round(max(float(B.safe(f,b)) for f in usable),4)
        rec['guarded']=round(min(B.guarded(f,b,20000,rng)[0] for f in usable),4); rec['fixed']=round(float(B.fixed(b)[0]),4)
    out.append(rec)
    if b>1:print(rec,flush=True)
with open('survey_d3.csv','w',newline='') as f:
    w=csv.DictWriter(f,list(out[0]),lineterminator='\n');w.writeheader();w.writerows(out)
