# Erdős #796 — exact values g₃(81..90)

For k ≥ 2, g_k(n) is the largest size of A ⊆ {1, …, n} such that every
integer m has fewer than k representations m = a₁a₂ with a₁ < a₂ in A.
Erdős #796 asks about the second-order term of g₃(n); this package is a
finite exact computation of its values, not a solution of the problem.

## Claim

```
g3(81..90) = 60, 61, 62, 62, 63, 64, 65, 65, 66, 66
```

Prior table (credited): Jude Wallis, `EconLearn/erdos796-gk`
(September 2026), gives proven-optimal g₃(n) for n ≤ 80, ending
g₃(76..80) = 57, 57, 58, 59, 59. Shlok Bendkule (aiXiv:2612.03873,
12 December 2026) independently computed g₃(66..75) extending OEIS
A401834 (which stopped at n = 65, Seiichi Manyama). No values beyond
n = 80 were located on 2026-12-25 in web or GitHub searches; no claim
of absolute bibliographic novelty is made.

## Why the computation is exhaustive

- g₃ is nondecreasing and g₃(n) ≤ g₃(n−1) + 1 (delete n from an optimal
  set). Starting from g₃(80) = 59, each step n = 81..90 is therefore a
  decision: a witness of size g₃(n−1)+1 inside {1..n} proves the jump,
  and infeasibility of that size proves g₃(n) = g₃(n−1).
- Witnesses for every n = 80..90 are embedded in the verifier and
  checked by brute force directly from the definition (every product
  of two distinct elements counted; maximum representations = 2).
- The three non-jump steps are proved infeasible by CP-SAT
  (OR-Tools): binary x_i; for each product m with factor pairs
  (a, b), a < b ≤ n — distinct pairs with the same product are
  automatically disjoint — at most two pairs can be fully selected,
  encoded as: for every triple of pairs, the six endpoints sum to
  ≤ 5, and the endpoints of all r pairs of m sum to ≤ r + 2; plus
  Σx ≥ target. Results: n = 84, target 63 INFEASIBLE (141 s);
  n = 88, target 66 INFEASIBLE (236 s); n = 90, target 67 INFEASIBLE
  (491 s), 4 workers.
- The starting value is not taken on trust: the verifier re-proves
  g₃(80) = 59 by CP-SAT maximization (OPTIMAL, 44 s), reproducing the
  last value of Wallis's table as a control. A planted sensitivity
  control {1, 2, 3, 4, 6, 12} (12 = 1·12 = 2·6 = 3·4) is rejected by
  the brute-force checker, as it must be.
- A second encoding (SAT triple clauses + sequential-counter
  cardinality, CaDiCaL) was tried as a cross-check during the search:
  its satisfiable controls (targets 62/62/66 at n = 83/84/90) agreed,
  but it did not finish the three infeasibility proofs in 7 minutes
  and is not part of the verification.

## Verify

```
python3 verify_erdos796.py --quick   # witnesses + controls, seconds
python3 verify_erdos796.py           # + CP-SAT proofs, ~15 min, 4 cores
```

Full mode needs OR-Tools (`pip install ortools`). It ends with
PASS/FAIL.

## Scope

Ten new exact values of a finite sequence. This does not determine
the second-order constant in Erdős #796 and does not resolve the
problem. License: MIT.
