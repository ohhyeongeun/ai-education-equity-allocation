#!/usr/bin/env python3
"""
Equitable Allocation of AI-Enabled Educational Opportunities
Reproducible Optimization, Inequality Metrics, and Pareto Frontier Simulation

Author: Hyeon-Geun Oh (오현근 / 吳賢根)
Affiliation: Department of Land Management, College of Humanities and Social Sciences, Cheongju University
ORCID: https://orcid.org/0009-0007-6327-2520
License: MIT (code) / CC-BY-4.0 (data, figures, documentation)

IMPORTANT NOTE:
Group-level baselines, marginal return curves, and country-regime calibration
parameters below are *stylized illustrative inputs* grounded conceptually in
comparative institutional evidence (OECD 2025/2026; UNESCO 2023; World Bank 2026).
They are NOT raw microdata or causal estimates of national student outcomes.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import minimize

# Exact reproducibility seed
SEED = 20261223
RNG = np.random.default_rng(SEED)

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
FIG_DIR = ROOT_DIR / "figures"


@dataclass(frozen=True)
class StudentGroup:
    group_id: str
    label: str
    population_share: float  # w_i, sums to 1.0
    baseline_attainment: float  # y0_i (index; outcomes are not bounded at 100)
    readiness_alpha: float  # productivity / absorption factor alpha_i
    unit_cost: float  # c_i: cost per effective AI-ed unit (connectivity/localization premium)
    min_floor: float  # m_i: guaranteed minimum effective units (per student)
    cap: float  # u_i: maximum absorbable units (per student)


def default_groups() -> List[StudentGroup]:
    """Six stylized heterogeneous student strata reflecting socio-economic,
    linguistic, and digital-infrastructure divides."""
    groups = [
        StudentGroup("G1", "High-SES Urban", 0.15, 78.0, 1.35, 0.85, 1.0, 12.0),
        StudentGroup("G2", "Middle-SES Urban", 0.25, 65.0, 1.20, 0.90, 1.0, 12.0),
        StudentGroup("G3", "Low-SES Urban", 0.20, 50.0, 1.05, 1.05, 1.5, 12.0),
        StudentGroup("G4", "Rural Connected", 0.18, 44.0, 0.95, 1.25, 1.5, 12.0),
        StudentGroup("G5", "Rural Low-Connectivity", 0.12, 34.0, 0.82, 1.55, 2.0, 12.0),
        StudentGroup("G6", "Linguistic/Marginalized", 0.10, 28.0, 0.78, 1.75, 2.0, 12.0),
    ]
    assert abs(sum(g.population_share for g in groups) - 1.0) < 1e-12
    return groups


def effective_outcome(x: np.ndarray, groups: List[StudentGroup]) -> np.ndarray:
    """Concave diminishing-returns educational outcome production function."""
    y0 = np.array([g.baseline_attainment for g in groups], dtype=float)
    alpha = np.array([g.readiness_alpha for g in groups], dtype=float)
    return y0 + 18.0 * alpha * np.log1p(np.maximum(x, 0.0))


def compute_gini(values: np.ndarray, weights: np.ndarray) -> float:
    w = weights / weights.sum()
    mu = float(np.sum(w * values))
    if mu <= 0.0:
        return 0.0
    diff_matrix = np.abs(values[:, None] - values[None, :])
    return float(np.clip(np.sum((w[:, None] * w[None, :]) * diff_matrix) / (2.0 * mu), 0.0, 1.0))


def compute_theil(values: np.ndarray, weights: np.ndarray) -> float:
    w = weights / weights.sum()
    v = np.maximum(values, 1e-12)
    mu = float(np.sum(w * v))
    if mu <= 0.0:
        return 0.0
    ratio = v / mu
    return float(np.sum(w * ratio * np.log(ratio)))


def compute_atkinson(values: np.ndarray, weights: np.ndarray, eps: float = 1.0) -> float:
    w = weights / weights.sum()
    v = np.maximum(values, 1e-12)
    mu = float(np.sum(w * v))
    if mu <= 0.0:
        return 0.0
    if abs(eps - 1.0) < 1e-9:
        ede = float(np.exp(np.sum(w * np.log(v))))
    else:
        ede = float(np.sum(w * (v ** (1.0 - eps))) ** (1.0 / (1.0 - eps)))
    return float(np.clip(1.0 - ede / mu, 0.0, 1.0))


def compute_bottom_ratio(values: np.ndarray, weights: np.ndarray) -> float:
    w = weights / weights.sum()
    mu = float(np.sum(w * values))
    return float(np.min(values) / mu) if mu > 0 else 0.0


def _solve_atkinson_welfare(
    groups: List[StudentGroup],
    budget: float,
    eps: float,
    enforce_floor: bool = False,
) -> np.ndarray:
    w = np.array([g.population_share for g in groups], dtype=float)
    c = np.array([g.unit_cost for g in groups], dtype=float)
    u = np.array([g.cap for g in groups], dtype=float)
    lower = np.array([g.min_floor if enforce_floor else 0.0 for g in groups], dtype=float)

    floor_cost = float(np.sum(w * c * lower))
    if floor_cost > budget + 1e-12:
        raise ValueError(f"Budget {budget:.3f} insufficient for floor cost {floor_cost:.3f}")

    rem_budget = max(0.0, budget - floor_cost)
    x0 = lower.copy()
    free_cap = np.maximum(u - lower, 0.0)
    if np.sum(w * c * free_cap) > 0:
        frac = min(1.0, rem_budget / np.sum(w * c * free_cap))
        x0 = lower + frac * free_cap

    def neg_swf(x: np.ndarray) -> float:
        y = np.maximum(effective_outcome(x, groups), 1e-9)
        if abs(eps) < 1e-9:
            return -float(np.sum(w * y))
        if abs(eps - 1.0) < 1e-9:
            return -float(np.sum(w * np.log(y)))
        y_s = y / 50.0
        if eps > 1.0:
            val = float(np.sum(w * (y_s ** (1.0 - eps))))
            return float(np.log(max(val, 1e-300)) / (eps - 1.0))
        return -float(np.sum(w * (y_s ** (1.0 - eps) - 1.0) / (1.0 - eps)))

    res = minimize(
        neg_swf,
        x0,
        method="SLSQP",
        bounds=list(zip(lower, u)),
        constraints=[{"type": "ineq", "fun": lambda x: budget - float(np.sum(w * c * x))}],
        options={"ftol": 1e-12, "maxiter": 600},
    )
    if not res.success:
        raise RuntimeError(f"Optimization failed (eps={eps}, floor={enforce_floor}): {res.message}")
    return np.clip(res.x, lower, u)


def solve_rawlsian_maximin(groups: List[StudentGroup], budget: float) -> np.ndarray:
    n = len(groups)
    w = np.array([g.population_share for g in groups], dtype=float)
    c = np.array([g.unit_cost for g in groups], dtype=float)
    u = np.array([g.cap for g in groups], dtype=float)
    y0 = np.array([g.baseline_attainment for g in groups], dtype=float)

    x_init = np.minimum(u, budget / np.sum(w * c))
    z0 = np.append(x_init, float(np.min(effective_outcome(x_init, groups))))

    constraints = [{"type": "ineq", "fun": lambda z: budget - float(np.sum(w * c * z[:n]))}]
    for i in range(n):
        constraints.append(
            {"type": "ineq", "fun": lambda z, idx=i: float(effective_outcome(z[:n], groups)[idx] - z[-1])}
        )

    res = minimize(
        lambda z: -float(z[-1]),
        z0,
        method="SLSQP",
        bounds=[(0.0, float(u[i])) for i in range(n)] + [(float(np.min(y0)), 200.0)],
        constraints=constraints,
        options={"ftol": 1e-12, "maxiter": 800},
    )
    if not res.success:
        raise RuntimeError(f"Rawlsian optimization failed: {res.message}")
    # Tie-break. Once the worst-off group reaches its cap, y_min cannot rise further and
    # any use of the leftover budget is maximin-optimal. Report the one with the highest
    # weighted mean, so that the result does not depend on where the solver stops.
    alpha = np.array([g.readiness_alpha for g in groups], dtype=float)
    y_min = float(np.min(effective_outcome(np.clip(res.x[:n], 0.0, u), groups)))
    need = np.clip(np.expm1((y_min - y0) / (18.0 * alpha)), 0.0, u)
    leftover = budget - float(np.sum(w * c * need))
    room = float(np.sum(w * c * (u - need)))
    start = need + (u - need) * (min(1.0, max(0.0, leftover) / room) if room > 0 else 0.0)
    best = minimize(
        lambda x: -float(np.sum(w * effective_outcome(x, groups))),
        start,
        method="SLSQP",
        bounds=list(zip(need, u)),
        constraints=[{"type": "ineq", "fun": lambda x: budget - float(np.sum(w * c * x))}],
        options={"ftol": 1e-12, "maxiter": 800},
    )
    if not best.success:
        raise RuntimeError(f"Rawlsian tie-break failed: {best.message}")
    return np.clip(best.x, need, u)


def solve_hybrid_floor_proportional(groups: List[StudentGroup], budget: float) -> np.ndarray:
    return _solve_atkinson_welfare(groups, budget, eps=1.0, enforce_floor=True)


def evaluate_allocation(name: str, x: np.ndarray, groups: List[StudentGroup], budget: float) -> Dict:
    w = np.array([g.population_share for g in groups], dtype=float)
    c = np.array([g.unit_cost for g in groups], dtype=float)
    y0 = np.array([g.baseline_attainment for g in groups], dtype=float)
    y = effective_outcome(x, groups)
    gain = y - y0
    spent = float(np.sum(w * c * x))
    return {
        "rule": name,
        "budget": round(budget, 4),
        "budget_spent": round(spent, 4),
        "budget_utilization": round(spent / budget, 6) if budget > 0 else 0.0,
        "mean_outcome": round(float(np.sum(w * y)), 4),
        "mean_gain": round(float(np.sum(w * gain)), 4),
        "min_outcome": round(float(np.min(y)), 4),
        "max_outcome": round(float(np.max(y)), 4),
        "gap_max_min": round(float(np.max(y) - np.min(y)), 4),
        "gini": round(compute_gini(y, w), 5),
        "theil_t": round(compute_theil(y, w), 5),
        "atkinson_e1": round(compute_atkinson(y, w, eps=1.0), 5),
        "atkinson_e2": round(compute_atkinson(y, w, eps=2.0), 5),
        "bottom_access_ratio": round(compute_bottom_ratio(y, w), 5),
        "allocations": {g.group_id: round(float(x[i]), 4) for i, g in enumerate(groups)},
        "outcomes": {g.group_id: round(float(y[i]), 4) for i, g in enumerate(groups)},
    }


def stylized_country_regimes() -> List[Dict]:
    return [
        {"country": "Finland", "regime": "Social Democratic (EU Rights-Based)", "budget_index": 4.8, "rule": "Hybrid_Floor_Prop", "effective_eps": 2.2, "dpi_note": "Strong public law, GDPR/EU AI Act, municipal teacher autonomy"},
        {"country": "Estonia", "regime": "Digital-State Small Democracy (PPP)", "budget_index": 4.4, "rule": "Atkinson_e2.0", "effective_eps": 1.9, "dpi_note": "TI-Hupe / AI Leap PPP, rapid universal upper-secondary onboarding"},
        {"country": "Singapore", "regime": "Developmental Technocratic State", "budget_index": 5.2, "rule": "Atkinson_e1.1", "effective_eps": 1.1, "dpi_note": "Centralized SLS public platform + PDLP device provisioning"},
        {"country": "South Korea", "regime": "Developmental Fast-Follower (Contested Rollout)", "budget_index": 4.9, "rule": "Atkinson_e0.5", "effective_eps": 0.7, "dpi_note": "High hardware spending; AIDT downgraded to optional materials in 2025"},
        {"country": "United States", "regime": "Federal Liberal Market", "budget_index": 5.0, "rule": "Utilitarian", "effective_eps": 0.1, "dpi_note": "District-level fragmented procurement; high private EdTech dispersion"},
        {"country": "India", "regime": "Constrained-Capacity Federal DPI State", "budget_index": 2.6, "rule": "Hybrid_Floor_Prop", "effective_eps": 1.6, "dpi_note": "DIKSHA/SWAYAM DPI scale, 22-language translation, rural connectivity bottleneck"},
    ]


def run_simulation() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, Dict]:
    groups = default_groups()
    budget = 4.5
    rules = {
        "Utilitarian": _solve_atkinson_welfare(groups, budget, eps=0.0),
        "Atkinson_e0.5": _solve_atkinson_welfare(groups, budget, eps=0.5),
        "Atkinson_e1.0": _solve_atkinson_welfare(groups, budget, eps=1.0),
        "Atkinson_e2.0": _solve_atkinson_welfare(groups, budget, eps=2.0),
        "Hybrid_Floor_Prop": solve_hybrid_floor_proportional(groups, budget),
        "Rawlsian_Maximin": solve_rawlsian_maximin(groups, budget),
    }

    w = np.array([g.population_share for g in groups], dtype=float)
    y0 = np.array([g.baseline_attainment for g in groups], dtype=float)
    baseline_metrics = {
        "mean_outcome": round(float(np.sum(w * y0)), 4),
        "min_outcome": round(float(np.min(y0)), 4),
        "gini": round(compute_gini(y0, w), 5),
        "theil_t": round(compute_theil(y0, w), 5),
        "atkinson_e1": round(compute_atkinson(y0, w, eps=1.0), 5),
        "bottom_access_ratio": round(compute_bottom_ratio(y0, w), 5),
    }

    summary_rows, group_rows, full_results = [], [], {}
    for rule_name, x in rules.items():
        ev = evaluate_allocation(rule_name, x, groups, budget)
        full_results[rule_name] = ev
        summary_rows.append({k: v for k, v in ev.items() if k not in ("allocations", "outcomes")})
        y = effective_outcome(x, groups)
        for i, g in enumerate(groups):
            group_rows.append({
                "rule": rule_name, "group_id": g.group_id, "label": g.label,
                "population_share": g.population_share, "unit_cost": g.unit_cost,
                "baseline": g.baseline_attainment, "allocation": round(float(x[i]), 4),
                "outcome": round(float(y[i]), 4), "gain": round(float(y[i] - g.baseline_attainment), 4),
            })

    eps_grid = [0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0]
    pareto_rows = []
    for eps in eps_grid:
        ev = evaluate_allocation(f"eps={eps}", _solve_atkinson_welfare(groups, budget, eps=eps), groups, budget)
        pareto_rows.append({k: ev[k] for k in ("mean_outcome", "mean_gain", "min_outcome", "gini", "theil_t", "atkinson_e1", "bottom_access_ratio")} | {"eps": eps})

    regime_rows = []
    for reg in stylized_country_regimes():
        b_reg = reg["budget_index"]
        x_reg = solve_hybrid_floor_proportional(groups, b_reg) if reg["rule"] == "Hybrid_Floor_Prop" else _solve_atkinson_welfare(groups, b_reg, eps=reg["effective_eps"])
        ev = evaluate_allocation(reg["country"], x_reg, groups, b_reg)
        regime_rows.append({
            "country": reg["country"], "regime": reg["regime"],
            "stylized_budget": b_reg, "stylized_eps": reg["effective_eps"],
            "mean_outcome": ev["mean_outcome"], "min_outcome": ev["min_outcome"],
            "gini": ev["gini"], "atkinson_e1": ev["atkinson_e1"],
            "bottom_access_ratio": ev["bottom_access_ratio"], "dpi_note": reg["dpi_note"],
        })

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    df_summary, df_groups, df_pareto, df_regimes = pd.DataFrame(summary_rows), pd.DataFrame(group_rows), pd.DataFrame(pareto_rows), pd.DataFrame(regime_rows)
    df_summary.to_csv(DATA_DIR / "allocation_summary.csv", index=False)
    df_groups.to_csv(DATA_DIR / "group_allocations.csv", index=False)
    df_pareto.to_csv(DATA_DIR / "pareto_frontier.csv", index=False)
    df_regimes.to_csv(DATA_DIR / "stylized_country_regimes.csv", index=False)

    bundle = {
        "seed": SEED, "stylized_budget_B": budget, "baseline_no_ai": baseline_metrics,
        "groups": [asdict(g) for g in groups], "rules": full_results,
        "pareto_frontier": pareto_rows, "stylized_country_regimes": regime_rows,
    }
    (DATA_DIR / "simulation_results.json").write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    _plot_fig1(df_groups, df_summary, baseline_metrics)
    _plot_fig2(df_pareto, df_regimes)
    return df_summary, df_groups, df_pareto, bundle


def _plot_fig1(df_groups: pd.DataFrame, df_summary: pd.DataFrame, baseline: Dict) -> None:
    plt.rcParams.update({"font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold"})
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.2), dpi=180)
    ax = axes[0]
    order = ["Utilitarian", "Atkinson_e1.0", "Hybrid_Floor_Prop", "Rawlsian_Maximin"]
    labels = ["Utilitarian\n(ε=0)", "Atkinson\n(ε=1)", "Hybrid\n(Floor + ε=1)", "Rawlsian\nMaximin"]
    colors = ["#4C72B0", "#55A868", "#DD8452", "#C44E52"]
    groups = ["G1", "G2", "G3", "G4", "G5", "G6"]
    x_pos, width = np.arange(len(groups)), 0.20
    for idx, (r, lab, col) in enumerate(zip(order, labels, colors)):
        sub = df_groups[df_groups["rule"] == r].set_index("group_id").loc[groups]
        ax.bar(x_pos + (idx - 1.5) * width, sub["allocation"].values, width, label=lab, color=col, alpha=0.92)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(["G1\nHigh-SES\nUrban", "G2\nMid-SES\nUrban", "G3\nLow-SES\nUrban", "G4\nRural\nConn.", "G5\nRural\nLow-Conn.", "G6\nLing./\nMarg."], fontsize=8.5)
    ax.set_ylabel("Effective AI-Education Units per Student ($x_i$)")
    ax.set_title("A. Per-Student Allocation by Rule (Budget B = 4.5)")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.legend(frameon=False, fontsize=8.2, ncol=2)

    ax2 = axes[1]
    rule_order = ["Utilitarian", "Atkinson_e0.5", "Atkinson_e1.0", "Atkinson_e2.0", "Hybrid_Floor_Prop", "Rawlsian_Maximin"]
    short = ["Util.", "Atk.\n0.5", "Atk.\n1.0", "Atk.\n2.0", "Hybrid\nFloor", "Rawls.\nMax."]
    sub_s = df_summary.set_index("rule").loc[rule_order]
    xp = np.arange(len(rule_order))
    bars = ax2.bar(xp, sub_s["gini"].values, color="#4C72B0", alpha=0.88, width=0.58, label="Post-AI Gini")
    ax2.axhline(baseline["gini"], color="#C44E52", linestyle="--", linewidth=1.4, label=f"No-AI Baseline Gini ({baseline['gini']:.3f})")
    for b, val in zip(bars, sub_s["gini"].values):
        ax2.text(b.get_x() + b.get_width() / 2, val + 0.003, f"{val:.3f}", ha="center", va="bottom", fontsize=8)
    ax2.set_xticks(xp)
    ax2.set_xticklabels(short, fontsize=8.5)
    ax2.set_ylabel("Outcome Gini Coefficient (lower = more equal)")
    ax2.set_title("B. Outcome Inequality Across Allocation Rules")
    ax2.set_ylim(0, max(baseline["gini"], float(sub_s["gini"].max())) * 1.18)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.legend(frameon=False, fontsize=8.5, loc="upper right")
    fig.suptitle("Stylized Simulation: Allocation Rules Under Heterogeneous Costs and Readiness", fontsize=12.5, fontweight="bold", y=1.02)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig1_allocation_rules_comparison.png", bbox_inches="tight")
    plt.close(fig)


def _plot_fig2(df_pareto: pd.DataFrame, df_regimes: pd.DataFrame) -> None:
    plt.rcParams.update({"font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold"})
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.2), dpi=180)
    ax = axes[0]
    ax.plot(df_pareto["mean_outcome"], df_pareto["min_outcome"], "-o", color="#2B5C8F", linewidth=2.2, markersize=6, label="Fixed-Budget Frontier (B = 4.5)")
    for _, row in df_pareto.iterrows():
        if row["eps"] in (0.0, 1.0, 2.0, 10.0):
            ax.annotate(f"ε={row['eps']:g}", (row["mean_outcome"], row["min_outcome"]), textcoords="offset points", xytext=(-6, 7), fontsize=8, color="#1E3F66")
    ax.set_xlabel("Weighted Mean Outcome (Efficiency)")
    ax.set_ylabel("Worst-Off Group Outcome $y_{\\min}$ (Equity)")
    ax.set_title("A. Efficiency–Equity Pareto Frontier (Atkinson Sweep)")
    ax.margins(0.09)
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend(frameon=False, fontsize=8.5)

    ax2 = axes[1]
    palette = {"Finland": "#2E8B57", "Estonia": "#1F77B4", "Singapore": "#9467BD", "South Korea": "#FF7F0E", "United States": "#D62728", "India": "#8C564B"}
    for _, r in df_regimes.iterrows():
        ax2.scatter(r["gini"], r["mean_outcome"], s=155, color=palette.get(r["country"], "#333333"), edgecolor="white", linewidth=1.2, zorder=4)
        dx, dy = (0.003, 0.4)
        if r["country"] == "United States":
            dx, dy = (-0.066, -0.5)
        elif r["country"] == "South Korea":
            dx, dy = (-0.015, 0.9)
        ax2.annotate(f"{r['country']}\n(B={r['stylized_budget']:.1f}, ε={r['stylized_eps']:.1f})", (r["gini"], r["mean_outcome"]), textcoords="offset points", xytext=(dx * 1000, dy * 10), fontsize=8, color="#222222")
    ax2.set_xlabel("Simulated Outcome Gini (lower = more equal)")
    ax2.set_ylabel("Simulated Weighted Mean Outcome")
    ax2.set_title("B. Author-Assigned Country Settings (Illustrative Only)")
    ax2.margins(0.09)
    ax2.grid(True, linestyle="--", alpha=0.35)
    fig.suptitle("Efficiency–Equity Tradeoffs and Comparative Governance Regimes (Stylized Parameters)", fontsize=12.5, fontweight="bold", y=1.02)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig2_pareto_frontier_regimes.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    df_sum, df_grp, df_par, _ = run_simulation()
    print("=== Allocation Rule Summary (B = 4.5, Seed = 20261223) ===")
    print(df_sum.to_string(index=False))
    print("\n=== Saved outputs to data/ and figures/ ===")
