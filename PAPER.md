# Equitable Allocation of AI-Enabled Educational Opportunities Across Governance Regimes: Optimization, Causal Evaluation Design, and Comparative Political Analysis

**Author:** Hyeon-Geun Oh (`오현근` / `吳賢根`)  
**Affiliation:** Department of Land Management, College of Humanities and Social Sciences, Cheongju University, Cheongju, Republic of Korea  
**ORCID:** https://orcid.org/0009-0007-6327-2520  
**Date:** December 23, 2026 (Working Paper, revised after v0.1.0)  
**License:** CC-BY-4.0 (text, figures, data) / MIT (code, tests, Lean 4 proofs)

---

## Abstract

Artificial intelligence (AI) can lower the marginal cost of personalized instruction, multilingual translation, and teacher lesson preparation, yet unguided deployment risks widening pre-existing educational divides across income, geography, and language. This working paper asks how governments can allocate finite AI-enabled educational resources—compute and tutoring tokens, teacher professional development, connectivity, and localized curriculum—to advance both learning efficiency and educational equity. Combining (1) verified comparative policy evidence across six countries spanning distinct welfare-state and governance regimes (**Finland**, **Estonia**, **Singapore**, **South Korea**, **United States**, and **India**), (2) constrained social-welfare optimization under heterogeneous costs and absorption capacities, (3) a causal identification and algorithmic auditing design, and (4) a pure Lean 4.37.1 formalization of discrete allocation invariants, the paper compares allocation rules. In the stylized simulation, at a fixed budget, the choice of allocation rule changes the distribution of outcomes far more than their mean. The simulation does not compare governance regimes with total spending, and its country settings are chosen by the author. In the six-group simulation ($B = 4.5$), moving from a Utilitarian ($\varepsilon = 0$) rule to an Atkinson rule with $\varepsilon = 1$ sacrifices less than 1% of mean outcome (`84.805` to `83.995`) while reducing the Gini coefficient by 18.1% (`0.1929` to `0.1580`) and raising the worst-off group's outcome by `+7.50` points (`40.147` to `47.644`). We conclude with policy suggestions, motivated by the country evidence rather than derived from the simulation, emphasizing public digital platforms, guaranteed minimum access floors, teacher co-design, and pre-deployment causal evaluation.

---

## 1. Introduction: The Allocation Problem in AI-Enabled Education

Recent international assessments warn of a central paradox in educational AI. According to the *OECD Digital Education Outlook 2026*, 37% of lower secondary teachers used AI in their work in 2024 (TALIS 2024), 57% agree AI helps write or improve lesson plans, and 72% worry AI can harm academic integrity by allowing students to pass off generated work as their own (OECD, 2026). Crucially, a randomized controlled trial in Türkiye reported in the same Outlook found that high school students practicing mathematics with generic generative AI achieved **+48% higher practice results** during access, yet scored **−17% lower on subsequent exams** without AI assistance—illustrating that unmanaged substitution can undermine learning rather than deepen mastery (OECD, 2026). Design mattered: in the same trial, students given a tutor version with learning safeguards improved **+127%** in practice and scored about the same as the control group on the exam (Bastani et al., 2025).

At the structural level, UNESCO's *Global Education Monitoring Report 2023* cautions that digital technologies frequently bypass the most disadvantaged learners while underestimating recurring system costs (UNESCO, 2023b). Complementary costing analysis by the World Bank (2026) documents stark infrastructure baselines: in 2024, fixed-broadband penetration stood at just **1%** in low-income countries (LICs) and **5%** in lower-middle-income countries (LMICs), compared to **32%** in upper-middle-income countries (UMICs) and **38%** in high-income countries (HICs), even though mobile network coverage reached 77%, 95%, 99%, and 100%, respectively in 2023 (World Bank, 2026).

- **Empirical/Data Transparency Note:** Throughout this paper, *verified country policy facts and international statistics* (Section 2) are cited directly from OECD, UNESCO, World Bank, and official national ministry publications. In contrast, the *student-group production parameters, unit costs, and country-regime model indices* (Sections 3–4) are **stylized illustrative inputs** designed to isolate mathematical and institutional tradeoffs—they are not raw student microdata or causal estimates of national outcomes.
- **Spending figures are not comparable across rows.** The OECD country notes report different education levels, years, and funding sources, so each figure in Section 2 is labeled with its own scope and should not be used to rank countries.

---

## 2. Verified Comparative Policy Evidence Across Six Regimes

| Country | Regime Archetype | Verified Fiscal / Infrastructure Indicators | Core National AI-Education Instrument | Governance & Equity Posture |
|---|---|---|---|---|
| **Finland** | Social Democratic (EU Rights-Based) | 5.2% of GDP on primary to tertiary education (OECD average 4.7%); USD 13,418 per student, primary to tertiary, in 2022, down from USD 13,856 in 2015 in real terms (OECD, 2025d) | Ministry of Education & Culture + EDUFI (2025) *AI in Education: Legislation and Recommendations* under Digital Compass | Strict compliance with EU AI Act (Reg. 2024/1689) & GDPR; strong teacher autonomy; high-risk educational AI oversight |
| **Estonia** | Digital-State Small Democracy (PPP) | Expenditure per student, primary to tertiary, rose from USD 9,921 (2015) to USD 11,116 (2022) in real terms (OECD, 2025e) | *AI Leap (`TI-Hüpe`)* Foundation (launched Feb 2025); Phase 1 Sep 2025 (~20,000 students, ~3,000 teachers), scaling to ~58,000 students & 5,000 teachers by 2027 | Apolitical public-private foundation prioritizing teacher retraining, Estonian-language adaptation, and universal upper-secondary onboarding |
| **Singapore** | Developmental Technocratic State | High centralized EdTech investment; universal secondary device provisioning under PDLP (MOE Singapore, 2026a) | *EdTech Masterplan 2030* & centralized **Student Learning Space (SLS)** (ALS, LEA, FA-Math, SAFA, AFA, SET, ACP) | State-curated DPI platform integrating Socratic guardrails (LEA does not give direct answers) and teacher oversight |
| **South Korea** | Developmental Fast-Follower (Contested) | USD 21,476/student (primary to post-secondary non-tertiary); 71% tertiary attainment (25–34), 40-pt gap by parental tertiary status (85% vs. 45%) (OECD, 2025a) | *AI Digital Textbooks (AIDT)*: 76 titles initially approved for 2025 (MOE Korea, 2024); downgraded to optional *educational materials* in Aug 2025 | Rapid hardware push; Dec 2025 Board of Audit and Inspection found that only 8.1% of students in adopting schools used AIDT on 10 or more days in March–May 2025, and about 60% never logged in (Asia Business Daily, 2025; programme history: MarLuc, 2026) |
| **United States** | Federal Liberal Market | USD 20,387/student (primary–tertiary incl. R&D vs. OECD USD 15,022); USD 14,603 government expenditure only (primary–post-secondary non-tertiary); 5.8% GDP; teacher relative salary <60% of peers (OECD, 2025b) | U.S. Dept. of Education OET (2023) *AI and the Future of Teaching and Learning* (non-binding guidance) | Decentralized school-district procurement; heavy reliance on private EdTech vendors; heightened concern over algorithmic discrimination |
| **India** | Constrained-Capacity Federal DPI | 246.9 million school students in 2024–25 (UDISE+, reported by Careers360, 2025); concurrent Union/State competence (PIB, 2026) | *NEP 2020*, **DIKSHA**, **SWAYAM** (110+ free AI courses, 41.2 lakh+ enrolled), NCERT AI translation of Grade 1–2 texts into 22 languages, *IndiaAI Mission* (`YUVA AI For All`) | Public-goods DPI scale-up focused on multilingual inclusion, foundational literacy/numeracy, and low-cost access |

---

## 3. Mathematical Formulation and Formal Algebraic Verification

Consider $n$ mutually exclusive student groups $i \in \{1, \dots, n\}$ with population shares $w_i > 0$ ($\sum_{i=1}^n w_i = 1$), baseline attainment $y_{0,i}$, readiness factor $\alpha_i > 0$, unit delivery cost $c_i > 0$, minimum floor $m_i \ge 0$, and capacity bound $u_i$. Under a concave production function $y_i(x_i) = y_{0,i} + 18 \alpha_i \ln(1 + x_i)$ and budget constraint $\sum_{i=1}^n w_i c_i x_i \le B$, we evaluate Utilitarian ($\varepsilon=0$), Atkinson ($\varepsilon=0.5, 1.0, 2.0$), Minimum-Floor + Atkinson ($\varepsilon=1$) Hybrid, and Rawlsian Maximin allocations. Outcomes are an index and are not bounded at 100.

Version 0.1.0 called the $\varepsilon=1$ rule "Nash proportional fairness". It maximizes $\sum_i w_i \ln y_i$ over final outcomes, whereas a Nash bargaining rule would maximize $\sum_i w_i \ln(y_i - y_{0,i})$ over gains from AI, so the label has been dropped.

**Maximin tie-break.** Rawlsian Maximin fixes only the worst-off outcome. At $B=4.5$ the worst-off group reaches its cap ($x=12$, $y_{\min}=64.01$) at a cost of 4.066, and any use of the remaining budget is equally optimal: the mean can lie anywhere from 66.36 (remainder unspent) to 73.65. We report the allocation with the highest mean.

`lean/AllocationInvariants.lean` provides a pure **Lean 4.37.1** verification module (zero Mathlib, zero `sorry`, zero custom `axiom`) proving six internal algebraic theorems: budget additivity, hybrid budget conservation, pointwise floor dominance, monotonicity under non-negative additions, sum preservation and weak minimum improvement under pairwise Rawlsian transfers, and exact split feasibility when $m \le B$. *Scope note:* Lean verifies internal logical consistency only; it does not establish empirical learning effects.

---

## 4. Stylized Simulation Results (`B = 4.5`, Seed `20261223`)

At the no-AI baseline, mean attainment is `52.750`, minimum outcome is `28.000`, and baseline Gini is `0.16973` (Theil-T `0.04611`, Atkinson $\varepsilon=1$ `0.04736`, bottom-group ratio `0.53081`).

| Allocation Rule | Mean Outcome | Mean Gain | Worst-Off ($y_{\min}$) | Max–Min Gap | Gini | Theil-T | Atkinson ($\varepsilon=1$) | Bottom Ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Utilitarian ($\varepsilon=0$) | 84.8047 | 32.0547 | 40.1466 | 89.7543 | 0.19289 | 0.05999 | 0.06254 | 0.47340 |
| Atkinson ($\varepsilon=0.5$) | 84.5600 | 31.8100 | 44.5110 | 80.4060 | 0.17346 | 0.04818 | 0.04976 | 0.52638 |
| Atkinson ($\varepsilon=1.0$) | 83.9954 | 31.2454 | 47.6439 | 72.7134 | 0.15796 | 0.03979 | 0.04087 | 0.56722 |
| Atkinson ($\varepsilon=2.0$) | 82.4869 | 29.7369 | 51.8509 | 60.6586 | 0.13418 | 0.02858 | 0.02917 | 0.62860 |
| Hybrid (Floor + $\varepsilon=1$) | 83.9954 | 31.2454 | 47.6443 | 72.7130 | 0.15796 | 0.03979 | 0.04087 | 0.56722 |
| Rawlsian Maximin (highest-mean tie-break) | 73.6508 | 20.9008 | 64.0119 | 36.1210 | 0.08832 | 0.01526 | 0.01452 | 0.86913 |

**The floor barely binds at this budget.** The floors cost 1.727 of the 4.5 budget, and the $\varepsilon=1$ rule already meets nearly all of them, so the hybrid is almost identical to it. A floor matters when money is short: at $B=2.6$ it raises the worst-off outcome from 42.16 to 43.42 and lowers the mean from 76.12 to 75.88. The case for a guaranteed minimum is therefore protection against low budgets, not better results at the baseline budget.

---

## 5. Scientific Evaluation, Comparative Politics, and Policy Recommendations

National AI-education deployments should embed: (1) stratified cluster RCTs measuring both assisted practice and delayed unassisted exams; (2) phased staggered DiD; (3) spillover and private-tutoring substitution tracking; and (4) subgroup algorithmic bias and privacy auditing aligned with EU AI Act high-risk standards.

The country evidence suggests four priorities. They are policy judgments, not outputs of the simulation:
- **South Korea:** Institutionalize a *"pilot-and-prove before scale"* mandate, replace flat textbook mandates with a cost-weighted funding formula with a **guaranteed minimum floor**, which protects disadvantaged groups mainly when budgets are tight, and center teacher autonomy inside open public AI sandboxes.
- **United States:** Expand federal/state **AI Equity Floor Grants** to counteract district-level procurement fragmentation.
- **India:** Prioritize open multilingual **offline-first small language models (SLMs)** and shared DPI teacher copilots over frontier cloud subscriptions.
- **Finland & Estonia:** Sustain longitudinal high-risk AI auditing, transparent procurement, and teacher co-design.

---

## Limitations

- The simulation describes one parameterization. The six student groups, their baselines, unit costs, readiness factors and response curves were chosen by the author, so the percentages reported here should not be read as forecasts for any country.
- The country comparison draws on public documents with different years, definitions and education levels, and the Korean findings are cited partly through a news report and a secondary case study. It describes policies and does not estimate their effects.
- The model is static. It leaves out teacher labour supply, peer effects, private tutoring and changes in the price of computation, any of which could change the ordering of the rules.

## Conclusion

At a fixed budget of $B=4.5$, moving from the utilitarian rule to an Atkinson rule with $\varepsilon=1$ lowered the mean outcome by less than 1% and the Gini coefficient by 18.1%. The maximin rule raised the worst-off group most, but at the upper end of its range it still lowered the mean from 84.8 to 73.7. Guaranteed floors mattered only when the budget was tight. In this model, then, the choice of rule is mainly a choice about distribution. Whether the same holds in schools has to be tested with trials that measure delayed, unassisted performance as well as assisted practice.

## AI-Assistance Disclosure

This working paper, simulation code, unit tests, Lean 4 formalization, and bibliography were drafted with assistance from an AI research assistant (Gemini, Google) under the author's direction. All cited policy documents, dates, figures, and URLs were cross-checked against public sources as of December 2026. These are primary institutional sources except for the Korean AIDT entries, which cite a news report of the Board of Audit and Inspection findings and a secondary case study. The author bears full responsibility for the conceptual framing, verification, and any remaining errors.

See `references.bib` for full BibTeX entries with verified URLs and DOIs.

In the revision of 26 December 2026, Claude (Anthropic) was used to check the bibliographic records against Crossref, to compile the Lean file (Lean 4.37.1, exit code 0), and to draft the added source notes, keywords, limitations and conclusion.
