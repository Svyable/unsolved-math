"""Fixed-target representation shift of R(2,2), issue #29."""

from collections import Counter
from itertools import permutations, product

Perm = tuple[int, ...]
State = tuple[Perm, Perm, Perm, Perm]


def mul(a: Perm, b: Perm) -> Perm:
    return tuple(a[b[i]] for i in range(len(a)))


def inv(a: Perm) -> Perm:
    return tuple(a.index(i) for i in range(len(a)))


def step(state: State) -> State:
    a, b, c, d = state
    # z_i z_(i+3) z_(i+4) = z_(i+2) z_(i+3).
    e = mul(mul(mul(inv(d), inv(a)), c), d)
    assert mul(mul(a, d), e) == mul(c, d)
    return b, c, d, e


def test_s3_representation_periods() -> None:
    group = list(permutations(range(3)))
    states = set(product(group, repeat=4))
    assert {step(state) for state in states} == states
    counts: Counter[int] = Counter()
    while states:
        start = min(states)
        state = start
        length = 0
        while True:
            states.remove(state)
            length += 1
            state = step(state)
            if state == start:
                break
        counts[length] += 1
    print(dict(sorted(counts.items())))
    assert sum(length * count for length, count in counts.items()) == 1296
    assert counts[1] == 1
    assert all(length == 1 or length % 3 == 0 or length % 4 == 0 for length in counts)
    assert counts[3] > 0 and counts[4] > 0
    for degree in range(2, 1001):
        assert any(length > 1 and degree % length == 0 for length in counts) == (
            degree % 3 == 0 or degree % 4 == 0
        )
