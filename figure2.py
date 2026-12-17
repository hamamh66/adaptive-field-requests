"""Rebuild the letter's Figure 2. H. Hamam, MIT. Requires Matplotlib."""
from pathlib import Path
import sys,csv
from collections import Counter
from itertools import product
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
P=Path(__file__).resolve().parent

from check import solve,instance
def binary(k):
    d=(k-1).bit_length()
    return [tuple((i>>j)&1 for j in range(d))+tuple(int(i==j and b) for j in range(k))
            for i in range(k) for b in (0,1)]
groups=['2x2x2','2x2x2x2','2x3x3']
gaps={x:Counter() for x in groups}
with (P/'census.csv').open() as f:
    for row in csv.DictReader(f):
        gaps[row['alphabet']][min(5,int(row['width'])-int(row['threshold']))]+=int(row['tables'])
assert [sum(gaps[k].values()) for k in groups]==[247,65519,262125]
plt.rcParams.update({'font.size':9,'axes.spines.right':False,'axes.spines.top':False,
                     'axes.edgecolor':'#8896a0','pdf.fonttype':42})
fig,(a,b)=plt.subplots(1,2,figsize=(9.0,2.72),gridspec_kw={'width_ratios':[1,1.35]})
colors=['#1c496b','#cf541f','#138274']
for ax in (a,b):
    ax.set_axisbelow(True);ax.grid(axis='y',color='#dae1e5',linewidth=.6)
    ax.tick_params(length=2)
for i,(name,rows) in enumerate([('Binary pairs, 10 rows',binary(5)),('Selector, 5 groups',instance(5)),('Full three-bit cube',list(product((0,1),repeat=3)))]):
    costs=[solve(rows,j) for j in range(1,6)]
    a.plot(range(1,6),[v/d for v,d,_,_ in costs],color=colors[i],marker='os^'[i],
           ls=['-','--',':'][i],markerfacecolor='white' if i==2 else colors[i],label=name,lw=1.7,ms=4)
a.set(xticks=range(1,6),ylim=(.34,1.06),xlabel='Number of targets  $b$',ylabel='Relative cost  $A_b/D$')
a.legend(frameon=False,fontsize=8,loc='lower right')
a.set_title('(a)  Exact worst-case costs',loc='left',fontsize=10,weight='bold')
for i,(k,label) in enumerate(zip(groups,['3 binary','4 binary','1 binary + 2 ternary'])):
    data=gaps[k];N=sum(data.values())
    b.bar([j+(i-1)*.26 for j in range(6)],[100*data[j]/N for j in range(6)],width=.245,
          color=colors[i],label=f'{label}  ({N:,})',hatch=['','///','...'][i],edgecolor='white',linewidth=.25)
b.set(xlabel=r'Width minus first saturating size  $w(R)-b^\ast$',ylabel='Share of tables',xticks=range(6),ylim=(0,57))
b.set_xticklabels(['0','1','2','3','4','5+'])
b.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
b.legend(frameon=False,fontsize=8,loc='upper right')
b.set_title('(b)  All row subsets with at least two rows',loc='left',fontsize=10,weight='bold')
fig.tight_layout(w_pad=1.7,pad=.5)
fig.savefig(P/'figure2.pdf',metadata={'Author':'H. Hamam','CreationDate':None})
