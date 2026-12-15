"""Explicit A5 cycles and constructive free-word interpolation (issue #29).

Integers 0..59 index even permutations of five letters in lexicographic order.
Letters +/-1,+/-2 denote c,d and their inverses. Composition is right first.
"""

from collections import deque
from itertools import combinations, permutations

Word = tuple[int, ...]
Pair = tuple[int, int]

A5 = [
    p for p in permutations(range(5))
    if sum(p[i] > p[j] for i in range(5) for j in range(i + 1, 5)) % 2 == 0
]
INDEX = {p: i for i, p in enumerate(A5)}
MUL = [[INDEX[tuple(a[b[i]] for i in range(5))] for b in A5] for a in A5]
INV = [row.index(0) for row in MUL]
CYCLES = ((1, 15, 26), (1, 15, 11, 36), (1, 15, 16, 25, 59))


def reduce_word(word: Word) -> Word:
    result: list[int] = []
    for letter in word:
        if result and result[-1] == -letter:
            result.pop()
        else:
            result.append(letter)
    return tuple(result)


def inverse(word: Word) -> Word:
    return tuple(-letter for letter in reversed(word))


def conj(a: Word, b: Word) -> Word:
    return reduce_word(a + b + inverse(a))


def comm(a: Word, b: Word) -> Word:
    return reduce_word(a + b + inverse(a) + inverse(b))


def evaluate(word: Word, pair: Pair) -> int:
    a, b = pair
    table = {1: a, 2: b, -1: INV[a], -2: INV[b]}
    value = 0
    for letter in word:
        value = MUL[value][table[letter]]
    return value


def images(gens: list[Pair]) -> set[Pair]:
    seen = {(0, 0)}
    todo = [(0, 0)]
    while todo:
        a, b = todo.pop()
        for c, d in gens:
            v = (MUL[a][c], MUL[b][d])
            if v not in seen:
                seen.add(v)
                todo.append(v)
    return seen


def assignments() -> dict[Pair, int]:
    required: dict[Pair, int] = {}
    for seq in CYCLES:
        value = 0
        for a, b in zip(seq, seq[1:] + seq[:1], strict=True):
            assert required.setdefault((a, b), value) == value
            value = MUL[INV[a]][value]
        assert value == 0
    return required


def separator(target: Pair, other: Pair) -> Word:
    """Find a word nontrivial at target and trivial at other."""
    found: dict[Pair, Word] = {(0, 0): ()}
    todo = deque([(0, 0)])
    while todo:
        a, b = todo.popleft()
        for letter, c, d in zip((1, 2), target, other, strict=True):
            v = (MUL[a][c], MUL[b][d])
            if v not in found:
                word = found[a, b] + (letter,)
                if v[0] and not v[1]:
                    return word
                found[v] = word
                todo.append(v)
    raise AssertionError("pairs are not separated")


def conjugates(word: Word, pair: Pair) -> dict[int, Word]:
    start = evaluate(word, pair)
    found = {start: word}
    todo = deque([start])
    while todo:
        a = todo.popleft()
        for letter, b in zip((1, 2), pair, strict=True):
            v = MUL[MUL[b][a]][INV[b]]
            if v not in found:
                found[v] = conj((letter,), found[a])
                todo.append(v)
    return found


def isolate(words: list[Word], pair: Pair) -> Word:
    """Balanced commutator tree retaining nonidentity at pair."""
    if len(words) == 1:
        return words[0]
    middle = len(words) // 2
    a, b = isolate(words[:middle], pair), isolate(words[middle:], pair)
    u = evaluate(a, pair)
    for v, word in conjugates(b, pair).items():
        if MUL[u][v] != MUL[v][u]:
            return comm(a, word)
    raise AssertionError("nontrivial conjugacy class must generate A5")


def achieve(seed: Word, pair: Pair, wanted: int) -> Word:
    generators = conjugates(seed, pair)
    found: dict[int, Word] = {0: ()}
    todo = deque([0])
    while todo:
        a = todo.popleft()
        if a == wanted:
            return found[a]
        for b, word in generators.items():
            v = MUL[a][b]
            if v not in found:
                found[v] = reduce_word(found[a] + word)
                todo.append(v)
    raise AssertionError("conjugates must generate A5")


def interpolation() -> Word:
    needed = assignments()
    result: Word = ()
    for pair, wanted in needed.items():
        if wanted:
            words = [separator(pair, other) for other in needed if other != pair]
            seed = isolate(words, pair)
            result = reduce_word(result + achieve(seed, pair, wanted))
    return result


def test_pairwise_surjectivity_and_periods() -> None:
    needed = assignments()
    assert len(needed) == 10
    assert all(len(images([(a, a), (b, b)])) == 60 for a, b in needed)
    for (a, b), (c, d) in combinations(needed, 2):
        assert len(images([(a, c), (b, d)])) == 3600
    assert all(seq[:2] == CYCLES[0][:2] for seq in CYCLES)
    assert all(len(seq) == n for seq, n in zip(CYCLES, (3, 4, 5), strict=True))


def test_constructive_interpolation() -> None:
    word = interpolation()
    assert word
    assert word == reduce_word(word)
    assert word.count(1) == word.count(-1) and word.count(2) == word.count(-2)
    assert all(evaluate(word, pair) == value for pair, value in assignments().items())
    print(f"interpolating commutator word: {len(word)} letters")
    for n in range(3, 101):
        # 3,4,5 and adding three covers all n >= 3.
        base = 3 + (n - 3) % 3
        seq = CYCLES[base - 3] + CYCLES[0] * ((n - base) // 3)
        assert len(seq) == n
        assert seq[:2] == CYCLES[0][:2]
        for i, a in enumerate(seq):
            b, c = seq[(i + 1) % n], seq[(i + 2) % n]
            assert MUL[a][evaluate(word, (b, c))] == evaluate(word, (a, b))
