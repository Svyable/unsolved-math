"""Exact finite controls for Button's branched-cover presentations (#29).

Infinitude follows from Edjvet--Howie, not from these computations.
"""

from itertools import permutations

Perm = tuple[int, ...]
# Button, arXiv:math/0703708, Theorem 4.1: a=1, t=2.
RELATOR = (2, -1, -1, -2, -1, 2, -1, -2, 1, 2, 1, -2, -1, 2, 1, -2, 1)


def schreier(word: tuple[int, ...], degree: int) -> tuple[int, tuple[tuple[int, int], ...]]:
    height = 0
    result = []
    for letter in word:
        if abs(letter) == 2:
            height += 1 if letter > 0 else -1
        else:
            result.append((height % degree, 1 if letter > 0 else -1))
    return height, tuple(result)


def mul(a: Perm, b: Perm) -> Perm:
    return tuple(a[b[i]] for i in range(len(a)))


def inverse(a: Perm) -> Perm:
    return tuple(a.index(i) for i in range(len(a)))


def button_relation(a: Perm, b: Perm) -> bool:
    c = mul(mul(inverse(a), b), a)
    return mul(mul(inverse(c), b), c) == mul(b, b)


def test_schreier_and_abelianization() -> None:
    for n in range(2, 65):
        height, word = schreier(RELATOR, n)
        assert height == 0
        assert word == ((1, -1), (1, -1), (0, -1), (1, -1), (0, 1),
                        (1, 1), (0, -1), (1, 1), (0, 1))
        for shift in range(n):
            row = [0] * n
            for index, exponent in word:
                row[(index + shift) % n] += exponent
            assert row == [-int(j == (shift + 1) % n) for j in range(n)]


def test_finite_order_obstruction() -> None:
    # Finite controls only; the least-prime argument proves the unbounded claim.
    assert all(pow(2, m, m) != 1 for m in range(2, 20001))


def test_button_representation_graphs() -> None:
    for size in range(2, 6):
        group = list(permutations(range(size)))
        unit = tuple(range(size))
        # Width-one representation graph: vertices a, edges a -> b iff relator holds.
        edges = {(a, b) for a in group for b in group if button_relation(a, b)}
        assert edges == {(a, unit) for a in group}
        # Every closed walk stays at the identity, for every period.
        assert {b for a, b in edges if (b, a) in edges} == {unit}
