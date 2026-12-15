"""Finite certificates for prescribed cyclic-cover patterns (issue #29).

The universal statement uses the group-theoretic proof in the issue; these
checks do not certify smooth standardness or novelty.
"""

from itertools import permutations
from math import factorial

Permutation = tuple[int, ...]


def identity(n: int) -> Permutation:
    return tuple(range(n))


def compose(a: Permutation, b: Permutation) -> Permutation:
    return tuple(a[b[i]] for i in range(len(a)))


def inverse(a: Permutation) -> Permutation:
    return tuple(a.index(i) for i in range(len(a)))


def power(a: Permutation, n: int) -> Permutation:
    result = identity(len(a))
    for _ in range(n):
        result = compose(result, a)
    return result


def conjugate(a: Permutation, b: Permutation) -> Permutation:
    return compose(compose(a, b), inverse(a))


def commutator(a: Permutation, b: Permutation) -> Permutation:
    return compose(conjugate(a, b), inverse(b))


def cycle(n: int, entries: tuple[int, ...]) -> Permutation:
    a = list(range(n))
    for i, j in zip(entries, entries[1:] + entries[:1], strict=True):
        a[i] = j
    return tuple(a)


def even(a: Permutation) -> bool:
    return sum(a[i] > a[j] for i in range(len(a)) for j in range(i + 1, len(a))) % 2 == 0


def closure(generators: list[Permutation]) -> set[Permutation]:
    unit = identity(len(generators[0]))
    seen, todo = {unit}, [unit]
    while todo:
        a = todo.pop()
        for b in generators:
            c = compose(a, b)
            if c not in seen:
                seen.add(c)
                todo.append(c)
    return seen


def kernel_image(x: Permutation, y: Permutation, n: int) -> set[Permutation]:
    z = compose(y, inverse(x))
    return closure([conjugate(power(x, i), z) for i in range(n)])


def alternating_pair(n: int) -> tuple[Permutation, Permutation]:
    size = 2 * n - 1
    x = cycle(size, tuple(range(n)))
    y = cycle(size, tuple(range(n - 1, size)))
    if n % 2 == 0:
        x = compose(x, cycle(size, (n, n + 2)))
        y = compose(y, cycle(size, (0, 2)))
    return x, y


def test_alternating_pair_support_certificate() -> None:
    # Check the structural ingredients, not enumerate huge alternating groups.
    for n in range(3, 41):
        x, y = alternating_pair(n)
        unit = identity(2 * n - 1)
        assert even(x) and even(y)
        for a in (x, y):
            assert power(a, n) == unit
            assert all(power(a, k) != unit for k in range(1, n))
        k = 1 if n % 2 else 2
        common = n - 1
        a, b = power(x, k), power(y, k)
        support = {i for i, j in enumerate(commutator(a, b)) if i != j}
        assert support == {common, a[common], b[common]}
        assert x[b[common]] == b[common]
        assert y[a[common]] == a[common]
        assert {i for i, j in enumerate(x) if i != j} | {
            i for i, j in enumerate(y) if i != j
        } == set(unit)


def test_small_alternating_pairs_by_full_enumeration() -> None:
    for n in (3, 4):
        x, y = alternating_pair(n)
        group = closure([x, y])
        assert group == {a for a in permutations(range(2 * n - 1)) if even(a)}
        assert len(group) == factorial(2 * n - 1) // 2


def test_divisibility_not_lcm_closure() -> None:
    # x,y have order six; the word vanishes in the degree-two and degree-three
    # orbifold quotients, but the degree-six kernel maps onto A5.
    x, y = (1, 2, 0, 4, 3), (1, 3, 4, 0, 2)
    unit = identity(5)
    for a in (x, y):
        assert power(a, 6) == unit
        assert all(power(a, i) != unit for i in range(1, 6))
    u = commutator(power(x, 2), power(y, 2))
    v = commutator(power(x, 3), power(y, 3))
    w = commutator(conjugate(x, u), v)
    assert w == (3, 0, 1, 4, 2)
    assert compose(y, w) == compose(w, x)
    assert kernel_image(x, y, 6) == {a for a in permutations(range(5)) if even(a)}


def test_four_block_unit_abelianization_with_a6_quotient() -> None:
    x, y = (1, 2, 3, 0, 5, 4), (1, 0, 4, 5, 3, 2)
    unit = identity(6)
    for a in (x, y):
        assert power(a, 4) == unit and power(a, 2) != unit
    w = compose(compose(compose(power(x, 2), y), x), power(y, 2))
    assert compose(y, w) == compose(w, x)
    f = [0] * 4
    for exponent, coefficient in ((0, 1), (2, -1), (3, 1), (4, -1), (6, 1)):
        f[exponent % 4] += coefficient
    assert f == [0, 0, 0, 1]
    assert kernel_image(x, y, 4) == {a for a in permutations(range(6)) if even(a)}
