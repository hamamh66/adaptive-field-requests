"""Rebuild Figures 2-4 from the CSV files.  H. Hamam, MIT.  Requires Matplotlib."""
import csv,statistics
from collections import Counter
from itertools import product
from pathlib import Path
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from frontier import Model
from extremes import address_table
OUT=Path(__file__).resolve().parent.parent/'Figures'
BLUE,ORANGE,GREEN,GREY='#1c496b','#cf541f','#138274','#7b8790'
plt.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#8896a0',
 'pdf.fonttype':42,'axes.titlesize':9.5,'axes.titleweight':'bold','axes.titlelocation':'left','legend.frameon':False,'legend.fontsize':8})
def read(n):return list(csv.DictReader(open(Path(__file__).with_name(n+'.csv'))))
def save(fig,n):OUT.mkdir(exist_ok=True);fig.savefig(OUT/(n+'.pdf'),metadata={'Author':'H. Hamam','Creator':None,'Producer':None});plt.close(fig)
def grid(ax,axis='y'):ax.set_axisbelow(True);ax.grid(axis=axis,color='#dae1e5',lw=.6);ax.tick_params(length=2)
def costs():
    fig,(a,b)=plt.subplots(1,2,figsize=(7.2,2.75),layout='constrained')
    selector=[(g,)+tuple(v if g==j else 0 for j in range(5)) for g in range(5) for v in range(1,7)]
    for R,l,c,m,ls in [(address_table(5),'Address table, 10 rows',BLUE,'o','-'),(selector,'Selector, 5 groups',ORANGE,'s','--'),(list(product((0,1),repeat=3)),'Three-bit cube',GREEN,'^',':')]:
        M=Model(R);y=[M.forward(x)[0]/M.D for x in range(1,6)]
        a.plot(range(1,6),y,color=c,marker=m,ls=ls,label=l,lw=1.7,ms=4.5,mfc='white' if m=='^' else c)
    a.set(xticks=range(1,6),ylim=(.33,1.06),xlabel='Number of targets  $b$',ylabel='Relative cost  $A_b/D$',title='(a)  Exact worst-case costs')
    a.legend(loc='lower right');grid(a)
    rows=[{k:int(v) for k,v in r.items()} for r in read('census')]
    for i,(m,c,h) in enumerate([(3,GREEN,''),(4,ORANGE,'///'),(5,BLUE,'...')]):
        T=sum(r['tables'] for r in rows if r['fields']==m)
        y=[100*sum(r['tables'] for r in rows if r['fields']==m and r['threshold']==t)/T for t in range(1,5)]
        xs=[j+(i-1)*.27 for j in range(4) if y[j]];b.bar(xs,[v for v in y if v],width=.25,color=c,hatch=h,edgecolor='white',lw=.25,label=f'{m} fields ({T:,})')
        for x,v in zip(xs,[v for v in y if v]):b.annotate(f'{v:.2g}',(x,v),ha='center',va='bottom',fontsize=6.5,xytext=(0,1),textcoords='offset points')
    b.set(yscale='log',ylim=(1e-3,3e5),xticks=range(4),xticklabels=range(1,5),xlabel=r'Threshold  $b^\ast$',ylabel='Share of tables (%)',title='(b)  All binary tables')
    b.legend(loc='upper right',title=None);grid(b);save(fig,'Costs_Census')
def performance():
    fig,(a,b)=plt.subplots(1,2,figsize=(7.2,2.85),layout='constrained')
    s=read('scaling');ns=[32,64,128,256,418]
    for k,l,c,m in [('fwd','Forward (Fwd)',BLUE,'o'),('back','Backward (Back)',ORANGE,'s'),('type','Block types (Type)',GREEN,'^')]:
        a.plot(range(5),[statistics.median(float(x[k]) for x in s if int(x['n'])==n) for n in ns],label=l,marker=m,color=c,ms=4.5)
    a.set(xticks=range(5),xticklabels=ns,xlabel='Catalogue rows',yscale='log',ylabel='Median time (ms)',title='(a)  Catalogue subsets');a.legend();grid(a)
    h=read('hard');N=len(h)
    for k,l,c,ls in [('type','Type',GREEN,'-'),('back','Back',ORANGE,'--'),('fwd','Fwd',BLUE,':')]:
        t=sorted(float(x[k]) for x in h if x[k]);b.step([t[0]]+t+[2e4],[0]+list(range(1,len(t)+1))+[len(t)],where='post',color=c,ls=ls,lw=1.8,label=f'{l}  ({len(t)} solved)')
    b.axhline(N,color=GREY,lw=.8);b.annotate(f'{N} tables',(b.get_xlim()[0],N),xytext=(3,2),textcoords='offset points',fontsize=7.5,color=GREY)
    b.set(xscale='log',ylim=(0,N*1.12),xlabel='Time limit per table (ms)',ylabel='Tables solved',title='(b)  Public tables with $b^\\ast>1$');b.legend(loc='lower right');grid(b);save(fig,'Performance')
def practice():
    fig,(a,b,c)=plt.subplots(1,3,figsize=(7.4,2.75),layout='constrained',gridspec_kw={'width_ratios':[1.25,1,1]})
    q=[r for r in read('survey') if r['status']=='solved' and int(r['D'])>2];n=Counter((int(r['D']),int(r['threshold'])) for r in q)
    mx=max(n.values())
    for (d,t),k in n.items():
        a.add_patch(plt.Rectangle((d-.5,t-.5),1,1,fc=plt.cm.Blues(.12+.75*(k/mx)**.4),ec='white'));a.text(d,t,k,ha='center',va='center',fontsize=8,color='white' if (k/mx)**.4>.55 else '#1a2a35')
    D=range(3,max(x for x,_ in n)+1);T=range(1,max(t for _,t in n)+1)
    a.set(xlim=(2.5,D[-1]+.5),ylim=(.5,T[-1]+.5),xticks=D,yticks=T,xlabel='Fixed key size  $D$',ylabel=r'Threshold  $b^\ast$',title='(a)  Public tables');a.tick_params(length=2)
    r=read('random_batches');x=[int(v['b']) for v in r]
    b.plot(x,[100*float(v['safe']) for v in r],color=BLUE,marker='o',ms=3.5);b.axvline(2,color=GREY,ls='--',lw=1);b.annotate(r'$b^\ast=2$',(2,6),xytext=(4,0),textcoords='offset points',color=GREY,fontsize=8)
    b.set(ylim=(0,104),xticks=[1,5,10,15,20],xlabel='Random targets  $b$',ylabel='Batches with a safe\nsecond request (%)',title='(b)  Certified saving');grid(b)
    for k,l,co,m in [('fixed','Fixed key',ORANGE,'s'),('guarded','Guarded policy',BLUE,'o')]:c.plot(x,[float(v[k]) for v in r],color=co,marker=m,ms=3.5,label=l)
    c.axhline(3,color=GREY,ls='--',lw=1);c.annotate('worst case of both',(20,3),ha='right',xytext=(0,-10),textcoords='offset points',color=GREY,fontsize=7.5)
    c.set(ylim=(1.6,3.08),xticks=[1,5,10,15,20],xlabel='Random targets  $b$',ylabel='Mean requests',title='(c)  With early stopping');c.legend(loc='center right',bbox_to_anchor=(1,.62));grid(c);save(fig,'Practice')
if __name__=='__main__':
    import sys
    for k in sys.argv[1:] or ['costs','performance','practice']:globals()[k]()
