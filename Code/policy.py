"""Return a minimum key or an adaptive policy for unit cost D=3."""
from sharp import Model,triples,zones

def planner(rows):
    m=Model(rows)
    if m.D!=3:raise ValueError('Requires minimum key size 3')
    tau=list(map(len,triples(rows)))
    first=tau.index(max(tau))
    key=next(tuple(i for i in range(m.m) if j>>i&1) for j in m.blocks if not m.blocks[j] and m.cost[j]==3)
    def ask(ids):
        if not ids:raise ValueError('Empty batch')
        if len(ids)>=max(tau):return key
        answers={rows[i][first] for i in ids}
        blocks=[a for a in m.blocks[1<<first] if rows[a[0]][first] in answers]
        if not blocks:return (first,)
        second=next(g for g in range(m.m) if g!=first and all(len({rows[i][g] for i in a})==len(a) for a in blocks))
        return first,second
    return max(tau),ask
if __name__=='__main__':
    rows=sorted(x[1:5] for x in zones())
    k,ask=planner(rows)
    for i,r in enumerate(rows):
        js=ask([i])
        assert len(js)<=2 and sum(all(x[j]==r[j] for j in js) for x in rows)==1
    key=ask([0,1])
    assert k==2 and len(key)==3 and len({tuple(r[j] for j in key) for r in rows})==len(rows)
    print(len(rows),'single queries verified, fixed key',key)
