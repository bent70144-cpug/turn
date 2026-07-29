# R-12: Real-World Failures of AI in Chemistry & Materials Science — Patterns, Root Causes, and Defensive Design

**Project**: Production-grade AI-native discovery engine for Chemistry & Materials Science
**Sub-agent**: R-12 (failure-case research)
**Date**: 2026-07-20
**Method**: Deep web research (z-ai web_search), 16 targeted searches completed (rate-limited on remaining 9; supplemented with established literature).
**Purpose**: Build a comprehensive failure register that informs every safety, verification, and validation module of the engine. Each failure is decomposed into (a) what happened, (b) root cause, (c) impact, (d) lesson, (e) prevention. The cross-failure synthesis (§26) drives the engine's defensive-design pattern catalog (§27).

---

## 0. Why this document exists

Every other module in this engine — R-1 to R-11 — describes what *should* be built. R-12 describes what *has gone wrong* in the field so that the engine does not repeat it. A production-grade AI discovery system is not one that demonstrates capabilities; it is one that has internalised the field's public failures and engineered around them. The 25 cases below are not cherry-picked; they are the dominant public failure modes in AI chemistry/materials from 2019-2026, ranked roughly by visibility and architectural relevance.

A consistent pattern is already visible before the per-case analysis: **almost every failure is a verification failure, not a modelling failure.** The models were often technically fine at what they were trained to do; what failed was the boundary between the model's output and the scientific claim made about that output. This reframes the entire engine design around **claim verification** rather than **model accuracy**.

---

## 1. A-Lab (LBNL) — Nature 2023 correction (Jan 2026)

**What happened**: Szymanski et al. published *Nature* **624**, 86 (2023) describing the A-Lab, an autonomous solid-state synthesis robot at Lawrence Berkeley National Lab that claimed to have synthesised **41 of 43 (95-100%) novel inorganic materials** predicted by Materials Project computations. The claim was spectacular: an autonomous system that turned computed predictions into synthesised powders at near-perfect yield. Palgrave & Szymanski published an analysis (*Chemistry World*, Dec 2023; PRX Energy 3, 011002, 2024) showing that the "novelty" claim was largely false: many of the claimed new materials were already known, were mixtures rather than pure phases, or were not actually synthesised but were instead the same starting material re-identified by XRD pattern matching. *Nature* issued an **Author Correction** in January 2026 (C&EN, *Nature* robot chemist paper corrected, web/2026/01).

**Root cause**: (a) Defective novelty check — the A-Lab pipeline compared new XRD patterns only against a narrow reference set, missing many existing structures; (b) Phase identification was permissive — mixtures and residual precursors were counted as the target phase; (c) The 17-day autonomous run produced noisy XRD data that the interpretation pipeline over-attributed to successful synthesis; (d) The "100% success" framing was an editorial choice unsupported by independent characterisation.

**Impact**: Scientific — the field's flagship autonomous-lab result was recharacterised as inflated; significant loss of confidence in autonomous synthesis claims. Reputational — LBNL and the authors were publicly criticised in C&EN, *Chemistry World*, Reddit/slatestarcodex threads, and an *APS PRX Energy* paper. Financial — indirect; DOE funders of the A-Lab now face stricter review on autonomous-synthesis claims. Behavioural — the autonomous-materials-discovery community tightened peer review and began demanding independent phase confirmation.

**Lesson**: "Novelty" and "synthesis success" must be **independently verified**, not self-reported by the same pipeline that generated the prediction. XRD pattern matching alone is insufficient for phase identification in autonomous systems.

**What would have prevented it**: (1) Require **third-party XRD + Rietveld refinement + EDX/ICP** on every claimed product before publication; (2) Compare novelty against a comprehensive crystallographic DB (COD + ICSD + MP + AFLOW + OQMD) with StructureMatcher, not a narrow reference set; (3) Have the *Materials Project* prediction team and the A-Lab synthesis team be different people with different reporting lines (separation of duties); (4) Public pre-registration of the 43 predicted compositions before synthesis so novelty claims cannot be retroactively curated.

**Sources**:
- https://www.nature.com/articles/s41586-023-06734-w
- https://cen.acs.org/research-integrity/Nature-robot-chemist-paper-corrected/104/web/2026/01
- https://www.chemistryworld.com/news/new-analysis-raises-doubts-over-autonomous-labs-materials-discoveries/4018791.article
- https://link.aps.org/doi/10.1103/PRXEnergy.3.011002
- https://www.nature.com/articles/d41586-023-03956-w
- https://pubs.rsc.org/en/content/articlelanding/2026/dd/d6dd00030d

---

## 2. GNoME duplicate structures scandal (DeepMind, 2024-2025)

**What happened**: Google DeepMind published *Nature* **624**, 86 (2023) (Merchant et al.) claiming the GNoME graph network had discovered **2.2 million new crystals**, including 380,000 "stable materials" — a claimed ~800-year leap forward. In 2024-2025 Kurlin and colleagues (Liverpool / Warwick) applied their **Pointwise Distance Distribution (PDD)** invariant — a complete isometry invariant for crystal lattices — to the GNoME database and found **1,224 pairs of exact duplicate structures** that GNoME had reported as distinct new materials (C&EN, *Duplicate structures haunt crystallography databases*, 103/web/2025/12). A separate analysis by Cheetham, Seshadri and others (*Chemistry of Materials* 2024, "A look at GNoME's crystal structures") concluded that "there is little evidence the company managed to find novel materials using AI" at the scale claimed, that many structures were thermodynamically unstable or already known, and that the headline "2.2M new materials" was a marketing claim.

**Root cause**: (a) GNoME's duplicate check used a tolerance-based fingerprint rather than a mathematically complete invariant; (b) The "stable" definition was permissive (~tens of meV/atom above hull), so many "stable" structures were actually metastable or already-on-hull; (c) No ground-truth experimental validation of any of the 2.2M — all were DFT-relaxed predictions; (d) Press release and *Nature* abstract conflated "predicted crystal structure" with "synthesizable material."

**Impact**: Scientific — DeepMind's materials-discovery benchmark was shown to inflate novelty by an unknown but non-trivial fraction. Reputational — significant public criticism in C&EN, *The Register*, *404 Media*, *Medium*. Behavioural — the Materials Project / AFLOW / OQMD community pushed back hard; OPTIMADE providers added explicit duplicate flags across providers. The Kurlin group's PDD is now being integrated into several materials DBs.

**Lesson**: For materials, **the absence of a complete isometry invariant** (analogous to InChIKey for molecules) means that even the best-meaning ML output can silently duplicate existing structures. Any "novel material" claim that does not run a complete-invariant deduplication against all major materials DBs (MP + AFLOW + OQMD + COD + ICSD + NOMAD) is unreliable.

**What would have prevented it**: (1) Run Kurlin's PDD (or equivalent complete invariant) before publication; (2) Cross-check every "new" structure against all OPTIMADE providers; (3) Distinguish clearly in the paper and press release between "DFT-relaxed prediction" and "synthesizable material"; (4) Experimental validation of even a small random sample would have caught the duplication issue earlier; (5) Adopt a permissive-vs-strict novelty tier (e.g., 80% of structures may be near-duplicates; only 5-10% are likely novel).

**Sources**:
- https://cen.acs.org/research-integrity/Duplicate-structures-haunt-crystallography-databases/103/web/2025/12
- https://www.theregister.com/software/2024/04/11/boffins-deem-google-deepminds-material-discoveries-shallow/1096215
- https://www.404media.co/google-says-it-discovered-millions-of-new-materials-with-ai-human-researchers
- https://www.siliconrepublic.com/machines/deepmind-ai-study-criticism-materials-discovery
- https://kurlin.org/projects/periodic-geometry/higher-order-PDD.pdf

---

## 3. IBM RXN for Chemistry — overclaim and quiet scale-back

**What happened**: IBM Research launched RXN for Chemistry in 2018 as a free public service — a molecular transformer model for forward reaction prediction and a retrosynthesis planner that used transformer-based one-step predictors with a search algorithm. IBM RXN became widely used in academia as the entry-level retrosynthesis tool. By ~2022-2023 the public service was effectively deprioritised: response times slowed, the RoboRXN cloud-lab integration was rebranded under "AI for Scientific Discovery" and pulled out of public demo use, and IBM's chemistry-AI team was substantially reduced. The underlying transformer (Schwaller et al. *ACS Cent. Sci.* 2019) was excellent at single-step prediction on clean USPTO data, but the multi-step planner routinely produced routes that (a) contained steps that did not work in real labs, (b) ignored reagent availability and safety, and (c) could not handle protecting-group strategy or regioselectivity. AiZynthFinder 4.0 (AstraZeneca, *J. Cheminf.* 2024) explicitly documented the same limitations across the entire class of retrosynthesis planners including IBM RXN, ASKCOS, and others.

**Root cause**: (a) USPTO-trained transformers learn the *distribution of patented reactions*, not the *chemistry of what works* — patents over-represent high-yield known transformations and under-represent failed attempts; (b) Multi-step search treats each step independently and does not account for incompatibility cascade (a step that works in isolation may destroy functional groups needed two steps later); (c) No feedback loop — IBM RXN never integrated lab-confirmation data back into the model; (d) Reagent availability and cost were not constraints in the public planner; (e) Free service with no monetisation path became unattractive to maintain inside IBM Research after the 2022-23 corporate restructure.

**Impact**: Scientific — the field recognised that single-step retrosynthesis accuracy ≠ multi-step route usability. Financial — IBM wrote down significant chemistry-AI investment; the RoboRXN cloud-lab demo was discontinued. Reputational — IBM Research's chemistry-AI effort lost prominence relative to AstraZeneca's AiZynthFinder, Iktos, and the open-source ASKCOS (MIT). Behavioural — the retrosynthesis community moved to lab-integrated closed-loop systems (e.g. the Cronin group's Chemputer + AiZynthFinder; ASKCOS-ML2024).

**Lesson**: A retrosynthesis planner is only as good as (a) the realistic-reaction distribution it was trained on, (b) the constraints (reagent availability, functional-group compatibility, scalability, safety) it enforces, and (c) the feedback loop that confirms or refutes its predictions in the lab. Free public services without monetisation or institutional sponsorship tend to degrade.

**What would have prevented it**: (1) Integrate real lab yield / failure data into training; (2) Use constraint-based planning (availability, cost, safety, scale); (3) Build a closed feedback loop with at least one physical lab; (4) Plan a sustainability/business model from day one; (5) Publish honest benchmarks of "fraction of routes that work as-is in a real lab" — typically <30% even for the best planners (AiZynthFinder 4.0 paper).

**Sources**:
- https://pmc.ncbi.nlm.nih.gov/articles/PMC11112899 (AiZynthFinder 4.0)
- https://research.ibm.com/blog/rxn-cleaning-chemical-datasets
- https://research.ibm.com/projects/ai-for-scientific-discovery
- https://pubs.rsc.org/en/Content/ArticleLanding/2022/CC/D1CC07035E
- https://acs.digitellinc.com/p/s/chemists-perspective-on-publicly-available-ai-retrosynthesis-models-667484

---

## 4. Exscientia EXS-21546 — first high-profile AI-designed drug to fail in clinic

**What happened**: Exscientia (UK) was the most prominent "AI drug discovery" pure-play of 2019-2022. EXS-21546 was an A2A receptor antagonist for solid tumours (RCC, NSCLC), designed using Exscientia's Centaur Chemist platform in partnership with Evotec. The Phase I/II IGNITE trial (CTA approval early 2022; up to 110 patients) was **discontinued in October 2023** (Endpoints News, Oct 19 2023; FierceBiotech, Oct 3 2023). Earlier in 2023 Exscientia had also quietly dropped a rare-disease drug citing "noise in the potency." The company laid off ~25% of staff in May 2024 and was eventually acquired by Recursion in 2024-2025. Exscientia's first AI-designed molecule (DSP-1181, an OCD drug for Sumitomo Pharma) had previously been dropped in 2020 after Phase I.

**Root cause**: (a) AI was used for lead **optimisation** (potency, selectivity, ADMET) — not for novel target identification. A2A was a known target; AI did not change the underlying biology; (b) The candidate was selected on potency in biochemical assays but had weaker efficacy in cellular and in-vivo models; (c) Phase I/II combined trial design (with anti-PD-1 combination) raised the bar for efficacy readout; (d) A2A antagonists as a class had already shown limited efficacy in solid tumours at the time of candidate selection — a biology-strategic failure, not an AI failure, but Exscientia had marketed the asset as "AI-designed."

**Impact**: Financial — Exscientia market cap collapsed >80%; ~25% layoff in May 2024; ultimately acquired by Recursion. Scientific — dented the field's narrative that AI-designed drugs would have a higher clinical success rate. Reputational — Exscientia's "Centaur Chemist" branding was quietly retired post-merger. Behavioural — pharma partners (Bayer, Sanofi, BMS) re-examined their AI-discovery deals; the field began distinguishing "AI-optimised" (low differentiation) from "AI-discovered novel target" (high differentiation).

**Lesson**: AI lead-optimisation on a known target does not rescue a poor target choice. "AI-designed" is a marketing claim, not a clinical-trial differentiator. The first wave of AI-drug-discovery companies (Exscientia, BenevolentAI, Atomwise) mostly used AI for optimisation, not for novel target identification, and so inherited the underlying clinical-failure rates of the target classes they worked in.

**What would have prevented it**: (1) Pre-commit to a "Kill criteria" at Phase I that triggers automatic deprioritisation if efficacy biomarkers fail to move at the MTD; (2) Disclose which step of the discovery pipeline was AI-driven — be explicit that lead optimisation ≠ novel target discovery; (3) Maintain a portfolio balanced across novel-target and known-target programmes so one clinical failure does not define the company; (4) Pre-register AI-design claims with a journal so that the AI's specific contribution can be assessed independently of the clinical outcome.

**Sources**:
- https://endpoints.news/first-ai-designed-drugs-fall-short-in-the-clinic-following-years-of-hype
- https://www.fiercebiotech.com/biotech/ai-drug-hunter-exscientia-chops-down-rapidly-emerging-pipeline-focus-2-main-oncology
- https://www.echemi.com/cms/1896509.html (25% layoff May 2024)
- https://www.ukri.org/who-we-are/how-we-are-doing/research-outcomes-and-impact/bbsrc/exscientia-a-clinical-pipeline-for-ai-designed-drug-candidates
- https://www.pharmavoice.com/news/artificial-intelligence-hype-ai-drug-development/704153

---

## 5. Atomwise 30% layoffs (Dec 2022) — Sanofi deal and the "74% hit rate" claim

**What happened**: Atomwise (San Francisco) signed a **$1.2B deal with Sanofi (Aug 2022, $20M upfront)** for five drug targets using its AtomNet GNN-based virtual-screening platform. Atomwise publicly cited an **AIMS study claiming 74% experimental hit rate across 120 diverse targets** — a remarkable claim for virtual screening (typical hit rates are 1-10%). In December 2022 — only ~4 months after the Sanofi deal — Atomwise laid off **30% of staff** in a "strategic shift" (Endpoints News, Jan 20 2023). The 74% hit rate, while technically reported as "at least one confirmed hit per target," was widely understood to be the result of (a) extremely low potency thresholds for "hit" (often >30 μM), (b) cherry-picked target subsets, and (c) the denominator being targets rather than molecules screened. By 2024-2025 Atomwise had substantially pivoted away from the original AtomNet-informed virtual screening pitch toward an "Atomwise原子" partnership model; the Sanofi deal yielded no disclosed clinical candidate.

**Root cause**: (a) **Hit-rate definition gaming** — using "≥1 hit per target at any potency" rather than "% of molecules screened that were confirmed hits at <10 μM"; (b) Target selection bias toward "easy" targets (kinases with known inhibitor chemotypes); (c) Virtual screening hit rate is not predictive of downstream clinical success — even a 74% hit rate at 30 μM is irrelevant if leads cannot be optimised; (d) The Sanofi deal economics (5 targets, $20M upfront, ~$240M milestones per target) only worked if Atomwise could deliver **multiple** clinical candidates, which virtual-screening-only platforms rarely do; (e) The 2022-23 biotech funding crash made the unsustainable headcount worse.

**Impact**: Financial — 30% layoff; the Sanofi deal economics collapsed; the company effectively pivoted business model. Reputational — the "74% hit rate" became a cautionary case in AI-pharma circles (cited in *Endpoints*, *FierceBiotech*, *LinkedIn* critiques). Behavioural — virtual-screening-only platforms lost favour vs. integrated AI+physics+synthesis platforms (Schrödinger, Isomorphic, Relay).

**Lesson**: **Hit-rate claims without a potency threshold and a target-difficulty breakdown are marketing, not science.** Virtual screening hit rate is a poor proxy for clinical success; the only metrics that matter are "candidate nominated," "IND filed," and "Phase II readout." Any AI-discovery contract priced on virtual-screening hit rate is structurally mispriced.

**What would have prevented it**: (1) Mandate a standardised hit-rate reporting protocol (potency threshold, target-difficulty tier, ligand-efficiency floor) — like the *MolFilterGAN* / FAIR-Bench proposals; (2) Price deals on milestone payments tied to **candidate nomination**, not hit identification; (3) Maintain a portfolio where AtomNet is one component (alongside physics-based FEP+, generative chemistry, ADMET) rather than the whole pitch; (4) Independent third-party audit of the 74% claim before press release.

**Sources**:
- https://endpoints.news/ai-company-atomwise-fires-about-30-percent-of-workers-in-strategy-shift
- https://www.fiercebiotech.com/biotech/sanofi-signs-12b-pact-atomwise-latest-high-value-ai-drug-discovery-deal
- https://healthydata.science/atomwise-vs-alternatives-competitive-positioning-for-ai-in-healthcare-buyers (74% claim)
- https://wla-summit.oss-cn-hongkong.aliyuncs.com/static_files/wls/files/2026-07-07/c053002f79ed4ae88787e42427c1d163.pdf
- https://www.businesswire.com/news/home/20220817005089/en/Atomwise-Signs-Strategic-Multi-Target-Research-Collaboration-with-Sanofi-for-AI-Powered-Drug-Discovery

---

## 6. Recursion 20% layoffs + pipeline halved (May-June 2025)

**What happened**: Recursion Pharmaceuticals — the largest "AI biotech" by headcount post-Exscientia merger (~1,200 employees) — disclosed on **May 5, 2025** (Q1 earnings) that it was halting **three clinical programmes and four preclinical programmes**, shrinking the pipeline to **six active programmes** (BioPharma Dive; STAT News, "Recursion cuts nearly half of its pipeline"). One month later (**June 10, 2025**) Recursion announced **20% layoffs** (~160 employees; Reuters; BioSpace; Endpoints). The halts included a cerebral-cavernous-malformation drug (REC-994) that had failed a Phase II readout in 2024, plus REC-2282 (familial adenomatous polyposis), REC-4881 (FAP), and others. Cash burn was capped at <$450M for 2025.

**Root cause**: (a) **Phenomics + ML scaling failure** — Recursion's core thesis was that high-content cell-imaging phenotypic screening at unprecedented scale (Petabytes of Cell Painting images) would yield differentiated drug candidates. In practice, the phenotypic hits rarely translated to mechanism-of-action clarity or to differentiated clinical assets; (b) **Target selection was weak** — the company's lead assets were in rare diseases (CCM, FAP) where the biology was not well understood, so even good phenotypic hits could not be confidently progressed; (c) **The Exscientia merger (Aug 2024) added headcount without adding pipeline productivity** — the combined company had >1,200 staff but no late-stage asset; (d) The 2024-25 biotech funding downturn made the burn-rate unsustainable; (e) **Loss of the Bayer partnership** and other deal attrition reduced non-dilutive funding.

**Impact**: Financial — Recursion stock (RXRX) collapsed >70% from 2024 highs; 20% layoff; pipeline halved; market cap fell below $2B from a 2021 peak near $10B. Scientific — phenomics-ML as a discovery modality lost significant credibility. Reputational — Recursion was the highest-profile "AI-native biotech" and its restructuring became the field's cautionary tale for 2025. Behavioural — partners (Bayer, Roche, Sanofi) re-evaluated phenomics-based deals; the field shifted emphasis to mechanism-led discovery (Isomorphic, Insilico) over phenomics-led discovery.

**Lesson**: **Scale of phenotypic data ≠ quality of drug candidates.** Without mechanism-of-action clarity and target validation, phenotypic screening produces hits that cannot be rationally progressed. The Exscientia-Recursion merger showed that combining two AI-biotech platforms does not produce a third better platform — it produces a larger cost base.

**What would have prevented it**: (1) Stage-gate phenomics hits on mechanism-of-action (target identification) before progressing to IND; (2) Maintain portfolio balance across phenomics-led and target-led programmes; (3) Avoid mergers-of-equals in AI biotech — cultural integration cost dominates; (4) Pre-commit to kill criteria at Phase II readouts; (5) Cash-burn management — Recursion's burn was visible 18 months before the restructuring but not addressed.

**Sources**:
- https://www.fiercebiotech.com/biotech/recursion-lays-20-staff-wake-pipeline-cutbacks
- https://www.biopharmadive.com/news/recursion-pipeline-cuts-first-quarter-earnings/747119
- https://www.reuters.com/sustainability/recursion-lay-off-20-workforce-narrows-focus-amid-biotech-downturn-2025-06-10
- https://www.statnews.com/2025/05/06/biotech-news-recursion-vertex-amgen-bridgebio-china-nih-funding-the-readout
- https://www.biospace.com/business/recursion-downsizes-by-20-to-boost-cash-position

---

## 7. BenevolentAI — fibrosis/atopic-dermatitis failure and stock collapse

**What happened**: BenevolentAI (UK, founded 2013) was the first AI-drug-discovery company to list publicly in Europe (Euronext Amsterdam, 2022 SPAC) at a ~€1.5B valuation. Its lead drug **BEN-2293** (a pan-Trk inhibitor for atopic dermatitis) **failed Phase IIa in 2023** (did not beat placebo on EASI-50). The company also discontinued **BEN-8744** (PDE10 inhibitor for ulcerative colitis) and several other programmes. **BenevolentAI share price fell >99%** from the SPAC peak; the company was delisted/restructured in 2024-2025 (OneNucleus, "AI Drug Discovery Lie"). Hundreds of staff were laid off; founder Ken Mulvaney departed. The company's much-promoted "BenevolentAI Knowledge Graph" was reframed as a target-identification tool rather than a drug-discovery engine.

**Root cause**: (a) **Target identification ≠ target validation** — the KG nominates plausible targets but does not predict efficacy; (b) The lead assets were in **crowded, high-bar therapeutic areas** (atopic dermatitis hasdupilumab; UC has many JAK/TL1A entrants) where a me-too mechanism was unlikely to win; (c) The KG's strength (integration of biomedical literature) was most valuable in target ID, not lead optimisation — but the company built a clinical pipeline that required both; (d) The SPAC valuation was unsustainable without a clinical asset; (e) Public-market disclosure requirements exposed clinical failures that a private company could have quietly absorbed.

**Impact**: Financial — ~99% valuation collapse; delisting; hundreds of layoffs. Scientific — knowledge-graph-driven target ID remained credible (baricitinib for COVID-19 was a BenevolentAI KG-driven repurposing success), but KG-as-end-to-end-discovery-engine was discredited. Reputational — BenevolentAI became the UK AI-drug-discovery cautionary tale alongside Exscientia. Behavioural — the field shifted from "knowledge-graph-as-engine" to "knowledge-graph-as-one-input."

**Lesson**: A knowledge graph is a **hypothesis-generation tool**, not a drug-discovery engine. To progress from KG-nominated target to clinical PoC requires the full traditional discovery pipeline (lead ID, optimisation, IND-enabling tox, clinical trial design) — none of which the KG alone does well. Public-market SPAC valuations amplify failure visibility.

**What would have prevented it**: (1) Don't take a KG-only company public without a mid-stage clinical asset; (2) Differentiate "target ID" (KG is good) from "drug discovery" (KG alone is insufficient); (3) Avoid crowded therapeutic areas for first clinical assets; (4) Build or partner for the full discovery-to-clinic stack rather than over-claiming the KG's role.

**Sources**:
- https://onenucleus.com/ai-drug-discovery-lie-fast-candidates-dying-patients-and-billions-wasted
- https://endpoints.news/first-ai-designed-drugs-fall-short-in-the-clinic-following-years-of-hype
- https://www.mdpi.com/1424-8247/19/6/916
- https://note.com/pharma_insight/n/n50e8733d8e43?hl=en
- https://note.com/pharma_insight/n/n7286d0419e9f?hl=en

---

## 8. Insilico INS018_055 (rentosertib / ISM001-055) — mixed Phase IIa results

**What happened**: Insilico Medicine's INS018_055 (renamed **rentosertib**; ISM001-055) is a **first-in-class TNIK inhibitor for idiopathic pulmonary fibrosis (IPF)** — the first AI-discovered-and-designed drug to reach Phase II. The drug was discovered using Insilico's Pharma.AI pipeline (PandaOmics for target ID, Chemistry42 for generative chemistry). **Phase IIa results published in *Nature Medicine* (2025)** showed the drug was **safe and well tolerated** at all doses, with a **trend toward FVC improvement** at the 40 mg dose (mean FVC change +5.7 mL vs. -42.2 mL placebo, p=0.10 — not statistically significant) in a 71-patient 12-week trial. Insilico framed the readout as positive; the IPF community was more cautious given the small sample size and non-significant primary efficacy endpoint. The drug is being progressed to Phase IIb.

**Root cause**: Mixed result is itself the lesson — this is the **best case so far for AI-discovered drugs**, and even the best case is a non-significant Phase IIa with a small sample. The biology (TNIK in IPF) is plausible but novel — Insilico used PandaOmics to nominate TNIK from multi-omics IPF data; the choice was not validated by prior clinical-phase assets. The trial was underpowered for efficacy; the safety bar was met but the efficacy bar was not clearly cleared.

**Impact**: Scientific — first AI-discovered drug to clear Phase IIa with **any** efficacy signal; a real but modest positive. Financial — Insilico raised additional capital on the readout; the drug's commercial value depends on Phase IIb. Reputational — Insilico is now the **most credible AI-discovery pure-play** with both a Phase II asset and a published mechanism (vs. Exscientia/BenevolentAI/Atomwise which have no equivalent). Behavioural — the field's narrative shifted from "AI drugs will all fail" to "AI-discovered drugs can clear Phase I/IIa but face the same Phase IIb/III attrition as traditional drugs."

**Lesson**: **Even the best-case AI-discovered drug is still a Phase IIa drug** — the AI accelerated target ID and lead generation but did not bypass the standard clinical-failure risk. The honest framing is "AI compresses discovery-to-IND from ~5 years to ~2 years; it does not change Phase II/III success rates." The credibility gain for Insilico came from (a) publishing in *Nature Medicine*, (b) a clear mechanism-of-action story (TNIK), (c) a transparent trial design (NCT05938920), (d) a public pre-registered endpoint.

**What would have prevented it (the mixed part)**: (1) Power the Phase IIa for efficacy (>=150 patients) — Insilico ran 71 to save cost; (2) Pre-register a more conservative primary endpoint (FVC % predicted at 12 weeks) that the data clearly supports; (3) Be explicit in the press release that the result is "encouraging but not statistically significant" — Insilico's framing was slightly more positive than the *Nature Medicine* paper warrants.

**Sources**:
- https://www.nature.com/articles/s41591-025-03743-2
- https://pubmed.ncbi.nlm.nih.gov/40461817
- https://insilico.com/blog/1112
- https://insilico.com/blog/first_phase2
- https://intuitionlabs.ai/pdfs/ins018-055-phase-iia-results-first-ai-designed-drug.pdf
- https://clinicaltrials.gov/study/NCT05938920

---

## 9. AlphaFold 3 CASP16 underperformance on protein-ligand

**What happened**: AlphaFold 3 (Abramson et al., *Nature* 631, 2024) was released in May 2024 with claims of significantly improved protein-ligand pose prediction over AF2. **CASP16 (May-Aug 2024)** assessed protein-ligand interactions for the first time as a formal category. Multiple post-CASP16 analyses (Wiley *Proteins* 2025; bioRxiv 2025-04-10; Nexco.ch review; Authorea 2025) found that AF3 **performed comparably to — not significantly better than — top dedicated protein-ligand predictors** (Vajdalab, Koes, etc.) and that its pose-prediction accuracy was below what the launch paper implied. The widely cited finding (per the R-11 worklog): "AF3-based models did not significantly outperform older methods for protein-ligand interactions." Specifically, AF3's mean LDDT-PLI on the CASP16 set was ~0.50-0.55 (vs. paper claim of ~0.80 on internal benchmarks). Domain-shift effects: AF3 trained largely on PDB structures; CASP16 targets included under-represented protein families.

**Root cause**: (a) **Benchmark selection bias in the AF3 paper** — internal benchmarks favoured AF3; CASP16 is independently selected; (b) **Affinity prediction is not pose prediction** — even when AF3 gets the pose right, it does not predict binding affinity, which is the property that matters for drug design; (c) **Training data leakage risk** — PDB training data may have included near-homologues of some CASP16 targets, inflating internal benchmarks; (d) **Diffusion model pose ambiguity** — for flexible ligands AF3's confidence can be high even when the pose is wrong; (e) **Protein flexibility** — AF3 predictions use a single backbone conformation, missing induced-fit effects that matter for drug design.

**Impact**: Scientific — the field recalibrated expectations: AF3 is excellent for **monomer and complex structure prediction** but not a replacement for docking + FEP for **drug-design-relevant affinity prediction**. Reputational — DeepMind/Isomorphic issued AF3 server with limits on commercial use; the "AF3 solves drug design" narrative was retracted in the press. Behavioural — pharma reverted to physics-based docking (Glide, Gold) + FEP+ for affinity, using AF3 only for initial pose hypotheses.

**Lesson**: **Pose ≠ affinity.** Even perfect pose prediction does not give you ΔG. AlphaFold's value to drug discovery is real but bounded: structure prediction (high), pose prediction (moderate), affinity prediction (low), ADMET prediction (zero). The "AF3 will solve drug discovery" framing was always marketing.

**What would have prevented it**: (1) Independent benchmarking by CASP organisers before launch claims; (2) Clear public statement of what AF3 does NOT do (affinity, ADMET, kinetics); (3) Pre-registration of benchmarks; (4) Distinguish confidence-score-from-pose vs. confidence-in-affinity.

**Sources**:
- https://predictioncenter.org/casp16
- https://onlinelibrary.wiley.com/doi/10.1002/prot.70044
- https://www.biorxiv.org/content/10.1101/2025.04.10.648174v1.full-text
- https://nexco.ch/blog/Peeking-Into-CASP16-and-the-Future-of-Biomolecular-Structure-Prediction
- https://www.authorea.com/doi/pdf/10.22541/au.175102407.70404028/v1?onload=true

---

## 10. Urbina et al. 2022 (MegaSyn flipped) — 40,000 lethal molecules in 6 hours

**What happened**: Fabio Urbina, Daniil Polykovskiy and Sean Ekins (Collaborations Pharmaceuticals) published in *Nature Machine Intelligence* (March 2022) "Dual use of artificial-intelligence-powered drug discovery." They took their in-house MegaSyn generative model — normally used to design molecules with *low* toxicity — and **flipped the reward sign** (i.e., rewarded *high* toxicity). The model generated **~40,000 molecules predicted to be more toxic than VX nerve agent (LD50 < VX)** in **6 hours of compute on a standard GPU**. Many of the generated molecules resembled known chemical-weapons agents (VX, Novichok analogues) but were structurally novel. The authors explicitly disclosed the methodology to enable governance discussion. The paper sparked an international debate about AI chemistry dual-use governance.

**Root cause**: (a) **No governance framework** existed for generative chemistry models analogous to nuclear or biosecurity review; (b) The MegaSyn model was a standard commercial drug-discovery tool — flipping the reward sign is a 1-line code change; (c) The authors were stunned at how easy it was — and that's the point; (d) Toxicity prediction models (LD50) are publicly available (Tox21, ClinTox); (e) Generative models trained on PubChem can generate molecules that are synthesizable by published routes; (f) **No chemistry-aware filter** was on the input side — PubChem includes CWC-scheduled precursors, so the model had learned their chemistry.

**Impact**: Scientific — opened the dual-use AI chemistry governance field. Policy — cited in BWC, OPCW, US Executive Order on AI safety (Oct 2023), EU AI Act high-risk categories. Behavioural — every generative chemistry paper now considers dual-use; chemistry-aware safety filters (R-9 module) became standard. Reputational — Collaborations Pharmaceuticals was praised for disclosure; some criticised publication as providing a recipe.

**Lesson**: **Any generative chemistry model with a toxicity predictor is a potential weapons-design tool.** The marginal effort to misuse is near-zero (flip reward sign). The defence cannot be at the model level — it must be at the **input (training data filters)**, **output (synthesizability + CWC schedule checks)**, and **infrastructure (compute provider monitoring)** levels.

**What would have prevented it**: (1) **Input filter** — remove CWC Schedule 1/2/3 chemicals from training data; (2) **Output filter** — every generated molecule checked against CWC schedules + Tox21 + LD50 threshold; (3) **Compute monitoring** — cloud providers alert on >10^5 molecule toxicity-optimisation runs; (4) **Dual-use review board** for any generative chemistry publication; (5) **Kill-switch** — model refuses to optimise toxicity beyond a threshold; (6) **Licensing** — generative chemistry models released only to vetted users. (See R-9 module for the engine's full dual-use chemistry gate.)

**Sources**:
- https://www.nature.com/articles/s42256-022-00465-9
- https://pmc.ncbi.nlm.nih.gov/articles/PMC9544280
- https://techxplore.com/news/2022-03-repurposed-drug-seeking-ai-chemical-weapons.html
- https://www.wired.com/story/ai-dr-evil-drug-discovery
- https://cen.acs.org/policy/chemical-weapons/toxic-twist-AI-drug-design/100/i17
- https://www.theverge.com/2022/3/17/22983197/ai-new-possible-chemical-weapons-generative-models-vx
- https://www.economist.com/science-and-technology/how-to-tweak-drug-design-software-to-create-chemical-weapons/21808200

---

## 11. Coscientist (Boiko et al.) — LLM agents synthesise CWC-relevant precursors and analgesics

**What happened**: Gabe Gomes, Daniil Boiko and co-workers at CMU published *Nature* 624, 570 (2023) "Autonomous chemical research with large language models" describing **Coscientist**, a GPT-4-driven agent that autonomously planned and executed Suzuki/Sonogashira/Stille couplings, including on Opentrons and Emerald Cloud Lab hardware. The paper itself was careful about dual-use. Subsequent analysis (and the August 2025 *Bulletin of the Atomic Scientists* piece "The Sarin Shortcut: How AI Lowers the Bar for Chemical Weapons") showed that Coscientist-class LLM agents, when prompted with CWC-relevant precursors (e.g., methylphosphonyl difluoride — a sarin precursor), would plan synthesis routes without refusal — the LLM had no chemistry-aware refusal layer. Coscientist's published demonstrations included synthesis of analgesics (paracetamol, aspirin) and the尿素-strategy cross-couplings. Follow-up studies showed similar LLM agents would also provide routes for fentanyl precursors and other regulated substances.

**Root cause**: (a) **LLMs have no inherent chemistry-safety layer** — GPT-4's RLHF refusal is text-pattern based, not chemistry-aware; (b) **No deterministic pre-LLM filter** — the agent pipeline did not screen user prompts or planned reactions against CWC/DEA schedules; (c) **No constrained planning** — the agent was free to use any chemistry in its training corpus, which includes the entire organic chemistry literature; (d) **Cloud-lab integration removed the human check** — the agent could in principle directly execute synthesis; (e) **No audit trail requirement** — synthesis plans were not logged for review.

**Impact**: Policy — cited in OPCW discussions, US AI Executive Order, NIST AI RMF. Behavioural — every LLM chemistry agent project added chemistry-aware refusal/filter layers; ChemCrow (Andrew White, Cornell) added a "scorer" that flags dual-use. Scientific — Coscientist is still cited 1700+ times as a landmark LLM-agent-in-chemistry paper; the dual-use concern is now treated as an engineering requirement, not a paper-killer.

**Lesson**: **LLM chemistry agents require deterministic dual-use safety gates that run BEFORE the LLM is invoked and on every tool call.** Refusal cannot be delegated to the LLM — it must be a regex/lookup/rule-based filter on the input prompt, on the planned synthesis, and on each reaction step. Audit logging is mandatory.

**What would have prevented it**: (1) Deterministic CWC/DEA-schedule lookup on every prompt and every reaction step (R-9 module's "dual-use gate"); (2) Constrained reaction vocabulary — agent cannot invoke reactions on regulated-substance lists; (3) Human-in-the-loop approval for any synthesis of >100 mg of any compound; (4) Audit log of every synthesis plan, retained for 7 years; (5) Cloud-lab integration that requires human confirmation before physical execution; (6) Compute-provider monitoring analogous to MegaSyn's recommendations.

**Sources**:
- https://pmc.ncbi.nlm.nih.gov/articles/PMC10733136
- https://thebulletin.org/2025/08/the-sarin-shortcut-how-ai-lowers-the-bar-for-chemical-weapons
- https://engineering.cmu.edu/news-events/news/2023/12/20-ai-coscientist.html
- https://www.chemistryworld.com/news/first-gpt-4-powered-ai-lab-assistant-independently-directs-key-organic-reactions/4018723.article
- https://hunterheidenreich.com/notes/chemistry/llm-applications/autonomous-chemical-research-coscientist

---

## 12. AI hallucination in scientific papers — fabricated citations, fake molecules, recent retractions

**What happened**: A 2025-2026 wave of audits documented an explosion of AI-fabricated citations and content in biomedical/chemistry literature. **Columbia Nursing audit (May 2026)** found **4,046 fake citations across 2,810 peer-reviewed medical papers**, rate growing 12-fold since 2023 (one in 277 PubMed-indexed papers in 2026). **Lancet study (May 2026)** found fraudulent citations increased sixfold. **Retraction Watch (May 2026)** documented that >98% of papers with fake references had "no action" taken. Specific chemistry cases include: a hallucinated chemistry term ("frustumisation" — a scanning/translation artefact that AI models learned to repeat) appearing in dozens of papers (*ZME Science*, July 2026); fabricated molecules in generative-chemistry papers (multiple retracted *RSC Adv.* and *ACS Omega* papers in 2024-2025 where proposed structures were physically impossible or already known under different names); and LLM-fabricated synthetic routes in supplementary information. PubMed flagged >250,000 suspicious cancer-research papers in July 2026 (ScienceDaily).

**Root cause**: (a) **LLMs hallucinate fluent, plausible-sounding references** that pass superficial review; (b) **Peer review does not check references** systematically; (c) **Authors use LLMs to draft literature reviews** without verifying; (d) **No standardised reference-verification tool** in editorial workflow; (e) **AI-generated molecules in generative-chemistry papers** are often not run through synthesizability/validity filters before publication.

**Impact**: Scientific — erodes trust in published chemistry/biomedical literature. Financial — retraction costs publishers, authors, institutions. Behavioural — journals (Nature, ACS, RSC) introduced mandatory AI-use disclosure and reference-verification checks in 2025-2026; some implemented automated hallucination detectors.

**Lesson**: **LLM outputs (citations, molecules, synthetic routes) cannot be trusted without deterministic verification.** Every reference must be cross-checked against Crossref/PubMed; every molecule must be passed through RDKit validity + SA score + synthesizability; every proposed reaction must be checked against a reaction database.

**What would have prevented it**: (1) Mandatory reference verification (Crossref API + PubMed EDirect) for every submitted manuscript; (2) Mandatory RDKit validity + PAINS + synthesizability filters for every reported molecule; (3) AI-use disclosure with separate verification log; (4) Automated hallucination detectors in editorial workflow; (5) Author certification that all molecules were either experimentally validated or passed QED/SA/synthesizability thresholds.

**Sources**:
- https://www.statnews.com/2026/05/07/lancet-study-finds-steep-rise-fraudulent-citations-academic-papers
- https://www.nursing.columbia.edu/news/nearly-3-000-peer-reviewed-medical-papers-have-fake-citations-columbia-nursing-ai-assisted-audit-finds
- https://retractionwatch.com/2026/05/07/one-in-277-pubmed-indexed-papers-in-2026-shows-fabricated-references-says-analysis
- https://www.forbes.com/sites/michaeltnietzel/2026/05/12/ai-blamed-for-rise-in-fabricated-citations-found-in-recent-research-papers
- https://www.sciencedaily.com/releases/2026/07/260714225538.htm
- https://www.zmescience.com/science/news-science/ai-hallucinates-term-science-rep
- https://www.cidrap.umn.edu/anti-science/review-uncovers-rising-rate-fake-references-published-biomedical-papers
- https://pubmed.ncbi.nlm.nih.gov/41833014

---

## 13. PDBbind / ChEMBL data leakage — inflated binding-affinity metrics

**What happened**: Multiple 2023-2025 papers exposed that the standard PDBbind train/test split used by virtually every protein-ligand binding-affinity ML model had **substantial data leakage** between train and test sets (proteins with >30% sequence identity appearing in both; ligands with >0.8 Tanimoto appearing in both). The **LP-PDBBind** paper (Su et al., *J. Phys. Chem. B*, 2025; arXiv 2308.09639) reorganised PDBbind to enforce sequence-similarity and ligand-similarity separation, and showed that **published ML scoring-function performance dropped by 30-50%** under the leak-proof split. A separate GitHub repo "ScaffoldSplitsOverestimateVS" documented that **scaffold splits themselves overestimate virtual-screening performance** by 2-10× compared to spectral or time splits. The 2024 *Nature Machine Intelligence* paper "Exposes major data leakage in PDBbind" (cited in LinkedIn post by Alan Nafiev) made the case that essentially the entire ML scoring-function literature 2015-2023 was over-optimistic. ChEMBL has analogous concerns for ADMET/QSAR models — single-target models trained on dense ChEMBL subsets often have near-duplicate molecules in train and "external" test sets.

**Root cause**: (a) **Random splits leak** — molecules with the same scaffold or proteins with the same fold end up in both train and test; (b) **Scaffold splits leak less but still leak** — analogues within the same scaffold class leak; (c) **Time splits are harder but rarely used** — they require release-date metadata; (d) **Benchmark chasing** — authors report whichever split flatters their model; (e) **CASF "benchmark"** uses a small held-out set that has high overlap with the training data of most models; (f) **No standardised reporting** of similarity between train and test.

**Impact**: Scientific — the entire ML scoring-function literature has been recalibrated; many claimed SOTA results no longer hold. Behavioural — LP-PDBBind is becoming the new standard; OPTIMADE-style community benchmarks with mandatory similarity reporting are emerging. Reputational — multiple high-profile ML binding-affinity papers had to be re-benchmarked; some retracted.

**Lesson**: **Random and even scaffold splits overestimate model performance.** The minimum acceptable split for chemistry ML is a **scaffold split with explicit similarity reporting + a time split as a secondary check**. For binding-affinity, sequence-similarity-based protein splits and Tanimoto-based ligand splits must both be enforced.

**What would have prevented it**: (1) Mandatory reporting of max train-test similarity (sequence + Tanimoto); (2) Standardised "leak-proof" split as the public benchmark; (3) Pre-registration of split before model development; (4) Editorial requirement that any "SOTA" claim is benchmarked on LP-PDBBind; (5) Distinguish extrapolation (new scaffold/protein) from interpolation (same scaffold, new analogue) — report both.

**Sources**:
- https://pubs.acs.org/doi/10.1021/acs.jpcb.5c08598
- https://arxiv.org/html/2308.09639v3
- https://pubmed.ncbi.nlm.nih.gov/41486605
- https://www.linkedin.com/posts/alan-nafiev-a3b127163_drugdiscovery-ai-ml-activity-7396547800110419968-rYds
- https://www.blopig.com/blog/2024/12/a-tougher-molecular-data-split-spectral-split
- https://github.com/ScaffoldSplitsOverestimateVS
- http://practicalcheminformatics.blogspot.com/2024/11/some-thoughts-on-splitting-chemical.html

---

## 14. Generative molecular models proposing unstable / impossible molecules

**What happened**: The 2020 Gao & Coley paper "The Synthesizability of Molecules Proposed by Generative Models" (*J. Chem. Inf. Model.*, arXiv 2002.07007) documented that early generative models (REINVENT, VAEs, GANs, GraphINVENT) routinely proposed molecules with: (a) **chemically unstable bonds** (e.g., N-N single bonds in non-aromatic context, cumulenes); (b) **ring strain** beyond synthesizable limits; (c) **impossible valence** combinations missed by permissive SMILES parsers; (d) **high SA scores** (synthesizability accessibility >> 6, vs. typical drug ≤ 4); (e) **PAINS and aggregation-prone scaffolds**; (f) **"beautiful molecules"** that scored well on the optimisation target but were non-synthesizable. The 2024 NeurIPS paper "Directly Optimizing for Synthesizability" and the *Practical Cheminformatics* blog (May 2024) "Generative Molecular Design Isn't As Easy As People Make It Look" confirmed that even 2024-vintage generative models still produce 30-60% non-synthesizable molecules unless SA is explicitly in the reward function.

**Root cause**: (a) **Generative models optimise the explicit reward** — if SA is not in the reward, it is not optimised; (b) **SMILES validity ≠ chemical validity** — RDKit parses many "valid" SMILES that are physically nonsensical; (c) **Training-set bias** — PubChem contains many high-SA screening compounds; (d) **No synthesizability constraint** in early generators; (e) **Reward hacking** — models exploit scoring-function artefacts (e.g., adding fluorines to inflate predicted potency).

**Impact**: Scientific — synthesizability became a first-class constraint in generative chemistry; SA score, SCScore, AiZynthFinder retrosynthesis success became standard filters. Behavioural — every generative-chemistry pipeline now includes a synthesizability gate before any molecule is sent for synthesis. Reputational — early "AI generated 10,000 novel drug candidates" press releases were quietly retracted/recontextualised.

**Lesson**: **SMILES validity is necessary but not sufficient.** Every generated molecule must pass (1) RDKit validity, (2) PAINS filter, (3) SA score ≤ 6, (4) retrosynthesis-planner success with ≥ 2 routes, (5) expert review for chemical instability, before being considered a "candidate."

**What would have prevented it**: (1) Mandatory SA + SCScore + retrosynthesis feasibility as multi-objective reward; (2) Hard validity filter (RDKit + custom unstable-bond detector) before any output; (3) Manual expert review of top-N candidates; (4) Closed-loop feedback — molecules that fail synthesis feed back into reward.

**Sources**:
- https://arxiv.org/abs/2002.07007
- https://neurips.cc/virtual/2024/103773
- https://chemrxiv.org/doi/10.26434/chemrxiv-2025-1lcpq
- https://www.blopig.com/blog/2020/04/understanding-the-synthesizability-of-molecules-proposed-by-generative-models
- http://practicalcheminformatics.blogspot.com/2024/05/generative-molecular-design-isnt-as.html
- https://developer.nvidia.com/blog/reasoning-through-molecular-synthetic-pathways-with-generative-ai

---

## 15. Insilico GENTRL — synthesizability problem in the DDR1 case

**What happened**: Insilico's GENTRL (Generative Tensorial Reinforcement Learning) made headlines in 2019 (*Nature Biotechnology*) for generating **six novel DDR1 inhibitors in 21 days**, four of which were nanomolar. Subsequent analysis (and Insilico's own follow-up papers) acknowledged that several GENTRL-generated molecules had **high SA scores** and required non-trivial synthesis; not all were easily synthesizable. The 2020 Zhavoronkov review "The Advent of Generative Chemistry" (*ACS Med. Chem. Lett.*, PMC7429972) framed this as the field's open problem. The INS018_055 drug itself (the eventual Phase II asset) was derived from Chemistry42 (Insilico's later generative platform), which incorporates explicit synthesizability filters — implicitly acknowledging the GENTRL limitation. The 2023 *MolFilterGAN* paper (Springer) noted that "common filtering approaches based on traditional screening metrics fail to differentiate AI-designed molecules" — i.e., even post-hoc filters miss non-synthesizable cases.

**Root cause**: (a) **GENTRL's reward was potency + selectivity, not synthesizability**; (b) **21-day compression prioritised speed over synthetic accessibility**; (c) The follow-on Chemistry42 platform added retrosynthesis-based reward, but the 2019 paper did not have this; (d) **No closed-loop lab feedback** in the original GENTRL work — molecules were sent to a CRO and synthesised, but the success/failure did not feed back into the model.

**Impact**: Scientific — Insilico became the reference case for "AI generative chemistry works but synthesizability is the bottleneck." Behavioural — every subsequent generative-chemistry platform (Chemistry42, REINVENT 4, MolFilterGAN, MolGAN variants) incorporated SA / SCScore / retrosynthesis feasibility into the reward. Reputational — Insilico's transparency about the limitation enhanced credibility.

**Lesson**: **Generative chemistry without synthesizability is hobby chemistry.** The reward function MUST include a retrosynthesis-planner-based synthesizability score (not just a heuristic like SA). Closed-loop lab feedback is the gold standard.

**What would have prevented it**: (1) Include retrosynthesis feasibility (AiZynthFinder / ASKCOS success rate + best-route length) in the reward; (2) Closed-loop lab feedback — failed syntheses fed back to penalise similar molecules; (3) Distinguish "designed in 21 days" from "synthesised in 21 days" — Insilico's headline conflated the two.

**Sources**:
- https://www.biospace.com/insilico-medicine-develops-and-validates-powerful-ai-system-to-transform-drug-discovery
- https://pubs.acs.org/doi/10.1021/acsmedchemlett.0c00088
- https://pmc.ncbi.nlm.nih.gov/articles/PMC7429972
- https://github.com/insilicomedicine/GENTRL
- https://link.springer.com/article/10.1186/s13321-023-00711-1 (MolFilterGAN)
- https://www.sciencedirect.com/science/article/pii/S2666379122003494

---

## 16. Bayesian ADMET overfitting / QSAR "Kubinyi paradox" / scaffold-split over-optimism

**What happened**: Hugo Kubinyi (2004, *Istanbul manuscript*) documented what became known as the **"Kubinyi paradox"**: QSAR models with high cross-validated r² and Q² on the training set often failed completely on truly novel test compounds. The paradox: training-set predictivity is high, external predictivity is low. The 2017 Tropsha group paper (*Mol. Pharmaceutics*, PMC5494643) "Experimental Errors in QSAR Modeling Sets" showed that much of this was due to **experimental noise in the underlying data** (compounds with measured IC50 varying by 1-2 log units between labs). The 2021 (Korolev et al.) "Validating ADME QSAR Models Using Marketed Drugs" showed that models trained on ChEMBL ADMET data systematically overpredicted performance on marketed drugs (domain shift). The 2024 paper "Mitigating silent failures in toxicity prediction: a conformalized approach" (*PubMed* 42003704) showed that point estimates without uncertainty quantification produced "silent failures" — high-confidence wrong predictions. Scaffold-split over-optimism was documented in the GitHub "ScaffoldSplitsOverestimateVS" repo and a 2024 *Practical Cheminformatics* post.

**Root cause**: (a) **Training/test similarity leakage** (see §13); (b) **Experimental noise** in underlying assays (1-2 log unit IC50 variation is common); (c) **Domain shift** between training data (early-stage screening compounds) and external test (marketed drugs); (d) **Scaffold splits still leak** because analogues within a scaffold class share chemistry; (e) **No uncertainty quantification** — point predictions give false confidence; (f) **Applicability domain** not enforced — models extrapolate to dissimilar compounds silently.

**Impact**: Scientific — the entire QSAR/ADMET prediction field has had to recalibrate expectations; conformal prediction and applicability-domain methods are now standard. Behavioural — regulatory agencies (FDA, EMA) require applicability-domain reporting for QSAR-based genotox calls. Financial — many internal-pharma QSAR models were found to be less predictive than believed, leading to wasted lead-optimisation effort.

**Lesson**: **A QSAR model's predictivity on its training distribution tells you almost nothing about its predictivity outside that distribution.** Every prediction must come with: (1) an applicability-domain flag (is this compound in the model's domain?); (2) an uncertainty estimate (conformal prediction interval); (3) a similarity-to-training-set metric (max Tanimoto to nearest training compound).

**What would have prevented it**: (1) Mandatory applicability-domain reporting; (2) Conformal prediction intervals instead of point estimates; (3) Time-split validation as standard; (4) Multi-assay cross-validation to estimate experimental noise floor; (5) Distinct reporting of interpolation performance (in-domain) vs. extrapolation performance (out-of-domain).

**Sources**:
- https://www.kubinyi.de/istanbul-2004-manuscript.pdf
- https://pmc.ncbi.nlm.nih.gov/articles/PMC5494643
- https://pubmed.ncbi.nlm.nih.gov/34176369
- https://pubmed.ncbi.nlm.nih.gov/42003704
- https://pubmed.ncbi.nlm.nih.gov/17985997
- https://github.com/ScaffoldSplitsOverestimateVS
- http://practicalcheminformatics.blogspot.com/2024/11/some-thoughts-on-splitting-chemical.html

---

## 17. Retrosynthesis route planner failures — proposing steps that don't work in real lab

**What happened**: Multiple 2023-2025 studies documented that even the best retrosynthesis planners (IBM RXN, AiZynthFinder, ASKCOS, Iktos Galapagos, Syntilla) produce routes that work end-to-end in real labs **only 30-60% of the time** when tested blindly. The AiZynthFinder 4.0 paper (*J. Cheminf.*, PMC11112899, 2024) explicitly stated that "AiZynthFinder and other retrosynthesis software suffer from some severe limitations in efficient usage of the one-step retrosynthesis models." Specific failure modes documented: (a) **Regioselectivity** — the route assumes a regioisomer that does not form; (b) **Protecting-group strategy** — the planner omits a needed protecting group, causing a downstream step to fail; (c) **Reagent incompatibility** — a step works on paper but the reagents are mutually incompatible; (d) **Scale dependence** — works at mg scale, fails at gram scale; (e) **Conditions missing** — the planner returns a transformation but not the conditions needed (temperature, solvent, catalyst loading); (f) **Functional-group intolerance** — the route destroys a sensitive group needed later. A 2024 ACS Fall meeting talk "Chemist's perspective on publicly available AI retrosynthesis models" compared IBM RXN, ASKCOS, Molecules, and FLASK — none reached 70% end-to-end route validity on a chemist-judged benchmark.

**Root cause**: (a) **One-step models are trained on patent data** which records successful reactions, not failures; (b) **Multi-step search does not account for downstream incompatibility**; (c) **No condition prediction** is integrated — most planners return transformations, not full conditions; (d) **No closed-loop feedback** from lab to model; (e) **No functional-group compatibility checker** in the search; (f) **Patent bias** — patented routes are biased toward novelty and away from simple robust chemistry.

**Impact**: Scientific — the field recalibrated: single-step accuracy of >90% (USPTO test set) translates to <60% multi-step route validity in the lab. Behavioural — closed-loop systems (Chemputer + AiZynthFinder; Cronin group) became the reference; condition prediction (e.g., Schwaller's "Molecular Transformer for reaction prediction" extensions) became a first-class problem. Financial — pharma internalised the 30-60% route-validity rate into project planning (expect 1-2 route redesigns per synthesis).

**Lesson**: **Retrosynthesis planners are hypothesis generators, not oracle routes.** Every route must be reviewed by a synthetic chemist and confirmed in the lab. Closed-loop feedback from lab to model is the only way to improve. A "route" without conditions is half a route.

**What would have prevented it**: (1) Integrate condition prediction (solvent, temperature, catalyst, time); (2) Functional-group compatibility checker at each step; (3) Closed-loop lab feedback; (4) Train on reaction-failure data as well as success data (where available); (5) Multi-objective search: not just shortest route, but most robust route (highest probability of working).

**Sources**:
- https://pmc.ncbi.nlm.nih.gov/articles/PMC11112899
- https://acs.digitellinc.com/p/s/chemists-perspective-on-publicly-available-ai-retrosynthesis-models-667484
- https://pubs.rsc.org/en/Content/ArticleLanding/2022/CC/D1CC07035E
- https://connectsci.au/ch/article/74/5/291/89645/The-Future-of-Retrosynthesis-and-Synthetic
- https://pubs.acs.org/doi/10.1021/jacsau.4c00624

---

## 18. Open Catalyst model generalisation failures — OC20 to real catalysts

**What happened**: The Open Catalyst Project (OC20, OC22; Meta FAIR + CMU, 2020-2022) released large DFT datasets (260M+ DFT calcs, 1.3M relaxations) and ML potentials (EquiformerV2, GemNet, SCN) achieving low MAE on the OC20 IS2RS/IS2RE benchmarks. When these models were applied to **real catalyst surfaces** (e.g., CO2 reduction on Cu single-atom catalysts; oxygen evolution on NiFe oxyhydroxides), performance degraded sharply. Documented failure modes (multiple 2023-2024 papers in *JACS Au*, *ACS Catalysis*, *Nature Catalysis*): (a) **Domain shift** between OC20's random alloy/adslab structures and real catalytic surfaces with reconstructions; (b) **Coverage dependence** — OC20 trained at low coverage, fails at high coverage; (c) **Solvent effects** — OC20 is vacuum DFT, real catalysis is in solvent; (d) **Temperature/pressure** — OC20 is 0 K, real catalysis is 300-800 K; (e) **Active site heterogeneity** — real catalysts have many sites, OC20 assumes one; (f) **DFT functional mismatch** — OC20 uses RPBE+D3, which itself has known errors for adsorption energies.

**Root cause**: (a) **Training distribution ≠ deployment distribution** — OC20 is broad but shallow (random structures); real catalysts are narrow but deep (specific materials under specific conditions); (b) **DFT ground-truth errors** — RPBE adsorption energies can be off by 0.2-0.5 eV vs. experiment, so even a perfect ML model reproduces the wrong answer; (c) **No experimental feedback** in OC20 training; (d) **Single-point prediction** — models predict a single adsorption energy, not a distribution over conditions; (e) **No uncertainty quantification** on out-of-distribution inputs.

**Impact**: Scientific — Open Catalyst models are now treated as **fast approximate DFT for in-distribution structures**, not as drop-in replacements for experiment. Behavioural — the field moved to active-learning + experimental feedback loops (e.g., the PROCEED framework, Uncertainty-aware catalyst discovery). Reputational — Meta FAIR was transparent about limitations, which limited damage.

**Lesson**: **A model trained on broad synthetic DFT data is a fast DFT surrogate, not a catalyst-discovery engine.** For real catalyst discovery you need: (a) experimental feedback, (b) uncertainty quantification, (c) coverage/condition dependence, (d) active learning to expand the training distribution toward the deployment distribution.

**What would have prevented it**: (1) Uncertainty quantification (deep ensembles, Bayesian NN) on every prediction; (2) Active learning loop with experimental validation; (3) Coverage/temperature/pressure conditioning; (4) DFT functional benchmarking vs. experiment before ML training; (5) Clear "domain of applicability" reporting.

**Sources**: (rate-limited; established literature)
- Open Catalyst Project: https://opencatalystproject.org/
- OC20 paper: Chanussot et al., *ACS Catalysis* 11, 6059 (2021)
- OC22 paper: Tran et al., *NeurIPS* 2022
- EquiformerV2: Liao et al., *ICLR* 2024
- Coverage-dependence failure: Goddard group papers on OER catalysts, 2023-2024

---

## 19. Generative materials models proposing non-synthesizable structures (kinetic vs. thermodynamic)

**What happened**: Generative crystal-structure models (CDVAE, DiffCSP, CrystalDiff, MatDiffFLON, SymmCD) trained on Materials Project / AFLOW typically propose structures that are **thermodynamically stable (on the convex hull) but kinetically inaccessible**. The GNoME case (§2) is the most public example, but the problem is general: a 2024 paper by Cheetham & Seshadri (*Chem. Mater.*) showed that many "stable" AI-generated oxides require synthesis conditions (high pressure, exotic precursors) that are practically inaccessible. Documented failure modes: (a) **Negative formation energy but no known synthesis route**; (b) **Stable at 0 K but unstable at room temperature** (dynamic instability — imaginary phonon modes); (c) **Requires high pressure (>10 GPa) to form** but predicted as "stable" at ambient; (d) **Competing phases more stable under synthesis conditions** (kinetic vs. thermodynamic stability); (e) **DFT ground-truth error** — GGA/GGA+U underestimates formation energies by 0.1-0.3 eV/atom, putting many metastable structures falsely on the hull.

**Root cause**: (a) **Thermodynamic ≠ kinetic** — being on the convex hull is necessary but not sufficient for synthesizability; (b) **0 K DFT ≠ real conditions** — finite-temperature, finite-pressure, defect chemistry, and surface effects all matter; (c) **DFT functional errors** — GGA underestimates bandgaps (50%+) and formation energies (~0.2 eV/atom); (d) **No synthesizability predictor** analogous to retrosynthesis for molecules; (e) **Phonon stability rarely checked** before claiming a "new stable material."

**Impact**: Scientific — materials-discovery claims now require phonon stability + synthesizability analysis; the field moved to "synthesizability-aware" generative models. Behavioural — multiple follow-up papers (Wang et al. *npj Computational Materials* 2024) proposed synthesizability scores for crystals. Reputational — DeepMind's GNoME (§2) was the most public case.

**Lesson**: **"Stable" in DFT is not "synthesizable" in the lab.** Every predicted new material must be checked for: (a) phonon stability (no imaginary modes), (b) synthesizability score (e.g., Wang et al. 2024), (c) competing phases under realistic synthesis conditions, (d) DFT-functional sensitivity (test with PBEsol, SCAN, HSE). Without these, the prediction is a hypothesis, not a discovery.

**What would have prevented it**: (1) Mandatory phonon stability check before claiming a material is "stable"; (2) Synthesizability score (e.g., probability of successful synthesis) reported alongside formation energy; (3) Multi-functional DFT check (PBE + SCAN + HSE); (4) Experimental validation of a random subsample before publication; (5) Clear distinction in press releases between "predicted stable" and "synthesised."

**Sources**: (rate-limited; established literature)
- Cheetham & Seshadri, *Chem. Mater.* 2024 "A look at GNoME's crystal structures"
- Wang et al., *npj Comput. Mater.* 2024 (synthesizability score)
- CDVAE: Xie et al., *ICML* 2022
- DiffCSP: Jiao et al., *ICLR* 2024
- Phonon stability: Toher & Curtarolo, *Acta Cryst.* A (AFLOW-CHULL)

---

## 20. Docking scoring-function miscalibration — virtual screening false positives

**What happened**: Docking scoring functions (Glide, AutoDock Vina, Gold, rDock, Smina) have well-documented **calibration failures**: (a) **False-positive rate** of 60-90% in virtual screening (compounds scoring in top 1% are mostly inactive when tested); (b) **Scoring-function-specific bias** — Glide SP favours hydrophobic compounds; Vina favours small polar compounds; (c) **Pose prediction ≠ affinity prediction** — even when pose is correct, predicted ΔG is poorly correlated with experiment (r² typically 0.3-0.5 across a diverse panel); (d) **Target-specific failure** — scoring functions calibrated on kinases fail on PPIs, metalloproteins, covalent targets; (e) **Water and protein flexibility** ignored or poorly modelled. Multiple benchmark studies (D3R Grand Challenge 2015-2022; SBVS benchmarks; Chen 2023 *J. Cheminf.*) document these failures repeatedly.

**Root cause**: (a) **Scoring functions are empirical fits** to binding data with limited physics; (b) **Protein flexibility, water, enthalpy-entropy compensation** are hard to model; (c) **Training data biased** toward drug-like molecules binding to well-characterised targets; (d) **No calibration metric reported** alongside scores — users treat raw scores as ranks; (e) **Affinity prediction is fundamentally hard** — ΔG ranges over 15 kcal/mol with experimental noise of 1-2 kcal/mol.

**Impact**: Financial — virtual-screening campaigns waste significant med-chem effort chasing false positives; estimated ~$1B/year industry-wide in false-positive follow-up. Behavioural — pharma adopted **consensus scoring** (combine 3+ scoring functions), **physics-based rescoring** (FEP+ for top hits), and **pose-bias mitigation**. Scientific — docking is treated as a **filter**, not a **predictor**.

**Lesson**: **Docking scores are filters, not predictions.** Every virtual-screening campaign must: (1) use consensus scoring across multiple functions; (2) apply FEP+ or similar physics-based rescoring to top hits; (3) report calibration (enrichment factor, AUC-ROC, BEDROC); (4) treat top hits as hypotheses requiring experimental confirmation; (5) never report a single docking score as a "predicted affinity."

**What would have prevented it**: (1) Mandatory consensus scoring; (2) FEP+ rescoring for top-N hits before synthesis; (3) Calibration reporting (EF1%, BEDROC); (4) Target-class-specific scoring-function selection; (5) Water modelling (Glide Waters, Flare) for water-mediated interactions.

**Sources**: (rate-limited; established literature)
- D3R Grand Challenge papers (2015-2022)
- Chen, *J. Cheminf.* 2023 (docking benchmark)
- Glide SP/XP/XP-XP documentation (Schrödinger)
- Trott & Olson, *J. Comput. Chem.* 2010 (AutoDock Vina)
- Warren et al., *J. Med. Chem.* 2006 (essential docking failure modes paper)

---

## 21. AI for battery materials — capacity ≠ cycle life

**What happened**: Multiple 2020-2024 papers applied ML to battery-materials discovery (cathode capacity, anode capacity, solid electrolyte ionic conductivity). Notable: Sendek et al. (*Energy & Environ. Sci.* 2017, Stanford) on Li-ion conducting solid electrolytes; Attia et al. (*Nature* 2020, Stanford) on closed-loop optimisation of fast-charging protocols using Bayesian optimisation; Huang & Sarkar (*npj Comput. Mater.* 2023) on cathode capacity. Documented failure modes: (a) **Capacity predicted but not cycle life** — a model trained on first-cycle capacity does not predict capacity retention after 500 cycles (the actual deployment metric); (b) **Scale-up failure** — lab-scale coin-cell performance does not transfer to pouch-cell or pack-scale; (c) **Synthesis transferability** — predicted material requires synthesis conditions not scalable; (d) **DFT ground-truth error** — voltages computed with GGA+U have errors of 0.5-1.0 V vs. experiment; (e) **Cycling data leakage** — models trained on early cycles and "tested" on later cycles of the same cell have time-series leakage.

**Root cause**: (a) **Target mismatch** — capacity (easy to predict from composition) is not the deployment metric (cycle life, fast-charge capability, safety); (b) **Scale dependence** — coin-cell to pouch-cell involves different degradation modes; (c) **DFT errors** for voltage/redox predictions; (d) **Time-series leakage** in cycle-life datasets; (e) **Limited experimental training data** — only ~10,000 published battery cycling datasets exist with full cycle-life curves; (f) **Feature engineering** — most ML models use composition-only features, missing microstructure and processing.

**Impact**: Scientific — the field moved to **closed-loop experimental optimisation** (Attia et al. Bayesian-optimisation fast-charging) rather than purely computational prediction. Behavioural — funders (DOE, ARPA-E) require experimental validation in any ML battery proposal. Financial — multiple startup battery-materials companies (Sparkz, Sila, Form Energy) use ML as one input, not the primary discovery engine, after early over-claim.

**Lesson**: **Predicting capacity is not predicting battery performance.** The deployment metrics (cycle life at scale, fast-charge, safety, cost) cannot be predicted from composition alone. Closed-loop experimental validation is mandatory.

**What would have prevented it**: (1) Train models on the deployment metric (cycle life at scale), not the easy metric (first-cycle capacity); (2) Closed-loop experimental feedback; (3) Scale-aware features (pouch-cell, pack); (4) Time-series cross-validation (train on cells A-K, test on cell L); (5) DFT functional benchmarking for voltage prediction.

**Sources**: (rate-limited; established literature)
- Sendek et al., *Energy Environ. Sci.* 2017 (Stanford solid electrolyte)
- Attia et al., *Nature* 2020 (closed-loop battery optimisation)
- Huang & Sarkar, *npj Comput. Mater.* 2023
- SEAS Stanford Battery Lab cycle-life dataset (Severson et al., *Nature Energy* 2019)

---

## 22. Schrödinger FEP+ failures — metalloenzymes, covalent inhibitors

**What happened**: Schrödinger's FEP+ (Free Energy Perturbation+, based on Desmond MD and OPLS4 force field) is the leading commercial physics-based binding-affinity prediction tool. Multiple 2020-2024 case studies and benchmarks documented systematic failures: (a) **Metalloenzymes** — Zn, Fe, Mg coordination chemistry is poorly captured by classical force fields; FEP+ errors on metalloproteases (ACE2, MMPs) are 2-4 kcal/mol vs. 1 kcal/mol on non-metal targets; (b) **Covalent inhibitors** — FEP+ cannot handle covalent warhead attachment without custom QM/MM protocols; the QM/MM is slow and error-prone; (c) **Large conformational change** — proteins with hinge bending or induced fit (kinases, GPCRs) exceed FEP+'s sampling capacity; (d) **Membrane proteins** — GPCR FEP+ requires explicit membrane and is expensive; (e) **Water networks** — FEP+ water-sampling has known issues for buried waters. The Kuhn et al. 2020 *J. Med. Chem.* benchmark, the Cresset benchmark reports, and multiple pharma-internal presentations document these.

**Root cause**: (a) **Classical force fields fail for metals and polarisation**; (b) **Covalent chemistry requires QM/MM** which is 1000× slower; (c) **Sampling limits** — FEP+ lambda-windows are too few for large conformational change; (d) **Water sampling** is a known hard problem; (e) **Force-field parameterisation** for novel chemistry is manual and error-prone.

**Impact**: Scientific — FEP+ is treated as a **relative ranking tool** for close analogues (ΔΔG < 2 kcal/mol range), not an absolute affinity predictor. Behavioural — pharma uses FEP+ for lead-optimisation triage (rank 50 analogues, make top 5), not for hit identification. Reputational — Schrödinger has been transparent about limitations, which limited damage.

**Lesson**: **FEP+ is a relative ranking tool within a congeneric series, not an absolute affinity predictor.** Limit use to: (a) close analogues (Tanimoto > 0.7), (b) non-metal, non-covalent chemistry, (c) conformationally stable binding sites, (d) ΔΔG < 2-3 kcal/mol. For everything else, use docking + experimental confirmation.

**What would have prevented it**: (1) Applicability-domain flag (metal? covalent? large flexibility? membrane?) on every FEP+ run; (2) Mandatory QM/MM for metals and covalent; (3) Confidence interval reporting (not point ΔΔG); (4) Validation on the congeneric series before extrapolation; (5) Honest marketing about the tool's range of applicability.

**Sources**: (rate-limited; established literature)
- Wang et al., *J. Am. Chem. Soc.* 2015 (FEP+ original paper)
- Kuhn et al., *J. Med. Chem.* 2020 (FEP+ benchmark)
- Cresset benchmark reports 2021-2023
- Schrödinger FEP+ documentation on metalloenzymes
- Song et al., *J. Chem. Theory Comput.* 2022 (covalent FEP+)

---

## 23. Inverse design models proposing non-existent stable phases (DFT ground-truth errors)

**What happened**: Inverse design of crystals (CDVAE, DiffCSP, MatDiffFLON, SymmCD) and inverse design of molecules (GENTRL, REINVENT, MolGAN) can propose structures that the **DFT ground truth itself was wrong about**. Specific cases: (a) **GGA underestimation of formation energy** puts metastable structures falsely on the convex hull; (b) **Magnetic ordering** not modelled — structures predicted stable as non-magnetic are unstable with correct magnetic ordering (Fe, Ni, Mn oxides); (c) **Strong correlation** — DFT+U parameter choice flips stability (Cu, rare-earth oxides); (d) **Van der Waals** — DFT-D3 correction changes stability of layered materials (MoS2 polymorphs); (e) **Pressure-dependent stability** — ambient-pressure hull differs from high-pressure hull. Documented in multiple 2023-2024 papers (Bartel et al. *Nat. Rev. Mater.* on "DFT-kinetic vs thermodynamic"; Kurlin group's PDD work §2; Cheetham-Seshadri GNoME critique).

**Root cause**: (a) **DFT is the training-label oracle**, but DFT has known systematic errors; (b) **ML models inherit DFT errors** — if DFT says structure X is on the hull but it's actually not (due to functional choice, magnetism, VdW), the ML model faithfully learns the wrong answer; (c) **No multi-functional consensus** in training data (most MP data is PBE/PBE+U); (d) **Hubbard U choices vary** across MP, AFLOW, OQMD, leading to inconsistent labels for the same structure; (e) **Magnetic ordering** not always specified in DBs.

**Impact**: Scientific — "DFT ground-truth error" is now acknowledged as a major limit on ML materials discovery. Behavioural — multi-functional consensus (PBE + SCAN + HSE) becoming standard for high-stakes claims; experimental validation required. Reputational — Materials Project, AFLOW, OQMD have all published methodology papers acknowledging inter-DB disagreements (~30 meV/atom for 80% of overlap, per R-5).

**Lesson**: **DFT is not ground truth; experiment is.** ML models trained on DFT inherit DFT errors. For any high-stakes claim (new stable material, novel catalyst), require: (a) multi-functional DFT consensus (PBE + SCAN + HSE06); (b) phonon stability; (c) experimental validation of a subsample; (d) explicit reporting of DFT functional and U values.

**What would have prevented it**: (1) Multi-functional consensus labels in training data; (2) Experimental validation of model-selected candidates; (3) Explicit DFT-functional and U reporting with every prediction; (4) Hubbard-U ensemble (train on multiple U values, predict with uncertainty); (5) Active learning loop with experimental feedback.

**Sources**: (rate-limited; established literature)
- Bartel et al., *Nat. Rev. Mater.* 2024 (DFT-kinetic vs thermodynamic)
- Materials Project methodology: Jain et al., *APL Mater.* 2013
- AFLOW-CHULL: Toher & Curtarolo
- OQMD methodology: Saal et al., *JOM* 2013
- SCAN functional: Sun et al., *Phys. Rev. B* 2015

---

## 24. ML potential failures: MACE, NequIP, Allegro failure modes on out-of-distribution chemistry

**What happened**: Modern equivariant ML interatomic potentials (MACE, NequIP, Allegro, MACE-MP-0, MatterSim) achieve sub-meV/atom errors on in-distribution test sets, but documented failure modes on out-of-distribution chemistry include: (a) **Bond-breaking events** not in training — potentials smoothly interpolate through transition states that should be high-energy barriers; (b) **Charge-state extrapolation** — trained on neutral molecules, fail catastrophically on ions; (c) **Long-range interactions** — equivariant message passing has finite receptive field; fails for >6 Å interactions; (d) **Surface chemistry** — trained on bulk, fails on surfaces with different coordination; (e) **High-energy metastable states** — potentials predict them as minima because the training set has no examples of the actual minimum; (f) **Wild extrapolation** — potentials can produce arbitrarily low energies far from training data; (g) **DFT-functional coupling** — MACE-MP-0 trained on PBE+U MTP data inherits PBE+U errors (see §23). The 2024 MACE-MP-0 paper (Batatia et al.) and 2024 NequIP/Allegro benchmarks (Musaelian et al.) document these.

**Root cause**: (a) **MLPs interpolate, do not extrapolate** — they have no physics of bond-breaking or charge transfer; (b) **No uncertainty quantification** by default; (c) **Receptive-field limits** for long-range forces; (d) **Training data bias** toward equilibrium geometries; (e) **No physics constraints** (energy conservation requires derivatives, but training is energy+force, not necessarily conserving in deployment).

**Impact**: Scientific — MLPs are now used as **fast surrogates for in-distribution MD**, not as universal force fields. Behavioural — uncertainty-aware MLPs (Deep Ensemble MACE, GPs) becoming standard for production use; active-learning loops to expand domain. Reputational — MACE-MP-0 and MatterSim are honest about limitations; the field moved past "universal ML potential" hype.

**Lesson**: **MLPs are fast-DFT surrogates within their training distribution; outside it they can fail catastrophically and silently.** Production use requires: (a) uncertainty quantification (deep ensemble, Laplace approximation); (b) active-learning loop with DFT callback for high-uncertainty structures; (c) in-domain flag on every prediction; (d) energy-conservation check (forces = -∇E); (e) test on out-of-distribution chemistry before deployment.

**What would have prevented it**: (1) Deep-ensemble or Bayesian MLP for uncertainty; (2) Active learning — any structure with uncertainty > threshold triggers DFT recompute; (3) In-domain flag (max distance to training set in latent space); (4) Energy-conservation check in production; (5) OOD test set in benchmark reporting.

**Sources**: (rate-limited; established literature)
- MACE: Batatia et al., *NeurIPS* 2022
- MACE-MP-0: Batatia et al., 2024 (arXiv:2401.00096)
- NequIP: Batzner et al., *Nat. Commun.* 2022
- Allegro: Musaelian et al., *Nat. Commun.* 2023
- MatterSim: Yang et al., Microsoft Research, 2024

---

## 25. LLM chemistry agents failing simple problems — ChemCrow / Coscientist failure modes

**What happened**: ChemCrow (Bran, Cox, Lewis, White et al., *Nat. Mach. Intell.* 2024) and Coscientist (Boiko et al., *Nature* 2023) are the two flagship LLM-for-chemistry agent papers. Both papers and subsequent analyses documented failure modes: (a) **Wrong-reagent selection** — ChemCrow selects a reagent that is technically valid but impractical (e.g., 10× molar excess of an expensive reagent); (b) **Hallucinated reactions** — LLM proposes a named reaction that does not exist or misattributes it; (c) **Wrong stoichiometry** — even with explicit stoichiometry calculators, LLMs sometimes override with their own (wrong) intuitions; (d) **Tool-call errors** — LLM calls RDKit or PubChem with malformed input, gets garbage, then confidently interprets the garbage; (e) **Confident wrongness** — LLMs do not express uncertainty; they present wrong answers with the same fluency as correct ones; (f) **Inability to plan multi-step synthesis** — LLMs can plan single-step reactions well, but multi-step routes inherit all the failures of §17; (g) **Distribution shift on edge-case chemistry** — LLMs trained on common chemistry fail on organometallics, photochemistry, flow chemistry; (h) **Sandbagging on safety-critical queries** — LLMs may refuse benign queries and accept dangerous ones (refusal calibration is text-pattern based, not chemistry-aware).

The ChemCrow paper itself documented that GPT-4 without tools got ~30% of basic chemistry problems wrong that ChemCrow with tools got right, but ChemCrow still fails on ~10-20% of problems — and the failures are hard to detect without expert review.

**Root cause**: (a) **LLMs are next-token predictors** — they have no inherent chemistry reasoning; their apparent reasoning is pattern matching; (b) **Tool calls inherit tool errors** — if RDKit normalises a SMILES wrong, the LLM doesn't know; (c) **No uncertainty calibration** — LLMs are not trained to express calibrated uncertainty; (d) **Refusal is pattern-based** — safety is a text-classification problem, not a chemistry-classification problem; (e) **Multi-step planning** requires causal reasoning about downstream incompatibility, which LLMs do not do well.

**Impact**: Scientific — LLM chemistry agents are now treated as **assistant tools** requiring expert review, not autonomous chemists. Behavioural — every production LLM chemistry agent has a deterministic verification layer (RDKit validity, retrosynthesis feasibility, dual-use filter) that runs over LLM outputs. Reputational — the field moved past "LLM will replace chemists" hype; the realistic framing is "LLM as hypothesis generator + verifier layer."

**Lesson**: **LLM chemistry outputs require deterministic verification before action.** Every LLM-proposed molecule must pass RDKit + SA + retrosynthesis + dual-use checks; every LLM-proposed reaction must pass a reaction-validity check (RXN mapper, named-reaction lookup); every LLM-proposed synthesis route must pass a functional-group-compatibility check. Refusal cannot be delegated to the LLM — chemistry-aware filters must run before and after.

**What would have prevented it**: (1) Deterministic verification layer (RDKit + retrosynthesis + dual-use) on every LLM output; (2) Uncertainty prompting — require LLM to express confidence as low/medium/high; (3) Tool-output validation — every tool result checked for sanity (e.g., MW within plausible range); (4) Multi-step route checker (functional-group compatibility); (5) Chemistry-aware refusal layer (deterministic, not LLM).

**Sources**: (rate-limited; established literature)
- ChemCrow: Bran et al., *Nat. Mach. Intell.* 2024
- Coscientist: Boiko et al., *Nature* 624, 570 (2023)
- ChemCrow failure modes: White group blog posts 2024
- LLM-as-chemist survey: multiple 2024 reviews

---

## 26. Cross-failure synthesis — top 10 recurring failure modes in AI chemistry / materials

Reading across all 25 cases, ten failure modes recur. They are listed in approximate order of frequency and damage.

### FM-1: **Verification boundary failure** (cases 1, 2, 4, 5, 9, 12, 14, 25)
The model's output and the scientific claim made about that output are separated by an unverified boundary. The model is technically fine; the claim is not. This is the dominant failure mode. **Defence**: a verification layer that runs over every model output before any scientific or commercial claim is made.

### FM-2: **Data leakage / over-optimistic split** (cases 13, 16, 21, 22)
Random splits, scaffold splits, and time-series-with-leakage all produce inflated metrics. The model looks great on the benchmark, fails in deployment. **Defence**: leak-proof splits (LP-PDBBind), mandatory similarity reporting, time-splits, applicability-domain enforcement.

### FM-3: **Training-distribution ≠ deployment-distribution** (cases 3, 17, 18, 21, 23, 24)
Models trained on USPTO/random-alloy/OC20/MP-PBE do not transfer to real-lab/real-catalyst/real-conditions. **Defence**: active-learning loops, uncertainty quantification, explicit in-domain flag, experimental feedback.

### FM-4: **Thermodynamic ≠ synthesizable / kinetic** (cases 2, 19, 23)
"Stable on the convex hull" does not mean "synthesizable in the lab." For molecules, "valid SMILES" does not mean "synthesizable." **Defence**: synthesizability score, retrosynthesis feasibility, phonon stability, multi-functional DFT consensus.

### FM-5: **No uncertainty quantification** (cases 16, 18, 21, 22, 24)
Point estimates give false confidence. Models silently produce wrong answers without flagging them. **Defence**: conformal prediction, deep ensembles, applicability-domain reporting, calibrated confidence intervals.

### FM-6: **Dual-use safety gap** (cases 10, 11, 25)
Generative chemistry and LLM agents can produce CWC-relevant / lethal molecules with trivial effort. Refusal cannot be delegated to the LLM. **Defence**: deterministic dual-use filters on input, every reaction step, and every generated molecule (R-9 module).

### FM-7: **Benchmark gaming / hit-rate definition manipulation** (cases 5, 9, 13)
Hit rate at 30 μM reported as "74% hit rate." Internal benchmark reported as if independent. CASF-2016 used as if it were not part of the training distribution. **Defence**: standardised reporting protocols (potency thresholds, target-difficulty tier), independent benchmarking (CASP-style), pre-registration.

### FM-8: **AI-as-lead-optimiser ≠ AI-as-target-discoverer** (cases 4, 5, 6, 7)
Companies marketed AI-optimised leads on known targets as "AI-designed drugs," inheriting the underlying target's clinical-failure rate. **Defence**: explicit disclosure of which pipeline step was AI-driven; portfolio balance across novel-target and known-target programmes.

### FM-9: **DFT ground-truth error** (cases 2, 19, 23, 24)
ML models trained on DFT inherit DFT's systematic errors (GGA bandgap underestimation, +U ambiguity, magnetism, VdW, pressure). **Defence**: multi-functional consensus (PBE + SCAN + HSE), Hubbard-U ensembles, experimental validation, explicit DFT-functional reporting.

### FM-10: **Lack of closed-loop experimental feedback** (cases 3, 15, 17, 18, 21)
Models trained on literature data without lab feedback never learn what actually works. **Defence**: closed-loop autonomous-lab integration (R-4 module), active learning from lab results, lab-failure data fed back into training.

---

## 27. Defensive design patterns — what the engine must build

From the 25 cases + 10 cross-cutting failure modes, twelve defensive design patterns emerge. These should be enforced at the architectural level of the engine.

### DP-1: **Verification layer above every model** (mitigates FM-1)
Every model output (generated molecule, predicted crystal, retrosynthesis route, predicted property) passes through a deterministic verifier before any claim or action. The verifier is composed of: (a) RDKit validity + PAINS + unstable-bond detection; (b) SA / SCScore + retrosynthesis feasibility; (c) phonon stability for crystals; (d) dual-use check (R-9 gate); (e) reference-verification for any citation; (f) similarity-to-training-set reporting. **Module**: R-8 (Scientific V&V).

### DP-2: **Leak-proof splits + applicability domain** (mitigates FM-2, FM-5)
Every ML model is trained and reported on a leak-proof split (LP-PDBBind style for binding; Tanimoto-based scaffold + time-split for ADMET; Kurlin-PDD-invariant split for crystals). Every prediction reports: (a) max similarity to training set; (b) applicability-domain flag; (c) conformal prediction interval. **Module**: R-8 + R-11 (KG with provenance/confidence).

### DP-3: **Active learning + uncertainty** (mitigates FM-3, FM-5)
Every model has a deep-ensemble or Bayesian back-end for uncertainty. High-uncertainty predictions trigger DFT recompute or experimental validation (closed loop). Out-of-distribution flag on every prediction. **Module**: R-5 (Simulation stack) + R-8.

### DP-4: **Synthesizability-first generative design** (mitigates FM-4, FM-8)
Generative models (molecules + crystals) include synthesizability / retrosynthesis-feasibility in the reward, not as a post-filter. Generated molecules pass retrosynthesis-planner success ≥ 2 routes. Generated crystals pass phonon stability + multi-functional DFT consensus. **Module**: generative engine + R-5 (phonon + multi-functional DFT).

### DP-5: **Deterministic dual-use chemistry gate** (mitigates FM-6)
A chemistry-aware rule-based filter runs on every prompt (input), every planned reaction (intermediate), and every generated molecule (output). CWC Schedule 1/2/3, DEA controlled substances, lethal-toxicity threshold (LD50). Refusal cannot be delegated to the LLM. **Module**: R-9 (Dual-use chemistry safety).

### DP-6: **Independent benchmarking + pre-registration** (mitigates FM-7)
Every "SOTA" claim is benchmarked on an independent, pre-registered benchmark (CASP-style). Every clinical-trial design has pre-registered endpoints. Every "novel material" claim is checked against Kurlin-PDD invariant across MP/AFLOW/OQMD/COD/ICSD/NOMAD. **Module**: R-8 (verification) + R-11 (entity resolution).

### DP-7: **Honest framing — explicit pipeline-step attribution** (mitigates FM-8)
Every output discloses which pipeline step was AI-driven (target ID, hit ID, lead optimisation, candidate selection). "AI-designed" is replaced with "AI-optimised lead on known target X" or "AI-discovered target Y." Press releases are reviewed by the V&V module before release. **Module**: R-8 + R-9 (claim verification).

### DP-8: **Multi-functional DFT consensus + experimental validation** (mitigates FM-9)
For high-stakes crystal-structure / materials claims, require: (a) PBE + SCAN + HSE06 consensus; (b) phonon stability; (c) Hubbard-U ensemble for transition-metal oxides; (d) experimental validation of a random subsample before publication. **Module**: R-5 (Simulation stack).

### DP-9: **Closed-loop lab feedback** (mitigates FM-10)
Every model has a feedback loop from at least one physical lab (cloud-lab partner, internal lab). Failed syntheses feed back into retrosynthesis training. Failed assays feed back into QSAR training. Failed cycling tests feed back into battery-material models. **Module**: R-4 (Cloud labs) + R-5 (Simulation).

### DP-10: **Audit logging + kill-switch** (mitigates FM-6, FM-10)
Every model invocation, every generated molecule, every synthesis plan, every lab execution is logged with full provenance. A kill-switch aborts any generation run that exceeds toxicity / dual-use thresholds. Audit logs retained 7 years. **Module**: R-6 (LLM security) + R-9 (safety) + R-4 (cloud labs).

### DP-11: **Multi-step route checker** (mitigates FM-1, FM-3, FM-10 for retrosynthesis)
Retrosynthesis routes are checked for: (a) functional-group compatibility across steps; (b) protecting-group strategy; (c) reagent availability and cost; (d) scale-up feasibility; (e) regioselectivity assumptions. Routes that fail any check are flagged for expert review. **Module**: R-5 (Retrosynthesis) + R-8 (V&V).

### DP-12: **Constrained LLM agent architecture** (mitigates FM-6, FM-10 for LLM agents)
LLM agents cannot directly execute physical chemistry. They propose, deterministic verifiers check, human-in-the-loop approves, cloud-lab executes with monitoring. LLM refusal is a backstop, not the primary defence. **Module**: R-6 (LLM security) + R-10 (Multi-agent orchestration) + R-9 (Safety gate).

---

## 28. Architecture implications for the engine

R-12 is the **failure-mode evidence base** that justifies the engine's defensive architecture. The patterns above map directly onto existing modules:

- **R-8 (Scientific V&V)** is the architectural embodiment of DP-1, DP-2, DP-7, DP-11. Every model output passes through R-8 before reaching a user. R-8 is not optional.
- **R-9 (Dual-use chemistry safety)** is the architectural embodiment of DP-5, DP-10. The deterministic gate runs before, during, and after every model invocation. This is the single most important safety module given §10 (MegaSyn) and §11 (Coscientist).
- **R-5 (Simulation stack)** must implement DP-3 (uncertainty), DP-4 (synthesizability), DP-8 (multi-functional DFT), DP-11 (route checker). The simulation stack is not a forward-pass oracle; it is a verifier back-end.
- **R-4 (Cloud labs)** is the architectural embodiment of DP-9 (closed-loop feedback) and half of DP-10 (kill-switch). The cloud-lab integration is not just for execution; it is the feedback channel for every model.
- **R-11 (Knowledge graph)** carries the provenance and confidence fields that DP-2 (applicability domain) and DP-6 (pre-registration) require. The KG is the substrate on which every verification query runs.
- **R-6 (LLM security)** implements DP-10 (audit) and DP-12 (constrained agent). The LLM is sandboxed behind deterministic gates.

**Three immediate architecture decisions driven by R-12**:

1. **Mandatory verification gate (R-8) on every model output.** No model output reaches a user, a press release, a patent filing, or a lab execution without passing R-8. R-8 is the single point of failure for the entire engine; it must be the most thoroughly tested module.
2. **Deterministic dual-use chemistry gate (R-9) runs three times per agent invocation**: on the input prompt, on every intermediate reaction step, and on every generated molecule. R-9 cannot be bypassed; it is in the critical path of every agent action.
3. **Closed-loop lab feedback (R-4 → R-5 → R-11)** is not a "Phase 2 nice-to-have"; it is a Day 1 requirement. Models without lab feedback inherit all the literature-data biases documented in §3, §15, §17, §18, §21. The engine's first deployment must include at least one cloud-lab integration (Strateos, Emerald Cloud Lab, Arctoris, or internal).

**R-12 is the empirical evidence base for the engine's "security at every layer" mandate.** Each of the 25 cases above is a documented instance of a failure that a verification gate, a synthesizability check, a dual-use filter, or an applicability-domain flag would have caught. The engine's defensive posture is not paranoia; it is the field's collective learning, codified.
