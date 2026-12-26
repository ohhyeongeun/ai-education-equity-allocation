# Equitable Allocation of AI-Enabled Educational Opportunities Across Governance Regimes

**Author:** Hyeon-Geun Oh (`오현근` / `吳賢根`)  
**Affiliation:** Department of Land Management, College of Humanities and Social Sciences, Cheongju University, Cheongju, Republic of Korea  
**ORCID:** [https://orcid.org/0009-0007-6327-2520](https://orcid.org/0009-0007-6327-2520)  
**Version:** revised after `0.1.0` (Working Paper, December 2026)  
**Licenses:** Dual-licensed — `MIT` for code/scripts/tests/proofs (`scripts/`, `tests/`, `lean/`); `CC-BY-4.0` for paper, documentation, bibliography, figures, and data (`PAPER.md`, `SUMMARY_KO.md`, `README.md`, `paper/`, `figures/`, `data/`, `references.bib`). See `LICENSE` for details. (`CITATION.cff` uses the single SPDX identifier `CC-BY-4.0`.)

---

## Overview

This working paper and reproducible computational project examines how governments can equitably allocate finite AI-enabled educational resources (compute/tutoring tokens, teacher training, connectivity, and localized curriculum) across heterogeneous student groups. It integrates three layers:

1. **Verified Comparative Policy Grounding** across six countries representing distinct governance and welfare-state regimes: **Finland**, **Estonia**, **Singapore**, **South Korea**, **United States**, and **India** (citing OECD 2025/2026, UNESCO 2023, World Bank 2026, and official national policies).
2. **Mathematical Optimization & Scientific Evaluation Design**: Constrained welfare optimization comparing Utilitarian ($\varepsilon=0$), Atkinson ($\varepsilon=0.5, 1.0, 2.0$), Minimum-Floor + Atkinson ($\varepsilon=1$) Hybrid, and Rawlsian Maximin allocations, paired with inequality metrics (Gini, Theil-T, Atkinson, bottom-group access ratio), an efficiency–equity Pareto frontier, and a stratified cluster RCT / staggered DiD causal evaluation framework.
3. **Formal Algebraic Verification (Lean 4.37.1)**: A lightweight pure Lean 4 module (`lean/AllocationInvariants.lean`, zero Mathlib, zero `sorry`, zero custom `axiom`) proving internal algebraic invariants (budget additivity, budget conservation, floor guarantee, monotonicity, and pairwise Rawlsian transfer invariants). *Note: Lean proves internal logical consistency only—not external empirical validity.*

## Key Stylized Simulation Results (`B = 4.5`, Seed `20261223`)

> **Important Distinction:** Country policy statistics cited in `PAPER.md` come from verified public sources. Student-group baselines, unit costs, readiness factors, and regime parameter mappings in `scripts/simulate_allocation.py` are **stylized illustrative parameters**, not measured national microdata.

| Allocation Rule | Mean Outcome | Worst-Off ($y_{\min}$) | Gini | Theil-T | Atkinson ($\varepsilon=1$) | Bottom Ratio |
|---|---:|---:|---:|---:|---:|---:|
| Utilitarian ($\varepsilon=0$) | 84.805 | 40.147 | 0.1929 | 0.0600 | 0.0625 | 0.4734 |
| Atkinson ($\varepsilon=0.5$) | 84.560 | 44.511 | 0.1735 | 0.0482 | 0.0498 | 0.5264 |
| Atkinson ($\varepsilon=1.0$) | 83.995 | 47.644 | 0.1580 | 0.0398 | 0.0409 | 0.5672 |
| Atkinson ($\varepsilon=2.0$) | 82.487 | 51.851 | 0.1342 | 0.0286 | 0.0292 | 0.6286 |
| Hybrid (Floor + $\varepsilon=1$) | 83.995 | 47.644 | 0.1580 | 0.0398 | 0.0409 | 0.5672 |
| Rawlsian Maximin (highest-mean tie-break) | 73.651 | 64.012 | 0.0883 | 0.0153 | 0.0145 | 0.8691 |

> **Reading the table:** at this budget the minimum floors barely bind, so the hybrid nearly equals the $\varepsilon=1$ rule. Maximin fixes only the worst-off outcome; its mean could lie anywhere from 66.36 to 73.65, and the highest is shown. The country settings are chosen by the author and do not show how real regimes perform.

## Reproducing Results

```bash
python3 scripts/simulate_allocation.py
pytest -v tests/test_allocation.py
lean lean/AllocationInvariants.lean
cd paper && pdflatex paper.tex && bibtex paper && pdflatex paper.tex
```

## AI-Assistance Disclosure

This working paper, computational simulation code, Lean 4 formalization, and documentation were drafted and verified with assistance from an AI research assistant (Gemini, Google) under the author's direction. All cited policy documents, institutional statistics, and URLs were checked against public sources (OECD, UNESCO, World Bank, EU, and official national ministries; the Korean AI-textbook entries use a news report and a secondary case study). The author retains full responsibility for the conceptual framing, interpretive judgments, verification, and any remaining errors.

---

**중국어판 / 中文译本:** [PDF](paper/paper.zh.pdf) · [LaTeX](paper/paper.zh.tex) — 내용이 다르면 영어판을 따릅니다. 内容如有出入，以英文版为准。
