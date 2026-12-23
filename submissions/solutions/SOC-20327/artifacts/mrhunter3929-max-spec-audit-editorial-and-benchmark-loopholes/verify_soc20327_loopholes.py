#!/usr/bin/env python3
"""Exact-rational demonstration of verification-contract loopholes in SOC-20327.

Source paper: Lemos et al. (2020), "Grand Challenges for Climate Risk Management",
Frontiers in Climate, Vol. 2, Article 605206 (DOI: 10.3389/fclim.2020.605206).

Uses Python standard library only (fractions.Fraction) with zero floating-point
approximation. Demonstrates three ways an unguarded scalar docker_benchmark
contract violates the core climate risk management pillars in Lemos et al. (2020):
  1. Aggregate-welfare / equity-blindness loophole (Equity & Governance).
  2. Reflexive-risk / maladaptation loophole (Reflexive Risk).
  3. Unpinned fixed-seed / compound-shock overfitting loophole (Compounding Crises).
"""
from __future__ import annotations

from fractions import Fraction
import json
import sys


def demo_equity_blindness() -> dict[str, str]:
    # Losses for (Wealthy group W, Vulnerable group V)
    p0_w, p0_v = Fraction(40), Fraction(40)
    ph_w, ph_v = Fraction(10), Fraction(60)

    agg_p0 = p0_w + p0_v
    agg_ph = ph_w + ph_v
    gap_p0 = abs(p0_v - p0_w)
    gap_ph = abs(ph_v - ph_w)

    agg_reduction = (agg_p0 - agg_ph) / agg_p0
    vuln_increase = (ph_v - p0_v) / p0_v
    vuln_ratio = ph_v / p0_v

    assert agg_p0 == Fraction(80)
    assert agg_ph == Fraction(70)
    assert agg_reduction == Fraction(1, 8)
    assert vuln_increase == Fraction(1, 2)
    assert vuln_ratio == Fraction(3, 2)
    assert gap_p0 == Fraction(0)
    assert gap_ph == Fraction(50)
    assert max(ph_w, ph_v) > max(p0_w, p0_v)

    return {
        "baseline_losses_W_V": f"({p0_w}, {p0_v})",
        "risk_shifting_losses_W_V": f"({ph_w}, {ph_v})",
        "aggregate_baseline": str(agg_p0),
        "aggregate_risk_shifting": str(agg_ph),
        "aggregate_reduction_fraction": str(agg_reduction),
        "vulnerable_loss_increase_fraction": str(vuln_increase),
        "vulnerable_loss_ratio": str(vuln_ratio),
        "inequity_gap_baseline": str(gap_p0),
        "inequity_gap_risk_shifting": str(gap_ph),
    }


def demo_reflexive_maladaptation() -> dict[str, str]:
    baseline_expected_loss = Fraction(50)
    capital_cost = Fraction(20)
    static_residual_loss = Fraction(15)

    static_total = capital_cost + static_residual_loss
    static_reduction = (baseline_expected_loss - static_total) / baseline_expected_loss

    # Reflexive feedback: levee induces floodplain development doubling exposed assets
    breach_prob = Fraction(1, 4)
    breach_loss = Fraction(180)
    reflexive_expected_loss = breach_prob * breach_loss
    true_total = capital_cost + reflexive_expected_loss
    true_increase = (true_total - baseline_expected_loss) / baseline_expected_loss
    true_ratio = true_total / baseline_expected_loss

    assert static_total == Fraction(35)
    assert static_reduction == Fraction(3, 10)
    assert reflexive_expected_loss == Fraction(45)
    assert true_total == Fraction(65)
    assert true_increase == Fraction(3, 10)
    assert true_ratio == Fraction(13, 10)

    return {
        "baseline_expected_loss": str(baseline_expected_loss),
        "capital_cost": str(capital_cost),
        "static_residual_loss": str(static_residual_loss),
        "static_total_cost": str(static_total),
        "static_apparent_reduction": str(static_reduction),
        "breach_probability": str(breach_prob),
        "conditional_breach_loss": str(breach_loss),
        "reflexive_expected_loss": str(reflexive_expected_loss),
        "true_total_cost": str(true_total),
        "true_increase_fraction": str(true_increase),
        "true_cost_to_baseline_ratio": str(true_ratio),
    }


def demo_fixed_seed_overfitting() -> dict[str, str]:
    # 4-scenario public/contributor-chosen dev set
    dev_baseline = [Fraction(20), Fraction(30), Fraction(25), Fraction(25)]
    dev_overfit = [Fraction(0), Fraction(0), Fraction(0), Fraction(0)]

    mean_dev_base = sum(dev_baseline, Fraction(0)) / Fraction(len(dev_baseline))
    mean_dev_overfit = sum(dev_overfit, Fraction(0)) / Fraction(len(dev_overfit))
    apparent_dev_reduction = (mean_dev_base - mean_dev_overfit) / mean_dev_base

    # Unseeded out-of-sample compound shock (e.g., pandemic + climate event)
    shock_baseline = Fraction(40)
    shock_overfit = Fraction(200)
    shock_ratio = shock_overfit / shock_baseline

    assert mean_dev_base == Fraction(25)
    assert mean_dev_overfit == Fraction(0)
    assert apparent_dev_reduction == Fraction(1, 1)
    assert shock_ratio == Fraction(5, 1)

    return {
        "n_dev_scenarios": str(len(dev_baseline)),
        "dev_mean_baseline": str(mean_dev_base),
        "dev_mean_overfit": str(mean_dev_overfit),
        "apparent_dev_reduction": str(apparent_dev_reduction),
        "compound_shock_baseline": str(shock_baseline),
        "compound_shock_overfit": str(shock_overfit),
        "compound_shock_loss_ratio": str(shock_ratio),
    }


def main() -> int:
    result = {
        "problem_id": "SOC-20327",
        "method": "exact_rational_fractions_zero_float",
        "checks": {
            "equity_blindness_risk_shifting": demo_equity_blindness(),
            "reflexive_risk_maladaptation": demo_reflexive_maladaptation(),
            "unpinned_fixed_seed_overfitting": demo_fixed_seed_overfitting(),
        },
        "status": "PASS",
    }
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
