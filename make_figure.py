import sys; sys.path.insert(0,'.')
from check import solve, instance
from itertools import product, combinations
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def sharp(n):
    k=n//2; d=(k+n%2-1).bit_length()
    return [tuple((r//2>>i)&1 for i in range(d))+tuple(int(r==2*j+1) for j in range(k)) for r in range(n)]
fams={'Binary extremal, $n=10$':sharp(10),'Selector family, $k=5$':instance(5),'Full cube $\\{0,1\\}^3$':list(product((0,1),repeat=3))}
fig,ax=plt.subplots(1,2,figsize=(7,2.6))
for (lab,rows),m in zip(fams.items(),'osd'):
    bs=range(1,6); r=[solve(rows,b) for b in bs]; D=r[0][1]; w=r[0][2]
    ax[0].plot(bs,[x[0]/D for x in r],marker=m,label=f'{lab} ($w={w}$)'); print(lab,[x[0] for x in r],D,w)
ax[0].axhline(1,color='k',lw=.6,ls='--'); ax[0].set_xlabel('Batch size $b$'); ax[0].set_ylabel('$A_b/D$'); ax[0].legend(fontsize=6.5); ax[0].set_title('(a) Cost curves',fontsize=9)
g={}
for n in range(2,9):
  for rows in combinations(list(product((0,1),repeat=3)),n):
    c=[solve(rows,b) for b in range(1,n//2+1)]; D,w=c[0][1],c[0][2]
    bs=[x[0] for x in c].index(D)+1; g[w-bs]=g.get(w-bs,0)+1
ax[1].bar(list(g),list(g.values()),color='gray'); ax[1].set_xlabel('$w(R)-b^\\ast$'); ax[1].set_ylabel('Tables'); ax[1].set_title('(b) 247 three-bit tables',fontsize=9)
for k,v in g.items(): ax[1].text(k,v+2,str(v),ha='center',fontsize=7)
plt.tight_layout(); plt.savefig('cost_curves.pdf'); print(g)
