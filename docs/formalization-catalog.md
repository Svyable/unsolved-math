# Provisional research-to-formalization catalog

This is an ordinary documentation index, not a research-cycle packet, queue
ranking, novelty certification or verified problem-status change. See
[research integrity](research-integrity.md) and
[external promotion gates](research-promotion.md). Operator-directed,
AI-assisted research prepared for Sven Hardy Benson; independent mathematical
review and a complete priority audit are outstanding.

## Cyclic-cover spectra

Canonical public record: [issue #29](https://github.com/Svyable/unsolved-math/issues/29).
[Complete historical claim index](https://github.com/Svyable/unsolved-math/issues/29#issuecomment-7462634741).
[Latest promotion index](https://github.com/Svyable/unsolved-math/issues/29#issuecomment-7468317441).
CV-15 is the preferred direct proof architecture, replacing the need for the
CV-11 inflation and correction lemmas in the headline theorem. Retain earlier
work as separately scoped evidence.

| Candidate | Exact scope | Evidence and status |
|---|---|---|
| CV-15 exact finite spectra | Every finite divisor-closed set of degrees >=2 containing 2, realized exactly by an Alexander-trivial fusion-one ribbon 2-knot with integral homology sphere covers | [P2 proof draft](https://github.com/Svyable/unsolved-math/issues/29#issuecomment-7465605448) |
| CV-15 fixed A5 complexity | For every such spectrum and every epsilon>0, at least 60^(n(1-epsilon)) independent index-60 kernels at all sufficiently large n; liminf minimum group rank/n >=1-epsilon | [P2 proof](https://github.com/Svyable/unsolved-math/issues/29#issuecomment-7465605448), [P1 tests](https://github.com/Svyable/unsolved-math/commit/dac2df784d8874a5801ddbe9ecf68b21ad9e0af9) |
| CV-15 representation extremum | Fixed finite target normalized representation-count growth has strict word-dependent bound below 1; at each finite spectrum, fixed A5 supremum is 1, not attained. Does not settle actual minimum-rank attainment. | [P2 proof](https://github.com/Svyable/unsolved-math/issues/29#issuecomment-7465612983) |
| CV-03 LCM counterexample | Explicit commutator word: trivial degrees 2 and 3, nontrivial degree 6. Finite permutation claims checked; group/topology inference remains draft. | [P2 manuscript §7](https://github.com/Svyable/unsolved-math/issues/29#issuecomment-7463871659), [finite Lean audit](https://github.com/Svyable/unsolved-math/issues/29#issuecomment-7463886401) |
| CV-04 and CV-06 | Computably enumerable spectrum necessity; non-c.e. divisor-closed counterexample; further conditional finite-detection obstruction | [P2 CV-04](https://github.com/Svyable/unsolved-math/issues/29#issuecomment-7448401438), [P2 CV-06](https://github.com/Svyable/unsolved-math/issues/29#issuecomment-7448530374) |

Novelty is not established. Hall's direct-power mechanism, Lubotzky word
interpolation, Silver–Williams representation shifts and Kanenobu's ribbon
knot presentation and fusion rank bound are prior art; see the detailed
bibliography in the [CV-15 note](https://github.com/Svyable/unsolved-math/issues/29#issuecomment-7465605448).
Do not describe the classical support lemmas as new research discoveries.

## Formalization portability evidence

- [32 audited declarations, Lean 4.19.0](https://github.com/Svyable/unsolved-math/issues/29#issuecomment-7466218581).
  Seven finite permutation declarations and 25 conditional algebra declarations.
- [Portable Challenge and exact verification record](https://github.com/Svyable/unsolved-math/issues/29#issuecomment-7468333786).
  Six selected support declarations compared on Lean 4.35.0-rc2, con-ron,
  NanoDa and Lean default kernel accepted. Actual same-head CI passed at
  `2205f507718720fe1d6627d3a12c671cfab1ccdb` in the private
  [lab PR #10](https://github.com/Svyable/unsolved-math-lab/pull/10),
  project `formalization/palomar/cyclic-spectrum-support`.
  The six Challenge holes are intentional statement stubs; the Solution has
  no admitted proofs. This is a local Comparator pilot, not registry review.
  Only permitted standard Lean axioms in audited dependencies.
- Main theorem still lacks free-group instances, actual finite simple-group
  witnesses, full marker language and finite counts, entropy limits, cyclic
  presentation semantics and geometric realization. The pilot is not the
  headline theorem and may not meet the registry's research-interest gate.

## External destinations

- **Palomar**: complete the abstract cyclic-presentation realization and
  fixed-target representation extremal theorem first; topology separately.
  Exact public licensed commit, module-system source files, small independent
  Challenge (allowed imports), matching Solution, current Comparator and
  permitted axioms, complete structured metadata, human review/approval.
  [Current submission guide](https://palomar-registry.org/how-to-submit).
  The private lab pilot is not submission-eligible as-is.
- **DeepMind Formal Papers**: after canonical reviewed 2026 manuscript release,
  use the applicable `formal-papers-2026` directory (`other/<slug>` for
  non-arXiv work, actual arXiv identifier otherwise); source rights, CLA,
  duplicate check, current PaperLib and Mathlib pins, theorem-to-source
  mapping, doctor preflight/check-pr and scoped build.
  [Contributor guide](https://github.com/google-deepmind/formal-papers/blob/main/CONTRIBUTING.md).
- **DeepMind Formal Conjectures**: candidate open questions from this work
  (not certified community-open) are existence of an infinite spectrum for a
  noncyclic Alexander-trivial fusion-one ribbon knot and attainment of the
  actual normalized minimum-generator rank coefficient 1. Require exact
  sourced statements, literature/duplicate checks, appropriate category/AMS
  attributes and discussion before any upstream proposal.
  [Statement policy](https://github.com/google-deepmind/formal-conjectures/blob/main/STATEMENTS.md).
- **Mathlib/PaperLib**: only missing, reusable mathematics after API and
  prior-art audit. Do not submit a duplicate custom group library.

No registration, external submission, official accepted cycle, licence
change, human sign-off or proof of the whole manuscript is claimed.
