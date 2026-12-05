"""Exact finite checks of the two-exponent presentation classification (issue #29).

The universal criterion uses the published trinomial resultant theorem.
"""

from math import gcd


def determinant(n: int, p: int, q: int) -> int:
    """Bareiss determinant of the circulant abelianization matrix."""
    a = [[0] * n for _ in range(n)]
    for i in range(n):
        for offset, value in ((0, 1), (p, -1), (p + q, 1)):
            a[i][(i + offset) % n] += value
    previous = sign = 1
    for k in range(n - 1):
        pivot = next((i for i in range(k, n) if a[i][k]), None)
        if pivot is None:
            return 0
        if pivot != k:
            a[k], a[pivot] = a[pivot], a[k]
            sign = -sign
        v = a[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                a[i][j], remainder = divmod(a[i][j] * v - a[i][k] * a[k][j], previous)
                assert remainder == 0
            a[i][k] = 0
        previous = v
    return sign * a[-1][-1]


def test_general_two_exponent_perfectness() -> None:
    counts = [0, 0, 0]
    for n in range(2, 19):
        for p in range(n):
            for q in range(n):
                d = gcd(gcd(n, p), q)
                trivial = p == 0 or q == 0
                equal = p == q and gcd(n // d, 6) == 1
                assert (abs(determinant(n, p, q)) == 1) == (trivial or equal)
                counts[0] += 1
                counts[1] += int(trivial)
                counts[2] += int(equal and not trivial)
    assert counts == [2108, 323, 62]


def test_general_amalgam_coset_graph() -> None:
    for n in range(2, 61):
        for q in range(n):
            d = gcd(n, q)
            order = n // d
            cyclic = frozenset(range(n))
            subgroup = frozenset((i * q) % n for i in range(order))
            cosets = {frozenset((i + x) % n for x in subgroup) for i in range(n)}
            assert len(cosets) == d
            assert all(len(coset) == order for coset in cosets)
            assert frozenset().union(*cosets) == cyclic
            vertices = {('trefoil', coset) for coset in cosets} | {('cyclic', cyclic)}
            edges = {(('trefoil', coset), ('cyclic', cyclic)) for coset in cosets}
            assert len(vertices) == d + 1 and len(edges) == d
            assert {vertex for edge in edges for vertex in edge} == vertices
