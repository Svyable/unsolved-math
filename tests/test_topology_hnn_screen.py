"""Exact word transformations for the spectrum screen in issue #29.

Tests verify finite algebraic controls, not the cited hyperbolic filling theorem.
"""

from collections import Counter
from itertools import permutations, product

Word = tuple[int, ...]
IndexedWord = tuple[tuple[int, int], ...]
Perm = tuple[int, ...]


def reduce_word(w: Word) -> Word:
    out: list[int] = []
    for letter in w:
        if out and out[-1] == -letter:
            out.pop()
        else:
            out.append(letter)
    return tuple(out)


def inv(w: Word) -> Word:
    return tuple(-x for x in reversed(w))


def power(letter: int, k: int) -> Word:
    return (letter if k >= 0 else -letter,) * abs(k)


def reduce_indexed(w: IndexedWord) -> IndexedWord:
    out: list[tuple[int, int]] = []
    for i, s in w:
        if out and out[-1] == (i, -s):
            out.pop()
        else:
            out.append((i, s))
    return tuple(out)


def indexed_inv(w: IndexedWord) -> IndexedWord:
    return tuple((i, -s) for i, s in reversed(w))


def shift(w: IndexedWord, k: int = 1) -> IndexedWord:
    return tuple((i + k, s) for i, s in w)


def schreier(w: Word) -> tuple[IndexedWord, int]:
    """x=t, y=a*t; return w=W*t**height, a_i=t**i*a*t**(-i)."""
    height = 0
    out = []
    for letter in w:
        if letter < 0:
            height -= 1
        if abs(letter) == 2:
            out.append((height, 1 if letter > 0 else -1))
        if letter > 0:
            height += 1
    return reduce_indexed(tuple(out)), height


def lift(w: IndexedWord) -> Word:
    out: Word = ()
    for i, s in w:
        a = power(1, i) + (2, -1) + power(1, -i)
        out += a if s > 0 else inv(a)
    return reduce_word(out)


def exponent_vector(w: IndexedWord) -> dict[int, int]:
    coeff: Counter[int] = Counter()
    for i, s in w:
        coeff[i] += s
    return {i: s for i, s in coeff.items() if s}


def cyclic_reduce(w: IndexedWord) -> IndexedWord:
    w = reduce_indexed(w)
    while len(w) > 1 and w[0] == (w[-1][0], -w[-1][1]):
        w = w[1:-1]
    return w


def relator(w: IndexedWord) -> IndexedWord:
    return cyclic_reduce(((0, 1),) + shift(w) + indexed_inv(w))


def normalize(w: Word) -> IndexedWord:
    """If Alexander polynomial is a unit, normalize the conjugating word."""
    local, h = schreier(w)
    f = exponent_vector(relator(local))
    if len(f) != 1 or next(iter(f.values())) != 1:
        raise ValueError("Alexander polynomial is not a positive Laurent monomial")
    m = next(iter(f))
    local, height = schreier(power(2, -m) + w + power(1, m - h))
    assert height == 0 and not exponent_vector(local)
    return local


def mul(a: Perm, b: Perm) -> Perm:
    return tuple(a[b[i]] for i in range(len(a)))


def inverse(a: Perm) -> Perm:
    return tuple(a.index(i) for i in range(len(a)))


def evaluate(w: IndexedWord, values: tuple[Perm, ...], shift_by: int = 0) -> Perm:
    result = tuple(range(len(values[0])))
    for i, s in w:
        value = values[(i + shift_by) % len(values)]
        result = mul(result, value if s > 0 else inverse(value))
    return result


def differences(values: tuple[Perm, ...]) -> tuple[Perm, ...]:
    return tuple(mul(a, inverse(values[(i + 1) % len(values)]))
                 for i, a in enumerate(values))


def images(w: IndexedWord, values: tuple[Perm, ...]) -> tuple[Perm, ...]:
    return tuple(evaluate(w, values, i) for i in range(len(values)))


def test_normalization_under_meridian_powers() -> None:
    words = (
        ((0, 1), (1, 1), (0, -1), (1, -1)),
        ((-3, 1), (4, 1), (-3, -1), (4, -1)),
        (),
    )
    for local in words:
        w = lift(local)
        assert schreier(w) == (local, 0)
        for left in range(-5, 6):
            for right in range(-5, 6):
                gauged = power(2, left) + w + power(1, right)
                assert normalize(gauged) == local


def test_alternative_presentation_bijection() -> None:
    group = tuple(permutations(range(3)))
    w = ((0, 1), (1, 1), (0, -1), (1, -1))
    # Use a second word with negative support and longer width to check wraparound.
    v = ((-2, 1), (1, 1), (-2, -1), (1, -1))
    for local in (w, v):
        for n in range(2, 5):
            for state in product(group, repeat=n):
                b = images(local, state)
                if state == differences(b):
                    assert images(local, differences(b)) == b
                a = differences(state)
                if state == images(local, a):
                    assert differences(images(local, a)) == a
                # Check the original a_i*W_(i+1)=W_i relations independently.
                original = all(mul(state[i], b[(i + 1) % n]) == b[i] for i in range(n))
                assert original == (state == differences(b))


def test_ascending_example_relator_and_nilpotence() -> None:
    w = ((0, 1), (1, 1), (0, -1), (1, -1))
    r = relator(w)
    expected = ((0, 1), (2, 1), (1, -1), (2, -1), (1, 1))
    assert r in {expected[i:] + expected[:i] for i in range(len(expected))}
    assert exponent_vector(r) == {0: 1}
    assert sum(i == 0 for i, _ in r) == 1
    # t^-1 sends a_1 to a_1^-1 a_2 a_1 a_2^-1 and a_2 to a_1.
    phi = {1: (-1, 2, 1, -2), 2: (1,)}

    def apply(word: Word) -> Word:
        return reduce_word(tuple(v for s in word for v in (phi[s] if s > 0 else inv(phi[-s]))))
    for i in (1, 2):
        result = apply(apply((i,)))
        assert result
        assert all(result.count(j) == result.count(-j) for j in (1, 2))


def test_complete_a5_periodic_orbits_of_ascending_example() -> None:
    group = tuple(p for p in permutations(range(5))
                  if sum(p[i] > p[j] for i in range(5) for j in range(i + 1, 5)) % 2 == 0)
    assert len(group) == 60
    # Word map induced by the explicitly solved local relator.

    def step(state: tuple[Perm, Perm]) -> tuple[Perm, Perm]:
        a, b = state
        return mul(mul(mul(inverse(a), b), a), inverse(b)), a

    remaining = set(product(group, repeat=2))
    counts: Counter[int] = Counter()
    while remaining:
        state = min(remaining)
        path: dict[tuple[Perm, Perm], int] = {}
        while state in remaining:
            remaining.remove(state)
            path[state] = len(path)
            state = step(state)
        if state in path:
            counts[len(path) - path[state]] += 1
    assert counts == {1: 1, 3: 40, 6: 40}
