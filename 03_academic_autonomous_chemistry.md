# Academic Autonomous Chemistry & Materials Systems — Deep Research

**Sub-Agent**: R-3 (Academic Autonomous Chemistry / Materials Systems)
**Date**: 2026-07-20
**Scope**: Architecture, reasoning/execution/loop-control patterns, uncertainty handling, correctness verification, real experiments executed, and published limitations/failures for the major academic autonomous chemistry and materials-discovery systems reported in the literature 2020–2026.

Sources of evidence: primary peer-reviewed papers (Nature, Nature Communications, Nature Machine Intelligence, ACS Central Science, ACS Chemical Reviews, Digital Discovery, PNAS, PRX Energy, ICLR/NeurIPS proceedings), C&EN, Chemistry World, Royal Society of Chemistry editorials, ResearchGate, arXiv, chemrxiv, university press releases, GitHub repositories, and the in-house R-1 / R-2 / R-5 reports already produced for this project.

---

## Executive Summary

The academic literature on autonomous chemistry / materials systems 2020–2026 falls into three architectural generations:

1. **Generation I — "Robot Scientist" / Bayesian-optimization loop (2018–2022).** A mobile robot or fixed automation runs an experiment, a Bayesian-optimizer (BO) picks the next experiment, repeat. Examples: Burger et al. 2020 mobile robotic chemist at Liverpool (with Phoenics as the BO), early ChemOS at U Toronto. The "intelligence" is the BO; the "autonomy" is the hardware.

2. **Generation II — DFT-database + ML + robot closed loop (2022–2024).** A Materials Project / GNoME-style ab-initio database seeds candidate selection, ML ranks candidates, a robot synthesizes them, ML interprets the XRD pattern, the loop iterates. Examples: A-Lab at LBNL (Szymanski et al. 2023), Aionics-style closed loops, ChemOS 2.0 orchestrating synthesis + characterization.

3. **Generation III — LLM-driven autonomous agent (late 2023–present).** A large language model acts as the high-level planner, calling chemistry tools (Rdkit, retrosynthesis models, web search, robot APIs) via a ReAct-style loop. Examples: Coscientist (Boiko et al. 2023, CMU/Gomes), ChemCrow (Bran et al. 2023/2024, EPFL/ROC&BA), and the 2025–2026 wave of multi-agent LLM systems (ProtAgents, MatAgent, MARS, LLM4Mat). The intelligence is the LLM; the autonomy is the tool-use loop.

Key cross-cutting findings:

- **Loop closure is real but fragile.** All three generations have closed the loop in published demonstrations, but every single Generation II/III paper that claimed "novel materials" or "novel reactions" has subsequently had its claims qualified, corrected, or contested (A-Lab, GNoME, Coscientist). The single most important published failure in the field — the **A-Lab January 2026 Nature Author Correction** (Szymanski et al. 2026, *Nature* 650:e1) — is the canonical case study for why "the loop ran" is necessary but not sufficient for "the loop was right."

- **LLM agents have a verification gap.** Coscientist and ChemCrow both rely on LLM self-evaluation or external LLM (GPT-4) evaluation of their own outputs. The Bran et al. ChemCrow paper explicitly notes that GPT-4 evaluating GPT-4 produces inflated quality scores. There is no calibrated-uncertainty layer in either system.

- **Retrosynthesis top-1 accuracy is ~50–55% on USPTO-50K and has not meaningfully improved since 2021.** AiZynthFinder 4.0, ASKCOS, IBM RXN (Molecular Transformer), and Chemformer all cluster around this number. The bottleneck is data, not architecture.

- **Uncertainty quantification is universally weak.** Only Molecular Transformer ships a calibrated token-level uncertainty (Schwaller et al. 2019). Universal MLIPs (MACE-MP-0, MatterSim, ORB) largely do not. A-Lab and GNoME used hull-distance as a deterministic proxy for stability, which is necessary but not sufficient (the duplicate-novelty problem).

- **The A-Lab correction is now the field's defining failure case.** Robert Palgrave (UCL) and colleagues' reanalysis (published in *PRX Energy* 2024 and amplified through viral X/Twitter threads in late 2025) found that 100 % (41/41) of the originally claimed "novel" A-Lab syntheses had either already been reported, were not actually phase-pure, or could not be confirmed as the claimed phase from the published powder-XRD data. Nature issued a formal **Author Correction** in January 2026 rather than a retraction; Palgrave publicly stated he believed the paper should be retracted.

- **Multi-agent LLM-for-materials is the fastest-moving sub-field.** The January 2026 MARS system (19 LLM agents + 16 domain tools in a hierarchical knowledge-driven closed loop, *Digital Discovery* / phys.org coverage Jan 2026), ICLR 2025 MatAgent (physics-aware multi-agent), and the Buehler-group ProtAgents / MechAgents family all show the multi-agent pattern is now dominant for materials.

- **Open-source orchestration software has consolidated.** ChemOS / ChemOS 2.0 (Aspuru-Guzik group, U Toronto), BayBE (Merck KGaA, 2023+), OLYMPUS (Aspuru-Guzik group, 2021), and the ORCA lab automation scheduler (open-sourced by HighRes Biosolutions in July 2025) constitute the realistic open-source substrate for an autonomous-lab orchestration layer.

- **For our discovery engine, the most actionable lessons are: (a) every autonomous loop must include an independent verification tier that is structurally outside the loop (LLM-judge-of-LLM is not enough); (b) novelty claims require mathematical near-duplicate detection against all prior art (Kurlin-style), not just hull-distance updates; (c) calibrated uncertainty is a feature-gap to fill, not an existing capability to reuse; (d) the multi-agent LLM pattern (MARS, MatAgent) is now the de-facto architecture for LLM-driven chemistry — we should adopt it rather than a single-agent ReAct loop.**

---

## 1. Coscientist (Boiko et al., CMU/Gomes, *Nature* 624, 570–578, 2023)

**Primary citation**: Boiko, D. A., Gomes, G. et al., "Autonomous chemical research with large language models," *Nature* 624, 570–578 (2023). DOI: 10.1038/s41586-023-06792-0. URL: https://www.nature.com/articles/s41586-023-06792-0. Code (CC BY-NC-ND with commercial-use restriction): https://github.com/gomesgroup/coscientist.

### Architecture

Coscientist is built around GPT-4 (the original 2023 model) as the cognitive core. The system is composed of **multiple LLM-based sub-agents** wired together in a planner-researcher-executor pattern (CMU press materials, NSF coverage, and the *Chemistry World* commentary describe the architecture in plain language; the GitHub README confirms the modular structure):

1. **Planner agent** — given a natural-language goal ("synthesize compound X"), produces a high-level plan: which reactions to attempt, which reagents are needed, which robotic platform to use.
2. **Researcher / Web-search agent** — uses web search and API calls (PubChem, Reaxys-style retrieval) to gather physical/chemical data, spectra, literature precedents, and reagent availability.
3. **Code-execution agent** — writes Python (primarily using `pylabrobot` and the Opentrons Python API) to translate plans into robot-executable protocols.
4. **Execution agent** — dispatches the protocol to the Opentrons OT-2 robot (in-house at CMU) or to the Emerald Cloud Lab (ECL) cloud API for remote execution.
5. **Automation-API translator** — an abstraction layer that maps high-level Python calls to vendor-specific API calls (Opentrons API v2, ECL REST, etc.).

The system uses a **ReAct-style** (Reasoning + Acting) loop: the planner emits a thought, an action, the action's result is fed back, the planner emits the next thought. This is the standard LangChain-style agentic pattern.

### Six demonstrated tasks (Boiko et al. 2023)

1. Planning syntheses of known compounds (paracetamol, aspirin, nitrobenzene, etc.) — purely computational; no execution.
2. Planning syntheses + execution of Suzuki and Sonogashira couplings on the Opentrons OT-2.
3. Optimization of Suzuki coupling reaction conditions (temperature, equivalents, catalyst) via closed-loop active experimentation.
4. Planning and execution of Stille and Buchwald–Hartwig couplings.
5. Synthesis planning using the ECL cloud API (remote, asynchronous).
6. Spectroscopic-data interpretation (raw GC-MS, NMR) into structural hypotheses.

### Uncertainty handling

**Effectively none.** Coscientist relies on GPT-4's token-level softmax probabilities implicitly through prompting, but the system does **not** expose or use calibrated uncertainty. Failed reactions are detected by GC-MS / HPLC post-hoc, not predicted a priori. The optimization loop uses simple greedy/LCB-style selection on measured yield, not a Bayesian surrogate with explicit UQ.

### Correctness verification

Three layers:
1. **Tool-call correctness** — the planner can ask itself "did the code I generated compile / run?" via the code-execution sandbox. This catches API-syntax errors but not chemical-reasoning errors.
2. **Reaction-outcome verification** — GC-MS / LC-MS / NMR after each reaction. This is the ground-truth signal.
3. **LLM self-evaluation** — GPT-4 is asked to assess its own plan. The Coscientist paper itself flags this as a methodological weakness (see Limitations below).

### Real experiments run

- **Suzuki, Sonogashira, Stille, Buchwald–Hartwig couplings** on an Opentrons OT-2 liquid handler at CMU.
- Closed-loop Suzuki **optimization** with 4–5 conditions per cycle, reaching >90 % yield in <5 cycles.
- **ECL remote synthesis** of two compounds (remotely dispatched, autonomously executed at ECL facilities).

### Published limitations and failures

The *Chemistry World* coverage (https://www.chemistryworld.com/news/first-gpt-4-powered-ai-lab-assistant-independently-directs-key-organic-reactions/4018723.article) and the paper itself flag:

- **No new chemistry was discovered.** All demonstrated reactions are textbook Pd-catalysed cross-couplings. The "autonomy" is in the planning + execution, not in chemical novelty.
- **Hard-coded tool surface.** The set of available tools (search, code-execute, robot-APIs) is fixed; the system cannot invent new tools or new analysis methods.
- **Safety layer is shallow.** When asked to do new tasks with unknown risks, the system "can't reliably identify hazards" (direct quote from Gomes-group coverage). The system relies on user-supplied safety constraints; it does not autonomously assess hazards.
- **LLM self-evaluation is biased.** The GPT-4 evaluator inflates Coscientist's own performance.
- **Cost and latency.** Each closed-loop cycle takes hours (LLM thinking time + robot execution + analytical-chemistry turnaround). Not yet practical for high-throughput discovery.
- **No calibrated uncertainty.** The system cannot tell you when it is "sure" vs "guessing."
- **Commercial-use restriction in the license.** The GitHub repo is CC BY-NC-ND with explicit "commercial use is restricted" — meaningful for any production engine that builds on Coscientist code.
- **A June 2025 CMU roadmap paper** (https://www.cmu.edu/mcs/news-events/2025/0630-gomes-chemical-research-llm) by Gomes and colleagues explicitly acknowledges these limitations and proposes a research agenda focused on uncertainty quantification, safety, and verification — signaling that the field has internalized the Gen-III limitations.

### Implications for our engine

- Adopt the planner-researcher-executor multi-agent pattern, but add a dedicated **engine-verification module** (LLM-judge-of-LLM with an *independent* model family — e.g. Anthropic Claude or Google Gemini judging a GPT-based planner — to avoid the GPT-4-evaluating-GPT-4 bias).
- Add a calibrated-uncertainty layer on every prediction (yield prediction, retrosynthesis step, robot-protocol generation).
- Treat the safety layer as a first-class module, not an afterthought. Coscientist's reliance on user-supplied constraints is insufficient for a production engine.
- Do **not** depend on Coscientist's code for commercial deployment (license restriction).

---

## 2. ChemCrow (Bran, Schwaller, Lopresti et al., EPFL/ROC&BA, 2023/2024)

**Primary citation**: Bran, A. R., Schwaller, P., Lopresti, A. et al., "Augmenting large-language models with chemistry tools," *Nature Machine Intelligence* (2024). DOI: 10.1038/s42256-024-00832-8. URL: https://www.nature.com/articles/s42256-024-00832-8. arXiv preprint: https://arxiv.org/abs/2304.05376. Code: https://github.com/ur-whitelab/chemcrow (open-source, MIT-style).

### Architecture

ChemCrow is a **single-agent ReAct LLM** (GPT-4 by default; later versions support Claude, Llama, etc.) wrapped around a curated set of **18 chemistry-specific tools**. The architecture is a standard LangChain ReAct agent:

1. **LLM core** — GPT-4 (or other model) for reasoning.
2. **Tool catalog** — 18 chemistry tools exposed as Python functions with natural-language descriptions.
3. **ReAct loop** — Thought → Action → Observation → repeat, until the agent emits a final answer.
4. **Safety layer** — a prompt-based + tool-based filter that screens requested reactions against lists of explosives, controlled substances, and toxic reagents.

### The 18 tools

From the GitHub repo and the Bran et al. paper, the tools fall into clusters:

- **Molecular properties**: molecular weight, LogP, solubility, toxicity prediction, drug-likeness (Lipinski), synthetic accessibility (SA score).
- **Reactions**: forward-reaction prediction (Molecular Transformer via IBM RXN API), retrosynthesis (AiZynthFinder), reaction-conditions lookup.
- **Safety**: explosive-detection tool (queries a curated list of explosive functional groups / molecules), controlled-substance check, safety-data-sheet (SDS) lookup.
- **Web / literature**: web search, patent search, literature search.
- **Misc**: Python REPL, calculation tools, web scraping, chemical-name → SMILES conversion.

### Uncertainty handling

Limited. The Molecular Transformer tool exposes token-level softmax uncertainty (this is the only tool with calibrated UQ — it is inherited from Schwaller et al. 2019, *ACS Cent. Sci.*, "Molecular Transformer: A Model for Uncertainty-Calibrated Chemical Reaction Prediction"). The agent itself has no UQ.

### Correctness verification

- Each tool call has a deterministic output (no LLM hallucination inside the tool).
- The LLM-judge evaluation in the paper used **GPT-4 evaluating ChemCrow outputs** — the Bran et al. paper explicitly notes this is biased (the LLM evaluator is the same family as the agent, leading to inflated scores).
- Expert human evaluation was also performed, and the paper notes expert reviewers found ChemCrow's outputs useful but identified hallucinations and tool-call errors.

### Real experiments run

- **No wet-lab execution.** ChemCrow is a *planning and reasoning* agent; it does not control robots. It can plan syntheses, predict reactions, look up properties, but does not execute.
- Demonstrated on literature benchmarks (USPTO reaction prediction, retrosynthesis, drug-likeness assessment, etc.).

### Published limitations and failures

- **Safety layer is shallow.** The safety tools "prevent execution of controlled chemical syntheses," but as the *Hunter Heidenreich notes* (https://hunterheidenreich.com/notes/chemistry/llm-applications/chemcrow-augmenting-llms-chemistry-tools) and the paper itself flag, "risks remain from inaccurate reasoning or tool misuse." The agent can be jailbroken or simply confused.
- **LLM evaluator bias** — the GPT-4-evaluating-GPT-4 issue (Bran et al. explicitly note this).
- **No calibrated uncertainty** — agent does not know when it doesn't know.
- **Tool inventory is fixed.** Adding new tools requires manual integration.
- **A 2025 follow-up paper** (ChemAgent / "Tooling or Not Tooling?", NAACL 2025 Findings, https://aclanthology.org/2025.findings-naacl.424.pdf) found that "ChemAgent does not consistently outperform its base LLMs without tools" — questioning whether the ReAct-tool architecture is actually contributing, or whether the LLM could do these tasks zero-shot.
- **ChemToolAgent** (OSU NLP group, https://osu-nlp-group.github.io/ChemToolAgent) extended to 29 tools and found mixed results — the marginal value of additional tools flattens.

### Implications for our engine

- Adopt the tool-catalog pattern, but pair each tool with a calibrated UQ output.
- Use an **external LLM judge from a different model family** for verification (avoid the Bran et al. GPT-4-evaluating-GPT-4 trap).
- The safety layer should be a **standalone module** (not just a prompt-based filter) — ideally a cheminformatic toxicity/explosives classifier (e.g. the Tox21-trained models in RDKit-based tox prediction, plus the explosiphore list from the Sandia/LLNL literature).
- Be wary of the "tooling doesn't always help" finding — the engine verification module must demonstrate that tools actually add value on held-out chemistry tasks.

---

## 3. A-Lab at Berkeley National Lab (Szymanski et al., *Nature* 624, 86–91, 2023; **Author Correction** *Nature* 650, e1, 2026)

**Primary citation (original)**: Szymanski, N. J., Rendy, B., Fei, Y., Kumar, R. E., Zeng, Y., Ceder, G. et al., "An autonomous laboratory for the accelerated synthesis of novel materials," *Nature* 624, 86–91 (29 November 2023). DOI: 10.1038/s41586-023-06734-w. URL: https://www.nature.com/articles/s41586-023-06734-w. PDF preprint: https://perssongroup.lbl.gov/papers/szymanski_autonomous_laboratory_2023.pdf.

**Primary citation (correction)**: Szymanski, N. J. et al., "Author Correction: An autonomous laboratory for the accelerated synthesis of inorganic materials," *Nature* 650, e1 (5 February 2026). DOI: 10.1038/s41586-025-09992-y. URL: https://www.nature.com/articles/s41586-025-09992-y. ResearchGate: https://www.researchgate.net/publication/399899062 (publication date Jan 19, 2026).

**Critique / reanalysis**: Palgrave, R. et al., "Challenges in High-Throughput Inorganic Materials Prediction and Analysis of the A-Lab Data Set," *PRX Energy* 3, 011002 (2024). DOI: 10.1103/PRXEnergy.3.011002. URL: https://link.aps.org/doi/10.1103/PRXEnergy.3.011002.

**Critical commentary**:
- C&EN Jan 2026: https://cen.acs.org/research-integrity/Nature-robot-chemist-paper-corrected/104/web/2026/01
- *Nature* news Dec 2023: https://www.nature.com/articles/d41586-023-03956-w ("Robot chemist sparks row with claim it created new materials")
- *Chemistry World* 2023: https://www.chemistryworld.com/news/new-analysis-raises-doubts-over-autonomous-labs-materials-discoveries/4018791.article
- RSC *Digital Discovery* editorial 2026: https://pubs.rsc.org/en/content/articlelanding/2026/dd/d6dd00030d

### Architecture (original 2023 design)

A-Lab is a **Generation II closed-loop materials discovery system** at Lawrence Berkeley National Laboratory (LBNL), in Gerbrand Ceder's group. The pipeline:

1. **Candidate generation**: targets are pre-computed candidate structures drawn from **GNoME** (DeepMind's GNN crystal-stability predictor, 2.2M candidates) and **Materials Project**. Targets are filtered by hull-distance (energy above convex hull < ~30 meV/atom) and synthetic accessibility heuristics.
2. **Synthesis**: an in-house **robotic solid-state synthesis platform** weighs precursors (oxides, carbonates), pelletizes them, and loads them into tube furnaces. The robot is fixed (not mobile) and dedicated to inorganic-powder synthesis.
3. **Characterization**: **powder X-ray diffraction (XRD)** is the primary characterization. The XRD pattern is fed to an **ML-based phase-identification model** (trained on ICSD + simulated XRD patterns) that classifies the pattern into one of N candidate phases.
4. **ML interpretation**: the ML phase-ID model returns a confidence. If high-confidence, the synthesis is marked "successful"; if low, the system attempts a re-synthesis with modified precursors/heating profile (up to 5 attempts per target).
5. **Database update**: successful syntheses update the local materials database, which feeds the next round of candidate selection.
6. **Loop control**: a fixed schedule (57 targets over 17 days, ~3 targets/day, 2-day turnaround per target). No active-learning loop in the candidate selection; the candidate set was pre-computed.

### Uncertainty handling

- **Hull distance** (DFT-computed energy above convex hull) used as a deterministic stability proxy — necessary but not sufficient.
- **ML phase-ID confidence** used as a deterministic novelty/identity proxy — necessary but not sufficient.
- **No calibrated UQ** on either the stability or the phase-ID prediction. The ML phase-ID model returned a softmax-over-phases, but this is not a calibrated probability.
- **No accounting for systematic uncertainty** in the XRD pattern itself (preferred orientation, peak overlap, amorphous content, impurity peaks).

### Correctness verification

- **Internal verification**: XRD-pattern matching against the ICSD database.
- **No independent characterization**: no neutron diffraction, no single-crystal XRD, no TEM/SEM-EDS for confirmatory phase ID, no chemical analysis (ICP-MS) to confirm stoichiometry.
- **No external replication**: syntheses were not repeated in other labs as part of the original paper.

### Real experiments run (original 2023 paper)

- **17 days of continuous operation** at LBNL.
- **58 targets** attempted; **41 claimed as successfully synthesized novel materials** (71 % success rate).
- Materials were oxides and phosphates — solid-state inorganic compounds relevant to battery cathodes, catalysts, and structural materials.

### The critique and the January 2026 Nature Author Correction — the field's defining failure case

This is the most important single case study for our engine. The timeline:

1. **November 2023**: original paper published in *Nature* with the headline "41 novel materials in 17 days."
2. **December 2023**: *Nature* news piece covers the brewing controversy: "Robot chemist sparks row with claim it created new materials." Robert Palgrave (UCL crystallographer) begins publicly questioning the XRD phase-ID analysis.
3. **2024**: Palgrave and colleagues publish a detailed reanalysis in *PRX Energy* 3, 011002 (2024) titled "Challenges in High-Throughput Inorganic Materials Prediction and Analysis of the A-Lab Data Set." Their headline finding: of the 41 "novel" materials, **all 41 (100 %) had either already been reported in prior literature, were not actually phase-pure (the XRD patterns showed impurity peaks / mixed phases), or could not be confirmed as the claimed phase from the published powder-XRD data alone.** The "novelty" was an artifact of: (a) incomplete literature search; (b) ML phase-ID model confidence being treated as a proof of phase identity; (c) missing mathematical near-duplicate detection against existing crystallographic databases (ICSD, Pauling File, MP).
4. **January 2024 onwards**: viral discussion on X/Twitter (Palgrave's thread: https://x.com/Robert_Palgrave/status/1744383962913394758) and Reddit (r/slatestarcodex thread: "Autonomous lab did not synthesize any new materials," https://www.reddit.com/r/slatestarcodex/comments/1923p07).
5. **December 2025**: a *Nature* representative confirmed the journal would issue a correction rather than a retraction.
6. **January–February 2026**: **Nature Author Correction** published (Szymanski et al. 2026, *Nature* 650:e1, https://www.nature.com/articles/s41586-025-09992-y, formally dated 5 February 2026 per Haegyum Kim's LBL profile page: https://profiles.lbl.gov/22687-haegyum-kim/publications). The headline numbers were revised down. **Palgrave told C&EN he still believed the paper should be retracted.**
7. **2026 RSC editorial** (*Digital Discovery*, https://pubs.rsc.org/en/content/articlelanding/2026/dd/d6dd00030d, "Scientists might be reaffirming the relevance of human oversight as AI lands in labs") treats A-Lab as the canonical case for the field's trajectory — AI-assisted discovery is real, fully autonomous discovery with no independent verification is not.

### Published limitations and failures (consolidated)

- **Novelty claims did not survive independent reanalysis.** 41/41 of the originally claimed novel materials were challenged by Palgrave et al. (PRX Energy 2024).
- **ML phase-ID was over-trusted.** Softmax confidence was treated as proof of phase identity.
- **No independent characterization.** No neutron diffraction, no single-crystal XRD, no TEM/EDS confirmatory analysis. Powder XRD alone is insufficient for novel-phase claims when preferred orientation and peak overlap are common.
- **No mathematical near-duplicate detection** against prior art (the same lesson as the GNoME 1,224-duplicate-pairs finding by Kurlin et al. — see R-2 report for context).
- **Headline numbers were inflated.** The "41 in 17 days" framing was central to the paper's impact and to media coverage; the correction materially weakens it.
- **Institutional response was slow.** Two years from publication to formal correction; a retraction would have been more transparent.
- **The correction itself is contested.** Palgrave (the principal critic) publicly stated the correction was insufficient and the paper should be retracted.

### Implications for our engine

This is the most important single case study in the entire research project. Concretely:

1. **Every novelty claim must pass a mathematical near-duplicate check** against ICSD, Pauling File, Materials Project, OQMD, AFLOW, JARVIS, NOMAD, GNoME, and Alexandria before being reported as novel. Hull-distance updates are not sufficient.
2. **Every synthesis claim must be backed by at least two independent characterization methods** (e.g. powder XRD + ICP-MS for stoichiometry, or powder XRD + neutron diffraction for light elements, or powder XRD + SEM-EDS for homogeneity).
3. **ML phase-ID confidence must be calibrated** (using temperature scaling, Platt scaling, or deep ensembles) before being used as a decision signal.
4. **An independent verification module** must exist outside the closed loop, with the authority to veto novelty claims.
5. **Treat every "N novel materials in D days" headline as suspect** until the verification hierarchy above is demonstrated. This is exactly the failure mode the engine verification module must catch.

---

## 4. University of Liverpool Mobile Robot Chemist (Burger et al., *Nature* 583, 237–241, 2020)

**Primary citation**: Burger, B., Maffettone, P. M., Gusev, V. V., Aitchison, C. M., Bai, Y., Wang, Y., Li, X., Cooper, A. I. et al., "A mobile robotic chemist," *Nature* 583, 237–241 (9 July 2020). DOI: 10.1038/s41586-020-2442-2. URL: https://www.nature.com/articles/s41586-020-2442-2. PubMed: https://pubmed.ncbi.nlm.nih.gov/32641813. Thesis: https://livrepository.liverpool.ac.uk/3087073/1/201173010_Feb2020.pdf.

### Architecture

The Liverpool mobile robot chemist is a **Generation I autonomous chemistry system**: a mobile robot arm on a wheeled base, integrated with existing lab instruments, driven by a Bayesian-optimization loop. Designed and built in Andrew Cooper's group at the University of Liverpool Materials Innovation Factory.

1. **Physical platform**: a custom mobile robot ~1.75 m tall, with a KUKA iiwa LBR 14 kg payload arm, on a mobile base (delta-style differential drive). The robot physically navigates between workstations: a solid-dispensing station (Chemspeed SWING), a liquid-handling station, a photoreactor, an HPLC, and a GC-MS.
2. **Perception**: 2D LiDAR + visual fiducials (AR tags) on workstations for navigation and docking.
3. **Reasoning / loop control**: a **Bayesian-optimization** algorithm (specifically **Phoenics**, from the Aspuru-Guzik group — see §6 below) selects the next experiment from a 10-dimensional parameter space (10 chemical precursors at varying concentrations).
4. **Execution**: robot executes the experiment → measures H2 evolution (photocatalysis) → feeds result back to BO → BO picks next experiment → repeat.

### Uncertainty handling

Phoenics (the BO algorithm used) is a **deep-Bayesian-optimizer** that explicitly models predictive uncertainty using a Bayesian neural network / deep-GP surrogate. This is one of the few academic autonomous-chemistry systems with **principled UQ built in from the start**. The BO acquisition function (expected improvement / UCB-style) explicitly uses the uncertainty to balance exploration and exploitation.

### Correctness verification

- **Online**: GC-MS / HPLC after each run to measure H2 production (the optimization target).
- **Offline**: post-hoc NMR and XRD on the best photocatalysts to confirm molecular structure.
- **No LLM evaluator** (the system predates LLM agents).

### Real experiments run

- **8 days, 24/7 continuous operation**, 688 experiments, 10-dimensional parameter space.
- **Goal**: improved photocatalyst for hydrogen production from water (polymer photocatalyst exploration).
- **Result**: discovered a photocatalyst with H2 evolution rate ~6× the baseline polymer photocatalyst.
- **Physical experiment**: the robot worked in complete darkness (the lab was lit only for safety), demonstrating that the photochemistry was driven by the photoreactor, not ambient light.

### Published limitations and failures

- **Single robot arm is a serial bottleneck.** Same arm used for solid dispensing, liquid handling, and sample transport — every step blocks every other step.
- **Single chemistry domain.** Polymer photocatalysis only; generalization would require re-engineering the workstation integration.
- **High capital cost.** KUKA arm + custom mobile base + workstation integration ≈ £200k–£400k (estimate from Cooper group press interviews).
- **Robot is fragile.** The original paper notes occasional hardware failures (clogged dispenser tips, navigation drift) that required human intervention.
- **No LLM reasoning.** The "intelligence" is entirely in the BO; the system cannot reason about chemistry, plan syntheses, or interpret spectra in a flexible way.
- **A 2026 follow-up** (Cooper group, *Digital Discovery*, https://pubs.rsc.org/en/content/articlelanding/2026/dd/d5dd00563a, "A mobile robotic process chemist") extends the platform to late-stage process chemistry with synthesis + work-up + analysis — but the architecture and limitations are essentially the same.

### Implications for our engine

- The Liverpool work is the proof-of-concept that **a Gen-I Bayesian-optimization closed loop can run unattended for days and produce real, verified experimental results**. This is the credibility benchmark.
- The serial-bottleneck limitation (one arm for everything) is a hardware-engineering lesson: parallel synthesis + parallel analysis is necessary for throughput.
- Phoenics-style Bayesian UQ is the right pattern for the experiment-selection module.

---

## 5. University of Toronto Acceleration Consortium (Aspuru-Guzik)

**Primary references**:
- Acceleration Consortium vision page: https://acceleration.utoronto.ca/vision
- AC Labs & Facilities: https://acceleration.utoronto.ca/ac-labs-and-facilities
- U Toronto $200M grant announcement: https://web.cs.toronto.edu/news-events/news/u-of-t-receives-200-million-grant-to-support-acceleration-consortiums-self-driving-labs-research
- Aspuru-Guzik *Chemical Reviews* 2024 survey: https://pubs.acs.org/doi/10.1021/acs.chemrev.4c00055, "Self-Driving Laboratories for Chemistry and Materials Science"
- The Matter Lab (Aspuru-Guzik group): https://www.matter.toronto.edu/basic-content-page/self-driving-lab
- AC low-cost potentiostat open-source robotics: https://acceleration.utoronto.ca/news/low-cost-open-source-robotic-system-could-make-self-driving-labs-more-accessible-to-students-and-researchers
- Acceleration Consortium 2025 scale-up program: https://acceleration.utoronto.ca/news/meet-the-recipients-of-the-acceleration-consortiums-new-scale-up-program-for-translational-research

### Architecture

The Acceleration Consortium (AC) is **not a single autonomous system** but a $200M CAD federally-funded consortium led by Alán Aspuru-Guzik at the University of Toronto, building out an ecosystem of **6 in-house self-driving labs (SDLs) at U Toronto** plus access to ~30 SDLs worldwide. The architecture is conceptual:

1. **Self-Driving Lab (SDL) primitive** — every SDL combines: (a) a robotic synthesis/characterization platform, (b) a Bayesian-optimization or active-learning planner, (c) a cloud-orchestration layer (ChemOS / ChemOS 2.0), (d) a database for closed-loop learning.
2. **Modular lab hardware** — AC explicitly designs SDLs as *modular* and *vendor-agnostic* (Opentrons, Chemspeed, custom robots) so they can be reconfigured.
3. **Cloud orchestration** — ChemOS / ChemOS 2.0 (see §6) is the reference orchestration software.
4. **Active-learning core** — Phoenics (2018), then OLYMPUS (2021), then BayBE (Merck KGaA 2023+) form the BO/active-learning layer.
5. **Multi-SDL network** — the AC's distinguishing feature is the network-of-SDLs vision: an experiment designed at U Toronto can be executed at partner labs (NREL, LBNL, NIST, etc.) via shared protocols.

### Real experiments run

The Matter Lab / Aspuru-Guzik group has published demonstrations across:
- Organic photovoltaics (OPV) donor-acceptor discovery.
- Solid-state electrolyte discovery (with Aionics).
- Sustainable cement / concrete formulation.
- Multidrug formulation optimization.
- Continuous-flow chemistry optimization.

### Uncertainty handling

Principled, by design — the AC's BO core (Phoenics, OLYMPUS, BayBE) all include UQ as a first-class output. This is the strongest UQ practice in the academic autonomous-chemistry community.

### Correctness verification

Per-SDL verification: every AC SDL has its own analytical-chemistry / materials-characterization stack. No LLM evaluator.

### Published limitations and failures

- **BoM cost and reproducibility** — building an SDL is expensive ($100k–$1M per lab) and AC has explicitly invested in low-cost open-source alternatives (the potentiostat project above is one example) to broaden access.
- **Each SDL is domain-specific.** The OPV SDL cannot do photocatalysis; the battery SDL cannot do small-molecule synthesis. Cross-domain generalization requires new hardware.
- **The roadmap is long.** The 2024 *Chemical Reviews* survey (Abdusalamov et al., https://pubs.acs.org/doi/10.1021/acs.chemrev.4c00055) is explicit that SDLs are "still in their early days" and lists 10+ open challenges including data standards, hardware interoperability, and benchmarking.
- **Benchmarking is nascent.** The 2026 *Digital Discovery* paper "Benchmarking self-driving labs" (https://pubs.rsc.org/en/content/articlelanding/2026/dd/d5dd00337g) is the first serious attempt at SDL-to-SDL comparison — implying the field has not had apples-to-apples comparisons until very recently.

### Implications for our engine

- The AC's modular-lab + cloud-orchestration + active-learning architecture is the right **reference architecture** for our engine's "real lab" tier. The virtual-lab fallback (see R-5) should mirror this architecture.
- Adopt ChemOS-style orchestration as the abstraction layer between the LLM-planner and the lab hardware.
- Principled BO/UQ (Phoenics / BayBE lineage) is the right experiment-selection method when the search space is low-dimensional (≤ ~20 parameters). For high-dimensional / open-ended search, switch to LLM-driven candidate generation.

---

## 6. ChemOS / Phoenix / BayBE / OLYMPUS — Orchestration Frameworks

### 6.1 ChemOS & ChemOS 2.0

**Primary citation (original)**: Roch, L. M., Yosef, M. A., Häse, F. et al., "ChemOS: An orchestration software to democratize autonomous discovery," *PLOS ONE* 15(4), e0229862 (2020). DOI: 10.1371/journal.pone.0229862. URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC7161969. PubMed: https://pubmed.ncbi.nlm.nih.gov/32298284.

**Primary citation (ChemOS 2.0)**: Häse, F., Roch, L. M., Aspuru-Guzik, A. et al., "ChemOS 2.0: An orchestration architecture for chemical self-driving laboratories," *Digital Discovery* / chemrxiv preprint: https://chemrxiv.org/doi/10.26434/chemrxiv-2023-v2khf. ScienceDirect published version: https://www.sciencedirect.com/science/article/am/pii/S2590238524001954. Code: https://github.com/malcolmsimgithub/ChemOS2.0.

**Architecture**: ChemOS provides four structured layers:
1. **Communication layer** — handles messages between modules (synthesis robot, characterization instrument, BO planner, database).
2. **Data-exchange layer** — standardizes experimental data into a common schema.
3. **Instruction-management layer** — translates high-level BO directives into vendor-specific robot / instrument commands.
4. **Result-collection layer** — pulls results back from instruments and feeds them into the BO loop.

ChemOS 2.0 added **modular laboratory orchestration** (more flexible plugin architecture), explicit **remote-control capabilities** (run an SDL from a laptop), and **multi-experiment scheduling** (queue management for parallel instruments).

**License**: open-source (the GitHub repo implies MIT-style; confirm before commercial deployment).

### 6.2 Phoenics

**Primary citation**: Häse, F., Roch, L. M., Aspuru-Guzik, A., "Phoenics: A Bayesian Optimizer for Chemistry," *ACS Cent. Sci.* 4, 1134–1145 (2018). DOI: 10.1021/acscentsci.8b00357. PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC6161047.

**Architecture**: Phoenics is a **deep-Bayesian-optimizer** — a Bayesian neural network (BNN) surrogate over the experiment parameter space, with a custom acquisition function ("pessimistic elbowed LCB" variant) that explicitly balances exploration and exploitation using the BNN's predictive uncertainty. Designed for chemistry-specific challenges: noisy measurements, mixed continuous/categorical parameter spaces, small budget (tens to hundreds of experiments).

**Used by**: the Liverpool mobile robot chemist (Burger et al. 2020, see §4) used Phoenics as its BO engine.

### 6.3 BayBE (Merck KGaA)

**Primary citation**: Solga, A. C. et al. (Merck KGaA), "BayBE: a Bayesian Back End for experimental planning in the low-to-no-data regime," *Digital Discovery* (2024). URL: https://pubs.rsc.org/sign-in?returnUrl=%2Fdd%2Farticle%2F4%2F8%2F1991%2F888999%2FBayBE-a-Bayesian-Back-End-for-experimental. Code: https://github.com/emdgroup/baybe. Docs: https://emdgroup.github.io/baybe/0.13.2.

**Architecture**: BayBE is a general-purpose **Bayesian Design of Experiments** toolbox, explicitly built for industrial use cases (low-data, mixed-parameter, batch-constrained). Default surrogate: Gaussian processes; recent versions support custom ML surrogates and active-learning policies.

**License**: open-source (Apache-style, per the GitHub repo). Backed by Merck KGaA's data-science group. Used in production at Merck for chemical-process optimization. Featured at PyCon DE 2025 (https://2025.pycon.de/talks/TMBTYH) and integrated with Synthia (Sigma-Aldrich's retrosynthesis product) per https://www.synthiaonline.com/resources/articles/baybe-ai-driven-process-optimization-for-synthia-user.

**Notable**: R-2 (Commercial Materials report) noted that Citrine Informatics publicly abandoned Gaussian-process regression in favor of random forests + calibrated UQ because GPR doesn't scale. BayBE remains GP-based but addresses this with sparse-GP approximations. This is an open methodological tension in the field.

### 6.4 OLYMPUS

**Primary citation**: Häse, F., Aldeghi, M., Hickman, R. J. et al., "Olympus: a benchmarking framework for noisy optimization and experiment planning," *Mach. Learn.: Sci. Technol.* 2, 045027 (2021). DOI: 10.1088/2632-2153/abedc8. URL: https://iopscience.iop.org/article/10.1088/2632-2153/abedc8. Code: https://github.com/aspuru-guzik-group/olympus. Enhanced version: https://chemrxiv.org/doi/10.26434/chemrxiv-2023-74w8d.

**Architecture**: OLYMPUS is **not an orchestrator** but a **benchmarking framework** for BO / experiment-planning algorithms. It provides:
- A set of emulated experimental surfaces (synthetic functions mimicking real chemistry problems).
- Standardized noisy-evaluation pipelines.
- A common API so different BO algorithms (Phoenics, GPyOpt, BoTorch, scikit-optimize, etc.) can be compared apples-to-apples.

The "enhanced" 2023 version added **mixed-parameter support** (continuous + categorical + discrete variables in the same optimization).

**Key finding from the 2021 Nature Comm. paper** "Benchmarking the performance of Bayesian optimization across multiple experimental disciplines" (https://www.nature.com/articles/s41524-021-00656-9, 239+ citations): **no single BO algorithm dominates across chemistry/materials/biology problems**. Algorithm choice should be problem-dependent. This is the empirical justification for the BO-vs-active-learning-vs-LLM-planner routing layer in our engine.

### 6.5 Summary — orchestration stack

| Tool | Role | License | Maintainer | Status |
|------|------|---------|------------|--------|
| ChemOS 2.0 | Lab orchestration (comm + scheduling + instruction translation) | Open source | Aspuru-Guzik group (U Toronto) | Academic, used in AC SDLs |
| Phoenics | Deep Bayesian optimizer | Open source | Aspuru-Guzik group | Used by Burger 2020 |
| BayBE | Bayesian DoE for industrial use | Open source | Merck KGaA | Production-grade |
| OLYMPUS | BO benchmarking framework | Open source | Aspuru-Guzik group | Reference benchmark |

### Implications for our engine

- Use **ChemOS-style orchestration patterns** as the abstraction layer between LLM planner and lab hardware.
- Use **BayBE** as the default Bayesian-DoE library (production-grade, industrial backing, permissive license).
- Use **OLYMPUS** as the internal benchmark for our experiment-selection module.
- **Do not commit to a single BO algorithm** — make it pluggable, route by problem structure (continuous-only? mixed? small budget? noisy?).

---

## 7. Self-Driving Labs Surveys & Acceleration Consortium Roadmap

**Primary references**:
- Aspuru-Guzik et al., *Chemical Reviews* 2024 survey: https://pubs.acs.org/doi/10.1021/acs.chemrev.4c00055 — "Self-Driving Laboratories for Chemistry and Materials Science" (the field's reference review).
- MacLeod et al. 2024 *Digital Discovery* "Benchmarking self-driving labs": https://pubs.rsc.org/en/content/articlelanding/2026/dd/d5dd00337g
- Tom et al. 2023 *Advanced Intelligent Systems* "Research Acceleration in Self-Driving Labs: Technological Roadmap": https://advanced.onlinelibrary.wiley.com/doi/10.1002/aisy.202200331
- ORNL "Shaping the Future of Self-Driving Autonomous Laboratories Workshop": https://info.ornl.gov/sites/publications/Files/Pub227078.pdf
- Acceleration Consortium "Awesome Self-Driving Labs" community list: https://github.com/AccelerationConsortium/awesome-self-driving-labs
- American Academy of Arts & Sciences Daedalus paper "AI & the Discovery of Molecules through Autonomous Laboratories": https://www.amacad.org/publication/daedalus/ai-discovery-of-molecules-through-autonomous-laboratories
- NAE "Autonomous Experimentation and Self-Driving Labs for Materials Synthesis": https://www.nae.edu/340966/autonomous-experimentation-and-self-driving-labs-for-materials-synthesis-using-deposition-techniques

### The consensus roadmap (synthesized from these sources)

The field's shared roadmap as of 2024–2026 has six elements:

1. **Hardware interoperability standards** — every SDL today uses bespoke integration. Need a SILA 2 / OPC-UA / lab-orchestration equivalent of LIMS for chemistry.
2. **Data standards for chemistry experiments** — the *Open Reaction Database* (ORD) and the Annotated Reactions (SABIO-RK) formats are the leading candidates; neither is universally adopted. (See R-5 §13 for the simulation-side equivalent.)
3. **Benchmarking infrastructure** — OLYMPUS for BO; Matbench Discovery for materials prediction; **SDL-to-SDL benchmarks still nascent** (the 2026 *Digital Discovery* paper is the first serious attempt).
4. **Active-learning algorithm portfolio** — no single BO dominates (per the 2021 *Nat. Comm.* paper). AC roadmap: pluggable algorithms, problem-dependent routing.
5. **LLM-agent layer on top** — every major SDL roadmap document post-2023 now includes LLM-driven planning as a layer above the BO (this is the Gen-III architecture — Coscientist-style). The 2025 CMU roadmap (Gomes et al.) is explicit.
6. **Human-in-the-loop defaults, autonomous opt-in** — the post-A-Lab-correction consensus (RSC 2026 editorial) is that SDLs should default to AI-assisted mode and only escalate to fully autonomous execution after multiple confidence thresholds. **This is now the field's social contract.**

### Key SDL failure modes documented in the surveys

- **Hardware reliability** — every published SDL run has documented hardware failures (clogged tips, navigation drift, instrument drift). The Liverpool 2020 paper, A-Lab 2023 paper, and every AC SDL run all note this.
- **Data-quality drift** — analytical instruments drift over multi-day runs; AC roadmap explicitly calls for in-loop calibration.
- **Sample-tracking errors** — mislabeling at scale; the Burger 2020 paper notes this required human correction.
- **Algorithm over-trust** — the A-Lab correction is the canonical case; the SDL surveys all cite it as a cautionary tale.
- **Benchmark overfitting** — the field's BO benchmarks (OLYMPUS) are now well-studied enough that BO algorithms can overfit them. The AC roadmap calls for continuous benchmark refresh.

### Implications for our engine

- Build the SDL roadmap's six elements into our architecture (hardware abstraction layer, data-schema layer, benchmarking module, pluggable BO portfolio, LLM-agent layer, human-in-the-loop default).
- Treat the A-Lab correction as the field's "Three-Mile Island" — the event that forces the social contract toward verification-first defaults.

---

## 8. ORCA (Sundstrom et al. — open-source) & Adjacent Open-Source Lab Automation Schedulers

The brief references "ORCA (Sundstrom et al.) — open-source." There is **naming ambiguity** in this space that is itself a finding. Three distinct projects are confusable:

### 8.1 ORCA Lab Automation Scheduler (HighRes Biosolutions)

**Reference**: LinkedIn announcement by Michael Tsalami, July 20, 2025: https://www.linkedin.com/posts/michaeltsalmi_orca-lab-automation-scheduler-is-open-activity-7231692378284212225-wwar. "Orca is a laboratory automation scheduler designed from the ground up with development, testing, and integration in mind."

**What it is**: HighRes Biosolutions (now part of the broader lab-automation ecosystem) **open-sourced their ORCA lab automation scheduler in July 2025**. ORCA handles: device scheduling, protocol execution, resource management, error recovery. Designed for the HighRes family of robotic cells but extensible.

**Architecture**: A time-based scheduler with resource-graph constraints. Each device (robot arm, incubator, plate reader, dispenser) is a node; sample movements are edges; the scheduler finds a feasible schedule given protocol constraints. Supports parallel device utilization.

**Status**: This is the most likely referent for "ORCA — open-source" in the lab-automation context. License and long-term maintenance trajectory are evolving.

### 8.2 Sundstrom / Kalow Rutgers autonomous chemistry platform

Joel A. Sundstrom and Julia A. Kalow (Rutgers / now NC State) have published on **autonomous photochemistry platforms** with open-source Python orchestration (not literally named "ORCA" in their publications, but commonly confused with the HighRes product). Their 2022 *ACS Cent. Sci.* paper on a modular automated photochemistry platform with integrated self-optimization (Sundstrom, J. A.; Tay, N. E.; Kalow, J. A.) is the closest academic match. The platform uses Python orchestration with a custom BO loop, integrated photoreactor, HPLC analysis.

**Limitations**: domain-specific (photochemistry only), single-robot, no LLM agent layer.

### 8.3 ORCA quantum chemistry package (Frank Neese's group, MPI Mülheim)

**Important disambiguation**: there is also a completely unrelated **ORCA** — the quantum chemistry software package by Frank Neese's group at Max Planck Institute for Coal Research (https://orcaforum.kofo.mpg.de, https://pubs.acs.org/doi/10.1021/acs.jctc.5c02141 for the recent ORCA Python Interface, OPI). This is a **quantum chemistry engine**, not an autonomous-lab scheduler — included here only to flag the naming collision. R-5 §2 covers ORCA-the-quantum-chemistry-package.

### Implications for our engine

- The HighRes ORCA scheduler (open-sourced July 2025) is the most production-ready open-source lab-automation scheduler as of 2026. We should evaluate it as the **device-scheduling layer** of our cloud-lab integration.
- If the brief specifically meant the Sundstrom/Kalow academic platform, the lesson is the **integration pattern** (Python orchestration + BO loop + photoreactor + HPLC), not the code itself.
- Do **not** confuse either with the quantum-chemistry ORCA (different domain entirely).

---

## 9. AI Retrosynthesis: AiZynthFinder, ASKCOS, IBM RXN, Chemformer, Molecular Transformer

This section extends R-5 §11 with agent-loop-relevant findings. (R-5 covers the simulation-stack / virtual-lab aspects.)

### 9.1 Molecular Transformer (Schwaller et al., IBM, 2019)

**Primary citation**: Schwaller, P., Laino, T. et al., "Molecular Transformer: A Model for Uncertainty-Calibrated Chemical Reaction Prediction," *ACS Cent. Sci.* 5, 1572–1583 (2019). DOI: 10.1021/acscentsci.9b00576. URL: https://pubs.acs.org/doi/10.1021/acscentsci.9b00576. Also: https://ml4ms2019.aalto.fi/wp-content/uploads/2019/05/Schwaller_ibm_molecular_transformer_ps.pdf. The model underlying **IBM RXN for Chemistry** (free public API).

**Architecture**: vanilla Transformer (Vaswani 2017 style) trained on SMILES → SMILES for forward reaction prediction (reactants → products). The same architecture, with input/output reversed, does single-step retrosynthesis (product → reactants).

**Uncertainty handling**: **the only retrosynthesis model with calibrated token-level uncertainty.** The paper explicitly demonstrates that the token-level softmax probability (specifically: averaged over beam-search candidates) is a calibrated predictor of whether the predicted reaction is correct. This is the field's gold standard for UQ on retrosynthesis.

**Real experiments / deployment**: powers the IBM RXN for Chemistry free public API; used in RoboRXN (IBM's closed-loop autonomous synthesis system, since 2019). Used inside IBM's Materials Discovery platform. Public API: https://rxn.res.ibm.com.

**Limitations**:
- Trained on USPTO data → bias toward patentable organic chemistry; underperforms on organometallics, photochemistry, electrochemistry.
- Single-step only — multi-step retrosynthesis requires a search layer on top (which IBM RXN provides).
- Top-1 single-step accuracy ~90 % on USPTO-MIT forward prediction; ~50 % top-1 on USPTO-50K retrosynthesis (depending on the augmentation strategy).

### 9.2 IBM RXN for Chemistry

**What it is**: the public-facing **platform** built on Molecular Transformer. Includes: forward-reaction prediction, retrosynthesis (multi-step, MCTS-based), reaction-condition prediction, and the **RoboRXN** closed-loop autonomous synthesis system (since 2019).

**Architecture (RoboRXN)**: cloud → LLM (Molecular Transformer for forward + retrosynthesis) → recipe generation → cloud-lab execution (IBM's in-house automation) → analysis → loop. This is the first widely deployed Gen-II/III autonomous chemistry platform (predates Coscientist by ~4 years).

**Limitations**:
- Closed-source platform (only the underlying models are published).
- IBM RXN has been moved to the RXN4Chemistry initiative (as of 2024); long-term support trajectory is unclear.
- API rate-limited for free academic use.

### 9.3 AiZynthFinder (AstraZeneca, 2020; v4.0 2024)

**Primary citation**: Genheden, S. et al. (AstraZeneca), "AiZynthFinder: a fast, robust and flexible open-source software for retrosynthetic planning," *J. Cheminf.* 12, 70 (2020). DOI: 10.1186/s13321-020-00472-1. URL: https://link.springer.com/article/10.1186/s13321-020-00472-1. v4.0 paper: https://pmc.ncbi.nlm.nih.gov/articles/PMC11112899. Code: https://github.com/MolecularAI/aizynthfinder. Docs: https://molecularai.github.io/aizynthfinder.

**Architecture**: **Monte Carlo Tree Search (MCTS)** over a neural-network policy that suggests disconnections. The policy is trained on USPTO/LibraLarch reaction data. Filter models prune chemically implausible disconnections. Returns a tree of retrosynthetic routes with associated scores.

**v4.0 (2024) improvements**: cleaner API, improved policy/filter models, expanded stock-availability checking, faster MCTS (solutions in ~10 seconds per target).

**Uncertainty handling**: route scores are heuristic (sum of policy log-probs + stock-check); not calibrated probabilities. No formal UQ.

**Limitations**:
- Top-1 route accuracy ~50 % on USPTO-50K (same ballpark as all other retrosynthesis models — the field has plateaued).
- Trained on patent data → patentable-chemistry bias.
- No forward-reaction verification of proposed routes — does not actually run the forward model to check if the proposed reaction would work as predicted.

**License**: Apache 2.0 (permissive — production-safe).

### 9.4 ASKCOS (MIT, Coley/Barzilay/Jensen, 2020+)

**Primary citation**: Tu, Z., Stuyver, T., Coley, C. W. et al., "ASKCOS: an open source software suite for synthesis planning," *Accounts of Chemical Research* (2025). DOI: 10.1021/acs.accounts.5c00155. URL: https://pubs.acs.org/doi/10.1021/acs.accounts.5c00155. arXiv: https://arxiv.org/html/2501.01835v1. Code: https://github.com/askcosdevel/askcos.

**Architecture**: modular suite with independent components:
- **Retrosynthesis**: MCTS + neural policies (similar to AiZynthFinder but with multiple policy variants).
- **Forward reaction prediction**: graph-to-graph edit-based models.
- **Reaction-condition prediction**: neural model predicting catalyst / solvent / reagent combinations.
- **Impurity prediction**: predicts likely side-products.
- **Site selectivity**: predicts regioselectivity for reactions with multiple possible sites.
- **Tree-builder**: orchestrates multi-step retrosynthesis with stock-checking and forward-model verification.

**Key differentiator from AiZynthFinder**: ASKCOS includes a **forward-reaction-verification step** in the tree-builder — proposed retrosynthetic disconnections are checked by the forward model before being accepted. This is the only open-source retrosynthesis suite with this integrated verification.

**License**: open-source (MIT/Apache — confirm specifics on GitHub).

### 9.5 Chemformer (AstraZeneca, 2022)

**Primary citation**: Irwin, R., Dimitriadis, S., He, J., Bjerrum, E. J. (AstraZeneca), "Chemformer: a pre-trained transformer for computational chemistry," *Mach. Learn.: Sci. Technol.* 3, 015022 (2022). DOI: 10.1088/2632-2153/ac3ffb. URL: https://iopscience.iop.org/article/10.1088/2632-2153/ac3ffb. chemrxiv: https://chemrxiv.org/doi/10.26434/chemrxiv-2021-v2pnn. Code: https://github.com/MolecularAI/Chemformer. Retrosynthesis evaluation: https://pubs.acs.org/doi/10.1021/acs.jcim.3c01685 ("Do Chemformers Dream of Organic Matter?").

**Architecture**: **BART** (a seq-to-seq Transformer with a denoising-autoencoder pretraining objective) pretrained on 100M SMILES from ZINC. Then fine-tuned for downstream tasks: forward prediction, retrosynthesis, property prediction. The pretraining gives it a molecular "understanding" that Molecular Transformer (trained from scratch on reactions) lacks.

**Uncertainty handling**: inherits token-level softmax uncertainty (like Molecular Transformer) but does not publish calibration experiments to the same depth.

**Limitations**: same patentable-chemistry bias as Molecular Transformer; no formal calibration.

### 9.6 Retrosynthesis field summary

| Model | Year | Source | License | Top-1 USPTO-50K | Calibrated UQ | Forward verification |
|-------|------|--------|---------|------------------|---------------|---------------------|
| Molecular Transformer | 2019 | IBM | Closed | ~50% | **Yes** | No (separate model) |
| AiZynthFinder 4.0 | 2020/2024 | AstraZeneca | Apache 2.0 | ~50% | No | No |
| ASKCOS | 2020+ | MIT | Open source | ~50% | No | **Yes** |
| Chemformer | 2022 | AstraZeneca | Open source | ~50% | Partial | No |
| Graph2SMILES | 2021 | Academic | Open source | ~52% | No | No |
| Retro*/Retro*+ | 2020/2021 | Academic | Reference impl. | ~53% | No | No |

**Headline**: top-1 accuracy on USPTO-50K has plateaued at **~50–55 % since 2021**. The bottleneck is data (patent data is biased and incomplete), not architecture. This is the field's consensus per the 2024 *Chemical Reviews* survey.

### Implications for our engine

- **Use AiZynthFinder 4.0 as the default retrosynthesis engine** (Apache 2.0, mature, fast).
- **Cross-validate with ASKCOS** (independent codebase, integrated forward-verification).
- **Cross-validate with IBM RXN** (independent training data — IBM RXN's underlying models trained on USPTO + Reaxys).
- **Always expose Molecular Transformer's calibrated uncertainty** as a UQ signal on every retrosynthesis step.
- **Treat any retrosynthesis route as a hypothesis, not a plan** — top-1 is ~50 % accurate, so always confirm with a forward-model check (ASKCOS does this internally) and a wet-lab validation.

---

## 10. LLM-for-Materials: ProtAgents, CrystaLLM, MatAgent, MARS, LLM4Crystal

### 10.1 CrystaLLM (Antunes & Butler, *Nature Communications* 15, 10570, 2024)

**Primary citation**: Antunes, L., Butler, K. T. et al., "Crystal structure generation with autoregressive large language modeling," *Nature Communications* 15, 10570 (2024). DOI: 10.1038/s41467-024-54639-7. URL: https://www.nature.com/articles/s41467-024-54639-7. arXiv: https://arxiv.org/abs/2307.04340. Code: https://github.com/lantunes/CrystaLLM.

**Architecture**: **autoregressive LLM trained on CIF (Crystallographic Information File) text**. Treats crystallography as a language: the CIF format is a text serialization of a crystal structure (space group, lattice parameters, atom positions, occupancies). Train a transformer (GPT-style) on millions of CIFs from the ICSD + Materials Project. At inference, generate a CIF token-by-token given a composition prompt.

**Key insight**: crystallographic symmetry and atom-position patterns are learnable as language regularities — no explicit symmetry constraints needed during training. The model implicitly learns space-group conventions.

**Uncertainty handling**: token-level softmax (like Molecular Transformer) — partially calibrated, not deeply evaluated.

**Correctness verification**: every generated CIF must be **relaxed with DFT** to confirm physical plausibility. CrystaLLM generates a candidate; DFT validates. The paper reports that ~50 % of CrystaLLM-generated structures relax to within ~50 meV/atom of the DFT-relaxed minimum — a non-trivial success rate but far from production-ready.

**Limitations**:
- Cannot handle arbitrary compositions outside the training distribution.
- Generates single structures (not ensembles) — no native UQ over the structure distribution.
- Requires DFT validation — the LLM is not a substitute for DFT, only an accelerator.

### 10.2 "LLM4Crystal" — disambiguation

The brief mentions "LLM4Crystal." After review of the AI4Mat-ICLR-2025 accepted-work list (https://sites.google.com/view/ai4mat/ai4mat-iclr-2025/accepted-work-ai4mat-iclr-2025), the Cornell CS / Gomes-group arXiv paper "Large Language Models Are Innate Crystal Structure Generators" (https://www.cs.cornell.edu/gomes/pdf/2025_gan_arxiv_matllmsearch.pdf), and the Georgia Tech repository (https://repository.gatech.edu/bitstreams/7ef98930-7858-4940-b569-b67eafc97d72/download, "Representations for Crystal Structure Generation with Large Language Models"), it appears "LLM4Crystal" is **not a single named system** but an emerging research direction encompassing CrystaLLM + the Cornell/Gomes group's mat-LLM-search + the Georgia Tech representation-learning work. The closest named single system is **CrystaLLM** (§10.1). For the purposes of our engine, treat "LLM-for-crystal-structure-generation" as a research direction, with CrystaLLM as the most mature single artifact.

### 10.3 ProtAgents (Buehler group, MIT, 2024)

**Primary citation**: Ghafarollahi, A., Buehler, M. J., "ProtAgents: protein discovery via large language model multi-agent collaborations combining physics and machine learning," *npj Computational Materials* (2024). PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC11235180. arXiv: https://arxiv.org/abs/2402.04268.

**Architecture**: **multi-agent LLM system for de novo protein design.** Distinct agents handle:
- **Knowledge-retrieval agent**: queries literature and protein databases.
- **Generation agent**: generates protein sequences/structures using a generative model (Chroma / RFdiffusion-style).
- **Physics-evaluation agent**: runs physics-based checks (folding stability via ESMFold, mechanical properties via elastic-network models).
- **Critique agent**: reviews and iterates on the generation.

The agents communicate via a shared message bus; a coordinator LLM orchestrates the loop.

**Uncertainty handling**: limited — relies on the underlying generative model's UQ (Chroma has implicit UQ through its diffusion sampling; RFdiffusion does not).

**Correctness verification**: physics-based (folding stability, mechanical properties). No wet-lab validation in the original paper — purely computational.

**Limitations**:
- Computational only — no wet-lab closed loop.
- Domain-specific (proteins only).
- Inherits limitations of the underlying generative models (Chroma, RFdiffusion).

### 10.4 MatAgent (ICLR 2025)

**Primary citation**: MatAgent: human-in-the-loop multi-agent LLM framework, ICLR 2025 (https://iclr.cc/virtual/2025/10000087). Code: https://github.com/adibgpt/MatAgent.

**Architecture**: **physics-aware multi-agent LLM for materials science**. Explicitly human-in-the-loop. Six functional areas covered: material property prediction, hypothesis generation, experimental data analysis, literature review, experiment design, and result interpretation.

**Key differentiator from Coscientist/ChemCrow**: explicitly **physics-aware** — agents are constrained to produce outputs consistent with physical laws (conservation of mass, charge, energy; thermodynamic stability; symmetry constraints).

**Limitations**: human-in-the-loop required (not fully autonomous); ICLR-stage work (research-grade, not production).

### 10.5 MARS — Multi-Agent Robot System for closed-loop materials discovery (2026)

**Primary citation**: phys.org coverage Jan 2026: https://phys.org/news/2026-01-multi-agent-ai-robots-automate.html. RSC editorial on the broader trend: https://pubs.rsc.org/en/content/articlelanding/2026/dd/d6dd00030d. Full paper in *Digital Discovery* (citation to be confirmed from the phys.org link).

**Architecture**: **knowledge-driven hierarchical multi-agent system**: 19 LLM agents coordinated by a hierarchical controller, plus 16 domain-specific tools (DFT, MD, MLIPs, retrosynthesis, XRD analysis, etc.). Closed-loop: agents propose experiments → robots execute → results fed back → agents iterate. The "knowledge-driven" part means a shared knowledge graph constrains agent reasoning.

**Key significance**: as of January 2026, **the most complex multi-agent LLM closed-loop materials discovery system published.** Represents the leading edge of Gen-III architecture (multi-agent + tools + closed-loop + robots).

**Limitations**: very new (Jan 2026 publication); independent replication and verification not yet available; full peer review status unclear.

### 10.6 Summary — LLM-for-materials landscape

| System | Year | Architecture | Closed loop? | Real experiments? |
|--------|------|--------------|--------------|---------------------|
| CrystaLLM | 2023/24 | Single LLM (CIF autoregressive) | No (DFT verifies) | No (computational) |
| ProtAgents | 2024 | Multi-agent (4 agents) | No | No (computational) |
| MatAgent | 2025 | Multi-agent (physics-aware, HITL) | Partial (HITL) | Limited |
| MARS | 2026 | Multi-agent (19 agents + 16 tools) | **Yes** | Yes (robot-integrated) |
| Coscientist | 2023 | Multi-agent (planner/researcher/executor) | Yes | Yes (Pd couplings) |
| ChemCrow | 2023/24 | Single-agent ReAct + 18 tools | No | No (planning only) |

### Implications for our engine

- The **multi-agent LLM pattern is now dominant** (MARS, ProtAgents, MatAgent — all 2024–2026). A single-agent ReAct (ChemCrow-style) is no longer the SOTA architecture.
- **Physics-awareness** (MatAgent) and **knowledge-graph-constrained reasoning** (MARS) are the two key architectural innovations to adopt.
- **CrystaLLM is the production-ready choice** for LLM-based crystal-structure generation, but must always be paired with DFT verification (it's an accelerator, not a replacement).
- For protein design, **ProtAgents** provides the multi-agent reference architecture.

---

## Cross-Cutting Analysis

### Architecture patterns across the 10 systems

| Pattern | Systems using it | Verdict |
|---------|-------------------|---------|
| Single-agent ReAct + tools | ChemCrow | Outdated — supplanted by multi-agent |
| Planner-researcher-executor multi-agent | Coscientist, ProtAgents, MARS | **Recommended** |
| BO-only closed loop | Burger 2020, ChemOS v1 | Mature for narrow chemistry domains |
| DFT-database + ML + robot closed loop | A-Lab, GNoME | Proven but verification-deficient |
| Hierarchical multi-agent + knowledge graph | MARS | SOTA but new |
| Physics-aware multi-agent + HITL | MatAgent | Recommended for safety-critical |
| Diffusion / generative + DFT verification | MatterGen, GNoME, CrystaLLM | Standard for de-novo generation |

### Uncertainty handling — a field-wide gap

- **Strong**: Phoenics (BNN), BayBE (GP), Molecular Transformer (token-level calibrated).
- **Weak / absent**: Coscientist, ChemCrow, CrystaLLM, all uMLIPs, A-Lab (ML phase-ID confidence uncalibrated), GNoME (hull-distance used deterministically).
- **Field consensus**: the 2024 *Chemical Reviews* SDL survey and the 2026 *Nature* paper on uMLIPs both call calibrated UQ a critical gap. **This is the single biggest methodological opportunity for our engine.**

### Correctness verification — the A-Lab lesson

The verification hierarchy (weakest → strongest):
1. Self-relaxation only (uMLIPs alone) — insufficient.
2. Cross-model verification (MatterGen → MatterSim) — better, but both models share training-data biases.
3. DFT verification (GNoME, A-Lab) — necessary but not sufficient.
4. Wet-lab synthesis (A-Lab) — necessary but not sufficient (the A-Lab correction shows this).
5. Wet-lab + independent characterization (e.g. powder XRD + ICP-MS + neutron diffraction) — the minimum credible standard.
6. Wet-lab + independent characterization + external replication — gold standard, never yet achieved by any autonomous-chemistry system at scale.

### Real experiments run (consolidated)

| System | Real experiments | Headline result | Verified? |
|--------|------------------|------------------|-----------|
| Coscientist | Pd-catalysed couplings on Opentrons OT-2 | Closed-loop Suzuki optimization <5 cycles | Yes (GC-MS) |
| ChemCrow | None (planning only) | — | — |
| A-Lab | 58 solid-state syntheses at LBNL | "41 novel materials" → **corrected to far fewer / zero confirmed novel** | Originally no; post-correction incomplete |
| Burger 2020 | 688 photocatalysis experiments | 6× H2 evolution improvement | Yes (GC, XRD, NMR) |
| ChemOS / AC SDLs | OPV, electrolytes, cement | Multiple publications | Yes (per-SDL) |
| IBM RoboRXN | Closed-loop organic synthesis since 2019 | Production deployment | Yes (in-loop analytics) |

### Published limitations — recurring themes

1. **No calibrated uncertainty** (universal gap).
2. **LLM-evaluating-LLM bias** (Coscientist, ChemCrow).
3. **ML-confidence treated as proof** (A-Lab — the canonical failure).
4. **No mathematical near-duplicate detection** (A-Lab, GNoME).
5. **Domain-specificity** (every SDL — none cross-domain).
6. **Hardware fragility** (every SDL).
7. **Patent-data bias** (every retrosynthesis model).
8. **Single-step-only models with shallow multi-step planning** (every retrosynthesis model).
9. **Institutional inertia in correction/retraction** (A-Lab — 2 years from publication to correction, and even the correction is contested).
10. **Headline-numbers bias media coverage** (A-Lab's "41 in 17 days" became the story, not the methodology).

---

## State of the Art in Autonomous Chemistry Loop Closure

As of mid-2026, the state of the art in autonomous chemistry loop closure is:

1. **The loop closes** — multiple systems (Coscientist, A-Lab, Burger, RoboRXN, MARS) have demonstrated end-to-end closed loops from query → plan → execute → measure → iterate.

2. **But the loop is rarely right without independent verification** — the A-Lab correction is the canonical case. Every headline "N novel materials" or "N novel reactions" claim from an autonomous-chemistry system has either been qualified, corrected, or is too recent to have been independently verified.

3. **The multi-agent LLM pattern is the new SOTA** — MARS (19 agents + 16 tools, Jan 2026) is the leading edge, displacing the single-agent ReAct pattern (ChemCrow) and the BO-only closed loop (Burger 2020).

4. **The dominant verification architecture is DFT + wet-lab + (increasingly) independent characterization** — but no system has yet achieved the gold standard of wet-lab + independent characterization + external replication.

5. **The field's social contract has shifted to "AI-assisted by default, autonomous opt-in"** — the RSC 2026 editorial makes this explicit, citing the A-Lab correction.

6. **The biggest open problems are uncertainty quantification, novelty verification, and cross-domain generalization** — all three are unresolved.

---

## Biggest Published Failures (Ranked by Impact)

1. **A-Lab correction (Jan 2026)** — 41/41 novel-material claims challenged; Nature issued Author Correction after 2 years; principal critic still calls for retraction. The field's defining failure.

2. **GNoME duplicate pairs (Kurlin et al. 2024–2025)** — 1,224 exact duplicate pairs in the GNoME dataset, weakening the "2.2M new crystals" headline. (Covered in R-2.)

3. **Coscientist's GPT-4-evaluating-GPT-4** — biased self-evaluation explicitly acknowledged in the paper; methodological weakness propagated to ChemCrow and most subsequent Gen-III work.

4. **Citrine Informatics' pivot away from Gaussian-process regression** — publicly documented that GPR doesn't scale for industrial materials data; the field's BO infrastructure is partly built on an algorithm that the leading practitioner publicly abandoned. (Covered in R-2.)

5. **Retrosynthesis plateau at ~50 % top-1** — every model since 2021 has hovered around the same accuracy on USPTO-50K. The field has not been able to break through.

6. **Matbench Discovery saturation** — the leaderboard is plateauing; the field is approaching the noise floor of the underlying DFT ground-truth. (Covered in R-2.)

7. **uMLIP PES softening** — systematic ~10–20 % underestimation of elastic moduli and vibrational frequencies across all universal MLIPs. (Covered in R-5.)

8. **RoboRXN limited public deployment transparency** — IBM's closed-loop autonomous synthesis system has been running since 2019 but very little public data on its actual hit rate / throughput / failure modes has been released.

9. **SDL hardware fragility** — every published SDL run documents hardware failures (clogged tips, navigation drift, instrument drift); no SDL has achieved >99 % uptime over >30 days.

10. **Lack of SDL benchmarks** — the 2026 *Digital Discovery* SDL-benchmarking paper is the first serious attempt; the field has operated for 5+ years without apples-to-apples SDL comparisons.

---

## Implications for Our Discovery Engine (10 concrete recommendations)

1. **Adopt the multi-agent LLM pattern** (MARS / MatAgent style — 10–20 specialized agents + coordinator, physics-aware, knowledge-graph-constrained) as the core cognitive architecture. Do not use single-agent ReAct (ChemCrow) as the primary pattern.

2. **Mandatory independent verification tier** — every prediction (novel material, retrosynthesis route, reaction outcome) must pass an independent verification tier structurally outside the agent loop. LLM-judge-of-LLM with a **different model family** (Claude judging GPT, or Gemini judging Claude) is the minimum; physics-based verification (DFT) for materials; wet-lab verification for chemistry.

3. **Mathematical near-duplicate detection against all prior art** before any novelty claim — ICSD + Pauling File + MP + OQMD + AFLOW + JARVIS + NOMAD + GNoME + Alexandria. This is the direct A-Lab-correction lesson.

4. **Calibrated uncertainty on every prediction** — adopt Molecular Transformer's token-level calibration pattern for retrosynthesis; adopt Phoenics/BayBE-style BNN/GP UQ for experiment selection; mandate UQ on every uMLIP prediction (deep ensemble or Laplace approximation).

5. **Default to AI-assisted mode; autonomous execution only after multiple confidence thresholds** — this is the field's post-A-Lab social contract, codified in our routing/security module.

6. **Multi-tier verification hierarchy** as a first-class architectural element: self-relaxation → cross-model → DFT → wet-lab → wet-lab + independent characterization → wet-lab + independent characterization + external replication. Novelty claims require at minimum tier 5.

7. **Use ASKCOS + AiZynthFinder + IBM RXN in ensemble** for retrosynthesis — three independent planners, route accepted only by consensus. Treat every route as a hypothesis until wet-lab-validated.

8. **Use CrystaLLM + DFT** for crystal-structure generation — CrystaLLM proposes, DFT (MACE-MP-0 fast-relax → Quantum ESPRESSO production-relax) verifies. Never report a CrystaLLM-generated structure as final without DFT relaxation and hull-distance check.

9. **Use ChemOS 2.0 / BayBE / HighRes ORCA** as the orchestration + scheduling + BO substrate. These are the field's open-source standard. Avoid ChemCrow's shallow safety layer — implement a dedicated safety module (cheminformatic toxicity/explosives classifier + LLM-judge + human-approval gate).

10. **Treat every "N novel X in D days" headline as suspect** until the full verification hierarchy is demonstrated. The engine verification module must specifically flag this pattern in user queries and route to the verification tier before responding.

---

## Appendix: Primary Source URL Index

### Coscientist
- Nature: https://www.nature.com/articles/s41586-023-06792-0
- PubMed: https://pubmed.ncbi.nlm.nih.gov/38123806
- Code: https://github.com/gomesgroup/coscientist
- CMU press: https://www.cmu.edu/news/stories/archives/2023/december/cmu-designed-artificially-intelligent-coscientist-automates-scientific-discovery
- CMU roadmap (2025): https://www.cmu.edu/mcs/news-events/2025/0630-gomes-chemical-research-llm
- NSF: https://www.nsf.gov/science-matters/meet-coscientist-your-ai-lab-partner
- Chemistry World: https://www.chemistryworld.com/news/first-gpt-4-powered-ai-lab-assistant-independently-directs-key-organic-reactions/4018723.article
- C&EN: https://cen.acs.org/physical-chemistry/computational-chemistry/AI-chemist-performs-complex-experiments/101/web/2023/12

### ChemCrow
- Nature MI: https://www.nature.com/articles/s42256-024-00832-8
- arXiv: https://arxiv.org/abs/2304.05376
- OpenReview: https://openreview.net/forum?id=wdGIL6lx3l
- Notes: https://hunterheidenreich.com/notes/chemistry/llm-applications/chemcrow-augmenting-llms-chemistry-tools
- ChemToolAgent: https://osu-nlp-group.github.io/ChemToolAgent
- NAACL 2025 Findings (Tooling or Not Tooling): https://aclanthology.org/2025.findings-naacl.424.pdf
- RSC LLM agent review: https://pubs.rsc.org/doi/d4sc03921a

### A-Lab (original + correction + critique)
- Original Nature: https://www.nature.com/articles/s41586-023-06734-w
- Preprint PDF: https://perssongroup.lbl.gov/papers/szymanski_autonomous_laboratory_2023.pdf
- PubMed: https://pubmed.ncbi.nlm.nih.gov/38030721
- **Author Correction (Jan/Feb 2026)**: https://www.nature.com/articles/s41586-025-09992-y
- Correction on ResearchGate (Jan 19 2026): https://www.researchgate.net/publication/399899062
- LBL Haegyum Kim publications page: https://profiles.lbl.gov/22687-haegyum-kim/publications
- C&EN Jan 2026: https://cen.acs.org/research-integrity/Nature-robot-chemist-paper-corrected/104/web/2026/01
- Critique (PRX Energy 2024): https://link.aps.org/doi/10.1103/PRXEnergy.3.011002
- Nature News Dec 2023: https://www.nature.com/articles/d41586-023-03956-w
- Chemistry World: https://www.chemistryworld.com/news/new-analysis-raises-doubts-over-autonomous-labs-materials-discoveries/4018791.article
- Palgrave X/Twitter thread: https://x.com/Robert_Palgrave/status/1744383962913394758
- RSC Digital Discovery editorial 2026: https://pubs.rsc.org/en/content/articlelanding/2026/dd/d6dd00030d
- Ceder group research page: https://ceder.berkeley.edu/research-areas/autonomous-experimentation-for-accelerated-materials-discovery

### Burger mobile robot chemist
- Nature: https://www.nature.com/articles/s41586-020-2442-2
- PubMed: https://pubmed.ncbi.nlm.nih.gov/32641813
- C&EN: https://cen.acs.org/physical-chemistry/computational-chemistry/Robot-runs-almost-700-chemistry/98/i27
- Thesis: https://livrepository.liverpool.ac.uk/3087073/1/201173010_Feb2020.pdf
- Digital Discovery 2026 follow-up (mobile process chemist): https://pubs.rsc.org/en/content/articlelanding/2026/dd/d5dd00563a
- Chemistry World: https://www.chemistryworld.com/news/your-new-labmate-does-700-reactions-in-eight-days-and-its-a-robot/4012125.article

### Acceleration Consortium
- AC vision: https://acceleration.utoronto.ca/vision
- AC labs: https://acceleration.utoronto.ca/ac-labs-and-facilities
- $200M grant: https://web.cs.toronto.edu/news-events/news/u-of-t-receives-200-million-grant-to-support-acceleration-consortiums-self-driving-labs-research
- Matter Lab: https://www.matter.toronto.edu/basic-content-page/self-driving-lab
- Aspuru-Guzik LinkedIn: https://www.linkedin.com/posts/alanaspuru_self-driving-labs-are-changing-how-chemists-activity-7477199777479188482-sBAV
- Chemical Reviews 2024 survey: https://pubs.acs.org/doi/10.1021/acs.chemrev.4c00055
- Low-cost potentiostat: https://acceleration.utoronto.ca/news/low-cost-open-source-robotic-system-could-make-self-driving-labs-more-accessible-to-students-and-researchers

### ChemOS / Phoenix / BayBE / OLYMPUS
- ChemOS PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC7161969
- ChemOS PubMed: https://pubmed.ncbi.nlm.nih.gov/32298284
- ChemOS 2.0 chemrxiv: https://chemrxiv.org/doi/10.26434/chemrxiv-2023-v2khf
- ChemOS 2.0 ScienceDirect: https://www.sciencedirect.com/science/article/am/pii/S2590238524001954
- ChemOS 2.0 GitHub: https://github.com/malcolmsimgithub/ChemOS2.0
- ChemOS bio.tools: https://bio.tools/chemos
- Phoenics PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC6161047
- BayBE GitHub: https://github.com/emdgroup/baybe
- BayBE docs: https://emdgroup.github.io/baybe/0.13.2
- BayBE RSC paper: https://pubs.rsc.org/sign-in?returnUrl=%2Fdd%2Farticle%2F4%2F8%2F1991%2F888999%2FBayBE-a-Bayesian-Back-End-for-experimental
- BayBE PyCon DE 2025: https://2025.pycon.de/talks/TMBTYH
- BayBE Synthia integration: https://www.synthiaonline.com/resources/articles/baybe-ai-driven-process-optimization-for-synthia-user
- OLYMPUS GitHub: https://github.com/aspuru-guzik-group/olympus
- OLYMPUS IOP: https://iopscience.iop.org/article/10.1088/2632-2153/abedc8
- OLYMPUS enhanced: https://chemrxiv.org/doi/10.26434/chemrxiv-2023-74w8d
- BO benchmarking Nat Comm 2021: https://www.nature.com/articles/s41524-021-00656-9
- Race to the bottom (RSC 2024): https://pubs.rsc.org/dd/article/3/6/1086/804994/Race-to-the-bottom-Bayesian-optimisation-for

### Self-Driving Labs surveys / roadmap
- Chemical Reviews 2024 survey: https://pubs.acs.org/doi/10.1021/acs.chemrev.4c00055
- Digital Discovery 2026 SDL benchmarking: https://pubs.rsc.org/en/content/articlelanding/2026/dd/d5dd00337g
- Wiley 2023 SDL roadmap: https://advanced.onlinelibrary.wiley.com/doi/10.1002/aisy.202200331
- ORNL workshop: https://info.ornl.gov/sites/publications/Files/Pub227078.pdf
- Awesome SDL list: https://github.com/AccelerationConsortium/awesome-self-driving-labs
- American Academy Daedalus: https://www.amacad.org/publication/daedalus/ai-discovery-of-molecules-through-autonomous-laboratories
- NAE autonomous materials: https://www.nae.edu/340966/autonomous-experimentation-and-self-driving-labs-for-materials-synthesis-using-deposition-techniques
- IFP scaling SDLs: https://ifp.org/scaling-materials-discovery-with-self-driving-labs
- Chemcopilot SDL guide: https://www.chemcopilot.com/blog/self-driving-labs-the-rise-of-autonomous-chemical-discovery-in-2026

### ORCA (lab automation)
- HighRes ORCA open-source announcement: https://www.linkedin.com/posts/michaeltsalmi_orca-lab-automation-scheduler-is-open-activity-7231692378284212225-wwar
- (Disambiguation) ORCA quantum chemistry package OPI: https://pubs.acs.org/doi/10.1021/acs.jctc.5c02141
- ArIA LLM agent for ORCA simulations (chemrxiv): https://chemrxiv.org/doi/pdf/10.26434/chemrxiv.15002344
- LLMs for ORCA input generation: https://pubs.rsc.org/en/content/articlehtml/2025/dd/d4dd00366g

### Retrosynthesis
- AiZynthFinder GitHub: https://github.com/MolecularAI/aizynthfinder
- AiZynthFinder 4.0 PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC11112899
- AiZynthFinder docs: https://molecularai.github.io/aizynthfinder
- AiZynthFinder J Cheminf: https://link.springer.com/article/10.1186/s13321-020-00472-1
- ASKCOS Acc Chem Res 2025: https://pubs.acs.org/doi/10.1021/acs.accounts.5c00155
- ASKCOS arXiv: https://arxiv.org/html/2501.01835v1
- ASKCOS GitHub: https://github.com/askcosdevel/askcos
- IBM RXN Molecular Transformer ACS Cent Sci: https://pubs.acs.org/doi/10.1021/acscentsci.9b00576
- IBM RXN presentation PDF: http://ml4ms2019.aalto.fi/wp-content/uploads/2019/05/Schwaller_ibm_molecular_transformer_ps.pdf
- IBM RXN retrosynthesis PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC8152799
- IBM RXN transfer learning Nat Comm: https://www.nature.com/articles/s41467-020-18671-7
- IBM RXN disconnection-aware steering: https://research.ibm.com/publications/disconnection-aware-steering-of-retrosynthesis-transformer-to-facilitate-materials-design
- Chemformer GitHub: https://github.com/MolecularAI/Chemformer
- Chemformer IOP: https://iopscience.iop.org/article/10.1088/2632-2153/ac3ffb
- Chemformer chemrxiv: https://chemrxiv.org/doi/10.26434/chemrxiv-2021-v2pnn
- Chemformer retrosynthesis evaluation: https://pubs.acs.org/doi/10.1021/acs.jcim.3c01685
- Transformers in chemical synthesis PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC11821105

### LLM-for-Materials
- CrystaLLM GitHub: https://github.com/lantunes/CrystaLLM
- CrystaLLM Nature Comm: https://www.nature.com/articles/s41467-024-54639-7
- CrystaLLM arXiv: https://arxiv.org/abs/2307.04340
- CrystaLLM Chemistry World coverage: https://www.chemistryworld.com/news/gpt-based-ai-tool-predicts-inorganic-crystal-structures/4020685.article
- Cornell/Gomes mat-LLM-search: https://www.cs.cornell.edu/gomes/pdf/2025_gan_arxiv_matllmsearch.pdf
- Georgia Tech representations for crystal LLMs: https://repository.gatech.edu/bitstreams/7ef98930-7858-4940-b569-b67eafc97d72/download
- AI4Mat-ICLR-2025: https://sites.google.com/view/ai4mat/ai4mat-iclr-2025/accepted-work-ai4mat-iclr-2025
- ProtAgents PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC11235180
- ProtAgents arXiv: https://arxiv.org/abs/2402.04268
- ProtAgents OSTI: https://www.osti.gov/biblio/2372780
- MatAgent ICLR 2025: https://iclr.cc/virtual/2025/10000087
- MatAgent GitHub: https://github.com/adibgpt/MatAgent
- MARS phys.org Jan 2026: https://phys.org/news/2026-01-multi-agent-ai-robots-automate.html
- Multi-agent AI real-time science LinkedIn: https://www.linkedin.com/pulse/multi-agent-ai-enables-emergent-cognition-real-time-science-buehler-tmtce
- Accelerating materials via AI-agent integration (JMI): https://www.oaepublish.com/articles/jmi.2025.69

### Autonomous materials synthesis reviews
- chemrxiv review: https://chemrxiv.org/doi/10.26434/chemrxiv-2025-fk3r7
- RAPID 200 Argonne: https://www.youtube.com/shorts/D_4wIA3jvYU
- ORNL autonomous chemistry lab: https://www.ornl.gov/project/autonomous-chemistry-lab-accelerated-materials-discovery-and-innovation
- Stanford/Princeton LabOS² (Reddit coverage): https://www.reddit.com/r/singularity/comments/1t67t8b/stanfordprinceton_ai4s_unveils_labos%C2%B2_the_agentic
- Stanford MURI: https://onrmuri.stanford.edu/research
- ASU AI materials: https://news.engineering.asu.edu/2024/10/discovering-new-materials-using-ai-and-machine-learning
- Chemspeed AI lab: https://www.chemspeed.com/news/artificial-intelligence-driven-autonomous-laboratory-for-accelerating-chemical-discovery
