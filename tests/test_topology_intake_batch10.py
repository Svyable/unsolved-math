"""Batch 10 intake regression controls (issue #29), not a verified research packet.

AI-assisted audit, 2026-12-06. No independent reviewer or Lean compilation.
Original targets (not endorsed): exotic minimal T3 caps at (b1,chi,sigma)
=(2,36,-24); g4 of (2,-3)-cable of 5_2 equals 2; exotic free-group
2-sphere links; nonbounding of Sigma(3,7,10) (also discusses Sigma(4,5,9));
exotic CP2#CP2bar; slice iff ribbon for P(1,-3,7,-5); essential S3
isotopy in S1xS3; nonconcordant strongly quasipositive knots with equal
Upsilon; exact Seifert fillings stably Stein; AP exotic CP2#2CP2bar
trisection genus >=5. Proposed upstream module: FourManifoldsBatch10.lean.

Source/claim mapping (accessed 2026-12-06):
- https://arxiv.org/abs/1407.1795, Thm 1.14: alternating Upsilon is
  determined by signature. Positive torus knots and their connected sums
  are strongly quasipositive. T(2,5) and T(2,3)#T(2,3) have signature -4;
  the determinant of their concordance difference is 45, not a square,
  contradicting the Fox-Milnor necessary condition for sliceness.
  This settles entry 8 as stated, with no mutation or Floer search needed.
- https://www.sciencedirect.com/science/article/abs/pii/S0378437103005855:
  an even number of odd pretzel parameters gives two components. Entry 6
  is not a knot statement even though the determinant calculation is 64.
- https://arxiv.org/abs/1202.1463: Hom's two epsilon branches for cabling.
  For the positive 5_2 convention tau=1, epsilon=+1 (not -1), so cable
  tau=0; this alone gives no positive genus lower bound. 5_2 is a twist
  knot with unknotting number 1, not 2. Confirm convention and other
  invariants before reasserting the genus interval. KnotInfo: https://knotinfo.org/.
- https://arxiv.org/abs/1410.8133 classifies genus TWO trisections;
  https://arxiv.org/abs/2503.04607 treats weakly reducible genus-three
  trisections. Do not infer a classification of all genus-three trisections
  from the former. Entry 10 requires a valid genus-three exclusion too.
- https://arxiv.org/abs/2608.17267: check latest revision/status before
  classifying entry 5 as open or solved; October author page
  https://bwuebben.github.io/papers/exotic-four-manifolds/ describes a
  conditional construction and unresolved filling problem.
- Entries 1, 3, 4, 7, 9: unresolved intake, not verified open problems.
  For 1, specify relative boundary marking and minimality. For 3, link
  homotopy is not ambient topological isotopy; no free-group certificate
  or smooth obstruction supplied. For 4, verify correction terms, plumbing
  and ranks; a lattice embedding is a necessary condition, not a filling
  certificate. For 7, justify cut-open h-cobordism and isotopy separately.
  For 9, define stabilization, attaching data and deformation equivalence.
- https://github.com/google-deepmind/formal-conjectures/blob/main/STATEMENTS.md:
  declarations must match sources; no axiom/opaque/constant placeholders.
  None of the proposed custom topology types was elaborated in Lean.

Tests below verify only finite arithmetic/combinatorics, not the cited
geometric theorems, current open status or independent verification.
"""

from fractions import Fraction
from itertools import product
from math import isqrt, prod


def pretzel_components(parameters: tuple[int, ...]) -> int:
    # Endpoint graph: (tangle, level [top/bottom], side [left/right]).
    nodes = list(product(range(len(parameters)), range(2), range(2)))
    graph = {v: set() for v in nodes}

    def join(a: tuple[int, int, int], b: tuple[int, int, int]) -> None:
        graph[a].add(b)
        graph[b].add(a)

    for i, twists in enumerate(parameters):
        for side in range(2):
            join((i, 0, side), (i, 1, side ^ (twists % 2)))
        for level in range(2):
            join((i, level, 1), ((i + 1) % len(parameters), level, 0))
    count = 0
    unseen = set(nodes)
    while unseen:
        count += 1
        pending = [unseen.pop()]
        while pending:
            for v in graph[pending.pop()] & unseen:
                unseen.remove(v)
                pending.append(v)
    return count


def test_pretzel_component_and_determinant_screen() -> None:
    p = (1, -3, 7, -5)
    assert pretzel_components(p) == 2
    assert pretzel_components((1, -3, 7)) == 1
    assert pretzel_components((2, -3, 7, -5)) == 1
    assert abs(prod(p) * sum(Fraction(1, x) for x in p)) == 64
    assert sum(abs(x) for x in p) == 16  # diagram size, not minimal crossing number


def test_matched_upsilon_nonsquare_determinant() -> None:
    # For alternating knots Upsilon(t) = sigma/2 * min(t, 2-t).
    signatures = (-4, -2 - 2)
    assert signatures[0] == signatures[1]
    for j in range(201):
        t = Fraction(j, 100)
        assert Fraction(signatures[0], 2) * min(t, 2-t) == (
            Fraction(signatures[1], 2) * min(t, 2-t)
        )
    # T(2, odd q) has determinant q. Determinants multiply under sum.
    det_difference = 5 * 3 * 3
    assert det_difference == 45
    assert isqrt(det_difference)**2 != det_difference


def test_hom_cable_arithmetic() -> None:
    p, q, tau = 2, -3, 1
    assert p*tau + (p-1)*(q-1)//2 == 0  # epsilon +1
    assert p*tau + (p-1)*(q+1)//2 == 1  # epsilon -1, hypothetical


def test_trisection_euler_characteristic() -> None:
    b2 = 3
    chi = 2 + b2  # closed simply connected
    for g in (3, 4):
        admissible = {ks for ks in product(range(g+1), repeat=3)
                      if 2+g-sum(ks) == chi}
        if g == 3:
            assert admissible == {(0, 0, 0)}
        else:
            assert admissible == {(1, 0, 0), (0, 1, 0), (0, 0, 1)}
    # Numerical feasibility is not existence or reducibility of a trisection.
