"""Finite certificates for power inflation and quotient-preserving corrections (#29).

The universal exact finite-spectrum theorem is a proof draft in the issue.
Letters +/-1, +/-2 encode x, y and their inverses; permutations act right first.
"""

from collections import deque
from itertools import permutations
from math import gcd, lcm

Word = tuple[int, ...]
Perm = tuple[int, ...]


def reduce(word: Word) -> Word:
    out: list[int] = []
    for letter in word:
        if out and out[-1] == -letter:
            out.pop()
        else:
            out.append(letter)
    return tuple(out)


def inverse(word: Word) -> Word:
    return tuple(-i for i in reversed(word))


def conjugate(a: Word, b: Word) -> Word:
    return reduce(a + b + inverse(a))


def commutator(a: Word, b: Word) -> Word:
    return reduce(a + b + inverse(a) + inverse(b))


def inflate(word: Word, m: int) -> Word:
    return reduce(tuple(i for i in word for _ in range(m)))


def relator(word: Word) -> Word:
    return reduce((2,) + word + (-1,) + inverse(word))


def mul(a: Perm, b: Perm) -> Perm:
    return tuple(a[b[i]] for i in range(len(a)))


def pinv(a: Perm) -> Perm:
    return tuple(a.index(i) for i in range(len(a)))


def power(a: Perm, m: int) -> Perm:
    result = tuple(range(len(a)))
    for _ in range(m):
        result = mul(result, a)
    return result


def evaluate(word: Word, x: Perm, y: Perm) -> Perm:
    letters = {1: x, 2: y, -1: pinv(x), -2: pinv(y)}
    result = tuple(range(len(x)))
    for i in word:
        result = mul(result, letters[i])
    return result


def orbit(seed: Word, x: Perm, y: Perm) -> dict[Perm, Word]:
    first = evaluate(seed, x, y)
    found = {first: seed}
    todo = deque([first])
    while todo:
        a = todo.popleft()
        for letter, b in ((1, x), (2, y)):
            v = mul(mul(b, a), pinv(b))
            if v not in found:
                found[v] = conjugate((letter,), found[a])
                todo.append(v)
    return found


def normal_form(word: Word, n: int) -> tuple[tuple[int, int], ...]:
    stack: list[tuple[int, int]] = []
    for i in word:
        g, exponent = abs(i), 1 if i > 0 else -1
        if stack and stack[-1][0] == g:
            exponent += stack.pop()[1]
        exponent %= n
        if exponent:
            stack.append((g, exponent))
    return tuple(stack)


def fox(word: Word, g: int) -> dict[int, int]:
    height = 0
    coeffs: dict[int, int] = {}
    for i in word:
        height -= int(i < 0)
        if abs(i) == g:
            coeffs[height] = coeffs.get(height, 0) + (1 if i > 0 else -1)
        height += int(i > 0)
    return {i: c for i, c in coeffs.items() if c}


def base_word() -> Word:
    # W(a_0,a_1)=[a_0^2,a_1], a_0=yx^-1, a_1=xyx^-2.
    return commutator((2, -1, 2, -1), (1, 2, -1, -1))


def correction(base: Word, x: Perm, y: Perm, keep: tuple[int, ...]) -> Word:
    """Single-factor demonstration: preserve the base relator and all keep degrees."""
    unit = tuple(range(len(x)))
    c = commutator((1,), (2,))
    seed = next(
        commutator(c, w)
        for w in orbit(c, x, y).values()
        if evaluate(commutator(c, w), x, y) != unit
    )
    # Every next seed is in F'' and the normal closure of each constraint.
    for constraint in (relator(base), *((1,) * t for t in keep)):
        assert evaluate(constraint, x, y) != unit
        seed = next(
            commutator(w, constraint)
            for w in orbit(seed, x, y).values()
            if evaluate(commutator(w, constraint), x, y) != unit
        )
    generators = orbit(seed, x, y)
    found: dict[Perm, Word] = {unit: ()}
    todo = deque([unit])
    while todo:
        a = todo.popleft()
        for b, w in generators.items():
            v = mul(a, b)
            if v in found:
                continue
            candidate = reduce(found[a] + w)
            adjusted = mul(evaluate(base, x, y), v)
            if mul(y, adjusted) == mul(adjusted, x):
                return candidate
            found[v] = candidate
            todo.append(v)
    raise AssertionError("no conjugator found")


def closure(gens: list[Perm]) -> set[Perm]:
    unit = tuple(range(len(gens[0])))
    seen, todo = {unit}, [unit]
    while todo:
        a = todo.pop()
        for b in gens:
            v = mul(a, b)
            if v not in seen:
                seen.add(v)
                todo.append(v)
    return seen


def test_quotient_preserving_degree_six_correction() -> None:
    keep = (2, 3)
    base = inflate(base_word(), lcm(*keep))
    x, y = (1, 2, 0, 4, 3, 6, 5), (5, 6, 3, 4, 2, 0, 1)
    unit = tuple(range(7))
    assert all(power(z, 6) == unit for z in (x, y))
    assert all(power(z, d) != unit for z in (x, y) for d in (1, 2, 3))
    assert not normal_form(base, 6)
    assert evaluate(relator(base), x, y) != unit
    v = correction(base, x, y, keep)
    final = reduce(base + v)
    assert all(not normal_form(final, t) for t in keep)
    assert not fox(final, 1) and not fox(final, 2)
    assert evaluate(relator(final), x, y) == unit
    z = mul(y, pinv(x))
    gens = [mul(mul(power(x, i), z), pinv(power(x, i))) for i in range(6)]
    even = {
        p for p in permutations(range(7))
        if sum(p[i] > p[j] for i in range(7) for j in range(i + 1, 7)) % 2 == 0
    }
    assert closure(gens) == even
    print(f"base={len(base)} correction={len(v)} final={len(final)} image={evaluate(final,x,y)}")


def test_power_substitution_representation_bijection() -> None:
    # Verify both presentation maps on all finite assignments in S3 and S4.
    for size in (3, 4):
        group = list(permutations(range(size)))
        unit = tuple(range(size))
        for n in range(2, 7):
            allowed = [x for x in group if power(x, n) == unit]
            for m in range(1, 5):
                N = n // gcd(n, m)
                for word in (base_word(), (1, 2), commutator((1,), (2,))):
                    direct = {
                        (x, y) for x in allowed for y in allowed
                        if evaluate(relator(inflate(word, m)), x, y) == unit
                    }
                    reconstructed = set()
                    for x in allowed:
                        a = power(x, m)
                        for b in group:
                            if power(b, N) != unit:
                                continue
                            h = evaluate(word, a, b)
                            if mul(mul(h, a), pinv(h)) == b:
                                y = mul(mul(h, x), pinv(h))
                                assert power(y, m) == b
                                reconstructed.add((x, y))
                    assert direct == reconstructed


def test_finite_cutoff_and_divisor_compatibility() -> None:
    for keep in ((2,), (2, 3), (2, 3, 4, 6, 12), (2, 3, 5, 7)):
        m = lcm(*keep)
        assert all(m % t == 0 for t in keep)
        for n in range(2, 13 * m + 1):
            if n > 11 * m:
                assert n // gcd(n, m) >= 12
            elif n not in keep:
                assert all(t % n for t in keep)
