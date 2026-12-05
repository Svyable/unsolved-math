"""Exact cyclic-cover group abelianization screens for issue #29.

The matrices come from z_i z_(i+p+1) z_(i+p+2) = z_(i+p) z_(i+p+1).
A unit determinant does not certify a trivial fundamental group.
"""

from math import gcd


def relation_matrix(n: int, p: int) -> list[list[int]]:
    rows = [[0] * n for _ in range(n)]
    for i in range(n):
        for offset, coefficient in ((0, 1), (p, -1), (p + 2, 1)):
            rows[i][(i + offset) % n] += coefficient
    return rows


def determinant(matrix: list[list[int]]) -> int:
    """Exact fraction-free Bareiss elimination with row pivoting."""
    a = [row[:] for row in matrix]
    n, sign, previous = len(a), 1, 1
    for k in range(n - 1):
        pivot = next((i for i in range(k, n) if a[i][k]), None)
        if pivot is None:
            return 0
        if pivot != k:
            a[k], a[pivot] = a[pivot], a[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                value = a[i][j] * a[k][k] - a[i][k] * a[k][j]
                assert value % previous == 0
                a[i][j] = value // previous
            a[i][k] = 0
        previous = a[k][k]
    return sign * a[-1][-1]


def test_divisor_degree_matrix_is_permutation() -> None:
    for n in range(2, 25):
        for p in (0, n, 2 * n, 7 * n):
            rows = relation_matrix(n, p)
            assert all(sum(row) == sum(abs(x) for x in row) == 1 for row in rows)
            assert all(sum(row[i] for row in rows) == 1 for i in range(n))
            assert abs(determinant(rows)) == 1


def test_fourfold_cover_exact_abelianization() -> None:
    for j in range(100):
        p = 6 * j + 2
        rows = relation_matrix(4, p)
        if p % 4 == 0:
            assert abs(determinant(rows)) == 1
        else:
            # Relations 2z_i-z_(i+2)=0 split into two identical 2x2 blocks.
            assert rows[0] == [2, 0, -1, 0]
            assert rows[2] == [-1, 0, 2, 0]
            assert rows[1] == [0, 2, 0, -1]
            assert rows[3] == [0, -1, 0, 2]
            assert abs(determinant(rows)) == 9


def test_threefold_homology_blind_spot() -> None:
    for j in range(100):
        assert abs(determinant(relation_matrix(3, 6 * j + 2))) == 4


def test_degree_residue_and_negative_two_formula() -> None:
    for n in range(2, 25):
        # The shift by two decomposes into gcd(n, 2) cycles.
        d = gcd(n, 2)
        expected = (2 ** (n // d) - 1) ** d
        assert abs(determinant(relation_matrix(n, 3 * n - 2))) == expected
        assert relation_matrix(n, 3 * n - 2) == relation_matrix(n, n - 2)


Permutation = tuple[int, ...]


def multiply(a: Permutation, b: Permutation) -> Permutation:
    return tuple(a[b[i]] for i in range(len(a)))


def generated_group(generators: list[Permutation]) -> set[Permutation]:
    identity = tuple(range(len(generators[0])))
    seen = {identity}
    pending = [identity]
    while pending:
        a = pending.pop()
        for b in generators:
            c = multiply(a, b)
            if c not in seen:
                seen.add(c)
                pending.append(c)
    return seen


def test_perfect_nontrivial_cover_quotients() -> None:
    examples = [
        (5, (1, 2, 3, 4, 0), (1, 3, 0, 4, 2), 60),
        (7, (1, 2, 3, 4, 5, 6, 0), (1, 3, 6, 2, 0, 4, 5), 168),
    ]
    for n, x, y, order in examples:
        identity = tuple(range(n))
        assert len(generated_group([x])) == len(generated_group([y])) == n
        assert multiply(x, y) != multiply(y, x)
        w = multiply(multiply(x, x), multiply(y, y))
        assert multiply(y, w) == multiply(w, x)
        inverse_x = tuple(x.index(i) for i in range(n))
        z = multiply(y, inverse_x)
        conjugates = []
        for _ in range(n):
            conjugates.append(z)
            z = multiply(multiply(x, z), inverse_x)
        assert len(generated_group(conjugates)) == order
        assert identity in generated_group(conjugates)
        assert abs(determinant(relation_matrix(n, 2))) == 1
        # Same words and determinant for all p=2 mod n.
        for k in range(10):
            assert relation_matrix(n, 2 + k * n) == relation_matrix(n, 2)
