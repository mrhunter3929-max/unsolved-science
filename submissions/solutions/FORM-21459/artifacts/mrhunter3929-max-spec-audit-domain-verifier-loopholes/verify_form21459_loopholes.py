#!/usr/bin/env python3
"""Exact-rational demonstration of verification-contract loopholes in FORM-21459.

Source paper: Vial et al. (2016), Journal of Natural Products 79(8):1982-1989
(DOI: 10.1021/acs.jnatprod.6b00258, PMID: 27447544).

Uses Python standard library only (fractions.Fraction) with zero floating-point
approximation. Demonstrates three ways an unguarded exact_numeric_verifier or
uncentered-correlation check can be trivially satisfied or inflated without
capturing real Parkinson's hONS phenotypic screening validity:
  1. Scale invariance (potency blindness) of uncentered correlation.
  2. Trivial orthogonal block-diagonal synthetic cluster purity (6/6 = 1).
  3. Constant plate-background offset inflating orthogonal MoA profiles from
     r_unc^2 = 0 to r_unc = 135/136 (r_unc^2 = 18225/18496 > 98/100).
"""
from __future__ import annotations

from fractions import Fraction
import json
import sys

Vec = tuple[Fraction, ...]


def to_frac_vec(values: tuple[int | Fraction, ...]) -> Vec:
    return tuple(v if isinstance(v, Fraction) else Fraction(v) for v in values)


def dot(u: Vec, v: Vec) -> Fraction:
    assert len(u) == len(v)
    return sum((a * b for a, b in zip(u, v)), Fraction(0))


def norm2(u: Vec) -> Fraction:
    return dot(u, u)


def scale(alpha: Fraction, u: Vec) -> Vec:
    return tuple(alpha * a for a in u)


def add_offset(u: Vec, c: Fraction) -> Vec:
    return tuple(a + c for a in u)


def centroid(vectors: list[Vec]) -> Vec:
    assert vectors
    k = Fraction(len(vectors))
    dim = len(vectors[0])
    return tuple(sum((v[j] for v in vectors), Fraction(0)) / k for j in range(dim))


def r_unc_sq(u: Vec, v: Vec) -> Fraction:
    denom = norm2(u) * norm2(v)
    assert denom > 0, "zero-norm vector"
    num = dot(u, v)
    return (num * num) / denom


def demo_scale_invariance() -> dict[str, str]:
    # 5-organelle profile: (mitochondria, lysosomes, endosomes, apoptosis, autophagy)
    x = to_frac_vec((3, -2, 1, 4, -1))
    alpha_weak = Fraction(1, 1000)
    alpha_strong = Fraction(1000, 1)

    x_weak = scale(alpha_weak, x)
    x_strong = scale(alpha_strong, x)

    r2_base_weak = r_unc_sq(x, x_weak)
    r2_weak_strong = r_unc_sq(x_weak, x_strong)
    potency_ratio = alpha_strong / alpha_weak

    assert dot(x, x_weak) > 0
    assert dot(x_weak, x_strong) > 0
    assert r2_base_weak == Fraction(1, 1)
    assert r2_weak_strong == Fraction(1, 1)
    assert potency_ratio == Fraction(1_000_000, 1)

    return {
        "base_profile": str(tuple(int(v) for v in x)),
        "alpha_weak": str(alpha_weak),
        "alpha_strong": str(alpha_strong),
        "potency_ratio": str(potency_ratio),
        "r_unc_sq_base_vs_weak": str(r2_base_weak),
        "r_unc_sq_weak_vs_strong": str(r2_weak_strong),
    }


def demo_block_diagonal_purity() -> dict[str, str | int]:
    # Block A: mitochondria + apoptosis (coordinates 0, 3)
    block_a = [
        to_frac_vec((2, 0, 0, 1, 0)),
        to_frac_vec((4, 0, 0, 2, 0)),
        to_frac_vec((6, 0, 0, 3, 0)),
    ]
    # Block B: lysosomes + endosomes + autophagy (coordinates 1, 2, 4)
    block_b = [
        to_frac_vec((0, 1, 2, 0, 1)),
        to_frac_vec((0, 2, 4, 0, 2)),
        to_frac_vec((0, 3, 6, 0, 3)),
    ]

    for block in (block_a, block_b):
        for i in range(len(block)):
            for j in range(i + 1, len(block)):
                assert dot(block[i], block[j]) > 0
                assert r_unc_sq(block[i], block[j]) == Fraction(1, 1)

    for a in block_a:
        for b in block_b:
            assert dot(a, b) == Fraction(0, 1)
            assert r_unc_sq(a, b) == Fraction(0, 1)

    c_a = centroid(block_a)
    c_b = centroid(block_b)

    correct = 0
    total = 0
    for true_label, block in (("A", block_a), ("B", block_b)):
        for v in block:
            score_a = r_unc_sq(v, c_a)
            score_b = r_unc_sq(v, c_b)
            assert score_a != score_b
            pred_label = "A" if score_a > score_b else "B"
            if pred_label == true_label:
                correct += 1
            total += 1

    purity = Fraction(correct, total)
    assert purity == Fraction(1, 1)
    assert correct == 6 and total == 6

    return {
        "n_compounds": total,
        "n_organelle_channels": 5,
        "intra_cluster_r_unc_sq": str(Fraction(1, 1)),
        "inter_cluster_r_unc_sq": str(Fraction(0, 1)),
        "centroid_purity": f"{correct}/{total}",
        "centroid_purity_exact": str(purity),
    }


def demo_plate_background_offset() -> dict[str, str]:
    # Two orthogonal single-organelle profiles
    x = to_frac_vec((1, 0, 0, 0, 0))
    y = to_frac_vec((0, 1, 0, 0, 0))
    r2_raw = r_unc_sq(x, y)
    assert r2_raw == Fraction(0, 1)

    c = Fraction(5, 1)
    xp = add_offset(x, c)
    yp = add_offset(y, c)

    dp = dot(xp, yp)
    nx = norm2(xp)
    ny = norm2(yp)
    assert dp == Fraction(135, 1)
    assert nx == Fraction(136, 1)
    assert ny == Fraction(136, 1)

    # Equal norms and positive dot product give exact rational r_unc = dp / nx
    r_shifted = dp / nx
    r2_shifted = r_unc_sq(xp, yp)
    assert r_shifted == Fraction(135, 136)
    assert r2_shifted == Fraction(18225, 18496)
    assert r2_shifted == r_shifted * r_shifted
    assert r2_shifted > Fraction(98, 100)

    return {
        "offset_c": str(c),
        "r_unc_sq_raw": str(r2_raw),
        "dot_shifted": str(dp),
        "norm2_x_shifted": str(nx),
        "norm2_y_shifted": str(ny),
        "r_unc_shifted": str(r_shifted),
        "r_unc_sq_shifted": str(r2_shifted),
        "exceeds_98_100": str(r2_shifted > Fraction(98, 100)),
    }


def main() -> int:
    result = {
        "problem_id": "FORM-21459",
        "method": "exact_rational_fractions_zero_float",
        "checks": {
            "scale_invariance_potency_blindness": demo_scale_invariance(),
            "trivial_block_diagonal_cluster_purity": demo_block_diagonal_purity(),
            "plate_background_offset_inflation": demo_plate_background_offset(),
        },
        "status": "PASS",
    }
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
