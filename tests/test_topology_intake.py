"""Exact regression checks for topology intake arithmetic (issue #29).

These tests are necessary-condition checks, not proof verification or a research cycle.
"""

from fractions import Fraction
from math import isqrt


def chain_determinant(weights: tuple[int, ...]) -> int:
    """Determinant of the sign-reversed linear plumbing matrix."""
    previous, current = 0, 1
    for weight in weights:
        if weight < 2:
            raise ValueError("expected negative plumbing weights of magnitude >= 2")
        previous, current = current, weight * current - previous
    return current


def required_correction_term(rank: int, characteristic_square: int) -> Fraction:
    """Necessary d(Y) lower bound from one certified characteristic vector."""
    return Fraction(rank + characteristic_square, 4)


def closed_oriented_invariants(chi: int, signature: int, b1: int = 0) -> tuple[int, int, int]:
    """Return b+, b- and 2 chi + 3 signature; reject inconsistent inputs."""
    b2 = chi - 2 + 2 * b1
    if b1 < 0 or b2 < abs(signature) or (b2 + signature) % 2:
        raise ValueError("inconsistent Betti numbers and signature")
    return (b2 + signature) // 2, (b2 - signature) // 2, 2 * chi + 3 * signature


def test_plumbing_boundary_square_order() -> None:
    for weights, expected in [((4,), 4), ((3, 2, 2), 7), ((5, 2, 2, 2), 17), ((5, 2), 9)]:
        assert chain_determinant(weights) == expected
        assert (isqrt(expected) ** 2 == expected) == (expected in {4, 9})


def test_characteristic_vector_quantifier() -> None:
    # In negative E8 plus <-1>, (0,k) is characteristic for every odd k.
    # Checking only k=3 misses the stronger obstruction at k=1.
    assert required_correction_term(9, -9) == 0
    assert required_correction_term(9, -1) == 2
    assert max(required_correction_term(9, -k * k) for k in range(-9, 10, 2)) == 2


def test_elliptic_and_proposed_surface_invariants() -> None:
    for n in range(2, 21):
        assert closed_oriented_invariants(12 * n, -8 * n) == (2 * n - 1, 10 * n - 1, 0)
    assert closed_oriented_invariants(116, -72) == (21, 93, 16)
    # A single blowup increases chi by one and decreases signature by one.
    assert closed_oriented_invariants(37, -25) == (5, 30, -1)
