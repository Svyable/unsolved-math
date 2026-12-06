"""Construct finite spectrum certificates; see Svyable/unsolved-math issue #29.

Letters +/-1, +/-2 denote x^+/-1, y^+/-1. Permutations compose right first.
No finite test establishes the infinite-spectrum nonrealizability theorem.
"""

from collections import deque
from itertools import permutations

Word = tuple[int, ...]
Perm = tuple[int, ...]


def reduce_word(word: Word) -> Word:
    stack: list[int] = []
    for letter in word:
        if stack and stack[-1] == -letter:
            stack.pop()
        else:
            stack.append(letter)
    return tuple(stack)


def inv_word(word: Word) -> Word:
    return tuple(-letter for letter in reversed(word))


def conjugate(word: Word, value: Word) -> Word:
    return reduce_word(word + value + inv_word(word))


def commutator(a: Word, b: Word) -> Word:
    return reduce_word(a + b + inv_word(a) + inv_word(b))


def mul(a: Perm, b: Perm) -> Perm:
    return tuple(a[b[i]] for i in range(len(a)))


def inverse(a: Perm) -> Perm:
    return tuple(a.index(i) for i in range(len(a)))


def evaluate(word: Word, x: Perm, y: Perm) -> Perm:
    letters = {1: x, 2: y, -1: inverse(x), -2: inverse(y)}
    result = tuple(range(len(x)))
    for letter in word:
        result = mul(result, letters[letter])
    return result


def conjugates(seed: Word, x: Perm, y: Perm) -> dict[Perm, Word]:
    first = evaluate(seed, x, y)
    found = {first: seed}
    todo = deque([first])
    while todo:
        value = todo.popleft()
        for letter, gen in ((1, x), (2, y)):
            nxt = mul(mul(gen, value), inverse(gen))
            if nxt not in found:
                found[nxt] = conjugate((letter,), found[value])
                todo.append(nxt)
    return found


def compiler(x: Perm, y: Perm, trivial: tuple[int, ...]) -> Word:
    """Single simple-factor compiler, assuming x,y generate a simple group.

    Every requested t must satisfy x**t != identity. The nested commutators
    certify membership in F'' and each normal closure of x**t,y**t.
    """
    unit = tuple(range(len(x)))
    c = commutator((1,), (2,))
    seed = next(
        commutator(c, v) for v in conjugates(c, x, y).values()
        if evaluate(commutator(c, v), x, y) != unit
    )
    for t in trivial:
        power = (1,) * t
        assert evaluate(power, x, y) != unit
        seed = next(
            commutator(v, power) for v in conjugates(seed, x, y).values()
            if evaluate(commutator(v, power), x, y) != unit
        )
    generators = conjugates(seed, x, y)
    found: dict[Perm, Word] = {unit: ()}
    todo = deque([unit])
    while todo:
        a = todo.popleft()
        for b, word in generators.items():
            value = mul(a, b)
            if value not in found:
                witness = reduce_word(found[a] + word)
                if mul(y, value) == mul(value, x):
                    return witness
                found[value] = witness
                todo.append(value)
    raise AssertionError("simple-factor assumptions or conjugacy failed")


def free_product_normal_form(word: Word, degree: int) -> tuple[tuple[int, int], ...]:
    """Reduced syllable form in C_degree * C_degree."""
    stack: list[tuple[int, int]] = []
    for letter in word:
        generator, exponent = abs(letter), 1 if letter > 0 else -1
        if stack and stack[-1][0] == generator:
            exponent += stack.pop()[1]
        exponent %= degree
        if exponent:
            stack.append((generator, exponent))
    return tuple(stack)


def fox_abelianized(word: Word, generator: int) -> dict[int, int]:
    exponent = 0
    coeffs: dict[int, int] = {}
    for letter in word:
        if letter < 0:
            exponent -= 1
        if abs(letter) == generator:
            coeffs[exponent] = coeffs.get(exponent, 0) + (1 if letter > 0 else -1)
        if letter > 0:
            exponent += 1
    return {k: v for k, v in coeffs.items() if v}


def closure(gens: list[Perm]) -> set[Perm]:
    unit = tuple(range(len(gens[0])))
    todo, seen = [unit], {unit}
    while todo:
        a = todo.pop()
        for b in gens:
            value = mul(a, b)
            if value not in seen:
                seen.add(value)
                todo.append(value)
    return seen


def test_constructive_degree_three_detection() -> None:
    x, y = (1, 2, 0, 3, 4), (0, 1, 3, 4, 2)
    trivial = (2, 4, 5, 7, 8, 10)
    word = compiler(x, y, trivial)
    assert word and len(word) < 5000
    assert all(not free_product_normal_form(word, t) for t in trivial)
    assert not fox_abelianized(word, 1) and not fox_abelianized(word, 2)
    w = evaluate(word, x, y)
    assert mul(y, w) == mul(w, x)
    unit = tuple(range(5))
    assert mul(mul(x, x), x) == mul(mul(y, y), y) == unit
    z = mul(y, inverse(x))
    kernel_generators = [z, mul(mul(x, z), inverse(x))]
    kernel_generators.append(mul(mul(x, kernel_generators[-1]), inverse(x)))
    even = {
        p for p in permutations(range(5))
        if sum(p[i] > p[j] for i in range(5) for j in range(i + 1, 5)) % 2 == 0
    }
    assert closure(kernel_generators) == even


def test_compiler_with_more_than_one_trivial_degree() -> None:
    x, y = (1, 2, 0, 3, 4), (0, 1, 3, 4, 2)
    for trivial in ((), (2,), (5, 7), (2, 4, 5, 7, 8, 10)):
        word = compiler(x, y, trivial)
        assert all(not free_product_normal_form(word, t) for t in trivial)
        assert not fox_abelianized(word, 1) and not fox_abelianized(word, 2)
        w = evaluate(word, x, y)
        assert mul(y, w) == mul(w, x)


def test_finite_product_normal_forms() -> None:
    for n in range(2, 15):
        assert not free_product_normal_form(commutator((1,) * n, (2,)), n)
        assert free_product_normal_form((1, 2, -1, -2), n)
        assert not free_product_normal_form((1, 2, -2, -1), n)
