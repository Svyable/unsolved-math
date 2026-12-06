"""Finite arithmetic from Conway–Powell, arXiv:1902.05321v4, Section 5.1.

The source supplies the geometric disk maps. These tests check their algebraic
specializations, not the Kirby diagrams or the smooth type of closed covers.
"""

from math import gcd


def cover_order(degree: int) -> int:
    """Order of Z[1/2]/(2**degree-1), for either deck-action convention."""
    if degree < 2:
        raise ValueError("expected cyclic covering degree >= 2")
    return 2**degree - 1


def test_specialized_alexander_relations() -> None:
    for degree in range(2, 33):
        order = cover_order(degree)
        inverse_two = pow(2, -1, order)
        assert gcd(order, 2) == 1
        assert pow(2, degree, order) == 1
        assert pow(inverse_two, degree, order) == 1
        assert (2 - 2) % order == (2 * inverse_two - 1) % order == 0
        assert gcd(2 - 1, order) == gcd(inverse_two - 1, order) == 1


def test_actual_double_cover_kernels() -> None:
    # Source: left disk kills alpha, right disk kills beta in the same basis.
    order = cover_order(2)
    points = {(a, b) for a in range(order) for b in range(order)}
    left = {(a, b) for a, b in points if b == 0}
    right = {(a, b) for a, b in points if a == 0}
    assert left == {(0, 0), (1, 0), (2, 0)}
    assert right == {(0, 0), (0, 1), (0, 2)}
    assert left & right == {(0, 0)}
    assert len({(a + c, b + d) for a, b in left for c, d in right}) == order**2


def test_gluing_relation_quotients() -> None:
    # Boundary maps onto the two cyclic filling groups are projections.
    # For opposite fillings, both target generators die; for equal fillings,
    # the relation identifies the two generators, leaving one cyclic group.
    for degree in range(2, 8):
        order = cover_order(degree)
        opposite_relations = {(b, -a % order) for a in range(order) for b in range(order)}
        same_relations = {(b, -b % order) for b in range(order)}
        assert order**2 // len(opposite_relations) == 1
        assert order**2 // len(same_relations) == order
