# Equitable Allocation of AI-Enabled Educational Opportunities Across Governance Regimes: Optimization, Causal Evaluation Design, and Comparative Political Analysis

**Author:** Hyeon-Geun Oh (`오현근` / `吳賢根`)  
**Affiliation:** Department of Cadastral Science, Cheongju University, Cheongju, Republic of Korea  
**ORCID:** https://orcid.org/0009-0007-6327-2520  
**Date:** December 23, 2026 (Working Paper v0.1.0)  
**License:** CC-BY-4.0 (text, figures, data) / MIT (code, tests, Lean 4 proofs)

---

## Abstract

Artificial intelligence (AI) can lower the marginal cost of personalized instruction, multilingual translation, and teacher lesson preparation, yet unguided deployment risks widening pre-existing educational divides across income, geography, and language. This working paper asks how governments can allocate finite AI-enabled educational resources—compute and tutoring tokens, teacher professional development, connectivity, and localized curriculum—to advance both learning efficiency and educational equity. Combining (1) verified comparative policy evidence across six countries spanning distinct welfare-state and governance regimes (**Finland**, **Estonia**, **Singapore**, **South Korea**, **United States**, and **India**), (2) constrained social-welfare optimization under heterogeneous costs and absorption capacities, (3) a causal identification and algorithmic auditing design, and (4) a pure Lean 4.37.1 formalization of discrete allocation invariants, the paper demonstrates that **regime architecture matters as much as total spending**. In a stylized six-group simulation ($B = 4.5$), moving from a Utilitarian ($\varepsilon = 0$) rule to a Nash Proportional Fairness ($\varepsilon = 1.0$) rule sacrifices less than 1% of mean outcome (`84.805` to `83.995`) while reducing the Gini coefficient by 18.1% (`0.1929` to `0.1580`) and raising the worst-off group's outcome by `+7.50` points (`40.147` to `47.644`). We conclude with regime-tailored institutional reforms emphasizing public digital platforms, guaranteed minimum access floors, teacher co-design, and pre-deployment causal evaluation.

---

## 1. Introduction: The Allocation Problem in AI-Enabled Education

Recent international assessments warn of a central paradox in educational AI. According to the *OECD Digital Education Outlook 2026*, 37% of lower secondary teachers used AI in their work in 2024 (TALIS 2024), 57% agree AI helps write or improve lesson plans, and 72% worry AI can harm academic integrity by allowing students to pass off generated work as their own (OECD, 2026). Crucially, a randomized controlled trial in Türkiye reported in the same Outlook found that high school students practicing mathematics with generic generative AI achieved **+48% higher practice results** during access, yet scored **−17% lower on subsequent exams** without AI assistance—illustrating that unmanaged substitution can undermine metacognitive learning rather than deepen mastery (OECD, 2026).

At the structural level, UNESCO's *Global Education Monitoring Report 2023* cautions that digital technologies frequently bypass the most disadvantaged learners while underestimating recurring system costs (UNESCO, 2023b). Complementary costing analysis by the World Bank (2026) documents stark infrastructure baselines: in 2024, fixed-broadband penetration stood at just **1%** in low-income countries (LICs) and **5%** in lower-middle-income countries (LMICs), compared to **32%** in upper-middle-income countries (UMICs) and **38%** in high-income countries (HICs), even though mobile network coverage reached 77%, 95%, 99%, and 100%, respectively in 2023 (World Bank, 2026).

- **Empirical/Data Transparency Note:** Throughout this paper, *verified country policy facts and international statistics* (Section 2) are cited directly from OECD, UNESCO, World Bank, and official national ministry publications. In contrast, the *student-group production parameters, unit costs, and country-regime model indices* (Sections 3–4) are **stylized illustrative inputs** designed to isolate mathematical and institutional tradeoffs—they are not raw student microdata or causal estimates of national outcomes.

---

## 2. Verified Comparative Policy Evidence Across Six Regimes

| Country | Regime Archetype | Verified Fiscal / Infrastructure Indicators | Core National AI-Education Instrument | Governance & Equity Posture |
|---|---|---|---|---|
| **Finland** | Social Democratic (EU Rights-Based) | 5.2% of GDP total education spending (5.0% public, 4th highest in OECD vs. 4.0% avg); USD 13,856/student baseline snippet (OECD, 2025d) | Ministry of Education & Culture + EDUFI (2025) *AI in Education: Legislation and Recommendations* under Digital Compass | Strict compliance with EU AI Act (Reg. 2024/1689) & GDPR; strong teacher autonomy; high-risk educational AI oversight |
| **Estonia** | Digital-State Small Democracy (PPP) | Expenditure per student rose from USD 9,921 to USD 11,116 (OECD, 2025e) | *AI Leap (`TI-Hüpe`)* Foundation (launched Feb 2025); Phase 1 Sep 2025 (~20,000 students, ~3,000 teachers), scaling to ~58,000 students & 5,000 teachers by 2027 | Apolitical public-private foundation prioritizing teacher retraining, Estonian-language adaptation, and universal upper-secondary onboarding |
| **Singapore** | Developmental Technocratic State | High centralized EdTech investment; universal secondary device provisioning under PDLP (MOE Singapore, 2026a) | *EdTech Masterplan 2030* & centralized **Student Learning Space (SLS)** (ALS, LEA, FA-Math, SAFA, AFA, SET, ACP) | State-curated DPI platform integrating Socratic guardrails (LEA does not give direct answers) and teacher oversight |
| **South Korea** | Developmental Fast-Follower (Contested) | USD 21,476/student (primary to post-secondary non-tertiary); 71% tertiary attainment (25–34), 40-pt gap by parental tertiary status (85% vs. 45%) (OECD, 2025a) | *AI Digital Textbooks (AIDT)*: 76 titles initially approved for 2025 (MOE Korea, 2024); downgraded to optional *educational materials* in Aug 2025 | Rapid hardware push; Dec 2025 Board of Audit and Inspection reported 8.1% average usage among adopting schools after limited piloting (MarLuc, 2026) |
| **United States** | Federal Liberal Market | USD 20,387/student (primary–tertiary incl. R&D vs. OECD USD 15,022); USD 14,603 (primary–post-secondary non-tertiary); 5.8% GDP; teacher relative salary <60% of peers (OECD, 2025b) | U.S. Dept. of Education OET (2023) *AI and the Future of Teaching and Learning* (non-binding guidance) | Decentralized school-district procurement; heavy reliance on private EdTech vendors; heightened concern over algorithmic discrimination |
| **India** | Constrained-Capacity Federal DPI | 320M+ school-going students (concurrent Union/State competence); wide rural power and connectivity gaps (World Bank, 2026; PIB, 2026) | *NEP 2020*, **DIKSHA**, **SWAYAM** (110+ free AI courses, 41.2 lakh+ enrolled), NCERT AI translation of Grade 1–2 texts into 22 languages, *IndiaAI Mission* (`YUVA AI For All`) | Public-goods DPI scale-up focused on multilingual inclusion, foundational literacy/numeracy, and low-cost access |

---

## 3. Mathematical Formulation and Formal Algebraic Verification

Consider $n$ mutually exclusive student groups $i \in \{1, \dots, n\}$ with population shares $w_i > 0$ ($\sum_{i=1}^n w_i = 1$), baseline attainment $y_{0,i}$, readiness factor $\alpha_i > 0$, unit delivery cost $c_i > 0$, minimum floor $m_i \ge 0$, and capacity bound $u_i$. Under a concave production function $y_i(x_i) = y_{0,i} + 18 \alpha_i \ln(1 + x_i)$ and budget constraint $\sum_{i=1}^n w_i c_i x_i \le B$, we evaluate Utilitarian ($\varepsilon=0$), Atkinson ($\varepsilon=0.5, 2.0$), Nash Proportional Fairness ($\varepsilon=1.0$), Minimum-Floor + Nash Hybrid, and Rawlsian Maximin allocations.

`lean/AllocationInvariants.lean` provides a pure **Lean 4.37.1** verification module (zero Mathlib, zero `sorry`, zero custom `axiom`) proving six internal algebraic theorems: budget additivity, hybrid budget conservation, pointwise floor dominance, monotonicity under non-negative additions, sum preservation and weak minimum improvement under pairwise Rawlsian transfers, and exact split feasibility when $m \le B$. *Scope note:* Lean verifies internal logical consistency only; it does not establish empirical learning effects.

---

## 4. Stylized Simulation Results (`B = 4.5`, Seed `20261223`)

At the no-AI baseline, mean attainment is `52.750`, minimum outcome is `28.000`, and baseline Gini is `0.16973` (Theil-T `0.04611`, Atkinson $\varepsilon=1$ `0.04736`, bottom-group ratio `0.53081`).

| Allocation Rule | Mean Outcome | Mean Gain | Worst-Off ($y_{\min}$) | Max–Min Gap | Gini | Theil-T | Atkinson ($\varepsilon=1$) | Bottom Ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Utilitarian ($\varepsilon=0$) | 84.8047 | 32.0547 | 40.1465 | 89.7543 | 0.19289 | 0.05999 | 0.06254 | 0.47340 |
| Atkinson ($\varepsilon=0.5$) | 84.5600 | 31.8100 | 44.5110 | 80.4060 | 0.17346 | 0.04818 | 0.04976 | 0.52638 |
| Nash / Prop. ($\varepsilon=1.0$) | 83.9954 | 31.2454 | 47.6439 | 72.7136 | 0.15796 | 0.03979 | 0.04087 | 0.56722 |
| Atkinson ($\varepsilon=2.0$) | 82.4869 | 29.7369 | 51.8509 | 60.6587 | 0.13418 | 0.02858 | 0.02917 | 0.62860 |
| Hybrid (Floor + Nash) | 83.9954 | 31.2454 | 47.6443 | 72.7131 | 0.15796 | 0.03979 | 0.04087 | 0.56722 |
| Rawlsian Maximin | 73.4533 | 20.7033 | 64.0119 | 41.5670 | 0.09178 | 0.01806 | 0.01672 | 0.87146 |

---

## 5. Scientific Evaluation, Comparative Politics, and Policy Recommendations

National AI-education deployments should embed: (1) stratified cluster RCTs measuring both assisted practice and delayed unassisted exams; (2) phased staggered DiD; (3) spillover and private-tutoring substitution tracking; and (4) subgroup algorithmic bias and privacy auditing aligned with EU AI Act high-risk standards.

Comparative political analysis highlights four priorities:
- **South Korea:** Institutionalize a *"pilot-and-prove before scale"* mandate, replace flat textbook mandates with a cost-weighted **Minimum-Floor + Nash Hybrid funding formula**, and center teacher autonomy inside open public AI sandboxes.
- **United States:** Expand federal/state **AI Equity Floor Grants** to counteract district-level procurement fragmentation.
- **India:** Prioritize open multilingual **offline-first small language models (SLMs)** and shared DPI teacher copilots over frontier cloud subscriptions.
- **Finland & Estonia:** Sustain longitudinal high-risk AI auditing, transparent procurement, and teacher co-design.

---

## AI-Assistance Disclosure

This working paper, simulation code, unit tests, Lean 4 formalization, and bibliography were drafted with assistance from an AI research assistant (Gemini, Google) under the author's direction. All cited policy documents, dates, figures, and URLs were cross-checked against public primary institutional sources as of December 2026. The author bears full responsibility for the conceptual framing, verification, and any remaining errors.

See `references.bib` for full BibTeX entries with verified URLs and DOIs.
