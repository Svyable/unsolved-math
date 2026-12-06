"""Finite checks for exponentially many independent A5 quotients (issue #29).

The proof of the asymptotic bound uses a recurrence and subdirect products.
The executable checks deliberately do not enumerate enormous direct products.
"""

from math import gcd

from test_topology_uniform_detection import CYCLES, MUL, evaluate, interpolation


def counts(limit: int) -> list[int]:
    c = [1] + [0] * limit
    for n in range(1, limit + 1):
        c[n] = sum(c[n - k] for k in (3, 4, 5) if n >= k)
    return c


def sequences(n: int) -> list[tuple[int, ...]]:
    if n == 0:
        return [()]
    return [cycle + tail for cycle in CYCLES if len(cycle) <= n
            for tail in sequences(n - len(cycle))]


def test_distinct_based_walks_and_relators() -> None:
    word = interpolation()
    c = counts(24)
    for n in range(3, 25):
        walks = sequences(n)
        assert len(walks) == len(set(walks)) == c[n]
        for seq in walks:
            assert seq[:2] == (1, 15)
            for i, a in enumerate(seq):
                b, z = seq[(i + 1) % n], seq[(i + 2) % n]
                assert MUL[a][evaluate(word, (b, z))] == evaluate(word, (a, b))
    assert c[3:9] == [1, 1, 1, 1, 2, 3]


def test_recurrence_and_inflation_counts() -> None:
    c = counts(300)
    # rho^3=rho+1 implies rho^5=rho^2+rho+1. Use rational lower
    # approximation 33/25 < rho; integer arithmetic avoids rounding claims.
    a, b = 33, 25
    assert a**3 < a * b**2 + b**3
    for n in range(6, 301):
        assert c[n] * b**(n - 6) >= a**(n - 6)
    for m in (2, 6, 30):
        for n in range(3, 301):
            g = gcd(n, m)
            degree = n // g
            if degree >= 6:
                assert c[degree]**g * b**(n - 6*g) >= a**(n - 6*g)
    print({n: c[n] for n in (12, 24, 30, 60, 100, 300)})
