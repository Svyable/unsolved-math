"""Exact finite checks of the ribbon-cover residue classification (issue #29).

The universal criterion uses the published trinomial resultant theorem.
"""

from math import gcd


def determinant(n: int, p: int) -> int:
    """Bareiss determinant of the circulant abelianization matrix."""
    a = [[0] * n for _ in range(n)]
    for i in range(n):
        for offset, value in ((0, 1), (p, -1), (p + 2, 1)):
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


def test_all_admissible_residues_through_48() -> None:
    counts = [0, 0, 0]
    for n in range(2, 49):
        for p in range(n):
            if (p - 2) % gcd(n, 6):
                continue
            divisor = p == 0
            trefoil = p == 2 % n and gcd(n // gcd(n, 2), 6) == 1
            assert (abs(determinant(n, p)) == 1) == (divisor or trefoil)
            counts[0] += 1
            counts[1] += int(divisor)
            counts[2] += int(trefoil and not divisor)
    assert counts == [675, 31, 22]


def test_nontrivial_perfect_residue_has_prime_obstruction() -> None:
    for n in range(3, 2001):
        length = n // gcd(n, 2)
        if gcd(length, 6) != 1:
            continue
        prime = next(k for k in range(2, length + 1) if length % k == 0)
        assert prime >= 5 and n % prime == 0
        assert all(prime % k for k in range(2, prime))


def test_even_trefoil_amalgam_coset_graph() -> None:
    # In C_(2m), the two trefoil vertex cosets and edge cosets are parity
    # classes; the cyclic vertex has one coset. The quotient graph is a tree.
    for m in range(1, 100):
        even = frozenset(range(0, 2 * m, 2))
        odd = frozenset(range(1, 2 * m, 2))
        cyclic = frozenset(range(2 * m))
        vertices = {('trefoil', even), ('trefoil', odd), ('cyclic', cyclic)}
        edges = {(('trefoil', parity), ('cyclic', cyclic)) for parity in (even, odd)}
        assert len(vertices) == 3 and len(edges) == 2
        assert all(len(parity) == m for parity in (even, odd))
        assert even.isdisjoint(odd) and even | odd == cyclic
        assert {v for edge in edges for v in edge} == vertices
