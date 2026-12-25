#!/usr/bin/env python3
"""Verifier for Erdos #796 exact values g3(81..90).

g3(n) = max |A|, A subset of {1..n}, such that every integer m has at most
two representations m = a*b with a < b in A.

Claim: g3(81..90) = 60, 61, 62, 62, 63, 64, 65, 65, 66, 66,
extending the table of Jude Wallis (EconLearn/erdos796-gk, Sep 2026),
which gives g3(n) for n <= 80 with g3(80) = 59; Bendkule (aiXiv:2612.03873,
12 Dec 2026) independently computed g3(66..75). No values beyond n = 80
were located on 2026-12-25 (web + GitHub search); no absolute novelty claim.

Method. g3 is nondecreasing and g3(n) <= g3(n-1) + 1 (delete n from an
optimal set). So starting from g3(80) = 59, each step is a decision:
either a witness of size g3(n-1)+1 exists in {1..n} (then g3(n) is that),
or it does not (then g3(n) = g3(n-1)). Witnesses below are checked by
brute force from the definition. The three non-jump steps
(n = 84, 88, 90) are proved infeasible with CP-SAT (OR-Tools):
binary x_i, and for every product m with factor pairs (a,b), a<b<=n,
at most two pairs can be fully selected. Distinct pairs with the same
product are automatically disjoint, so for every triple of such pairs
the six endpoints satisfy sum x <= 5; also sum of endpoints over all
r pairs of m is <= r + 2. Plus sum x >= target. INFEASIBLE = no witness.
The control g3(80) = 59 is also re-proved by CP-SAT maximization, so the
chain does not rest on the earlier table alone.

Usage: python3 verify_erdos796.py [--quick]
  --quick: witnesses + controls only (seconds).
  full:    also the CP-SAT optimality/infeasibility proofs
           (needs OR-Tools: pip install ortools; about 15 min on 4 cores
           in our run: g3(80) 44 s, n=84 141 s, n=88 236 s, n=90 491 s).
Ends with PASS/FAIL.
"""
import itertools
import sys
import time
from collections import defaultdict

VALUES = {80: 59, 81: 60, 82: 61, 83: 62, 84: 62, 85: 63, 86: 64, 87: 65, 88: 65, 89: 66, 90: 66}
WITNESSES = {80: [1, 2, 3, 5, 7, 8, 11, 12, 13, 19, 21, 22, 23, 25, 27, 29, 31, 32, 34, 37, 38, 39, 40, 41, 43, 45, 46, 47, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 79, 80], 81: [1, 3, 4, 5, 6, 9, 11, 13, 14, 16, 17, 19, 23, 25, 27, 28, 29, 31, 33, 35, 37, 38, 39, 41, 43, 44, 45, 46, 47, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 77, 78, 79, 80, 81], 82: [1, 3, 4, 5, 6, 9, 11, 13, 14, 16, 17, 19, 23, 25, 27, 28, 29, 31, 33, 35, 37, 38, 39, 41, 43, 44, 45, 46, 47, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 77, 78, 79, 80, 81, 82], 83: [1, 3, 4, 5, 6, 9, 11, 13, 14, 16, 17, 19, 23, 25, 27, 28, 29, 31, 33, 35, 37, 38, 39, 41, 43, 44, 45, 46, 47, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 77, 78, 79, 80, 81, 82, 83], 84: [1, 3, 4, 5, 6, 9, 11, 13, 14, 16, 17, 19, 23, 25, 27, 28, 29, 31, 33, 35, 37, 38, 39, 41, 43, 44, 45, 46, 47, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 77, 78, 79, 80, 81, 82, 83], 85: [1, 3, 4, 5, 6, 9, 11, 13, 14, 16, 17, 19, 23, 25, 27, 28, 29, 31, 33, 35, 37, 38, 39, 41, 43, 44, 45, 46, 47, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 77, 78, 79, 80, 81, 82, 83, 85], 86: [1, 3, 4, 5, 6, 9, 11, 13, 14, 16, 17, 19, 23, 25, 27, 28, 29, 31, 33, 35, 37, 38, 39, 41, 43, 44, 45, 46, 47, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 77, 78, 79, 80, 81, 82, 83, 85, 86], 87: [1, 3, 4, 5, 6, 9, 11, 13, 14, 16, 17, 19, 23, 25, 27, 28, 29, 31, 33, 35, 37, 38, 39, 41, 43, 44, 45, 46, 47, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 77, 78, 79, 80, 81, 82, 83, 85, 86, 87], 88: [1, 3, 4, 5, 6, 9, 11, 13, 14, 16, 17, 19, 23, 25, 27, 28, 29, 31, 33, 35, 37, 38, 39, 41, 43, 44, 45, 46, 47, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 77, 78, 79, 80, 81, 82, 83, 85, 86, 87], 89: [1, 3, 4, 5, 6, 9, 11, 13, 14, 16, 17, 19, 23, 25, 27, 28, 29, 31, 33, 35, 37, 38, 39, 41, 43, 44, 45, 46, 47, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 77, 78, 79, 80, 81, 82, 83, 85, 86, 87, 89], 90: [1, 3, 4, 5, 6, 9, 11, 13, 14, 16, 17, 19, 23, 25, 27, 28, 29, 31, 33, 35, 37, 38, 39, 41, 43, 44, 45, 46, 47, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 77, 78, 79, 80, 81, 82, 83, 85, 86, 87, 89]}
NON_JUMPS = [(84, 63), (88, 66), (90, 67)]  # (n, infeasible target)


def max_representations(A):
    cnt = defaultdict(int)
    for a, b in itertools.combinations(sorted(A), 2):
        cnt[a * b] += 1
    return max(cnt.values()) if cnt else 0


def check_witnesses():
    ok = True
    for n in range(80, 91):
        A = WITNESSES[n]
        good = (len(A) == VALUES[n] and len(set(A)) == len(A)
                and all(1 <= a <= n for a in A)
                and max_representations(A) <= 2)
        print(f"witness n={n}: |A|={len(A)} maxrep={max_representations(A)} "
              f"{'ok' if good else 'BAD'}")
        ok &= good
    # sensitivity control: {1,2,3,4,6,12} has 12 = 1*12 = 2*6 = 3*4
    planted = max_representations([1, 2, 3, 4, 6, 12])
    print(f"planted control maxrep={planted} (must be 3)")
    ok &= planted == 3
    # chain arithmetic: values nondecreasing, steps of at most 1
    seq = [VALUES[n] for n in range(80, 91)]
    ok &= all(0 <= seq[i + 1] - seq[i] <= 1 for i in range(len(seq) - 1))
    print("value chain 80..90:", seq)
    return ok


def build_model(n):
    from ortools.sat.python import cp_model
    pairs_by_product = defaultdict(list)
    for a in range(1, n + 1):
        for b in range(a + 1, n + 1):
            pairs_by_product[a * b].append((a, b))
    model = cp_model.CpModel()
    x = [None] + [model.NewBoolVar(f"x{i}") for i in range(1, n + 1)]
    for pairs in pairs_by_product.values():
        if len(pairs) >= 3:
            model.Add(sum(x[a] + x[b] for a, b in pairs) <= len(pairs) + 2)
            for trip in itertools.combinations(pairs, 3):
                model.Add(sum(x[a] + x[b] for a, b in trip) <= 5)
    return model, x


def prove():
    from ortools.sat.python import cp_model
    ok = True
    # control: g3(80) = 59 by maximization
    model, x = build_model(80)
    model.Maximize(sum(x[1:]))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 900.0
    solver.parameters.num_search_workers = 4
    t0 = time.time()
    st = solver.Solve(model)
    val = int(solver.ObjectiveValue()) if st == cp_model.OPTIMAL else None
    print(f"control g3(80): status={solver.StatusName(st)} value={val} "
          f"({time.time()-t0:.0f} s)")
    ok &= (st == cp_model.OPTIMAL and val == 59)
    # non-jump infeasibility
    for n, target in NON_JUMPS:
        model, x = build_model(n)
        model.Add(sum(x[1:]) >= target)
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 1800.0
        solver.parameters.num_search_workers = 4
        t0 = time.time()
        st = solver.Solve(model)
        print(f"n={n} target>={target}: status={solver.StatusName(st)} "
              f"({time.time()-t0:.0f} s)")
        ok &= (st == cp_model.INFEASIBLE)
    return ok


def main():
    ok = check_witnesses()
    if "--quick" in sys.argv:
        print("quick mode: CP-SAT proofs skipped")
    else:
        try:
            ok &= prove()
        except ImportError:
            print("OR-Tools not installed: pip install ortools")
            ok = False
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
