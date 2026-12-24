"""Unit tests verifying algebraic, economic, and reproducibility invariants."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import simulate_allocation as sim


def test_population_shares_sum_to_one():
    groups = sim.default_groups()
    assert abs(sum(g.population_share for g in groups) - 1.0) < 1e-12


def test_budget_conservation_and_bounds():
    groups = sim.default_groups()
    budget = 4.5
    w = np.array([g.population_share for g in groups])
    c = np.array([g.unit_cost for g in groups])
    u = np.array([g.cap for g in groups])

    solvers = [
        ("util", sim._solve_atkinson_welfare(groups, budget, eps=0.0)),
        ("atk1", sim._solve_atkinson_welfare(groups, budget, eps=1.0)),
        ("atk2", sim._solve_atkinson_welfare(groups, budget, eps=2.0)),
        ("hybrid", sim.solve_hybrid_floor_proportional(groups, budget)),
        ("rawls", sim.solve_rawlsian_maximin(groups, budget)),
    ]
    for name, x in solvers:
        assert np.all(x >= -1e-9), f"{name}: negative allocation"
        assert np.all(x <= u + 1e-7), f"{name}: exceeded capacity cap"
        spent = float(np.sum(w * c * x))
        assert spent <= budget + 1e-5, f"{name}: budget violated ({spent} > {budget})"


def test_hybrid_enforces_minimum_floor():
    groups = sim.default_groups()
    budget = 4.5
    floors = np.array([g.min_floor for g in groups])
    x_hybrid = sim.solve_hybrid_floor_proportional(groups, budget)
    assert np.all(x_hybrid >= floors - 1e-7)


def test_rawlsian_maximizes_worst_off_over_utilitarian():
    groups = sim.default_groups()
    budget = 4.5
    x_util = sim._solve_atkinson_welfare(groups, budget, eps=0.0)
    x_rawls = sim.solve_rawlsian_maximin(groups, budget)
    y_util = sim.effective_outcome(x_util, groups)
    y_rawls = sim.effective_outcome(x_rawls, groups)
    assert float(np.min(y_rawls)) >= float(np.min(y_util)) - 1e-5
    assert float(np.sum(np.array([g.population_share for g in groups]) * y_util)) >= (
        float(np.sum(np.array([g.population_share for g in groups]) * y_rawls)) - 1e-5
    )


def test_rawlsian_tie_break_is_mean_maximizing():
    """At B = 4.5 the worst-off group hits its cap, so maximin alone leaves ties."""
    groups = sim.default_groups()
    w = np.array([g.population_share for g in groups])
    c = np.array([g.unit_cost for g in groups])
    u = np.array([g.cap for g in groups])
    x = sim.solve_rawlsian_maximin(groups, 4.5)
    y = sim.effective_outcome(x, groups)
    assert x[5] == pytest.approx(u[5], abs=1e-6)
    y_min = float(np.min(y))
    # Marginal mean gain per unit cost is equal across groups strictly inside their bounds.
    alpha = np.array([g.readiness_alpha for g in groups])
    rate = 18.0 * alpha / (1.0 + x) / c
    inside = (y > y_min + 1e-3) & (x < u - 1e-3) & (x > 1e-3)
    assert inside.sum() >= 2
    assert np.ptp(rate[inside]) < 1e-2
    assert float(np.sum(w * c * x)) == pytest.approx(4.5, abs=1e-6)


def test_floor_barely_binds_at_baseline_budget_but_binds_at_low_budget():
    groups = sim.default_groups()
    gap = lambda b: float(
        np.min(sim.effective_outcome(sim.solve_hybrid_floor_proportional(groups, b), groups))
        - np.min(sim.effective_outcome(sim._solve_atkinson_welfare(groups, b, eps=1.0), groups))
    )
    assert abs(gap(4.5)) < 1e-2
    assert gap(2.6) > 1.0


def test_inequality_metrics_bounds_and_pigou_dalton():
    w = np.array([0.5, 0.5])
    equal = np.array([50.0, 50.0])
    unequal = np.array([20.0, 80.0])
    less_unequal = np.array([30.0, 70.0])

    assert sim.compute_gini(equal, w) == pytest.approx(0.0, abs=1e-12)
    assert sim.compute_theil(equal, w) == pytest.approx(0.0, abs=1e-12)
    assert sim.compute_atkinson(equal, w, eps=1.0) == pytest.approx(0.0, abs=1e-12)

    assert 0.0 < sim.compute_gini(less_unequal, w) < sim.compute_gini(unequal, w) < 1.0
    assert 0.0 < sim.compute_theil(less_unequal, w) < sim.compute_theil(unequal, w)
    assert 0.0 < sim.compute_atkinson(less_unequal, w, 1.0) < sim.compute_atkinson(unequal, w, 1.0) < 1.0


def test_determinism_and_reproducible_outputs():
    groups = sim.default_groups()
    x1 = sim._solve_atkinson_welfare(groups, 4.5, eps=1.0)
    x2 = sim._solve_atkinson_welfare(groups, 4.5, eps=1.0)
    assert np.allclose(x1, x2, atol=1e-10)
