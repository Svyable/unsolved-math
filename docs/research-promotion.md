# Research preservation and external promotion

Operator-requested policy proposal, 2026-12-06. This supplements, never
overrides, [research integrity](research-integrity.md), [hourly-loop gates](hourly-loop.md),
or AGENTS.md. No external submission is authorized by this document.

## Canonical record and material delta

- Use the frozen problem identifier and exact quantified statement, with domain,
  conventions, markings, equivalence relation and source version. Off-queue intake
  belongs in an issue until a compliant cycle is selected; do not invent a case,
  rank, status, or independent verification.
- For each distinct delta record a stable claim ID, what was already known,
  what changed, hypotheses, exact conclusion, proof or counterexample,
  dependency arrows (proved, conditional, shared method, or refuted), explicit
  nonclaims, sources with theorem/page and date, input and output hashes,
  toolchain, reproduction command, and falsification conditions.
- Separate provenance, mathematical validity, novelty, formalization,
  reproducibility and publication readiness. These are independent dimensions,
  not a single confidence number. A known theorem is useful provenance, not new
  knowledge. A counterexample to a malformed prompt is not a counterexample to
  its intended conjecture. A finite test is not a universal proof.
- Preserve negative results and corrections; link superseded claims instead of
  deleting their history. Deduplicate by exact statement and proof mechanism.
  Save only genuinely changed knowledge as a material progress unit. Avoid
  claiming all source material is captured unless inventory and scope are known.
- Keep proofs and evidence in compliant case/cycle packets when eligible;
  ordinary issues may hold provisional evidence and source indexes. Private
  working notes may live in unsolved-math-lab; do not promote private material
  without explicit approval. Use immutable commit links for executable artifacts.

## Promotion ladder (hard gates)

| Stage | Evidence required | Permitted output |
|---|---|---|
| P0 capture | Exact source, statement, reason to retain, uncertainty | Issue or private working note |
| P1 reproduce | Versioned runnable artifact or explicit hand-checkable certificate; record finite scope | Evidence-linked test/tool PR or counterexample note |
| P2 theorem candidate | Complete proof draft, dependency audit, boundary cases, comparison with nearest literature, explicit novelty unknown if not established | Private manuscript; public clearly labeled provisional note |
| P3 independent validation | Fresh reviewer/context starts from frozen statement and raw evidence; independent proof or counterexample attempt; all critical objections resolved; human mathematical review for publication | Reviewed manuscript candidate, not a parent problem status change |
| P4 formalization | Exact statement matches intended mathematics, pinned Lean/Mathlib/PaperLib, clean build, axiom audit and nonvacuity witnesses | Formal artifact, with exact dependencies and limits |
| P5 external release | P3 plus P4 when target requires formal proof, source rights, attribution, destination fit, duplicate checks, exact approved packet and human consent | Preprint or destination-specific issue/PR |

P4 does not automatically establish novelty, and a formal statement with
`sorry` is not P4 proof. For an open conjecture statement, formal statement
validation can be promoted without a proof, but the question must be correctly
sourced and explicitly open; do not imply a resolution. For any use of custom
axioms, imported literature assumptions, or native evaluation, record them
separately; never claim axiom-free proof from a successful build. Run
`#print axioms` on the exact declaration. Check that hypotheses are satisfiable,
that the conclusion is not vacuous, and that equivalent mathematical statements
have not been silently weakened. Formal proof links must pin a declaration and
revision, not just a repository.

## Routing rules (checked 2026-12-06; recheck at submission)

- [DeepMind Formal Conjectures](https://github.com/google-deepmind/formal-conjectures/blob/main/CONTRIBUTING.md):
  source-linked research-level statement; search existing statements/issues,
  coordinate via issue, use exact category and AMS tags, correct folder and
  existing definitions, no invented axioms or placeholders in definitions.
  Long proofs go in the contributor's repository with stable formal_proof link.
  Follow [statement guidance](https://github.com/google-deepmind/formal-conjectures/blob/main/STATEMENTS.md)
  and [proof guidance](https://github.com/google-deepmind/formal-conjectures/blob/main/PROOFS.md).
  Do not mark an open problem solved on an agent's assertion.
- [DeepMind Formal Papers](https://github.com/google-deepmind/formal-papers/blob/main/CONTRIBUTING.md):
  formalizes existing identifiable works, not a substitute for publication or
  peer review. After manuscript release, license and duplicate checks, route
  work to the year/period repository (e.g. formal-papers-2026); shared reusable
  PaperLib lemmas to formal-papers. Run their doctor preflight/check-pr and
  scoped build, preserve exact theorem mapping, formalization.yaml, provenance,
  and audit transitive axioms including megatheorems. Respect Apache-2.0,
  copyright holder permissions, CLA and AI-origin policy; do not commit raw
  manuscript sources. Human performs CLA/sign-off. No automatic submission.
- [AlphaEvolve problem repository](https://github.com/google-deepmind/alphaevolve_repository_of_problems):
  only scoped, relevant computational problem or verifier improvements;
  runnable inputs, objective/constraints, independent verifier, baseline and
  reproducible measured results. Existing collection accompanies a paper;
  discuss fit first. Do not substitute a search score for proof.
- [MathEconLib](https://github.com/matheconlib/matheconlib/blob/main/CONTRIBUTING.md):
  economics or mathematics demonstrably needed by its economic API.
  Search Mathlib and library, use design issue for foundational changes;
  leaf theorems or worked applications may go directly to scoped PR.
  ForMathlib material must be reusable and needed, not a dumping ground.
  Core never imports tests/examples. For main results construct a checked
  concrete application. Follow imports regeneration, lake build, proof
  integrity check, API stability, citation and license standards. No sorry,
  admit, native_decide or custom axioms per its current policy. Unrelated
  topology/group theory belongs in its own repo or Mathlib if independently
  useful. A fork is not upstream acceptance.
- [Mathlib](https://github.com/leanprover-community/mathlib4):
  general reusable missing mathematics; search existing API first, minimize
  imports, follow upstream style and tests. Do not create a parallel library
  solely to accommodate a draft.

## Decision rubric for candidate work

Rank candidates for preparation (not the dataset's official queue) on:
mathematical significance, exactness, nearest-literature delta, proof
completeness, independent reproducibility, formalization feasibility, and
destination fit. Hard gates override any score. Prioritize a short rigorous
counterexample or reusable bridge lemma over a sweeping unverifiable claim.
Require at least one fresh attempt to falsify a theorem before promotion.
If novelty remains unknown, publish only as a labeled note or reproduction
after approval; never market a discovery solely because an AI derived it.
If a route is blocked, preserve the precise missing dependency and move to
another bounded target. All external publication requires explicit operator
approval of the actual artifact; this policy does not change repository
merge rules or the existing two-lane research protocol.

## Acceptance record for every candidate

Record: claim ID; stage; frozen statement; cited source and version; prior
art and nearest difference; proof dependencies; exact evidence links and
checksums; reviewer identity/context and independence; Lean toolchain and
axioms when relevant; rights and attribution; destination and duplication
check; remaining blockers; approval; external URL when actually submitted.
No fabricated review, acceptance, priority, or endorsement.
