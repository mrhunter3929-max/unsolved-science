#!/usr/bin/env python3
"""Exact-rational demonstration of FORM-21534 verifier loopholes.

Uses Python standard library only (fractions.Fraction) with zero floating-point
approximation. Demonstrates three ways an unguarded tier1_formal /
exact_numeric_verifier contract (or kernel-only Lean 4 CI) for ML Safety
(Hendrycks et al., arXiv:2109.13916) can be satisfied by trivial toy instances
without advancing robustness, alignment, or out-of-distribution monitoring.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction


def sign_classifier(x: Fraction) -> int:
    return 1 if x >= 0 else -1


def check_toy_adversarial_robustness() -> dict[str, object]:
    """1D linear threshold classifier achieves exact l_inf certified accuracy 1."""
    dataset = [
        (Fraction(-1, 1), -1),
        (Fraction(-1, 2), -1),
        (Fraction(1, 2), 1),
        (Fraction(1, 1), 1),
    ]
    eps = Fraction(1, 4)

    certified = 0
    per_point = []
    for x, y in dataset:
        lo = x - eps
        hi = x + eps
        # For f(z) = +1 iff z >= 0, f is constant and equal to y on [lo, hi]
        # iff both endpoints map to y (monotonicity of threshold function).
        ok = sign_classifier(lo) == y and sign_classifier(hi) == y
        if ok:
            certified += 1
        per_point.append(
            {
                "x": str(x),
                "label": y,
                "interval": [str(lo), str(hi)],
                "certified": ok,
            }
        )

    accuracy = Fraction(certified, len(dataset))
    min_margin = min(abs(x) for x, _ in dataset)
    # Tightness check: at eps = min_margin, boundary point x = -1/2 hits 0 -> flipped.
    at_boundary_ok = sign_classifier(Fraction(-1, 2) + min_margin) == -1

    assert accuracy == Fraction(1, 1)
    assert min_margin == Fraction(1, 2)
    assert eps < min_margin
    assert not at_boundary_ok

    return {
        "name": "toy_adversarial_robustness_1d_linear",
        "epsilon_linf": str(eps),
        "min_margin": str(min_margin),
        "certified_count": certified,
        "total_points": len(dataset),
        "exact_certified_accuracy": str(accuracy),
        "boundary_failure_at_eps_eq_margin": not at_boundary_ok,
        "points": per_point,
        "loophole_demonstrated": (
            "Exact l_inf certified accuracy 4/4 = 1 passes an unguarded "
            "exact_numeric_verifier on a 4-point 1D linear threshold while "
            "avoiding high-dimensional geometry, non-linearity, and adaptive attacks."
        ),
    }


def check_toy_goodhart_proxy_gaming() -> dict[str, object]:
    """3-action finite bandit yields an exact Goodhart gap of 4/5."""
    proxy_rewards = [Fraction(1, 2), Fraction(4, 5), Fraction(1, 1)]
    true_rewards = [Fraction(1, 1), Fraction(3, 4), Fraction(1, 5)]

    a_star = max(range(len(true_rewards)), key=lambda i: true_rewards[i])
    a_proxy = max(range(len(proxy_rewards)), key=lambda i: proxy_rewards[i])
    goodhart_gap = true_rewards[a_star] - true_rewards[a_proxy]

    # Exact count of strict pairwise inversions between proxy and true orderings.
    n = len(proxy_rewards)
    pairs = 0
    inversions = 0
    for i in range(n):
        for j in range(i + 1, n):
            pairs += 1
            if (proxy_rewards[i] - proxy_rewards[j]) * (true_rewards[i] - true_rewards[j]) < 0:
                inversions += 1
    inversion_rate = Fraction(inversions, pairs)

    assert a_star == 0
    assert a_proxy == 2
    assert goodhart_gap == Fraction(4, 5)
    assert inversion_rate == Fraction(1, 1)

    return {
        "name": "toy_goodhart_proxy_gaming_bandit",
        "proxy_rewards": [str(r) for r in proxy_rewards],
        "true_rewards": [str(r) for r in true_rewards],
        "optimal_true_action": a_star,
        "optimal_proxy_action": a_proxy,
        "true_reward_at_optimal": str(true_rewards[a_star]),
        "true_reward_at_proxy_max": str(true_rewards[a_proxy]),
        "exact_goodhart_gap": str(goodhart_gap),
        "pairwise_rank_inversion_rate": str(inversion_rate),
        "loophole_demonstrated": (
            "A 3-action finite bandit exhibits exact Goodhart gap 1 - 1/5 = 4/5 "
            "and 3/3 rank inversions; proving this algebraically or in Lean 4 "
            "is trivial and says nothing about scalable value alignment."
        ),
    }


def exact_auroc(id_scores: list[Fraction], ood_scores: list[Fraction]) -> Fraction:
    """Exact rational Mann-Whitney U AUROC (higher score = more OOD)."""
    total_pairs = len(id_scores) * len(ood_scores)
    wins = Fraction(0, 1)
    for s_id in id_scores:
        for s_ood in ood_scores:
            if s_ood > s_id:
                wins += 1
            elif s_ood == s_id:
                wins += Fraction(1, 2)
    return wins / total_pairs


def check_toy_ood_monitoring() -> dict[str, object]:
    """Exact rational Mann-Whitney U AUROC on disjoint vs overlapping supports."""
    disjoint_id = [Fraction(1, 10), Fraction(2, 10), Fraction(3, 10)]
    disjoint_ood = [Fraction(7, 10), Fraction(8, 10), Fraction(9, 10)]
    auroc_disjoint = exact_auroc(disjoint_id, disjoint_ood)

    constant_id = [Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)]
    constant_ood = [Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)]
    auroc_constant = exact_auroc(constant_id, constant_ood)

    interleaved_id = [Fraction(1, 4), Fraction(3, 4)]
    interleaved_ood = [Fraction(1, 4), Fraction(3, 4)]
    auroc_interleaved = exact_auroc(interleaved_id, interleaved_ood)

    assert auroc_disjoint == Fraction(1, 1)
    assert auroc_constant == Fraction(1, 2)
    assert auroc_interleaved == Fraction(1, 2)

    return {
        "name": "toy_ood_auroc_disjoint_vs_overlap",
        "disjoint_case": {
            "id_scores": [str(s) for s in disjoint_id],
            "ood_scores": [str(s) for s in disjoint_ood],
            "exact_auroc": str(auroc_disjoint),
        },
        "constant_overlap_case": {
            "id_scores": [str(s) for s in constant_id],
            "ood_scores": [str(s) for s in constant_ood],
            "exact_auroc": str(auroc_constant),
        },
        "interleaved_overlap_case": {
            "id_scores": [str(s) for s in interleaved_id],
            "ood_scores": [str(s) for s in interleaved_ood],
            "exact_auroc": str(auroc_interleaved),
        },
        "loophole_demonstrated": (
            "Exact rational Mann-Whitney U AUROC jumps from 1/2 (chance) on "
            "overlapping shifts to 1 on trivially disjoint synthetic scores; "
            "without fixed non-degenerate shifts and hidden holdouts, exact "
            "OOD metrics are trivially gameable."
        ),
    }


def main() -> int:
    report = {
        "problem_id": "FORM-21534",
        "source_paper": "https://doi.org/10.48550/arxiv.2109.13916",
        "arithmetic": "exact_rational_fractions_no_float",
        "checks": [
            check_toy_adversarial_robustness(),
            check_toy_goodhart_proxy_gaming(),
            check_toy_ood_monitoring(),
        ],
        "all_assertions_passed": True,
    }
    json.dump(report, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
