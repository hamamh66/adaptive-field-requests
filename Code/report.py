"""Print the numbers quoted in the article from the CSV files.  H. Hamam, MIT."""
import csv,statistics
from collections import Counter
rd=lambda n:list(csv.DictReader(open(n+'.csv')))
med=lambda q,k:round(statistics.median(float(x[k]) for x in q),4)
def report():
    for m in '345':
        q=[r for r in rd('census') if r['fields']==m];T=sum(int(r['tables']) for r in q);h=Counter()
        for r in q:h[int(r['threshold'])]+=int(r['tables'])
        print(m,'binary fields:',T,'tables, thresholds',dict(h),'saving %.2f%%'%(100-100*h[1]/T))
    q=rd('synthetic');print('generated tables:',Counter(r['threshold'] for r in q),'static witness exact',sum(r['cert']==r['threshold'] for r in q))
    print(' Back < Fwd on',sum(float(r['back'])<float(r['fwd']) for r in q),' Type < Prep+Fwd on',sum(float(r['type'])<float(r['prep'])+float(r['fwd']) for r in q))
    for n in ('256','418'):
        z=[r for r in rd('scaling') if r['n']==n];print(' catalogue rows',n,{k:med(z,k) for k in ('fwd','back','type','peak','types')})
    s=rd('survey');q=[r for r in s if r['status']=='solved'];h=[r for r in q if int(r['D'])>2];p=[r for r in h if int(r['threshold'])>1]
    print('survey:',Counter(r['status'] for r in s),'D>=3 solved',len(h),'saving',len(p),'thresholds',dict(sorted(Counter(int(r['threshold']) for r in h).items())))
    d=rd('survey_d3');e=[r for r in d if r['safe']]
    print(' D=3:',len(d),'greedy exact',sum(r['greedy']==r['threshold'] for r in d),'safe median',med(e,'safe'),'gain median',round(statistics.median(float(r['fixed'])-float(r['guarded']) for r in e),3))
    t=rd('hard');print('solved within 20 s of',len(t),{k:sum(bool(r[k]) for r in t) for k in ('type','back','fwd')})
if __name__=='__main__':report()
