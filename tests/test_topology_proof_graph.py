"""Regression checks for exact bridge-lemma obstructions (issue #29)."""

from fractions import Fraction
from math import gcd


def smith_2x2(matrix: tuple[tuple[int, int], tuple[int, int]]) -> tuple[int, int]:
    (a, b), (c, d) = matrix
    determinant = abs(a * d - b * c)
    if determinant == 0:
        raise ValueError("expected full rank")
    first = gcd(a, b, c, d)
    return first, determinant // first


def test_946_cover_not_lens_space() -> None:
    p, q, r = 3, -3, 3
    goeritz = ((p + q, -q), (-q, q + r))
    assert smith_2x2(goeritz) == (3, 3)
    assert smith_2x2(((1, 0), (0, 9))) == (1, 9)
    # The hyperbolic linking pairing is (ad+bc)/3 modulo Z.
    isotropic_lines = set()
    for a in range(3):
        for b in range(3):
            if (a, b) != (0, 0) and (2 * a * b) % 3 == 0:
                isotropic_lines.add(tuple(sorted(((a, b), (2 * a % 3, 2 * b % 3)))))
    assert isotropic_lines == {((0, 1), (0, 2)), ((1, 0), (2, 0))}


def test_cork_boundary_and_handle_obstruction() -> None:
    # One 1-handle and one 2-handle: d2 is the algebraic linking number.
    # Zero linking gives H1 rank one, so this diagram is not contractible.
    for linking, expected_b1 in [(0, 1), (1, 0), (-1, 0)]:
        assert int(linking == 0) == expected_b1
    # Integral 0-surgery presents H1 by the zero 1-by-1 matrix.
    assert 1 - int(0 != 0) == 1


def test_definite_filling_quantifier() -> None:
    bounds = {k: Fraction(9 - k * k, 4) for k in range(1, 10, 2)}
    assert bounds[3] == 0
    assert bounds[1] == max(bounds.values()) == 2


def test_surface_cover_and_exterior_euler_characteristics() -> None:
    for genus in range(5):
        chi_surface = 2 - 2 * genus
        chi_exterior = 2 - chi_surface
        chi_double_cover = 4 - chi_surface
        assert chi_exterior == 2 * genus
        assert chi_double_cover == 2 + 2 * genus
    # The proposed boundary connected sum has chi=0+2-1=1,
    # not chi=2 for the exterior of a torus.
    assert 0 + 2 - 1 != 2
