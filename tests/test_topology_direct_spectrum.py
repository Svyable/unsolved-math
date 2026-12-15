"""Finite controls for direct periodic constraints and fixed-A5 markers.

Universal interpolation and growth are proved in issue #29, not by these tests.
Permutations compose right factor first.
"""
from itertools import pairwise, product

Perm = tuple[int, ...]


def mul(a: Perm, b: Perm) -> Perm:
    return tuple(a[b[i]] for i in range(len(a)))


def inv(a: Perm) -> Perm:
    return tuple(a.index(i) for i in range(len(a)))


def cycle(n: int, points: tuple[int, ...]) -> Perm:
    a = list(range(n))
    for i, j in zip(points, points[1:] + points[:1], strict=True):
        a[i] = j
    return tuple(a)


def even(a: Perm) -> bool:
    return sum(a[i] > a[j] for i in range(len(a)) for j in range(i+1, len(a))) % 2 == 0


def cycles(a: Perm) -> list[tuple[int, ...]]:
    seen: set[int] = set()
    out: list[tuple[int, ...]] = []
    for i in range(len(a)):
        if i in seen:
            continue
        seq = []
        while i not in seen:
            seen.add(i)
            seq.append(i)
            i = a[i]
        out.append(tuple(seq))
    return sorted(out, key=lambda p: (len(p), p))


def pair(d: int) -> tuple[Perm, Perm]:
    n = 2*d-1
    x = cycle(n, tuple(range(d)))
    y = cycle(n, tuple(range(d-1, n)))
    if d % 2 == 0:
        x = mul(x, cycle(n, (d, d+2)))
        y = mul(y, cycle(n, (0, 2)))
    return x, y


def conjugator(x: Perm, y: Perm) -> Perm:
    h = list(range(len(x)))
    cx, cy = cycles(x), cycles(y)
    for a, b in zip(cx, cy, strict=True):
        for i, j in zip(a, b, strict=True):
            h[i] = j
    ans = tuple(h)
    if not even(ans):
        fixed = [p[0] for p in cx if len(p) == 1]
        if len(fixed) >= 2:
            s = cycle(len(x), (fixed[0], fixed[1]))
        else:
            s = cycle(len(x), next(p for p in cx if len(p) == 2))
        ans = mul(ans, s)
    assert even(ans) and mul(y, ans) == mul(ans, x)
    return ans


def shift(x: Perm, a: Perm) -> Perm:
    return mul(mul(x, a), inv(x))


def witness(d: int) -> tuple[list[Perm], list[Perm]]:
    x, y = pair(d)
    a, b = mul(y, inv(x)), conjugator(x, y)
    aa, bb = [], []
    for _ in range(d):
        aa.append(a)
        bb.append(b)
        a, b = shift(x, a), shift(x, b)
    assert a == aa[0] and b == bb[0]
    return aa, bb


def test_periodic_small_degree_witnesses() -> None:
    for d in range(3, 41):
        aa, bb = witness(d)
        unit = tuple(range(2*d-1))
        assert all(a != unit and even(a) for a in aa)
        for i in range(d):
            assert mul(aa[i], bb[(i+1) % d]) == bb[i]
        for t in range(1, 51):
            assert all(a == aa[(i+t) % d] for i, a in enumerate(aa)) == (t % d == 0)


def test_fixed_alphabet_long_marker() -> None:
    q = 60
    unit = tuple(range(5))
    u, v = (1, 2, 3, 4, 0), (1, 2, 0, 3, 4)
    p = (unit, u, v)
    # r=3: regular chunk has one free entry, extended chunk two.
    # R=r+2=5 identities in the long marker; t=1 payload chunk per block.
    r = 3
    R = r+2
    marker = (unit,)*R+(u, v)
    blocks = [marker + free + (u, v) for free_length in (r-2, r-1)
              for free in product(p, repeat=free_length)]
    windows = set()
    k = 2*max(map(len, blocks))+R+2
    for chain in product(blocks, repeat=3):
        seq = sum(chain, ())
        windows.update(seq[i:i+k+1] for i in range(len(seq)-k))
    assert windows
    for b in windows:
        a = tuple(mul(x, inv(y)) for x,y in pairwise(b))
        pos = next(i for i in range(len(b)-R-1) if len(set(b[i:i+R])) == 1)
        assert b[pos:pos+R+2] == marker
        for t in range(1,R):
            assert a[pos+R-1-t] == unit and a[pos+R-1] != unit
        # recover the whole window from the marker's known first identity
        recovered = [unit]*len(b)
        for j in range(pos-1,-1,-1):
            recovered[j] = mul(a[j], recovered[j+1])
        for j in range(pos,len(a)):
            recovered[j+1] = mul(inv(a[j]), recovered[j])
        assert tuple(recovered) == b
    print(f"{len(windows)} distinct long-marker windows, fixed target order {q}")


def test_fixed_target_count_and_cutoff() -> None:
    # r=1000, t=1000 makes the free-symbol fraction > 99% with Q=A5.
    for r, t in ((3, 1), (10, 20), (1000, 1000)):
        A = (r+4)+t*r
        F = t*(r-2)
        for n in range(A*(A-1), A*(A-1)+10):
            s, j = divmod(n,A)
            assert s >= j
            assert (s-j)*A+j*(A+1) == n
            assert (s*F+j)*A >= n*F
    assert 100*1000*(1000-2) > 99*((1000+4)+1000*1000)


def test_interval_block_lengths_linear_cutoff() -> None:
    # The long-marker construction can use every length from A to 2A-1.
    # Each payload is split into chunks of length r or r+1.
    for r, t in ((3, 2), (4, 3), (10, 20), (400, 400)):
        marker = r + 4
        A = marker + t*r
        for n in (A, A+1, 2*A-1, 2*A, 3*A+7, 100*A-1):
            s, j = divmod(n, A)
            lengths = [A]*(s-1) + [A+j]
            free = 0
            for length in lengths:
                free_length = length-marker
                z, v = divmod(free_length,r)
                assert z >= v
                assert (z-v)*r+v*(r+1) == free_length
                free += free_length-2*z
            # free/n >= 1-marker/A-2/r, exact rational arithmetic.
            assert free*A*r >= n*(A*r-marker*r-2*A)
    r, t = 400, 400
    A = r+4+t*r
    assert 100*(A*r-(r+4)*r-2*A) > 99*A*r
