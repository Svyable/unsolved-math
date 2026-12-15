"""Batch 11 exact E8 split and composite-multiplicity sieve controls.

AI-assisted regression tooling, not a research cycle or independent review.
Sources: https://arxiv.org/abs/math/0203265 (plumbing correction term),
https://people.math.harvard.edu/~elkies/Misc/E8.pdf (rank-eight uniqueness),
https://arxiv.org/abs/1807.10310 (central-weight obstruction).

If v is characteristic of norm one in an integral unimodular lattice,
x = <x,v>v + (x-<x,v>v) splits the lattice integrally; the complement is
unimodular and even. In positive rank nine it is E8. The arithmetic below
checks the concrete Seifert certificate, not these external theorems.
For (2,3,q,r), q>1 coprime to 6, the weight-one condition forces the first
two normalized numerators to be 1. The last prefix numerator b satisfies
1 <= b < q/6, gcd(b,q)=1. Its unique residue r modulo 6q is
-(5q+6b)^(-1). Inclusion-exclusion counts these b by the Mobius sum
sum_{d|q} mu(d) floor(q/(6d)). This extends the prime-only count.
"""
from itertools import combinations
from math import gcd, prod


def gram(a, columns):
    return [[sum(x[i]*a[i][j]*y[j] for i in range(len(a)) for j in range(len(a)))
             for y in columns] for x in columns]


def determinant(a):
    # Fraction-free Bareiss elimination; pivoting handles singular matrices.
    m = [row[:] for row in a]
    sign, previous = 1, 1
    for k in range(len(m)-1):
        if m[k][k] == 0:
            pivot = next((i for i in range(k+1, len(m)) if m[i][k]), None)
            if pivot is None:
                return 0
            m[k], m[pivot] = m[pivot], m[k]
            sign = -sign
        p = m[k][k]
        for i in range(k+1, len(m)):
            for j in range(k+1, len(m)):
                numerator = p*m[i][j]-m[i][k]*m[k][j]
                assert numerator % previous == 0
                m[i][j] = numerator // previous
        for i in range(k+1, len(m)):
            m[i][k] = 0
        previous = p
    return sign*m[-1][-1]


def test_explicit_e8_splitting_basis():
    a = [[0]*9 for _ in range(9)]
    for i, w in enumerate((2,2,2,2,3,2,3,2,2)):
        a[i][i] = w
    for i,j in ((0,1),(0,2),(2,3),(0,4),(4,5),(0,6),(6,7),(7,8)):
        a[i][j] = a[j][i] = -1
    v = [6,3,4,2,2,1,3,2,1]
    unit = [[int(i==j) for i in range(9)] for j in range(9)]
    columns = [v] + [unit[j] for j in (0,1,2,3,5,7,8)]
    columns += [[x+y for x,y in zip(unit[4],unit[6], strict=True)]]
    assert abs(determinant([list(row) for row in zip(*columns, strict=True)])) == 1
    g = gram(a,columns)
    assert g[0] == [1]+[0]*8
    assert all(g[i][0]==0 for i in range(1,9))
    c = [row[1:] for row in g[1:]]
    assert all(c[i][i]%2==0 for i in range(8))
    assert all(determinant([row[:k] for row in c[:k]])>0 for k in range(1,9))
    assert determinant(c)==1


def prime_factors(n):
    result = []
    d = 2
    while d*d <= n:
        if n%d == 0:
            result.append(d)
            while n%d == 0:
                n //= d
        d += 1
    if n>1:
        result.append(n)
    return result


def survivor_count(q):
    ps = prime_factors(q)
    return sum((-1)**k * (q//(6*prod(ds)))
               for k in range(len(ps)+1) for ds in combinations(ps,k))


def test_composite_residue_sieve():
    for q in range(5,301):
        if gcd(q,6)!=1:
            continue
        m=6*q
        predicted={-pow(5*q+6*b,-1,m)%m for b in range(1,q//6+1) if gcd(b,q)==1}
        direct={r for r in range(1,m) if gcd(r,m)==1 and
                sum((-pow(r*(m//x),-1,x)%x)*(m//x) for x in (2,3,q))<m}
        assert predicted==direct
        assert survivor_count(q)==len(direct)


def test_composite_examples():
    assert survivor_count(25)==4
    assert survivor_count(35)==4
    assert survivor_count(49)==7
    assert survivor_count(77)==10
