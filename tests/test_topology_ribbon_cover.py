"""Arithmetic controls for the R(6j+2,2) branched-cover argument (#29)."""

from itertools import product


def quaternion_multiply(a: int, b: int) -> int:
    # Signed basis 1, i, j, k encoded by +/- 1, 2, 3, 4.
    table = ((1, 2, 3, 4), (2, -1, 4, -3), (3, -4, -1, 2), (4, 3, -2, -1))
    sign = 1 if a * b > 0 else -1
    return sign * table[abs(a) - 1][abs(b) - 1]


def test_threefold_quaternion_certificate() -> None:
    mul = quaternion_multiply
    elements = tuple(range(-4, 0)) + tuple(range(1, 5))
    assert all(mul(mul(a, b), c) == mul(a, mul(b, c)) for a, b, c in product(elements, repeat=3))
    a, b, c = 2, 3, -4
    assert mul(mul(a, b), c) == 1
    assert (mul(a, c), mul(b, a), mul(c, b)) == (b, c, a)
    assert mul(a, b) != mul(b, a)
    generated = {1, a, b, mul(a, b), mul(a, a), mul(-1, a), mul(-1, b), mul(-1, mul(a, b))}
    assert generated == set(elements)


def test_alexander_degree_and_double_cover_determinant() -> None:
    for j in range(101):
        p = 6 * j + 2
        assert abs(1 - (-1)**p + (-1)**(p + 2)) == 1
        assert p % 3 == 2
        assert p + 2 == 6 * j + 4


def test_ribbon_cover_handle_count() -> None:
    # Two sheets of the base minimum, two branch minima and one branch saddle.
    handles = [2, 2, 1]
    assert handles[0] - handles[1] + handles[2] == 1
    handles[0] -= 1
    handles[1] -= 1
    assert handles == [1, 1, 1]
    # A one-generator presentation with one relator x^e is trivial iff |e|=1.
    assert [e for e in range(-20, 21) if abs(e) == 1] == [-1, 1]
