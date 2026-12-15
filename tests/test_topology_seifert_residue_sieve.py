"""Exact residue sieve for normalized Seifert integral homology spheres.
AI-assisted intake tooling, not an independent review or research cycle.
OS plumbing formula: https://arxiv.org/abs/math/0203265 (Cor. 1.4).
Elkies: https://arxiv.org/abs/math/9906019. For a negative-definite star
with unimodular A=-Q and at most one bad vertex, d=(rank-min_char_norm)/4.
Hence d=0 iff A is standard diagonal. Searching this same lattice for a
Donaldson obstruction after d=0 is redundant. This is not a filling theorem.
Issa--McCoy https://arxiv.org/abs/1807.10310 gives the central-weight screen.
Lee--Savk https://arxiv.org/abs/2508.15384 Question 1.4 is the smooth target;
Etnyre--Ozbagci--Tosun https://arxiv.org/abs/2408.09292 excludes symplectic
fillings for Sigma(p,q,pqn+1) except the (2,3) case, not smooth fillings.

For fixed pairwise coprime prefix a, M=prod(a), gcd(r,M)=1, r>1,
put b_i=-(r*M/a_i)^(-1) mod a_i and T=sum(b_i*M/a_i).
T is a unit modulo M, since each a_i divides every other summand.
If h is the least positive inverse of r modulo M, T=-h mod M.
The last numerator is (h*r-1)/M, hence e=(T+h)/M=ceil(T/M).
The CRT gives a bijection between units r mod M and all tuples b_i
of units mod a_i. Replacing r by -r replaces b_i by a_i-b_i,
so e(r)+e(-r)=len(a)+1. In particular half the residues survive for
triples. An e=1 residue exists iff sum(1/a_i)<1 (take all b_i=1).
All finite checks below are arithmetic, not Lean or topology proofs.
"""
from fractions import Fraction
from itertools import product
from math import gcd, prod


def direct_weight(a: tuple[int, ...]) -> int:
    p = prod(a)
    b = [-pow(p // x, -1, x) % x for x in a]
    e = (1 + sum(y * (p // x) for x, y in zip(a, b, strict=True)))
    assert e % p == 0
    return e // p


def sieve_weight(a: tuple[int, ...], r: int) -> int:
    m = prod(a)
    b = [-pow(r * (m // x), -1, x) % x for x in a]
    t = sum(y * (m // x) for x, y in zip(a, b, strict=True))
    assert gcd(t, m) == 1
    return (t + m - 1) // m


def survivors(a: tuple[int, ...]) -> list[int]:
    m = prod(a)
    return [r for r in range(1, m) if gcd(r, m) == 1 and sieve_weight(a, r) == 1]


def test_periodicity_and_complement() -> None:
    for a in ((2, 3), (3, 5), (5, 7), (2, 3, 5), (2, 3, 7), (3, 5, 7), (2, 3, 7, 11)):
        m = prod(a)
        for r in range(1, m):
            if gcd(r, m) != 1:
                continue
            e = sieve_weight(a, r)
            assert e + sieve_weight(a, m-r) == len(a)+1
            for k in (1, 2, 7):
                assert direct_weight((*a, r + k * m)) == e
        if len(a) == 2:
            assert 2*len(survivors(a)) == sum(gcd(r, m)==1 for r in range(1, m))


def test_crt_count_and_existence() -> None:
    for a in ((2, 3), (3, 5), (2, 3, 5), (2, 3, 7), (3, 5, 7), (2, 3, 7, 11)):
        units = [[b for b in range(1, x) if gcd(b, x)==1] for x in a]
        count = sum(
            sum(Fraction(b, x) for b, x in zip(bs, a, strict=True)) < 1
            for bs in product(*units)
        )
        assert len(survivors(a)) == count
        assert bool(count) == (sum(Fraction(1, x) for x in a) < 1)


def test_exact_four_fiber_classes() -> None:
    assert survivors((2, 3, 5)) == []
    assert survivors((2, 3, 7)) == [1]
    assert survivors((2, 3, 11)) == [53]
    assert survivors((2, 3, 13)) == [1, 67]
    for q in (5, 7, 11, 13, 17, 19, 23, 29, 31):
        assert len(survivors((2, 3, q))) == q//6
    assert survivors((2, 3, 7, 11)) == []
