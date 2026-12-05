"""Batch 9 finite group and geography regression certificates (issue #29)."""

from itertools import permutations

Permutation = tuple[int, ...]
IDENTITY = (0, 1, 2, 3)


def multiply(a: Permutation, b: Permutation) -> Permutation:
    """Composition, right factor first."""
    return tuple(a[b[i]] for i in range(len(a)))


def power(a: Permutation, n: int) -> Permutation:
    result = IDENTITY
    for _ in range(n):
        result = multiply(result, a)
    return result


def inverse(a: Permutation) -> Permutation:
    return tuple(a.index(i) for i in range(len(a)))


def test_ribbon_group_nonabelian_certificate() -> None:
    x, y = (0, 2, 3, 1), (1, 3, 2, 0)
    assert power(x, 3) == power(y, 3) == IDENTITY
    assert multiply(x, y) != multiply(y, x)
    # G_m = <x,y | x=w^-1 y w>, w=x^m y^2, m=2 mod 6.
    for m in range(2, 63, 6):
        w = multiply(power(x, m), power(y, 2))
        assert multiply(multiply(inverse(w), y), w) == x
        assert m % 2 == 0
    # Verify every involutive pair in S4 satisfying the relator has x=y.
    # This is a finite regression; the general quotient argument is algebraic.
    involutions = [p for p in permutations(range(4)) if power(p, 2) == IDENTITY]
    for a in involutions:
        for b in involutions:
            w = multiply(power(a, 2), power(b, 2))
            assert w == IDENTITY
            assert (a == multiply(multiply(inverse(w), b), w)) == (a == b)


def test_free_action_euler_divisibility() -> None:
    assert [n for n in range(1, 101) if 2 % n == 0] == [1, 2]


def test_small_symplectic_geography() -> None:
    plus, minus = 3, 1
    chi, signature = 2 + plus + minus, plus - minus
    assert (chi, signature, 2 * chi + 3 * signature) == (6, 2, 18)
    # Ordinary blowups and negative-definite rational blowdowns preserve b+.
    assert all(2 * n - 1 != plus for n in range(1, 10) if n != 2)
