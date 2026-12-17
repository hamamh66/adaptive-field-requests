"""Exact audit of the distinct-target theorem. H. Hamam."""
from itertools import permutations, combinations, product
from functools import lru_cache
from check import solve

def injective(rows,b,cost):
    """Solve directly on ordered assignments without replacement."""
    assert 1 <= b <= len(rows) and len(cost)==len(rows[0])
    @lru_cache(None)
    def visit(candidates):
        if len(candidates)==1:
            return 0
        values=[]
        for f,price in enumerate(cost):
            buckets={}
            for assignment in candidates:
                response=tuple(rows[r][f] for r in assignment)
                buckets.setdefault(response,[]).append(assignment)
            if len(buckets)>1:
                values.append(price+max(visit(tuple(v)) for v in buckets.values()))
        return min(values)
    ans=visit(tuple(permutations(range(len(rows)),b)))
    visit.cache_clear()
    return ans

def compare_models():
    for costs in [(1,1,1),(1,2,4)]:
        count=0
        for n in range(2,9):
            for rows in combinations(list(product((0,1),repeat=3)),n):
                for b in range(1,(n if n<=5 else n//2)+1):
                    result=injective(rows,b,costs)
                    unrestricted=solve(rows,b,costs)[0]
                    assert result==unrestricted,(rows,b,costs,result,unrestricted)
                    count+=1
        print(costs,count,'distinct-target comparisons passed.')

if __name__=='__main__':
    compare_models()
