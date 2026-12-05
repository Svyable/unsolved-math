"""Arithmetic checks for the trefoil group transfer in issue #29.

The group isomorphism is proved algebraically in the issue, not by these tests.
"""

from math import gcd

Matrix = tuple[int, int, int, int]
IDENTITY: Matrix = (1, 0, 0, 1)


def mul(a: Matrix, b: Matrix, modulus: int = 0) -> Matrix:
    i, j, k, l = a
    m, n, o, p = b
    values = (i * m + j * o, i * n + j * p, k * m + l * o, k * n + l * p)
    if modulus:
        return (values[0] % modulus, values[1] % modulus,
                values[2] % modulus, values[3] % modulus)
    return values


def power(a: Matrix, exponent: int, modulus: int = 0) -> Matrix:
    result = IDENTITY
    for _ in range(exponent):
        result = mul(result, a, modulus)
    return result


def inverse(a: Matrix, modulus: int) -> Matrix:
    i, j, k, l = a
    assert (i * l - j * k) % modulus == 1
    return (l % modulus, -j % modulus, -k % modulus, i % modulus)


def generated(generators: list[Matrix], modulus: int) -> set[Matrix]:
    seen = {IDENTITY}
    todo = [IDENTITY]
    while todo:
        a = todo.pop()
        for b in generators:
            c = mul(a, b, modulus)
            if c not in seen:
                seen.add(c)
                todo.append(c)
    return seen


def test_reversible_power_change() -> None:
    for n in range(3, 102, 2):
        r = (n + 1) // 2
        assert 2 * r % n == 1
        assert gcd(2, n) == 1


def test_special_linear_kernel_witnesses() -> None:
    for prime in (5, 7, 11, 13):
        a, b = (1, 1, 0, 1), (1, 0, prime - 1, 1)
        assert mul(mul(a, b, prime), a, prime) == mul(mul(b, a, prime), b, prime)
        r = (prime + 1) // 2
        x, y = power(a, r, prime), power(b, r, prime)
        assert power(x, 2, prime) == a
        assert power(y, 2, prime) == b
        assert power(x, prime, prime) == power(y, prime, prime) == IDENTITY
        assert x != IDENTITY and y != IDENTITY
        w = mul(a, b, prime)
        assert mul(y, w, prime) == mul(w, x, prime)
        xi = inverse(x, prime)
        z = mul(y, xi, prime)
        conjugates = []
        for _ in range(prime):
            conjugates.append(z)
            z = mul(mul(x, z, prime), xi, prime)
        kernel_image = generated(conjugates, prime)
        assert len(kernel_image) == prime * (prime**2 - 1)
        assert all((i * l - j * k) % prime == 1 for i, j, k, l in kernel_image)


def test_homology_recurrence_smith_factors() -> None:
    # Each shift-by-two orbit of length L has recurrence v_(i+2)=v_(i+1)-v_i.
    transition = (0, 1, -1, 1)
    assert power(transition, 3) == (-1, 0, 0, -1)
    assert power(transition, 6) == IDENTITY
    expected = {0: (0, 0), 1: (1, 1), 2: (1, 3), 3: (2, 2), 4: (1, 3), 5: (1, 1)}
    for n in range(2, 145):
        d = gcd(n, 2)
        length = n // d
        a, b, c, e = power(transition, length)
        a -= 1
        e -= 1
        first = gcd(a, b, c, e)
        det = abs(a * e - b * c)
        smith = (first, det // first) if first else (0, 0)
        assert smith == expected[length % 6]
        if n % 2:
            assert smith == ((2, 2) if n % 3 == 0 else (1, 1))


def test_all_degree_nontriviality_partition() -> None:
    # Every n>2 is odd, divisible by 4, or has an odd divisor >1.
    for n in range(3, 1001):
        if n % 4 == 0:
            assert n >= 4
        else:
            odd_divisor = n if n % 2 else n // 2
            assert odd_divisor >= 3 and odd_divisor % 2 and n % odd_divisor == 0
