"""Batch 11 intake guardrails, AI-assisted 2026-12-06 (issue #29).

Not a research cycle, novelty claim, independent review or Lean proof.
Literature dependencies and derived reductions:
- Bartels--Teichner, https://math.berkeley.edu/~teichner/Papers/2-spheres.pdf:
  Alexander duality gives H2(S4-L)=0 for a union of spheres; Hopf gives
  H2(pi1)=0. Meridians give H1(F_m) ~= H1(G); Stallings identifies all
  lower-central quotients. For m>=2 G cannot be nilpotent, as the explicit
  unitriangular witnesses below illustrate at any prescribed depth.
  This rejects the nilpotent premise, not the existence of exotic links.
- Issa--McCoy, https://arxiv.org/abs/1807.10310, Thm 2 and Cor 3:
  standard central weight -e with e>=2 excludes rational balls and d=0
  for Seifert integral homology spheres. Consequently sum(1/a_i)>=1
  excludes all pairwise coprime multiplicity tuples, since beta_i>=1
  and e=sum(beta_i/a_i)+1/P. In particular every (2,3,5,r) with r>1
  coprime to 30 is excluded. The two Batch 10 triples also have e=2.
- Elkies, https://arxiv.org/abs/math/9906019: the short characteristic
  vector test is complete for positive definite unimodular lattices.
- Greene--Issa--McCoy, https://arxiv.org/abs/2610.27095 (Oct 2026 preprint):
  claims the general tree-lattice weight-one theorem. Do not register
  that theorem as an open conjecture. Full proof not reviewed here.
- Harichurn--Khan--Nemethi--Svoboda, https://arxiv.org/abs/2610.36472
  (Oct 2026 preprint): classification of d=0 for Sigma(2,q,r).
  Read before enumerating that locus. Lee--Savk Question 1.4,
  https://arxiv.org/abs/2508.15384, asks whether a Seifert sphere with
  d=0 fails to bound a rational ball; central weight -1 is necessary,
  not sufficient for d=0. No solution claimed; current status not certified.
Finite tests below check arithmetic and explicit group witnesses only.
"""
from fractions import Fraction
from itertools import combinations
from math import gcd, prod


def normalized_data(a: tuple[int, ...]) -> tuple[int, tuple[int, ...]]:
    assert len(a) >= 3 and all(x > 1 for x in a)
    assert all(gcd(x, y) == 1 for x, y in combinations(a, 2))
    p = prod(a)
    beta = tuple((-pow(p // x, -1, x)) % x for x in a)
    e = sum(Fraction(b, x) for x, b in zip(a, beta, strict=True)) + Fraction(1, p)
    assert e.denominator == 1 and all(0 < b < x for x, b in zip(a, beta, strict=True))
    return int(e), beta


def test_prior_batch_seifert_corrections() -> None:
    assert normalized_data((3, 7, 10)) == (2, (2, 3, 9))
    assert normalized_data((4, 5, 9)) == (2, (3, 4, 4))
    assert normalized_data((2, 3, 5, 7)) == (2, (1, 2, 2, 3))
    assert normalized_data((2, 3, 7)) == (1, (1, 1, 1))


def test_reciprocal_sum_screen() -> None:
    assert sum(Fraction(1, x) for x in (2, 3, 5)) == Fraction(31, 30)
    for r in range(2, 1001):
        if gcd(r, 30) == 1:
            assert normalized_data((2, 3, 5, r))[0] >= 2
    for k in (3, 4):
        for a in combinations(range(2, 21), k):
            if (
                all(gcd(x, y) == 1 for x, y in combinations(a, 2))
                and sum(Fraction(1, x) for x in a) >= 1
            ):
                assert normalized_data(a)[0] >= 2


def multiply(a: list[list[int]], b: list[list[int]]) -> list[list[int]]:
    return [
        [sum(x*y for x, y in zip(row, col, strict=True)) for col in zip(*b, strict=True)]
        for row in a
    ]


def identity(n: int) -> list[list[int]]:
    return [[int(i == j) for j in range(n)] for i in range(n)]


def test_unbounded_commutator_depth_witnesses() -> None:
    # For each d>=1 work in UT_(d+1)(Z). Let X=I+E_12 and
    # Y=I+sum E_(i,i+1), i>=2 (1-based). For a first-row R,
    # [I+R,Y]=I+R(Y-I) using [U,V]=U^-1 V^-1 U V.
    # Iterating produces I+E_(1,j+1) in gamma_j for j<=d.
    for d in range(1, 13):
        n = d + 1
        y = identity(n)
        for i in range(1, n-1):
            y[i][i+1] = 1
        yi = identity(n)
        for i in range(1, n):
            for j in range(i+1, n):
                yi[i][j] = (-1)**(j-i)
        assert multiply(y, yi) == multiply(yi, y) == identity(n)
        x = identity(n)
        x[0][1] = 1
        for j in range(1, d+1):
            expected = identity(n)
            expected[0][j] = 1
            assert x == expected and x != identity(n)
            xi = identity(n)
            xi[0][j] = -1
            assert multiply(x, xi) == identity(n)
            x = multiply(multiply(multiply(xi, yi), x), y)
        assert x == identity(n)
