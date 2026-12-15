"""Exact Batch 11 Seifert plumbing certificate (AI-assisted, 2026-12-06).

Only finite arithmetic is tested here. No novel open-problem claim or Lean
kernel acceptance. For the plumbing convention and Donaldson implication see
https://doi.org/10.1112/jlms.70744 (general star-shaped plumbings) and
https://arxiv.org/abs/2408.09292 (Seifert plumbing conventions); the standard
rational-ball lattice obstruction is described in
https://link.springer.com/article/10.1007/s13398-017-0464-x.

The normalized negative Euler number is -1/210. The intersection matrix Q
has central weight -2 and legs [-2], [-2,-2], [-3,-2], [-3,-2,-2].
Set A=-Q. A is positive definite and unimodular. The characteristic vector
v below has squared norm 1. A same-rank integral isometry M would satisfy
M^T M=A, hence det(M)=+/-1. It would map v to a characteristic vector of
Z^9, whose nine coordinates must all be odd, contradicting squared norm 1.
Consequently the lattice cannot embed into the rank-nine diagonal lattice.
The geometric nonbounding conclusion uses the external plumbing/Donaldson
implication, not a computation of d or a proof of that implication here.
"""

from fractions import Fraction
from math import prod

LEGS = ((2,), (2, 2), (3, 2), (3, 2, 2))
V = (6, 3, 4, 2, 2, 1, 3, 2, 1)


def negative_cf(weights: tuple[int, ...]) -> Fraction:
    value = Fraction(weights[-1])
    for weight in reversed(weights[:-1]):
        value = weight - 1 / value
    return value


def matrix() -> list[list[int]]:
    n = 1 + sum(map(len, LEGS))
    a = [[0] * n for _ in range(n)]
    a[0][0] = 2
    i = 1
    for leg in LEGS:
        parent = 0
        for weight in leg:
            a[i][i] = weight
            a[i][parent] = a[parent][i] = -1
            parent, i = i, i + 1
    return a


def pivots(a: list[list[int]]) -> list[Fraction]:
    # Exact symmetric Schur-complement elimination; positive pivots prove
    # positive definiteness and their product is the determinant.
    m = [[Fraction(x) for x in row] for row in a]
    result = []
    for k in range(len(m)):
        p = m[k][k]
        assert p > 0
        result.append(p)
        for i in range(k + 1, len(m)):
            for j in range(k + 1, len(m)):
                m[i][j] -= m[i][k] * m[k][j] / p
    return result


def test_seifert_normalization() -> None:
    fractions = tuple(negative_cf(leg) for leg in LEGS)
    assert fractions == tuple(map(Fraction, ('2', '3/2', '5/2', '7/3')))
    alpha = prod(x.numerator for x in fractions)
    assert alpha == 210
    assert alpha * (-2 + sum(1 / x for x in fractions)) == -1


def test_positive_definite_unimodular_form() -> None:
    a = matrix()
    assert len(a) == 9
    assert prod(pivots(a)) == 1


def test_short_characteristic_vector() -> None:
    a = matrix()
    av = tuple(sum(x*y for x, y in zip(row, V, strict=True)) for row in a)
    assert all((av[i] - a[i][i]) % 2 == 0 for i in range(9))
    assert sum(x*y for x, y in zip(V, av, strict=True)) == 1
    # Characteristic vectors of the identity form have odd coordinates.
    assert sum(1 for _ in V) == 9 > 1
