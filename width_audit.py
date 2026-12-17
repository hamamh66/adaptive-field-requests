"""Verify the independent-set reduction for all simple labelled graphs of order 1 to 5.
H. Hamam, MIT (see LICENSE). Requires Python 3.9+ only.
"""
from functools import lru_cache
from itertools import combinations

def table(n, edges):
    # Each vertex gives a pair of rows. Last field is a unique row identifier.
    return [tuple(1 if x == i else 2+r if (min(i,x),max(i,x)) in edges
                  else 0 for i in range(n)) + (r,)
            for r in range(2*n) for x in [r//2]]

def width(rows):
    @lru_cache(None)
    def search(indices):
        if len(indices)<2:
            return 0
        best=1
        for f in range(len(rows[0])):
            blocks={}
            for r in indices:
                blocks.setdefault(rows[r][f],[]).append(r)
            if len(blocks)>1:
                best=max(best,sum(search(tuple(B)) for B in blocks.values()))
        return best
    return search(tuple(range(len(rows))))

def independence(n, edges):
    for size in range(n,0,-1):
        for subset in combinations(range(n),size):
            if edges.isdisjoint(combinations(subset,2)):
                return size

if __name__=='__main__':
    total=0
    for n in range(1,6):
        pairs=list(combinations(range(n),2))
        count=0
        for mask in range(1<<len(pairs)):
            edges={e for i,e in enumerate(pairs) if mask>>i&1}
            w=width(table(n,edges))
            a=independence(n,edges)
            if w!=a:
                raise AssertionError((n,edges,w,a))
            count+=1
        total+=count
        print(n,count)
    print(total,'graphs checked, all widths equal independence numbers.')
