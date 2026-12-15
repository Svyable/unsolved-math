"""Exact d-invariant intake controls, AI-assisted, 2026-12-06.
Seetharaman--Yue--Zhu https://arxiv.org/abs/2110.13405 Thms 3.1, 4.1,
4.2 (printed formula has e=-1/P); Lidman--Tweedy
https://arxiv.org/abs/1707.09648 Lemma 3.2 and Props 4.1, 4.4 include
regular fibers (multiplicity 1). Issa--McCoy
https://arxiv.org/abs/1807.10310 Cor 3 excludes e_abs>1 when d=0.
Lee--Savk https://arxiv.org/abs/2508.15384 Q1.4 is the rational target;
K3 problem list (2026), 4.58(a), p237 is the integral target. Neither
is solved here. No Lean acceptance or independent human review.
"""
from fractions import Fraction as F
from math import gcd, prod


def normalized(a):
    p = prod(a)
    b = tuple(-pow(p // x, -1, x) % x for x in a)
    e, rem = divmod(1 + sum(y * (p // x) for x, y in zip(a, b, strict=True)), p)
    assert rem == 0
    return p, b, e


def shift(a):
    p, b, _ = normalized(a)
    n = (len(a) - 2) * p - sum(p // x for x in a)
    s = sum(F(sum((2*i-x)*(2*(i*y % x)-x) for i in range(1, x)), 4*x*x)
            for x, y in zip(a, b, strict=True))
    return (5 - F(n*n+1, p) - 12*s) / 4


def correction(a):
    p, b, e = normalized(a)
    n = (len(a)-2)*p - sum(p//x for x in a)
    t = low = 0
    for i in range(max(0, n+1)):
        t += 1 + e*i - sum((i*y+x-1)//x for x,y in zip(a,b, strict=True))
        low = min(low,t)
    d = shift(a)-2*low
    assert d.denominator == 1 and d >= 0 and d % 2 == 0
    return int(d)


def cf(a,b):
    out = []
    while b:
        x = (a+b-1)//b
        out.append(x)
        a,b = b,x*b-a
    return out


def plumbing(a):
    _, b, e = normalized(a)
    legs = [cf(x,y) for x,y in zip(a,b, strict=True)]
    n = 1+sum(map(len,legs))
    A = [[0]*n for _ in range(n)]
    A[0][0] = e
    i = 1
    for leg in legs:
        prev = 0
        for w in leg:
            A[i][i] = w
            A[i][prev] = A[prev][i] = -1
            prev,i = i,i+1
    return A


def solve(A,b):
    B = [[F(x) for x in row]+[F(y)] for row,y in zip(A,b, strict=True)]
    for i in range(len(B)):
        pivot = B[i][i]
        assert pivot > 0
        B[i] = [x/pivot for x in B[i]]
        for j in range(len(B)):
            if i != j:
                q = B[j][i]
                B[j] = [x-q*y for x,y in zip(B[j],B[i], strict=True)]
    return [row[-1] for row in B]


def test_atlas():
    expected = {7:{1:0},11:{53:0},13:{1:0,67:0},17:{41:0,65:0},
                19:{1:0,49:0,79:0},23:{65:2,83:0,113:0},
                35:{29:0,137:2,173:0,191:2},
                37:{1:0,43:0,127:0,151:0,187:0,205:4},
                41:{17:0,29:0,107:0,179:2,197:0,239:6}}
    for q, row in expected.items():
        m = 6*q
        reps = [(r,r if r>1 else r+m) for r in range(1,m) if gcd(r,m)==1]
        got = {r:correction((2,3,q,s)) for r,s in reps
               if normalized((2,3,q,s))[2]==1}
        assert got == row


def test_periods_and_controls():
    for a,d in [((2,3,5),2),((2,3,7),0),((2,3,5,7),2),
                ((3,7,10),2),((4,5,9),2),((2,3,7,43),0),
                ((2,3,23,65),2),((2,3,41,239),6)]:
        assert correction(a)==d
        assert correction((*a[:-1], a[-1] + prod(a[:-1])))==d
        A = plumbing(a)
        k = [A[i][i]-2 for i in range(len(A))]
        assert (len(A)-sum(x*y for x,y in zip(k,solve(A,k), strict=True)))/4==shift(a)


def test_regular_fiber_stable_split():
    # With prefix product M, append r=kM+1 and numerator k; the new
    # leg is [M+1,2,...,2]. Integral projection using A^-1 e_0
    # makes the first new diagonal entry 1, then peel down the chain.
    for a in ((2,3,5),(2,3,7),(3,5,7),(2,3,7,43)):
        A = plumbing(a)
        m = prod(a)
        v = solve(A,[1]+[0]*(len(A)-1))
        assert v[0]==m and all(x.denominator==1 for x in v)
        for k in (1,2,3,5):
            r = k*m+1
            _,b,e = normalized((*a, r))
            assert b[-1]==k and b[:-1]==normalized(a)[1]
            assert e==normalized(a)[2]
            assert cf(r,k)==[m+1]+[2]*(k-1)
            assert cf(r,k)[0]-v[0]==1
            # Reflected family has complementary central weight.
            assert normalized((*a, k * m - 1))[2]+e==len(a)+1
