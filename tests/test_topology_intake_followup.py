"""Exact arithmetic regressions for topology intake batches 7–8 (issue #29)."""

from fractions import Fraction
from math import gcd, isqrt


def torus_signature(p: int, q: int, t: Fraction) -> int:
    """Levine–Tristram signature away from roots, positive torus knot convention."""
    if p < 2 or q < 2 or gcd(p, q) != 1 or not 0 < t < 1:
        raise ValueError("expected coprime torus knot parameters and 0 < t < 1")
    spectrum = [Fraction(i, p) + Fraction(j, q) for i in range(1, p) for j in range(1, q)]
    if any(x in (t, t + 1) for x in spectrum):
        raise ValueError("signature evaluation at a root is not supported")
    return len(spectrum) - 2 * sum(t < x < t + 1 for x in spectrum)


def test_opposite_signature_witnesses() -> None:
    # Feller–Park, arXiv:2009.01815, Theorem 1.1: both signs matter.
    for t, a, b in [(Fraction(3, 20), -4, -2), (Fraction(2, 5), -6, -8)]:
        assert (torus_signature(3, 5, t), torus_signature(2, 9, t)) == (a, b)
    assert torus_signature(3, 5, Fraction(1, 2)) == -8
    assert torus_signature(2, 9, Fraction(1, 2)) == -8


def test_cyclic_branched_cover_parity() -> None:
    # For a double branched cover of a spin base, [F]=2a and a^2 is even.
    for square_a in range(-20, 21, 2):
        square_f = 4 * square_a
        sigma_cover = -square_f // 2  # base signature zero
        assert square_f % 8 == 0
        assert sigma_cover % 4 == 0


def test_figure_eight_cable_determinant() -> None:
    # Delta_4_1(t)=3-t-t^-1; Delta_C(p,1)(t)=Delta_4_1(t^p).
    for p in range(1, 21):
        sign = (-1) ** p
        determinant = abs(3 - 2 * sign)
        assert determinant == (1 if p % 2 == 0 else 5)
        assert (isqrt(determinant) ** 2 == determinant) == (p % 2 == 0)
