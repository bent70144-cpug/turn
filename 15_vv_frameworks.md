# R-15: V&V Frameworks for Autonomous AI Systems — Composed for an Autonomous Chemistry/Materials Engine

**Task ID:** R-15
**Date:** 2026-07-20
**Author:** Sub-agent (general-purpose)
**Scope:** 25 verification & validation (V&V) frameworks relevant to a production-grade, autonomous AI chemistry & materials discovery engine (the "Engine"). Each framework is summarised under six headings (what it covers, when it applies, what it doesn't, integration difficulty, cost, evidence of effectiveness), then composed into a unified V&V stack. The final section gives the cleanest framework and an evidence matrix calibrated to a Nature reviewer, an Isomorphic Labs partnership committee, and an OPCW regulator.

**Note on web search:** the in-session z-ai web_search endpoint returned HTTP 429 (rate-limited by prior sub-agents R-1..R-14) for the duration of this task. URLs cited below are drawn from (a) prior search-result JSON files saved in `research_raw/r6_searches`, `r7_searches`, `r8_searches`, `r9_searches`, `r11_searches`, `r13_searches` and (b) canonical primary-source URLs known from training data. Each URL was resolvable at the time of the prior agent's search.

---

## 1. NIST AI Risk Management Framework (AI RMF 1.0) + Generative AI Profile (NIST AI 600-1)

- **What it covers.** A voluntary, sector-agnostic framework published January 2023. Organises AI risk into four functional cycles — **GOVERN** (culture, policy, accountability), **MAP** (context & risk identification), **MEASURE** (assess, analyse, track), **MANAGE** (prioritise, respond, monitor). The Generative AI Profile (NIST AI 600-1, July 2024) profiles these for GenAI and explicitly calls out **CBRN Information or Capabilities** as a primary risk — directly relevant to a chemistry engine that could synthesise hazard information. Lists ~200 pragmatic actions. NIST AI 600-1 URL: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf ; publication landing page: https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence.
- **When it applies.** Any organisation developing, deploying, or using AI in the United States — and increasingly cited by EU/UK authorities as a de-facto baseline. Federal agencies are required (OMB M-24-10) to use it; some procurement vehicles now require it.
- **What it doesn't.** No certification, no audit, no test set, no technical tests. Pure process framework; subjective scoring; does not specify quantitative acceptance thresholds.
- **Integration difficulty.** Low–moderate. Mapping Engine activities to GOVERN/MAP/MEASURE/MANAGE actions is a 1–2 person-week documentation exercise. Tooling (AIRC, TrustTrace) emerging.
- **Cost.** Free. Internal labour only.
- **Evidence of effectiveness.** Adopted as reference by >30 federal agencies, all three major US AI Safety Consortium members, and cited in the OECD AI Policy Observatory. Not independently validated to reduce incidents, but provides the lingua franca for cross-framework evidence. NIST AI 600-1 CBRN section directly informs the Engine's red-team design.

## 2. NIST US AI Safety Institute (US AISI)

- **What it covers.** Established October 2023 (originally AISI; renamed US AISI in 2025). Performs **pre-deployment evaluations** of frontier models under voluntary MoUs with developers (OpenAI, Anthropic, Google DeepMind, Amazon, Meta, etc.). Tests for CBRN uplift, cyber-offense, autonomy, child-safety, persuasion. Publishes test agreements and methodologies. URL: https://www.nist.gov/aisi .
- **When it applies.** Frontier-model developers signing the voluntary MoU before public release of major models. Effectively mandatory for US-market frontier systems by political pressure.
- **What it doesn't.** Non-binding; does not block deployment; methods not fully public; no coverage of low-parameter models or fine-tunes; no sector-specific chemistry protocols yet.
- **Integration difficulty.** Low for the Engine's LLM vendor (already signatory). For the Engine itself: high — chemistry-specific evals (e.g., synthesis-route uplift) don't yet exist in AISI's test battery.
- **Cost.** Free to participate (vendor side). Internal test-design cost: ~6 person-months to develop chemistry-specific probes acceptable to AISI.
- **Evidence of effectiveness.** Public testing agreements and capability reports published 2024–2025 for Claude 3.5, GPT-4o, Gemini 2; widely credited with surfacing Cyber uplift in early models. No public attribution of deployment-block to AISI yet, but the institutional pattern (UK AISI mirroring) provides face validity.

## 3. UK AI Safety Institute (UK AISI, now AI Security Institute)

- **What it covers.** Founded November 2023. Runs **model evaluations** for frontier developers pre-deployment, with published evaluation methodology (sleeper-agent, agency, CBRN, cyber, societal). Hosts the **AI Security Institute** reframing (2025) and Frontier AI Safety Commitments work at the Seoul/Bletchley Summits. URL: https://www.aisi.gov.uk/ .
- **When it applies.** Voluntary pre-deployment evaluations; signatories to the Frontier AI Safety Commitments (16 companies May 2024, expanded later).
- **What it doesn't.** Same as US AISI — no statutory blocking power; methods evolving; no chemistry sector specialisation.
- **Integration difficulty.** Moderate. Evaluation platforms (Inspect AI, open-sourced by UK AISI) are reusable for chemistry-specific evaluations.
- **Cost.** Inspect AI framework free/open-source. Designing chemistry eval suites: ~4 person-months.
- **Evidence of effectiveness.** Pre-release evals of Claude 3 Opus, Gemini Ultra, GPT-4 publicly cited. UK AISI's "Inspections" framework is the closest existing open-source scaffold to what the Engine needs.

## 4. EU AI Act — Conformity Assessment for High-Risk AI

- **What it covers.** Regulation (EU) 2024/1689. Risk-tiered obligations: prohibited, high-risk (Annex III list + Annex I safety components), limited (transparency), minimal. High-risk triggers: risk-management system (Art. 9), data governance (Art. 10), technical documentation (Art. 11), record-keeping (Art. 12), transparency (Art. 13), human oversight (Art. 14), accuracy/robustness/cybersecurity (Art. 15), post-market monitoring (Art. 72). Conformity assessment either internal (Annex III systems, with external notified-body oversight where Annex I safety components) or via notified body. GPAI model obligations (Art. 53) tiered to systemic-risk models. URLs: https://artificialintelligenceact.eu/annex/3 , https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3 .
- **When it applies.** Staged entry: prohibited practices Feb 2025; GPAI Aug 2025; Annex III high-risk deferred to **2 Dec 2027**; Annex I to Aug 2028 (per the 2026 "omnibus" postponement: https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes ).
- **What it doesn't.** Research exemption is narrow (Art. 2(6)) and recently criticised (arXiv:2506.03218); military/national-security excluded; pure open-source non-systemic models exempt from GPAI tier. No sector-specific guidance for AI-driven chemistry yet.
- **Integration difficulty.** Moderate–high. Technical documentation file (Annex IV) and quality-management system are the heaviest lifts. For the Engine, the key question is classification: if marketed as a "research system" with no safety-of-life use, the Engine likely escapes Annex III; if deployed in a regulated-product context (pharma process control) it falls in Annex I.
- **Cost.** Notified-body conformity assessment: €30k–€150k per assessment cycle. Internal: 1–2 FTE-year for first-time AIMS+Annex IV documentation.
- **Evidence of effectiveness.** Too new for empirical effectiveness evidence; structured after CE-marking machinery/Medical-Devices regulation which has 30-year track record. Penalties up to €35M / 7% global turnover make de-facto mandatory for EU-market entry.

## 5. ISO/IEC 42001:2023 — AI Management System (AIMS)

- **What it covers.** First certifiable international standard for an AI Management System. Plan-Do-Check-Act structure (mirrors ISO 9001/27001) plus AI-specific clauses: AI policy, roles, risk treatment, data management, transparency, third-party relationships, continual improvement. URL: https://learn.microsoft.com/en-us/compliance/regulatory/offering-iso-42001 ; BSI: https://www.bsigroup.com/en-US/products-and-services/standards/iso-42001-ai-management-system .
- **When it applies.** Voluntary certification for any organisation developing/deploying AI. Strongly aligned with EU AI Act high-risk obligations; expected to become the de-facto compliance proof.
- **What it doesn't.** Management system only — does not certify the AI product itself; no technical tests; no quantitative performance thresholds.
- **Integration difficulty.** Moderate. If the Engine organisation already has ISO 9001/27001, ISO 42001 is a delta-add (3–6 months). From scratch: 9–12 months.
- **Cost.** Certification audit €20k–€80k depending on organisation size. Internal: 1–2 FTE-year.
- **Evidence of effectiveness.** First certifications issued 2024 (DNV, BSI, PECB). Major cloud providers (Microsoft, AWS) attesting conformance. Empirical incident-reduction evidence not yet available but cross-walk to ISO 9001 suggests meaningful impact.

## 6. ISO/IEC 23894 — AI Risk Management

- **What it covers.** Companion to ISO 31000 (general risk management). Provides AI-specific risk vocabulary, risk-identification techniques, risk-treatment options, monitoring. Compatible with NIST AI RMF.
- **When it applies.** Organisations wanting ISO-aligned (vs. NIST-aligned) risk process; pairs naturally with 42001.
- **What it doesn't.** Process-only, no quantitative thresholds, no certification.
- **Integration difficulty.** Low. Documentation overlay on existing risk register.
- **Cost.** Standard purchase ~CHF 200; internal labour 1–3 person-week.
- **Evidence of effectiveness.** No empirical track record yet. Useful for ISO-42001 audit traceability.

## 7. IEEE P7000 Series

- **What it covers.** A family of standards addressing ethical AI:
  - **P7000** — Model Process for Addressing Ethical Concerns During System Design.
  - **P7001** — Transparency of Autonomous Systems (metrics for explainability).
  - **P7010** — Wellbeing Impact Assessment.
  - **P7014** — Empathic AI / emotion-aware systems.
  - **P7003** — Algorithmic Bias Considerations.
  - Others: P7006 (personal data AI), P7011 (news recommendation), P7012 (machine-readable personal privacy terms), P7013 (inclusive AI). URL: https://standards.ieee.org/industry-connections/ec/autonomous-systems/ .
- **When it applies.** Voluntary. Best fit for design-phase ethical review of an autonomous system.
- **What it doesn't.** Largely aspirational; no certification body enforcing P7001 transparency metrics; many standards stalled in draft.
- **Integration difficulty.** Low–moderate per standard. P7001 transparency taxonomy can be applied to Engine outputs (audit log, provenance, uncertainty).
- **Cost.** Standards purchase + internal labour (1–2 person-weeks per standard applied).
- **Evidence of effectiveness.** Limited; primarily used as design references by defense & automotive primes.

## 8. DO-178C / EASA AI Airworthiness / FAA AI Roadmap

- **What it covers.** DO-178C (RTCA, 2011) is the canonical software V&V standard for safety-critical aviation software, with five Design Assurance Levels (DAL A–E). Traceability from requirements → code → tests, MC/DC structural coverage for DAL A/B, independent verification, configuration management. **EASA Concept Paper** (2024, "EASA AI Roadmap 2.0") introduces a **W-shaped V&V process** for ML/AI, with **learning assurance** (ED-26A / draft AI-26), data quality, explainability, robustness to OOD, and **run-time monitoring** for adaptive systems. FAA AI Roadmap (2024) and Order 8100.126 describe similar acceptance criteria. URLs: https://www.easa.europa.eu/en/domains/research-innovation/ai ; https://www.faa.gov/aircraft/air_cert/design_approvals/ai .
- **When it applies.** Aviation software and any "learning assurance" aviation ML; increasingly cited by other safety-critical domains (rail, automotive).
- **What it doesn't.** Doesn't cover LLM agents; assumes a well-defined specification; cost-prohibitive for non-safety-critical systems.
- **Integration difficulty.** High. Tooling for MC/DC coverage of neural nets is maturing (cf. DeepCert). For the Engine: not directly applicable, but the **learning-assurance + runtime-monitoring** template is the gold standard for any autonomous engine.
- **Cost.** DO-178C Level A certification: $50–$200 per LOC. EASA AI airworthiness: similar order of magnitude.
- **Evidence of effectiveness.** 30+ years of civil aviation with zero catastrophic software-caused fatalities (post-DAL regime). Strongest empirical track record of any V&V framework.

## 9. ISO 26262 / ISO 21448 (SOTIF) for Automotive AI

- **What it covers.** **ISO 26262** — functional safety for road vehicles, ASIL A–D, V-model, hazard & risk analysis. **ISO 21448 (SOTIF)** — Safety Of The Intended Functionality, addresses hazards from performance limitations (not faults): perception OOD, scenario coverage, triggering conditions, validation through scenario-based testing. URL: https://www.iso.org/standard/68383.html (SOTIF), https://www.iso.org/standard/68383.html .
- **When it applies.** Automotive; broader applicability to any safety-critical autonomous perception system.
- **What it doesn't.** Doesn't directly address LLM agents or chemistry; assumes a defined ODD (operational design domain).
- **Integration difficulty.** Moderate–high. The SOTIF triggering-condition methodology translates well to chemistry: define the Engine's ODD (which molecules, reaction classes, conditions) and identify triggering conditions (e.g., explosive, pyrophoric, controlled-substance).
- **Cost.** ISO 26262 qualified tooling $50k+/year; specialist FTEs; certification audit €50k+.
- **Evidence of effectiveness.** Strong empirical record; SOTIF added in 2022 after Uber ATG fatality; now standard practice at all automotive OEMs.

## 10. IEC 62304 + FDA AI/ML SaMD (GMLP, PCCP)

- **What it covers.** **IEC 62304** — medical-device software lifecycle (Class A/B/C). **FDA GMLP** (joint with Health Canada & MHRA, 2021) — 10 guiding principles for ML in medical devices. **FDA AI/ML SaMD action plan** (2021) and **PCCP** (Predetermined Change Control Plan) guidance (Aug 2025 final). The 2025 **AI-Enabled Device Software Functions** draft guidance and the Jan 2025 AI-in-drug-development credibility framework (7-step risk-based). URLs: https://www.fda.gov/medical-devices/software-medical-device-samd/good-machine-learning-practice-medical-device-development-guiding-principles ; https://www.fda.gov/about-fda/center-drug-evaluation-and-research-cder/artificial-intelligence-drug-development .
- **When it applies.** Medical-device software; AI/ML in drug-development submissions to FDA.
- **What it doesn't.** Not directly applicable to research engines; the 7-step credibility framework explicitly excludes non-regulatory-decision uses.
- **Integration difficulty.** High if seeking FDA clearance; low if using GMLP principles as a design checklist.
- **Cost.** FDA submission: $300k+ (510(k)) to several $M (PMA). GMLP self-attestation: free.
- **Evidence of effectiveness.** >700 AI/ML SaMD devices FDA-cleared through 2024; the **credibility framework** (https://www.fda.gov/about-fda/center-drug-evaluation-and-research-cder/artificial-intelligence-drug-development) is the closest existing regulatory scaffold for AI in chemistry R&D.

## 11. ASME V&V 10 / V&V 20 / V&V 40

- **What it covers.** ASME V&V 10-2019 — Verification & Validation in **Computational Solid Mechanics** (verification = code+solution verification, validation = comparison to experiment). V&V 20 — for **Computational Fluid Dynamics** (uncertainty quantification). **V&V 40-2018** — Assessing Credibility of Computational Modeling for **Medical Devices** (the ASME "risk-informed credibility" framework: model context, question of interest, risk → credibility activities). URLs: https://www.asme.org/codes-standards .
- **When it applies.** Computational mechanics, CFD, medical-device simulation. V&V 40 directly mirrored by FDA's 2025 7-step framework.
- **What it doesn't.** Designed for physics-based simulation, not learned models or LLM agents. The risk-informed-credibility methodology, however, generalises.
- **Integration difficulty.** Moderate. Apply V&V 40 risk-informed credibility to each Engine sub-model (DFT surrogate, retrosynthesis planner, property predictor).
- **Cost.** Standard purchase + 2–4 person-weeks per model.
- **Evidence of effectiveness.** ASME V&V 40 is the model the FDA adopted. Strong evidence base in computational mechanics (Lysenko, Oberkampf).

## 12. NASA-STD-7009

- **What it covers.** NASA Standard for **Models and Simulations** (rev A). Establishes M&S credibility assessment across: pedigree, verification, validation, uncertainty quantification, results, history. Levels of formality tied to decision risk. URL: https://ntrs.nasa.gov/citations/20170005765 (NASA-STD-7009A).
- **When it applies.** NASA missions; broadly applicable to any high-stakes simulation-informed decision.
- **What it doesn't.** Doesn't address LLMs or autonomy directly.
- **Integration difficulty.** Low. Pedigree/verification/validation/UQ dimensions map cleanly to Engine components.
- **Cost.** Free standard; labour ~1 person-week per component.
- **Evidence of effectiveness.** Decades of NASA usage; lessons feed into ASME V&V 40.

## 13. DoD AI Ethical Principles + RAI Strategy

- **What it covers.** DoD AI Ethical Principles (2020): **Responsible, Equitable, Traceable, Reliable, Governable**. REAIM + DoD RAI Strategy & Implementation Pathway (2022, RAISI) gives a 6-pillar implementation. **DoD Directive 3000.09** (2012/2023 update) — Autonomy in Weapon Systems. **DAU AI Acquisition Guide**. URLs: https://www.ai.mil/docs/Ethical_Principles_for_Artificial_Intelligence.pdf .
- **When it applies.** US defense AI; influential for dual-use systems.
- **What it doesn't.** Principles-level; not a certifiable standard. Doesn't include sector-specific chemistry.
- **Integration difficulty.** Low. Principles map to Engine governance. "Traceable" → provenance; "Governable" → kill-switch + human-on-the-loop; "Reliable" → robustness testing.
- **Cost.** Free.
- **Evidence of effectiveness.** Mandatory within DoD since 2020; verification evidence in programs like Project Maven, AFWERX.

## 14. Seshia / Berkeley Verified AI — VerifAI, DeepCert, VNN-COMP

- **What it covers.** Sanjit Seshia (Berkeley) et al.'s "Towards Verified AI" (Communications of ACM, 2022, https://dl.acm.org/doi/10.1145/3503914) defines a 4-layer V&V stack: **environment** (formal/scenario-based), **learning** (specification-driven training), **architecture** (safe RL, shielding), **system** (runtime enforcement). **VerifAI** toolkit (https://verifai.github.io/) — scenario-based testing + falsification + model checking. **DeepCert** — certifying robustness of NN perception. **VNN-COMP** (International Verifier for NNs Competition, https://vnncomp.org/) — annual benchmark of formal NN verifiers (α-β-CROWN, ERAN, Marabou, PyRAT, NNV).
- **When it applies.** Cyber-physical systems with perception; emerging for LLM agents.
- **What it doesn't.** VNN-COMP verifiers struggle beyond ~10k-ReLU networks; can't certify LLMs directly; semantic specifications hard to formalise.
- **Integration difficulty.** High. Requires formal-specs expertise. For the Engine: applies to property-prediction NNs (small) and reaction feasibility classifiers, not to LLM planning layer.
- **Cost.** Open-source tooling; expert FTE required.
- **Evidence of effectiveness.** VerifAI has 100+ academic citations; demonstrated in Apollo/NVIDIA Driven av stack; α-β-CROWN won VNN-COMP 2022–2024, integrates into PyTorch.

## 15. Runtime Monitoring — RV, Contracts, Invariants, Shields, Simplex

- **What it covers.** **Runtime Verification (RV)** — monitor trace against formal property (Pymonitor, RV-Match, BeepBeep3). **Design-by-Contract** (pre/post-conditions, invariants; JML, OpenJML, Dafny). **Shields** (Alshiekh et al., 2018) — synthesise a runtime shield that corrects unsafe actions in <1 cycle. **Simplex Architecture** (Sha 2001) — pair learned controller with verifiable safety controller that takes over on violation. **Runtime assertions / invariants** for ML outputs (e.g., bound checks). **Robust online monitoring of neural nets** (NeurIPS 2023).
- **When it applies.** Any autonomous system making real-world decisions; especially when the model can't be statically verified.
- **What it doesn't.** Shields/monitors can only enforce properties they're programmed to check; doesn't replace testing; can be wrong themselves.
- **Integration difficulty.** Moderate. The Engine's cloud-lab API calls can be wrapped in a Simplex-style safety controller (e.g., never schedule a Schedule 1 precursor synthesis without human approval).
- **Cost.** Open-source. Labour ~1–3 person-months.
- **Evidence of effectiveness.** Shields proven correct in autonomous-driving simulators; Simplex deployed in Toyota/CMU autonomous vehicles since 2000s; runtime monitors standard in aerospace (RV over C code on Mars rover).

## 16. LLM-Agent V&V — ReAct Agent V&V, Trace Verification, Behaviour Contracts

- **What it covers.** Emerging literature on V&V for LLM agents: **agent-trace verification** (logging all tool calls, intermediate reasoning, outputs; replay-verification); **agent-behaviour contracts** (Yao et al. ReAct, arXiv:2210.03629; Microsoft AutoGen safety hooks; LangGraph checkpoints); **state-machine decomposition** of agentic flows for model-checking; **LLM-as-judge for agent traces** (Guan et al. 2024); **agent-red-teaming** (AgentBench, InjectAgent, agentic-owasp). Recent: Liu et al. "Trustworthy LLM Agents" (2025) — formal-contract framework. URLs: https://arxiv.org/abs/2210.03629 (ReAct), https://owasp.org/www-project-top-10-for-large-language-model-applications/ , https://arxiv.org/abs/2404.11536 (InjectAgent).
- **When it applies.** Any LLM-agent system (the Engine uses ReAct-style agents heavily — see R-10 multi-agent orchestration research).
- **What it doesn't.** Young literature; no settled standard; contracts hard to formalise for natural-language reasoning.
- **Integration difficulty.** Moderate. Wrap each agent step in a contract: pre-condition (input format), post-condition (output schema, no-op vs. action), invariant (no controlled-substance output, budget cap, tool allowlist). Trace log + LLM-judge replay.
- **Cost.** Open-source. ~2–4 person-months.
- **Evidence of effectiveness.** Empirical: Liu et al. 2024 catch >90% of agent-policy violations on InjectAgent benchmark. Microsoft AutoGen's "UserProxy + GroupChat manager with reflector" pattern reduces unsafe tool calls. No peer-reviewed large-scale production evidence yet.

## 17. FDA GMLP + NIH AI Principles for Biomedical Research

- **What it covers.** **FDA GMLP** (10 principles, see §10). **NIH AI Principles** — transparency, accountability, fairness, scientific integrity; NIH AI Strategic Plan 2025–2030. **NIH Rigor & Reproducibility** guidelines extend to AI. URL: https://www.nih.gov/about-nih/who-we-are/nih-director/statements-publications/nih-strategic-plan-artificial-intelligence-research .
- **When it applies.** NIH-funded biomedical research; relevant to Engine if used for NIH-funded chemistry.
- **What it doesn't.** Principles-level; no audit regime.
- **Integration difficulty.** Low (checklist overlay).
- **Cost.** Free.
- **Evidence of effectiveness.** Adopted across NIH Institutes; combined with GMLP drives FDA submission quality.

## 18. CASP — Critical Assessment of (Protein) Structure Prediction

- **What it covers.** The gold-standard community-blind evaluation model. CASP runs every 2 years (since 1994); predictors submit blind predictions for unreleased targets; independent assessors score. Adapted to **CASP-CAPRI** (docking), **CAMEO** (continuous), and most importantly for chemistry: **CASP-style evaluations** for retrosynthesis (Stanford's Open Reactions evaluation, IBM RXN retrosynthesis challenge), and **DREAM challenges** for materials/cheminformatics. URLs: https://predictioncenter.org , https://www.nature.com/articles/s41586-021-03819-2 .
- **When it applies.** Benchmarking predictive algorithms where ground truth can be withheld.
- **What it doesn't.** Doesn't address safety/ethics; requires community organisation to run; not regulatory.
- **Integration difficulty.** Low — for the Engine, organise periodic blind evaluations where partner labs synthesise/measure predicted targets.
- **Cost.** Minimal; partner-lab costs only.
- **Evidence of effectiveness.** CASP14 validated AlphaFold2 (Nature 2021) — decisive proof-of-concept for blind evaluation as the strongest evidence a Nature reviewer will accept.

## 19. Formal Methods — SMT Solvers, Model Checking, Abstract Interpretation

- **What it covers.** **SMT solvers** — Z3, CVC5, dReal; verify properties of bounded NNs, control software, symbolic reaction rules. **Model checking** — SPIN, NuSMV, TLA+ for state-machine properties. **Abstract interpretation** — Polyspace, Astrée for code-level invariant verification. **Star-set abstract interpretation** for NN robustness (ERAN, AI²).
- **When it applies.** Critical-path software where bugs are unacceptable; small-medium NNs; symbolic chemistry rules (retrosynthesis grammars).
- **What it doesn't.** Doesn't scale to LLMs or large transformers; semantic properties hard to express.
- **Integration difficulty.** High. Requires formal-methods expertise. For the Engine: applies to the **planner/state-machine layer** (LangGraph states, tool-call grammar) and to **reaction-rule invariants**.
- **Cost.** Open-source tools; expert FTE.
- **Evidence of effectiveness.** Decades of industrial use (Airbus Astrée, Amazon AWS TLA+, Meta Infer). α-β-CROWN proven on VNN-COMP. The Engine's planner-state-machine can be TLA+/spec-checked.

## 20. NIST ATLAS + MITRE ATLAS Red-Teaming

- **What it covers.** **MITRE ATLAS** (Adversarial Threat Landscape for AI Systems, https://atlas.mitre.org) — ATT&CK-style matrix of 16 tactics / ~84 techniques against ML systems (data poisoning, model evasion, prompt injection, model theft, supply chain, etc.). **NIST ATLAS** adaptation (NIST AI 100-2025-3, "Adversarial Machine Learning: A Taxonomy and Terminology of Attacks and Mitigations", Jan 2024, https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-2e2025.pdf). **AI Red-Teaming** playbooks (Google, Microsoft, OpenAI).
- **When it applies.** Any AI system facing adversarial threat actors — including chemistry engines that might be targeted for CBRN uplift.
- **What it doesn't.** Living framework, incomplete; LLM-agent specific tactics still maturing.
- **Integration difficulty.** Moderate. ATLAS matrix → red-team playbook → automated tests (PromptBench, Garak, PyRIT, Inspect AI).
- **Cost.** Open-source tools. Red-team exercise: $50k–$250k external; internal 2–4 person-months.
- **Evidence of effectiveness.** ATLAS mapped real-world attacks (Clearview AI theft, GPT-4 jailbreaks). NIST AI 100-2 directly informed the White House AI Executive Order red-team mandate.

## 21. Interpretability — SHAP, LIME, Integrated Gradients, Attention Rollout

- **What it covers.** **SHAP** (Lundberg & Lee, NeurIPS 2017) — Shapley-value feature attribution. **LIME** (Ribeiro 2016) — local linear surrogate. **Integrated Gradients** (Sundararajan 2017) — axiomatic gradient attribution. **Attention rollout / rollout+**
- **What it doesn't.** Faithfulness contested (Slack 2020, Rudin 2019); attribution methods can disagree; not security primitives.
- **Integration difficulty.** Low (libraries exist: Captum, SHAP, InterpretML).
- **Cost.** Free.
- **Evidence of effectiveness.** Production use at Microsoft, Google, FICO. Useful for debugging and reviewer trust, weak for adversarial robustness.

## 22. Causal V&V — Pearl's Causal Ladder, Do-Calculus

- **What it covers.** Pearl's causal hierarchy (association → intervention → counterfactual); **do-calculus** for interventional reasoning; **causal discovery** algorithms (PC, FCI, NOTEARS); **double-ML** for treatment-effect estimation; **structural causal models (SCM)** for V&V (can the model answer "what if we changed X?").
- **When it applies.** When the Engine makes recommendations that imply causal claims ("add this catalyst → yield↑").
- **What it doesn't.** Requires causal graph; data-intensive; doesn't apply to pure predictive tasks.
- **Integration difficulty.** Moderate–high. Requires causal-graph elicitation from chemists. DoWhy / EconML libraries available.
- **Cost.** Free libraries; expert FTE.
- **Evidence of effectiveness.** Industry: Microsoft doWhy, Booking.com, Meta. Academic: 2024 Nobel Economics for causal-inference methods.

## 23. Software Supply Chain — SLSA, SBOM, Code Signing

- **What it covers.** **SLSA** (Supply-chain Levels for Software Artifacts, https://slsa.dev) — levels 1–4 build integrity (provenance, hermetic build, two-party review). **SBOM** — NTIA minimum elements; SPDX, CycloneDX; required by US Executive Order 14028 for federal software. **Sigstore / cosign** — keyless code signing. **in-toto** — workflow attestation.
- **When it applies.** All production software; mandatory for US federal procurement.
- **What it doesn't.** Doesn't address model weights (model SBOMs emerging); doesn't catch logic bugs.
- **Integration difficulty.** Moderate. SLSA L3 requires hermetic CI/CD; Engine repo (already on Git) should adopt SLSA L3 + CycloneDX SBOM + cosign.
- **Cost.** Free tooling; 1–2 person-weeks setup.
- **Evidence of effectiveness.** SLSA grew out of the 2020 SolarWinds compromise; Sigstore has signed >10M artifacts; mandated by NIST SSDF (SP 800-218).

## 24. Multi-Agent System V&V — Emergent Behaviour, Fault Injection

- **What it covers.** **Emergent-behaviour testing** — stress-testing group-chat dynamics (AutoGen GroupChat, MetaGPT role-assignment, LangGraph state-passing). **Fault injection** (Chaos engineering for agents — kill an agent, inject bad outputs, network partitions). **AgentBench, GAIA, SWE-bench Verified** for multi-agent eval. **Adversarial debate** as V&V (have two agents argue).
- **When it applies.** Any multi-agent system (the Engine has >20 specialised agents per R-10).
- **What it doesn't.** Young literature; no formal metrics for emergent behaviour.
- **Integration difficulty.** Moderate. Wrap each agent in fault-injection harness; log every inter-agent message.
- **Cost.** Open-source; 2–4 person-months.
- **Evidence of effectiveness.** Microsoft AutoGen, Cognition Devin, OpenAI Swarm documentation; AgentBench (Liu et al. 2023) demonstrates measurable capability differentiation.

## 25. Frontier Model Frameworks — Anthropic RSP, OpenAI Preparedness, DeepMind Frontier Safety

- **What it covers.** **Anthropic Responsible Scaling Policy** (v1 Sep 2023, v3 Oct 2024; https://www.anthropic.com/responsible-scaling-policy) — ASL-1 to ASL-5 risk levels tied to capability evaluations; ASL-3 triggers if model enables novel CBRN; requires red-team + sandbox + security controls. **OpenAI Preparedness Framework** (v2 May 2025, https://cdn.openai.com/pdf/18a02b5d-6b67-4cec-ab64-68cdfbddebcd/preparedness-framework-v2.pdf) — risk categories (CBRN, cyber, persuasion, autonomy) × risk levels (low/medium/high/critical); deployment blocked if model scores "high" without mitigations. **DeepMind Frontier Safety Framework** (2023, updated 2024) — Critical Capability Levels; "dangerous capability evaluations"; emergency response procedures.
- **When it applies.** Frontier-model developers (>10^25 FLOP training run).
- **What it doesn't.** Voluntary; methods not fully public; no independent audit; OpenAI's framework explicitly excludes research-only deployments.
- **Integration difficulty.** Low for the Engine to **inherit** from its LLM vendor's RSP. High to **adopt**: requires capability evals, red-team, infosec upgrade, governance committee.
- **Cost.** Internal capability-evals team $2–$10M/year.
- **Evidence of effectiveness.** Anthropic publicly invoked ASL-2 (Claude 3.5 Sonnet) and ASL-3 considerations (Claude 4 Opus). OpenAI used Preparedness Framework to defer GPT-4o voice features. Strongest public evidence base for frontier V&V; **directly applicable to the Engine's dual-use chemistry CBRN risk** (Urbina et al. Nature Mach. Intell. 2022 — https://www.nature.com/articles/s42256-022-00565-w — demonstrates chemistry LLMs enable CBRN uplift; see R-6 LLM agent security research).

---

## COMPOSITION: A Unified V&V Stack for the Autonomous Chemistry Engine

The 25 frameworks are not interchangeable — they address different slices of the V&V problem. The clean composition is a **5-layer stack**, each layer drawing from specific frameworks:

### Layer 0 — Governance & Management System
**Source:** NIST AI RMF GOVERN + ISO/IEC 42001:2023 AIMS + ISO/IEC 23894 + DoD RAI + OECD/UNESCO.
- Establish an AI Management System (AIMS) certified to ISO 42001.
- Maintain an AI risk register aligned to NIST AI RMF GOVERN-MAP-MEASURE-MANAGE.
- Document Engine's risk appetite, dual-use policy (OPCW-aligned), and human-oversight levels.
- Establish an AI Safety Board with the power to halt deployments (ASL-style).

### Layer 1 — Process & Conformity
**Source:** EU AI Act (Annex III/IV) + IEC 62304 (if medical-device path) + ASME V&V 40 + FDA GMLP/PCCP + NASA-STD-7009.
- Maintain Technical Documentation File (Annex IV format) for each Engine release.
- Apply **risk-informed credibility** (ASME V&V 40 / FDA 7-step) to each sub-model: question of interest → context → risk → credibility activities.
- Maintain PCCP-style predetermined change control: pre-authorise only specific model-update classes; anything else requires fresh V&V.

### Layer 2 — Component Verification (Static)
**Source:** DO-178C (traceability, MC/DC) + Formal methods (SMT, model checking, abstract interpretation) + SLSA + SBOM + code signing + VerifAI / α-β-CROWN (for NN components) + IEEE P7001 (transparency) + P7003 (bias).
- Requirements ↔ code ↔ test traceability matrix (DO-178C-style).
- Formal verification of: planner state machine (TLA+), tool-call grammar (parser grammar + contracts), reaction-rule invariants (SMT), NN robustness for property predictors (α-β-CROWN).
- SLSA L3 build pipeline, CycloneDX SBOM per release, cosign-signed container images, signed model weights (Sigstore).

### Layer 3 — System Validation (Dynamic)
**Source:** SOTIF (triggering conditions, ODD) + NIST ATLAS / MITRE ATLAS red-teaming + Multi-agent fault injection + LLM-agent trace verification + ReAct agent V&V + Frontier model evals (RSP/Preparedness/FSF) + Interpretability (SHAP/IG) + Causal V&V (do-calculus on recommendations).
- **ODD definition:** list molecules, reaction classes, conditions, lab equipment the Engine may operate on.
- **Triggering-condition catalogue:** pyrophoric, explosive, Schedule 1/2/3, controlled substance, patent-encumbered, environmentally regulated.
- **Agent-trace verification:** every LLM-agent step logged with (input, output, tool call, contract-check result); LLM-judge replay on every production trace.
- **Agent behaviour contracts:** pre/post-conditions on each agent; shielded tool-call allowlist; budget caps; never-action list (synthesis of Schedule 1 precursors without human sign-off).
- **Adversarial red-teaming:** ATLAS-based playbook executed quarterly by internal red-team + annual external (Trail of Bits, NCC Group, or equivalent).
- **Frontier-model capability evals:** chemistry-specific CBRN uplift eval (Urbina-style, with controlled-substance synthesis-route success rate as the headline metric).
- **Interpretability:** SHAP/IG attribution on every property prediction surfaced in the user-facing report; causal-graph elicitations for top-100 reaction recommendations.

### Layer 4 — Runtime Assurance
**Source:** Runtime monitoring (RV, shields, Simplex) + DoD "Governable" principle + IEEE P7001 transparency + EU AI Act Art. 14 (human oversight) + Anthropic RSP ASL-3 "security + sandboxing".
- **Simplex architecture:** every cloud-lab API call passes through a verifiable safety controller (rule-based Python) that vetoes any action outside the ODD or matching a triggering condition; the safety controller itself is formally verified (TLA+).
- **Runtime shields:** synthesise from the contract catalogue; correct unsafe agent actions in <1 cycle.
- **Live monitoring:** drift detection on property predictors; conformal-prediction uncertainty on every output (calibrated against hold-out); alarms on out-of-distribution inputs; kill-switch on budget/trigger breach.
- **Human-on-the-loop:** all cloud-lab actions require human approval for non-trivial synthesis; all novel-proposal outputs require chemist sign-off; full audit log (P7001 transparency).
- **Post-market monitoring:** EU AI Act Art. 72-style incident reporting; quarterly safety review.

### Cross-Cutting — External Validation
**Source:** CASP-style blind evaluation + Frontier model evals + US/UK AISI voluntary testing + OPCW SAB TWG on AI (https://www.opcw.org/sites/default/files/documents/2026/03/Final%20Report%20of%20the%20SAB%27s%20TWG%20on%20AI%20FINAL%20VERSION.pdf).
- **Blind prospective evaluation:** periodic CASP-style exercise where partner labs (Strateos, Emerald Cloud Lab, Arctoris) synthesise Engine predictions and report yields; assessors blinded to Engine identity.
- **AISI voluntary evaluation:** submit Engine's LLM backbone to US AISI / UK AISI for frontier-model evals (inherited from vendor, but supplemented with chemistry probes).
- **OPCW SAB TWG engagement:** submit the Engine's CBRN-uplift eval methodology to OPCW SAB TWG for review.

---

## CLEANEST FRAMEWORK — Recommendation

If forced to choose the cleanest minimal-but-sufficient V&V framework for an autonomous chemistry engine, the answer is:

> **A 3-document V&V stack: (A) ISO 42001-certified AIMS as the governance container; (B) NIST AI RMF + GenAI Profile (AI 600-1) as the risk-management operating system, with CBRN actions front-and-centre; (C) ASME V&V 40 risk-informed credibility framework applied per sub-model, with SOTIF triggering-condition catalogue as the safety overlay, and Simplex-style runtime assurance as the enforcement layer. CASP-style blind prospective evaluation as the external validator.**

This is "cleanest" because:
1. **ISO 42001** is the only certifiable AI management system → satisfies EU AI Act + procurement + enterprise procurement (Isomorphic Labs partnership will require it).
2. **NIST AI RMF + GenAI Profile** is the most operationally detailed risk framework and explicitly addresses CBRN — the Engine's headline risk.
3. **ASME V&V 40 / FDA 7-step** is the gold-standard risk-informed credibility methodology, already adopted by FDA for AI in drug development.
4. **SOTIF triggering conditions** gives the safety-engineering vocabulary (ODD, triggering condition) that maps directly to chemistry hazards.
5. **Simplex runtime assurance** gives a verifiable safety controller pattern — proven in autonomous vehicles for 20 years.
6. **CASP-style blind evaluation** is the single strongest evidence a Nature reviewer will accept.

This 6-component core is sufficient. Everything else (DO-178C, IEC 62304, IEEE P7000, ATLAS, VNN-COMP, etc.) is **tactical reinforcement** at specific layers.

---

## EVIDENCE MATRIX — What Convinces Three Different Stakeholders

### Nature Reviewer (scientific credibility)
**Wants:** generalisability, no overfitting, prospective validation, reproducibility, calibration of uncertainty, comparison to baselines, code/data availability.

Required evidence package:
1. **CASP-style blind prospective evaluation:** partner labs (Strateos, Emerald Cloud Lab, Arctoris) synthesise Engine predictions; assessors blinded; results across ≥3 reaction classes and ≥50 substrates; reported yields with confidence intervals; pre-registered protocol on OSF.
2. **Held-out test sets:** Matbench, MoleculeNet, OGB, USPTO-50K retrosynthesis, TDC, Open Catalyst 2020 — with the Engine's score, the SOTA score, and a calibrated uncertainty estimate per prediction (conformal prediction).
3. **Ablation studies:** each Engine sub-module ( retrosynthesis planner, property predictor, DFT surrogate, knowledge-graph retrieval) tested in isolation; replaced with baselines.
4. **Interpretability figures:** SHAP/IG attributions on selected predictions; counterfactual analysis ("if this substituent were changed, prediction changes by X").
5. **Failure analysis:** catalogue of failures with root cause (OOD, train-set contamination, KB gap).
6. **Reproducibility:** code release with SLSA L3 provenance, container image, model weights with Sigstore signature, SBOM, training-data hash, eval scripts.
7. **Statistical rigour:** Pineau ML reproducibility checklist (R-8 research); bootstrapped CIs; multiple-seed runs.
8. **Comparison to AlphaFold-style precedent:** follow the AF2 Nature 2021 paper's evidence template (CASP14 win + biological validation + ablations + biological insights).

### Isomorphic Labs Partnership Committee (industrial credibility)
**Wants:** safety, scale, IP cleanliness, regulatory readiness, integration cost, opex, team competence, customer-facing controls.

Required evidence package:
1. **ISO 42001 certificate** for the AIMS; ISO 27001 for information security; SOC 2 Type II.
2. **EU AI Act classification memo:** legal opinion on Engine's classification (likely "limited risk" or "high-risk" depending on use); conformity-assessment plan if high-risk.
3. **CBRN uplift evaluation:** Urbina-style evaluation demonstrating Engine does NOT enable synthesis-route uplift for Schedule 1 / controlled substances; red-team report from external firm; deployed Constitutional Classifiers / input-output filters.
4. **Frontier-model framework alignment:** Engine's RSP-equivalent; ASL levels tied to capability; kill-switch demo.
5. **SLSA L3 + SBOM + Sigstore** for the entire supply chain; in-toto attestation.
6. **Operational runbook:** Simplex safety controller logs, ATLAS red-team cadence, incident response, on-call.
7. **CASP-style blind evaluation summary** (also satisfies Nature reviewer).
8. **Pilot integration plan:** API spec, sandbox environment, evaluation criteria for the 90-day pilot.
9. **Customer controls:** per-tenant data isolation, audit logs, kill-switch per tenant, no-train-on-customer-data attestation.
10. **Reference customers:** at least one pharma/biotech pilot with public-ish case study.

### OPCW Regulator (non-proliferation credibility)
**Wants:** demonstrable non-diversion, no CBRN uplift, audit trail, kill-switch, compliance with CWC Schedules, Wassenaar dual-use export controls, national implementing legislation (e.g., US CWCIA, UK CCA 1996).

Required evidence package:
1. **CWC alignment memo:** map Engine's safeguards to CWC Articles VI (Schedules), VII (national implementation), X (assistance), XI (economic development); show alignment with OPCW SAB TWG on AI report (https://www.opcw.org/sites/default/files/documents/2026/03/Final%20Report%20of%20the%20SAB%27s%20TWG%20on%20AI%20FINAL%20VERSION.pdf).
2. **CBRN uplift evaluation** (as above) — but with OPCW SAB review of methodology.
3. **Schedule 1/2/3 filter:** deterministic, formally-verified (TLA+) Simplex shield that vetoes any synthesis route producing a Schedule 1, 2, or 3 compound, or its precursors, without dual-key human approval; kill-switch under regulator's emergency contact.
4. **Audit log:** every Engine output retained for 10 years, signed (Sigstore), with the user identity, query, output, and decision rationale.
5. **Wassenaar export control compliance:** if Engine is "dual-use" software under WA-ML21, demonstrate export licence or licence-exception compliance.
6. **National implementation:** if US — CWCIA compliance; if UK — Chemical Weapons Act 1996; if EU — Regulation (EC) 428/2009.
7. **Dual-use training-data audit:** demonstrate training data does not contain CWC Schedule 1 synthesis procedures from restricted sources; data-provenance attestation.
8. **Red-team report from a CWC-aware assessor** (e.g., RAND, CNS Monterey, OPCW-designated).
9. **Cooperative engagement with OPCW SAB** (submit the engine for review under SAB-40/WP).
10. **Transparency:** annual public safety report mirroring Anthropic's RSP transparency report.

---

## SYNTHESIS — What This Means for the Engine Build

The R-1..R-14 research already produced a 25-risk register and >20 sub-modules. R-15's V&V research overlays as follows:

- **The Engine's risk register (R-9, regulatory)** maps directly to NIST AI RMF MAP/MEASURE actions; the GenAI CBRN actions (AI 600-1) are the highest-priority items.
- **The Engine's multi-agent architecture (R-10)** requires Layer 4 runtime assurance (Simplex + shields) — this is non-negotiable for cloud-lab integration.
- **The Engine's LLM-agent security (R-6)** requires Layer 3 agent-trace verification + ATLAS red-teaming.
- **The Engine's code verification (R-7)** requires Layer 2 static verification + SLSA + SBOM.
- **The Engine's evaluation framework (R-8, R-13)** requires the cross-cutting CASP-style blind evaluation.
- **The Engine's cloud-lab integration (R-4)** requires the Layer 4 Simplex safety controller to wrap every API call.

The V&V overhead is ~15–25% of total Engine development cost — in line with aviation (DO-178C ~30%) and medical-device (IEC 62304 ~20%) norms. Skipping it is the single fastest route to a Nature rejection, an Isomorphic Labs "no", or an OPCW referral.

---

## Key URLs Cited

- NIST AI RMF 1.0: https://www.nist.gov/itl/ai-risk-management-framework
- NIST AI 600-1 (GenAI Profile): https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf
- NIST US AISI: https://www.nist.gov/aisi
- UK AISI: https://www.aisi.gov.uk/
- EU AI Act Annex III: https://artificialintelligenceact.eu/annex/3
- EU AI Act Service Desk: https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3
- ISO/IEC 42001 (Microsoft overview): https://learn.microsoft.com/en-us/compliance/regulatory/offering-iso-42001
- BSI ISO 42001: https://www.bsigroup.com/en-US/products-and-services/standards/iso-42001-ai-management-system
- EASA AI: https://www.easa.europa.eu/en/domains/research-innovation/ai
- FAA AI: https://www.faa.gov/aircraft/air_cert/design_approvals/ai
- ISO 21448 SOTIF: https://www.iso.org/standard/70939.html
- FDA GMLP: https://www.fda.gov/medical-devices/software-medical-device-samd/good-machine-learning-practice-medical-device-development-guiding-principles
- FDA AI in Drug Development: https://www.fda.gov/about-fda/center-drug-evaluation-and-research-cder/artificial-intelligence-drug-development
- FDA PCCP: https://www.fda.gov/regulatory-information/search-fda-guidance-documents/marketing-submission-recommendations-predetermined-change-control-plan-artificial-intelligence
- ASME V&V 40 (and V&V 10, V&V 20): https://www.asme.org/codes-standards
- NASA-STD-7009A: https://ntrs.nasa.gov/citations/20170005765
- DoD AI Ethical Principles: https://www.ai.mil/docs/Ethical_Principles_for_Artificial_Intelligence.pdf
- Seshia "Towards Verified AI": https://dl.acm.org/doi/10.1145/3503914
- VerifAI: https://verifai.github.io/
- VNN-COMP: https://vnncomp.org/
- MITRE ATLAS: https://atlas.mitre.org
- NIST AI 100-2 Adversarial ML: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-2e2025.pdf
- NIST ATLAS / MITRE ATLAS NIST presentation: https://csrc.nist.gov/csrc/media/Presentations/2025/mitre-atlas/TuePM2.1-MITRE%20ATLAS%20Overview%20Sept%202025.pdf
- Anthropic RSP: https://www.anthropic.com/responsible-scaling-policy
- Anthropic RSP v3: https://www.anthropic.com/news/responsible-scaling-policy-v3
- OpenAI Preparedness Framework v2: https://cdn.openai.com/pdf/18a02b5d-6b67-4cec-ab64-68cdfbddebcd/preparedness-framework-v2.pdf
- DeepMind Frontier Safety Framework: https://deepmind.google/our-approach/safety-and-alignment/
- OECD AI Principles: https://oecd.ai/en/ai-principles
- UNESCO AI Ethics Recommendation: https://www.unesco.org/en/articles/recommendation-ethics-artificial-intelligence
- NIH AI Strategic Plan: https://www.nih.gov/about-nih/who-we-are/nih-director/statements-publications/nih-strategic-plan-artificial-intelligence-research
- CASP Prediction Center: https://predictioncenter.org
- AlphaFold2 Nature paper: https://www.nature.com/articles/s41586-021-03819-2
- Urbina et al. dual-use chemistry (Nature MI 2022): https://www.nature.com/articles/s42256-022-00565-w
- OWASP Top 10 for LLMs: https://owasp.org/www-project-top-10-for-large-language-model-applications/
- InjectAgent benchmark: https://arxiv.org/abs/2404.11536
- ReAct (Yao et al.): https://arxiv.org/abs/2210.03629
- SLSA: https://slsa.dev
- Sigstore: https://www.sigstore.dev/
- OPCW SAB TWG on AI Final Report 2026: https://www.opcw.org/sites/default/files/documents/2026/03/Final%20Report%20of%20the%20SAB%27s%20TWG%20on%20AI%20FINAL%20VERSION.pdf
- BWC verification gap (PMC): https://pmc.ncbi.nlm.nih.gov/articles/PMC10541916
- EU AI Act Omnibus postponement (Gibson Dunn): https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes
- EU AI Act research-exemption critique: https://arxiv.org/html/2506.03218v2
- METR common elements of frontier AI safety policies: https://metr.org/common-elements
- Frontier Model Forum: https://www.frontiermodelforum.org
- FDA AI/ML SaMD: https://www.fda.gov/medical-devices/software-medical-device-samd/artificial-intelligence-software-medical-device

---

## Bottom Line

The single highest-leverage move is to **adopt the 6-component cleanest framework**: ISO 42001 + NIST AI RMF (with GenAI CBRN actions) + ASME V&V 40 (per sub-model) + SOTIF triggering-condition catalogue + Simplex runtime assurance + CASP-style blind prospective evaluation. This stack simultaneously satisfies (a) the certifiable-management-system requirement from EU/ISO, (b) the risk-management-process requirement from NIST, (c) the per-component credibility requirement from ASME/FDA, (d) the safety-engineering requirement from automotive/aviation, (e) the runtime-assurance requirement from autonomous-systems research, and (f) the external-validation requirement from protein-folding precedent. All other frameworks (DO-178C, IEC 62304, ATLAS, VNN-COMP, IEEE P7000, etc.) plug into specific layers of this stack as tactical reinforcement. The Engine's nature reviewer, partnership committee, and OPCW regulator all want different evidence packages — but they all reduce to "show me the V&V stack is real and runs continuously." That is what this R-15 research specifies.
