"""Finite controls for the sparse-marker near-optimal rank construction (#29).

No huge interpolation word is computed. The universal claim is deductive.
"""

from itertools import permutations, product
from math import factorial, gcd

Perm = tuple[int, ...]
UNIT = tuple(range(5))
A5 = tuple(
    p for p in permutations(range(5))
    if sum(p[i] > p[j] for i in range(5) for j in range(i + 1, 5)) % 2 == 0
)
U = (1, 2, 3, 4, 0)
V = (1, 2, 0, 3, 4)
MARKER = (UNIT, UNIT, U, V)


def mul(a: Perm, b: Perm) -> Perm:
    return tuple(a[b[i]] for i in range(len(a)))


def inv(a: Perm) -> Perm:
    return tuple(a.index(i) for i in range(len(a)))


def closure(gens: tuple[Perm, ...]) -> set[Perm]:
    seen, todo = {UNIT}, [UNIT]
    while todo:
        a = todo.pop()
        for b in gens:
            c = mul(a, b)
            if c not in seen:
                seen.add(c)
                todo.append(c)
    return seen


def differences(values: tuple[Perm, ...]) -> tuple[Perm, ...]:
    return tuple(mul(a, inv(b)) for a, b in zip(values, values[1:], strict=False))


def blocks(payload: tuple[Perm, ...], length: int) -> list[tuple[Perm, ...]]:
    return [MARKER + seq for size in (length, length + 1)
            for seq in product(payload, repeat=size)
            if all(a != b for a, b in zip(seq, seq[1:], strict=False))]


def recover(ds: tuple[Perm, ...], marker_index: int) -> tuple[Perm, ...]:
    values = [UNIT] * (len(ds) + 1)
    for j in range(marker_index - 1, -1, -1):
        values[j] = mul(ds[j], values[j + 1])
    for j in range(marker_index, len(ds)):
        values[j + 1] = mul(inv(ds[j]), values[j])
    return tuple(values)


def test_marker_recognition_and_window_reconstruction() -> None:
    payload = tuple(p for p in A5 if p not in MARKER)[:3]
    length = 1
    k = length + 8
    words = blocks(payload, length)
    assert len(words) == 9
    windows = set()
    for chain in product(words, repeat=3):
        values = sum(chain, ())
        for i in range(len(values) - k):
            windows.add(values[i:i + k + 1])
    known: dict[tuple[Perm, ...], Perm] = {}
    assert closure((inv(U), mul(U, inv(V)))) == set(A5)
    for values in windows:
        ds = differences(values)
        # The complete-marker index is read from the equality pattern alone.
        pos = next(j for j in range(k - 2) if ds[j] == UNIT)
        assert values[pos:pos + 4] == MARKER
        assert recover(ds, pos) == values
        assert known.setdefault(ds, values[0]) == values[0]
    assert len(known) == len(windows)
    print(f"distinct complete windows: {len(windows)}")


def test_finite_automorphism_orbit_control() -> None:
    # All conjugations by S5 include Aut(A5). The proof for arbitrary Q uses
    # only preservation of equality and fixation of two generating elements.
    payload = tuple(p for p in A5 if p not in MARKER)[:2]
    words = blocks(payload, 1)
    k = 9
    windows = set()
    for chain in product(words, repeat=3):
        values = sum(chain, ())
        windows.update(values[i:i + k + 1] for i in range(len(values) - k))
    differences_set = {differences(values) for values in windows}
    for h in permutations(range(5)):
        hi = inv(h)
        conj = {g: mul(mul(h, g), hi) for g in A5}
        for ds in differences_set:
            transformed = tuple(conj[g] for g in ds)
            if transformed in differences_set:
                assert h == UNIT and transformed == ds
    print(f"orbit representatives checked: {len(differences_set)}")


def test_cutoff_and_near_optimal_coefficient() -> None:
    for length in (1, 2, 10, 100, 1000):
        a = length + 4
        for n in range(a * (a - 1), a * (a - 1) + 50):
            q, r = divmod(n, a)
            assert q >= r
            assert (q - r) * a + r * (a + 1) == n
            payload_count = n - 4 * q
            assert payload_count * a >= n * length
    # Rational verification of |Q|-4 >= sqrt(|Q|) and explicit examples.
    for m in (5, 7, 9, 11):
        size = factorial(m) // 2
        assert (size - 4)**2 >= size
    # For epsilon=1/100, choose L=800 and A7; bound each loss by 1/200.
    size, length = factorial(7) // 2, 800
    assert 200 * 4 <= length + 4
    assert (size - 4)**200 >= size**199
    for m in (2, 6, 30):
        for n in range(100, 200):
            g = gcd(n, m)
            assert g * (n // g) == n
