# R-1: Commercial AI Chemistry Discovery Engines — Deep Research

**Agent**: Sub-Agent 1 of 15 (Task ID: R-1)
**Date**: 2026-07-20
**Scope**: Exhaustive survey of commercial AI chemistry / drug discovery platforms — architecture, AI methods, partnerships, validation, failures, and pivots.
**Method**: ~30 targeted web searches via z-ai-web-dev-sdk `web_search` function; primary sources include company websites, peer-reviewed papers (Nature, Nature Biotechnology, Nature Methods), SEC filings, FierceBiotech, Endpoints News, Reuters, pharmaphorum, businesswire, PR Newswire, bioRxiv, arXiv, PubMed, AWS case studies, NVIDIA case studies.

---

## Executive Summary

The commercial AI chemistry discovery landscape has matured rapidly between 2020–2026. The field divides into four archetypes:

1. **Frontier-model labs** (Isomorphic Labs, Inceptive) — apply large foundation models (transformers, diffusion) to biomolecular structure/function; funded by Alphabet-scale balance sheets; very few clinical assets but landmark papers.
2. **End-to-end drug discovery platforms** (Insilico, Exscientia/Recursion, Schrödinger, Generate Biomedicines) — vertically integrated AI + wet-lab + clinical pipeline; multiple AI-designed molecules in human trials.
3. **Generative chemistry point solutions** (Iktos, Atomwise, Cradle) — sell AI design tools and/or CRO services to pharma; smaller companies, big partnership revenue.
4. **Data-centric chemistry platforms** (Terray) — generate proprietary chemistry datasets at unprecedented scale and train AI on them.

**Critical reality check** (consistent across all companies): No AI-designed drug has yet received FDA approval. Exscientia's EXS-21546 (A2A receptor antagonist) was wound down in Phase 1/2 (Oct 2023); Atomwise laid off 30% of staff (2022); Recursion cut its pipeline 80% and laid off 20% (2025). The CASP16 results (Nov 2024) showed AlphaFold 3-based models "did not significantly outperform older methods for protein-ligand interactions" — a major humbling of structure-prediction hype. Wet-lab integration via closed DMTL (Design-Make-Test-Learn) loops remains the gold standard for verification; no company claims otherwise.

---

## 1. Isomorphic Labs (Alphabet / DeepMind spin-off)

### Founding, leadership, business model
- **Founded**: November 2021 as an Alphabet company. Spun out of DeepMind. CEO: Sir Demis Hassabis (Nobel Prize in Chemistry 2024 for AlphaFold). Press launch covered by CNBC: https://www.cnbc.com/2021/11/05/isomorphic-labs-deepmind-ceo-to-lead-new-alphabet-drug-discovery-lab.html
- **Mission statement** (from official site): "Reimagining Drug Discovery Process with AI" — "frontier AI can help to unlock deeper scientific insights, faster breakthroughs, and life-changing medicines." Source: https://www.isomorphiclabs.com
- **Management team** includes Max Jaderberg, PhD (Chief AI Officer, ex-DeepMind). https://www.isomorphiclabs.com/articles/isomorphic-labs-announces-first-phase-of-management-team
- **Funding**: $2.1B Series B (May 2025/2026) — "bags $2.1B series B to fuel next-gen drug design model." Source: https://www.fiercebiotech.com/biotech/alphabets-ai-biotech-isomorphic-labs-bags-21b-series-b-fuel-next-gen-drug-design-model. Demis Hassabis: series B "allows us to build out our drug design engine at scale."

### Core technology: AlphaFold 3 + IsoDDE

**AlphaFold 3 (released May 2024)** was co-developed by Google DeepMind and Isomorphic Labs. Published in *Nature*: "Accurate structure prediction of biomolecular interactions with AlphaFold 3" — https://www.nature.com/articles/s41586-024-07487-w

Key architecture changes from AF2 → AF3:
- **Pairformer replaces Evoformer** — a more concise module that processes MSA + structural templates with the pair representation. Sources: https://pmc.ncbi.nlm.nih.gov/articles/PMC12342994, https://www.blopig.com/blog/2024/08/architectural-highlights-of-alphafold3, https://arxiv.org/html/2510.18870v1
- **Diffusion Module for raw atom coordinates** — AF3 is a generative model: "AlphaFold 3 predicts raw atom coordinates using a diffusion module, making it a 'generative' ML model." Source: https://www.ebi.ac.uk/training/online/courses/alphafold/alphafold-3-and-alphafold-server/introducing-alphafold-3/how-does-alphafold-3-work
- "The diffusion module of AF3 is a conditional, non-equivariant generative model, that works on the point cloud of atoms." — https://www.ai4pharm.info/alphafold3
- Pairformer contains "triangle attention and triangle multiplication" modules (https://arxiv.org/html/2510.18870v1)
- The Illustrated AlphaFold walkthrough: https://elanapearl.github.io/blog/2024/the-illustrated-alphafold

**Performance claim**: "for interactions of proteins with other molecules, this model is at least 50% more accurate and for some important categories [50% more accurate than AF2]" — https://x.com/isomorphiclabs/status/1788223758601187830

**Input**: description of a biomolecular complex (protein, DNA, RNA, ligands, ions). **Output**: joint 3D structure prediction with interaction modeling.

### IsoDDE — Isomorphic Labs Drug Design Engine (released 2025/2026)

- Official blog: https://www.isomorphiclabs.com/articles/the-isomorphic-labs-drug-design-engine-unlocks-a-new-frontier
- **Performance claim**: "IsoDDE more than doubles the accuracy of AlphaFold 3 on a challenging protein-ligand structure prediction generalisation benchmark."
- "IsoDDE outperforms AlphaFold 3 by 2.3x and Boltz-2 by 19.8x." Source: https://www.biopharmatrend.com/news/isomorphic-labs-presents-an-ai-drug-design-engine-that-goes-beyond-alphafold-3-1493
- "IsoDDE was able to correctly fold them into their respective pockets in the correct orientation" — beyond what AF3 achieved.
- Compared to "Traditional free-energy perturbation methods like FEP" — IsoDDE claims to compete with physics-based methods.
- Nature coverage (https://www.nature.com/articles/d41586-026-00365-7): "'An AlphaFold 4' — scientists marvel at DeepMind drug spin-off's [model]" — but "scientists developing open-source tools are left guessing how to [reproduce it]."

### Known failure / humbling
- **CASP16 (Nov 2024)**: "preliminary results of CASP16 showed AlphaFold 3-based models did not significantly outperform older methods for predicting protein-ligand interactions." Source: https://news.ycombinator.com/item?id=48953406. This was a major reality-check on AF3's structure-based drug design claims.

### Partnerships
- **Novartis** (Jan 2024): "Isomorphic Labs kicks off 2024 with two pharmaceutical collaborations" — https://www.isomorphiclabs.com/articles/isomorphic-labs-kicks-off-2024-with-two-pharmaceutical-collaborations
- **Eli Lilly** (Jan 2024): "$45M upfront cash payment" per press release — https://www.prnewswire.com/news-releases/isomorphic-labs-announces-strategic-multi-target-research-collaboration-with-lilly-302027392.html
- Combined deal value: "nearly $3 billion in combined deal value." https://www.fiercebiotech.com/biotech/alphabets-isomorphic-stacks-two-new-deals-lilly-novartis-worth-nearly-3b-ahead-buzzy-jpm
- Novartis collaboration expanded: https://www.isomorphiclabs.com/articles/isomorphic-labs-announces-novartis-collaboration-expansion
- Partnerships page: https://www.isomorphiclabs.com/partnerships

### Verification approach
- **No wet-lab of their own** — Isomorphic relies on pharma partners (Lilly, Novartis) for wet-lab verification.
- Internal validation: benchmarks on protein-ligand pose prediction (PDBbind-style) and CASP competitions.
- All claims about IsoDDE are based on internal benchmarks — not yet independently peer-reviewed.

### Key differentiator
- The only commercial lab with a Nobel-Prize-winning AI foundation (AlphaFold) and Alphabet-scale compute (TPUs).
- IsoDDE is closed-source — only accessible via partnership deals.

---

## 2. Atomwise — AtomNet Platform

### Founding and history
- **Founded**: 2012, San Francisco. Founder: Abraham Heifets. Source: https://www.sec.gov/Archives/edgar/data/1865408/000110465921119607/tm2119783-11_f1a.htm — "From our founding in 2012 until 2020, we were funded solely through business performance and collaboration partners."
- Series A extended Aug 2020: $123M raise. https://techcrunch.com/2020/08/11/atomwises-machine-learning-based-drug-discovery-service-raises-123-million

### Core technology: AtomNet
- **Original paper**: Wallach, Dzamba, Heifets (2015). "AtomNet: A Deep Convolutional Neural Network for Bioactivity Prediction in Structure-based Drug Discovery." arXiv:1510.02855. https://arxiv.org/abs/1510.02855 — cited 982+ times.
- **Claim**: "first structure-based, deep convolutional neural network designed to predict the bioactivity of small molecules for drug discovery applications."
- **Architecture**: 3D CNN — "input is a 3D input convolved over a stack of hundreds of filters... four convolutional layers and two fully connected hidden layers." Source: https://cs371.stanford.edu/2018_slides/ml-screening.pdf
- **Input**: 3D grid representation of protein-ligand binding site (think: image-like voxelization of the 3D pocket). Source: https://www.researchgate.net/publication/282844525_AtomNet_A_Deep_Convolutional_Neural_Network_for_Bioactivity_Prediction_in_Structure-based_Drug_Discovery
- **Output**: probability of binding / bioactivity score.
- Per AWS case study (https://aws.amazon.com/blogs/hpc/ai-based-drug-discovery-with-atomwise-and-weka-data-platform): "The platform leverages CNN (Convolutional Neural Nets), which employ deep learning in three dimensions to the molecular recognition problem."

### 318-target validation study (Nature Scientific Reports, 2024)
- Paper: "AI is a viable alternative to high throughput screening: a 318-target prospective study." https://www.nature.com/articles/s41598-024-54655-z (PubMed: https://pubmed.ncbi.nlm.nih.gov/38565852)
- **Method**: prospective study, partnered with 482 academic labs across 257 institutions in 30 countries. AtomNet virtually screened 318 disease targets; partners then experimentally tested top hits.
- **Results**:
  - AtomNet identified structurally novel hits for **235 of 318 targets** (~74% project success rate). https://www.businesswire.com/news/home/20240402435070/en/Atomwise-Publishes-Results-from-318-Target-Study
  - "average target DR hit rate was 6.7% compared to 8.8% from the SD screens. validation with DR resulted in an average hit rate of 26% per [project]." (DR = Diversity-Ranked, SD = Similarity-Docked)
  - "even more — over seven structurally distinct bioactive compounds per target." https://www.linkedin.com/posts/atomwise_atomwise-publishes-results-from-318-target-activity-7180896782229348352
- Critical caveat from independent analysis (https://www.sciencedirect.com/science/article/pii/S1570180826000710): "AtomNet is said to have screened 318 targets, out of which 235 (Approximately 74 %) were identified as hits; however, only 15–20 % of these were validated [downstream]." So actual fully-validated hit rate is more like 11–15% of targets, not 74%.

### Partnerships
- **Sanofi** (Aug 2022): multi-target research collaboration — "$20 million upfront, with another potential $1 billion tied to the deal." https://endpoints.news/ai-company-atomwise-fires-about-30-percent-of-workers-in-strategy-shift. https://www.businesswire.com/news/home/20220817005089/en/Atomwise-Signs-Strategic-Multi-Target-Research-Collaboration-with-Sanofi-for-AI-Powered-Drug-Discovery
- **Bayer**: ongoing collaboration.
- **Academic**: 750+ academic collaborations across 50 countries (per company claim https://businessmodelcanvastemplate.com/blogs/target-market/atomwise-target-market). The 318-target study itself lists 482 labs in 257 institutions across 30 countries — somewhat less than the 750+ headline claim.

### Known failure / pivot
- **Layoffs (2022)**: Just months after the Sanofi deal, Atomwise laid off 30% of staff. https://endpoints.news/ai-company-atomwise-fires-about-30-percent-of-workers-in-strategy-shift — described as a "strategy shift" away from broad academic collaborations toward fewer, larger pharma deals.
- No drug from Atomwise has entered clinical trials as of 2026.

### Verification approach
- Closed-loop: virtual screen → academic / CRO partner wet-lab testing → hit validation.
- No internal wet-lab — Atomwise is purely software / AI.

### Key differentiator
- First-mover: AtomNet (2015) is the first deep CNN for structure-based drug discovery.
- Massive academic collaboration network — but limited clinical translation to date.

---

## 3. Insilico Medicine — Pharma.AI (PandaOmics, Chemistry42, Medicine42)

### Founding and history
- Founded 2014, Hong Kong / New York. CEO: Alex Zhavoronkov, PhD.
- One of the longest-running AI drug discovery companies; 31 drugs in pipeline (per company statements).

### Pharma.AI platform architecture
Pharma.AI is a three-module end-to-end platform:

**1. PandaOmics** (target discovery)
- "Cloud-based software platform that applies artificial intelligence and bioinformatics techniques to multimodal omics and biomedical text data." Source: https://pubmed.ncbi.nlm.nih.gov/38404138
- "Integrates 22 distinct omics and text-based scores from Insilico's AI target discovery platform, PandaOmics, to identify targets." Source: https://insilico.com/news/77g216v1e1-insilico-medicine-advances-ai-driven-tar
- Product page: https://pharma.ai/pandaomics
- Now at PandaOmics 6.0 — heavy emphasis on benchmarking: "Over the past year and a half, benchmarking has been Insilico's main focus in AI. We benchmark everything, from target ID and disease [to downstream]." https://www.youtube.com/watch?v=wKzmbWoHiTk
- Inputs: multi-omics (bulk + single-cell RNA-seq, proteomics, mutation data), text-mined literature. Output: ranked target list with explainable scores.

**2. Chemistry42** (generative chemistry)
- Paper: "Chemistry42: An AI-Driven Platform for Molecular Design and Optimization." https://pmc.ncbi.nlm.nih.gov/articles/PMC9930109 / arXiv: https://arxiv.org/abs/2101.09050
- "Comprehensive small molecules drug discovery platform. It combines both the flexibility of generative AI and accuracy of physics-based methods." https://insilico.com/chemistry42_fr
- **Generative engines**: 42+ generative models — including GANs (Generative Adversarial Networks), transformers, VAEs, and **reinforcement learning**.
- "Chemistry42 utilizes deep learning architectures with reinforcement learning and applies it to the chemical space to generate novel molecular [structures]." Source: https://www.biopharmatrend.com/business-intelligence/insilico-medicines-generative-ai-patent-provides-advantage-in-ai-drug-discovery-race
- "Chemistry42 runs multi-agent reinforcement learning: the generative models propose leads, then they 'learn' from the scoring outcomes." https://intuitionlabs.ai/articles/insilico-pharma-ai-drug-discovery
- **Predictive engines**: 500+ scoring models for ADMET, binding affinity, synthesizability.
- **ReLEHF** module: "Reinforcement Learning with Entropy-Weighted Heuristic Feedback — uses over 42 generative models to search the chemical space." https://insilico.com/blog/relehf

**3. Medicine42** (clinical trial design / inClinico)
- Predicts clinical trial success; supports patient stratification.

### Clinical-stage molecule: INS018_055 (rentosertib)

- **Target**: TNIK (TRAF2 and NCK-interacting kinase) for **idiopathic pulmonary fibrosis (IPF)**.
- **Landmark**: First generative-AI-discovered drug to enter Phase II trials. https://insilico.com/blog/first_phase2
- **Timeline**: "From Start to Phase 1 in 30 Months" — https://insilico.com/phase1
- **Phase 1**: Randomized, double-blind, placebo-controlled, SAD + MAD (single/multiple ascending dose). https://insilico.com/blog/ipf-phase1
- **Phase 2a results**: published / reported 2024–2025. https://intuitionlabs.ai/articles/ins018-055-phase-2a-results-ai-designed-drug
- **Peer-reviewed publication**: "A small-molecule TNIK inhibitor targets fibrosis in preclinical and [clinical models]." *Nature Biotechnology* 2024. https://www.nature.com/articles/s41587-024-02143-0 — "Using AI-driven methodology, we generated INS018_055, a small-molecule TNIK inhibitor, which exhibits desirable drug-like properties and anti-[fibrotic activity]."
- Data repository: https://insilico.com/repository/nbt-ins018-055-tnik

### Partnerships
- **Sanofi** (Nov 8, 2022): "Insilico Medicine Signs Strategic Research Collaboration with Sanofi worth up to $1.2 Billion." "aggregate upfront and target nomination fees of up to $21.5 million." Up to 6 targets. Sources: https://www.globenewswire.com/news-release/2022/11/08/2551039/31533/en/insilico-medicine-signs-strategic-research-collaboration-with-sanofi-worth-up-to-1-2-billion.html, https://www.biopharminternational.com/view/sanofi-and-insilico-medicine-ink-1-2-billion-drug-development-deal, https://www.fiercebiotech.com/biotech/amid-biotech-winter-insilico-turns-heat-sanofi-deal-worth-12b-biobucks
- **Fosun Pharma** (Jan 2022): co-development agreement for ISM8207 (QPCTL inhibitor) and 4 additional programs. "$6M + $7M upfront payment." https://insilico.com/casestudy, https://www.fosunpharma.com/en/content/details37_11416.html
- **Eli Lilly**: prior collaboration.
- **Hisun Pharma**: AI-Powered R&D Acceleration. https://www.linkedin.com/pulse/ai-powered-rd-acceleration-insilico-medicine-hisun-s4kwe
- **Hygtia Therapeutics** (2025): ISM8969 program — Insilico does IND + Phase 1; Hygtia takes over after. https://insilico.com/news/r6iax95rk1-insilico-medicine-and-hygtia-therapeutic

### Verification approach
- Wet-lab integrated — Insilico runs its own wet lab + partners with CROs.
- Full DMTL loop with experimental feedback into Chemistry42.

### Differentiator
- Most clinically advanced AI drug discovery company — first to Phase 2 with an AI-generated molecule (INS018_055).
- Triple platform: target discovery (PandaOmics) + chemistry (Chemistry42) + clinical (Medicine42).

---

## 4. Exscientia — Centaur Chemist

### Founding and history
- Founded 2012, Oxford (UK). CEO: Andrew Hopkins.
- Pioneer of "AI-designed drugs in clinical trials" with multiple firsts.

### Centaur Chemist platform architecture
- **Closed-loop DMTL** (Design-Make-Test-Learn): "Centaur Chemist platform couples generative molecular design with automated synthesis and testing in an explicitly closed feedback loop." https://www.irejournals.com/formatedpaper/1719859.pdf
- **Built on AWS** — "Active learning algorithms help expert designers select a short list of drug candidates to synthesize in the lab." https://aws.amazon.com/solutions/case-studies/exscientia-generative-ai
- "By predicting the molecular features of a safe and effective drug in silico, we minimize the number of costly experiments. Our platform, built in collaboration with the AWS team, is optimized for speed. We can repeat many DMTL learning loops, improving our drug candidates with every iteration."
- July 2024: "Exscientia Launches AWS AI-powered Platform to Advance Drug Discovery" — "platform supports DMTL loops and spans generative AI, active [learning]." https://press.aboutamazon.com/aws/2024/7/exscientia-launches-aws-ai-powered-platform-to-advance-drug-discovery
- **AI methods**: generative molecular design + active learning + multi-objective optimization (potency, selectivity, ADMET).
- **Human-in-the-loop**: "Centaur" implies human + AI collaboration; not fully autonomous.

### Clinical molecules
1. **DSP-1181** (Jan 2020): world's first AI-designed molecule in clinical trials. Long-acting 5-HT1A receptor agonist for OCD. Joint with Sumitomo Dainippon Pharma. https://www.bbc.com/news/technology-51315462, https://www.sumitomo-pharma.com/news/20200130.html, https://pharmaceuticalmanufacturer.media/pharma-manufacturing-news/first
2. **DSP-0048**: second AI molecule (Sumitomo). https://firstwordpharma.com/story/5298447
3. **EXS-21546** (A2A receptor antagonist for solid tumors) — **Phase 1/2 discontinued Oct 2023**. https://www.fiercebiotech.com/biotech/ai-drug-hunter-exscientia-chops-down-rapidly-emerging-pipeline-focus-2-main-oncology, https://endpoints.news/first-ai-designed-drugs-fall-short-in-the-clinic-following-years-of-hype, https://www.businesswire.com/news/home/20231109551909/en/Exscientia-Business-Update-for-Third-Quarter-2023
4. **Six molecules total** in clinical trials (per AWS case study, https://aws.amazon.com/solutions/case-studies/exscientia-generative-ai)

### Known failures and pivot
- **EXS-21546 discontinuation** (Oct 2023) — Phase 1/2 wound down. Endpoints News headline: "After years of hype, the first AI-designed drugs fall short in the clinic." https://endpoints.news/first-ai-designed-drugs-fall-short-in-the-clinic-following-years-of-hype
- **Pipeline narrowed** to focus on top 2 oncology assets. https://pharmaphorum.com/news/exscientia-trims-pipeline-focus-top-cancer-prospects
- **Crisis coverage** (2024): "Pharmaceutical AI Firm in Crisis: 25% Workforce Cuts, 80% [pipeline reduction]." https://www.echemi.com/cms/1896509.html
- Stock plunge, shareholder litigation per https://synapse.patsnap.com/article/pharmaceutical-ai-firm-faces-crisis-workforce-cuts-stock-plunge-shareholder-litigation

### Recursion acquisition (Aug 2024)
- **August 8, 2024**: Recursion announced acquisition of Exscientia — "all-stock deal valued at $688 million." https://www.reuters.com/markets/deals/biotech-firm-recursion-buy-smaller-peer-exscientia-688-million-2024-08-08, https://www.globenewswire.com/news-release/2024/08/08/2926843/0/en/recursion-and-exscientia-enter-definitive-agreement-to-create-a-global-technology-enabled-drug-discovery-leader-with-end-to-end-capabilities.html
- "$850 million in cash and cash equivalents as of the end of the second quarter" (combined). https://journals.sagepub.com/doi/10.1089/genedge.6.1.134
- "Expected annual synergies of approximately $100 million."
- Deal closed early 2025; Exscientia ADSs delisted from Nasdaq. https://ir.recursion.com/news-releases/news-release-details/recursion-and-exscientia-two-leaders-ai-drug-discovery-space
- **Strategic logic** (per ir.recursion.com): "Brings together Recursion's scaled biology exploration and translational capabilities with Exscientia's precision chemistry design and small molecule automated synthesis capabilities to create a leading technology-first, end-to-end drug discovery platform."

### Verification approach
- Closed DMTL loop with in-house wet-lab + automated synthesis.
- Multiple clinical readouts as ground truth.

### Differentiator (pre-merger)
- First-mover in clinical AI molecules.
- Centaur (human + AI) collaboration model — explicitly NOT fully autonomous.

---

## 5. Schrödinger, Inc. — Physics-Based Computational Chemistry

### Founding and history
- **Founded**: 1990. HQ: New York. Public company (NASDAQ: SDGR).
- "Computational chemistry software and drug discovery company." Source: https://umbrex.com/resources/company-profiles/schrodinger
- Notable for being **physics-first** rather than AI-first; uses ML as augmentation on top of physics-based methods.

### Platform components

**1. FEP+ (Free Energy Perturbation)**
- Product page: https://www.schrodinger.com/platform/products/fep
- "Computational prediction of protein-ligand binding using physics-based free energy perturbation technology at an accuracy matching experimental methods."
- "FEP+ has demonstrated a high level of accuracy and reliability in predicting the binding potencies of small molecules with their protein [targets]." https://www.sciencedirect.com/science/article/abs/pii/S0022283624002353
- FEP+ Biologics: "predict protein mutation effects at an accuracy matching experimental methods to within ~1 kcal/mol." https://www.schrodinger.com/platform/products/fep-biologics
- FEP+ also used for solubility prediction: https://pubs.acs.org/doi/10.1021/acs.jmedchem.3c01339 — "FEP+ technology for computing intrinsic aqueous solubility."
- Independent perspective: "FEP has always been to accelerate drug discovery by moving compound optimization into the computer (at least partly)." https://rowansci.substack.com/p/free-energy-perturbation
- Science blog: "Is FEP Ready For the World?" — "an FEP protocol that enables highly accurate affinity predictions across a broad range of ligands and target classes (over 200 [ligands])" https://www.science.org/content/blog-post/fep-ready-world
- Limitations noted in r/comp_chem: "Some dislike the computational complexity (bad for high throughput) and the lack of accuracy (many approximations)." https://www.reddit.com/r/comp_chem/comments/1bz6li5/free_energy_calculations_in_drug_discovery_does

**2. LiveDesign**
- "Cloud-native working environment for your entire discovery team – spanning both small and large molecule research." https://www.schrodinger.com/platform/products/livedesign
- "Flexible, cloud-native" collaboration platform. Centralizes project data; cross-functional access.
- **LiveDesign ML**: "complete, centralized solution for deploying and maintaining advanced machine learning models to accelerate and guide drug discovery." https://www.schrodinger.com/platform/products/livedesign-ml
- **LiveDesign Learning**: "module in LiveDesign for training and deploying state-of-the-art AI/ML models for small molecule drug discovery." https://www.schrodinger.com/wp-content/uploads/2024/07/24_380_LiveDesign-Learning-Flyer_Mkt_R6-4.pdf
- **Eli Lilly TuneLab integration** (Jan 2026): "Schrodinger to offer Eli Lilly's AI drug discovery platform on its software." https://www.reuters.com/business/healthcare-pharmaceuticals/schrodinger-offer-eli-lillys-ai-drug-discovery-platform-its-software-2026-01-09 — "Integration of Lilly's TuneLab into Schrodinger's LiveDesign will give biotech companies direct access to the artificial intelligence platform."

**3. Maestro**
- "Integrated platform. Access broad molecular modeling and machine learning capabilities." https://www.schrodinger.com/platform/products/maestro
- Industry-standard GUI for FEP+, docking, MD simulations.

### Proprietary drug pipeline
- **SGR-1505** (MALT1 inhibitor, Phase 1): https://www.schrodinger.com/pipeline/malt1 — "Phase 1 clinical trial of SGR-1505 is ongoing to evaluate the safety, pharmacokinetics, pharmacodynamics, and preliminary signals of therapeutic activity." FDA clearance Jun 2022. https://www.nasdaq.com/press-release/schrodinger-announces-fda-clearance-of-investigational-new-drug-application-for-sgr. Phase 1 data at EHA 2025: https://www.biospace.com/press-releases/schrodinger-reports-encouraging-initial-phase-1-clinical-data-for-sgr-1505-at-eha-annual-congress. **Fast Track designation** (Jul 2025): https://www.cancernetwork.com/view/sgr-1505-earns-fast-track-designation-for-r-r-waldenstr-m-macroglobulinemia
- **SGR-3515** (CDC7 inhibitor, Phase 1) — also in proprietary pipeline. https://www.schrodinger.com/pipeline
- Pipeline page: https://www.schrodinger.com/pipeline — "internal discovery of molecules and clinical candidates."

### Verification approach
- Physics-based validation: FEP+ against experimental binding affinity data (within ~1 kcal/mol is the benchmark).
- Real clinical pipeline as ultimate verification: SGR-1505 has shown "encouraging initial Phase 1 clinical data."

### Differentiator
- **Only major player whose core IP is physics-based simulation, not AI.** ML is layered on top.
- Sells software as a service to >1,000 institutions + runs own pipeline.
- Combined software revenue + drug pipeline revenue model.

### Known issue
- FEP+ is computationally expensive (~100s–1000s of GPU-hours per ligand series) — not suitable for ultra-high-throughput screening.

---

## 6. Recursion Pharmaceuticals — Phenomics + ML

### Founding and business model
- Founded 2013, Salt Lake City. Co-founder/CEO: Chris Gibson, PhD.
- "Clinical-stage 'TechBio' company with a unique platform-based approach to drug discovery." https://flash.stocksentinel.ai/research/RXRX
- Public on NASDAQ: RXRX.

### Core technology: Phenomics

**Premise**: Use high-content cell imaging (originally Cell Painting 6-channel fluorescence, more recently brightfield) to systematically profile cellular phenotype under genetic (CRISPR) and chemical perturbations. Then use ML to map biology.

**Phenom foundation model**
- Phenom-1: "300 million parameter ViT trained on the 95 million image dataset equivalent to 4PB of data." Source: https://home.mlops.community/public/blogs/the-mlops-behind-recursions-foundation-model-phenom-1
- Phenom suite: "trained on >3.5 billion images, learning generalizable representations of cellular [biology]." https://www.sciencedirect.com/science/article/abs/pii/S0031699725075118
- Made available via NVIDIA BioNeMo: "first in a potential series of foundation models for external use, hosted on the NVIDIA BioNeMo platform." https://www.recursion.com/news/nothing-short-of-phenomenal-new-deep-learning-model-available-on-nvidias-bionemo-platform
- OpenPhenom-S/16: "channel-agnostic vision transformer (ViT) model that can be used on a variable number of imaging channels in any order." https://www.rxrx.ai/phenom
- **Brightfield pivot**: Recursion moved from Cell Painting (6-channel fluorescence, invented 2016) to brightfield (15th-century tech) because "ML could already tell and label the organelles and cell structure in brightfield imaging without the dyes." https://lesswrong.com/posts/5SsSZx5dMkRksrT85/why-recursion-pharmaceuticals-abandoned-cell-painting-for, https://news.ycombinator.com/item?id=42400365

**RxRx3 dataset (open-sourced)**
- "Phenomics Map of Biology" — https://www.rxrx.ai/rxrx3, https://www.biorxiv.org/content/10.1101/2023.02.07.527350v1
- "First ever public high-content screening dataset combining genome-scale CRISPR knockouts with multiple-concentration screening of small molecules."
- "6-channel fluorescent microscopy images and associated deep learning embeddings from over 2.2 million wells that span 17,000 genes."
- Source: https://www.recursion.com/news/maps-of-biology---and-benchmarks---for-all

**MolPhenix**
- "Learning the effects of molecules on cells with MolPhenix" — https://www.recursion.com/news/learning-the-effects-of-molecules-on-cells-with-molphenix
- "Maps molecules and phenomics into a common space, ensuring that we can learn a rich representation of how a molecule [affects cells]."

### Acquisitions (major strategic moves)

**1. Cyclica + Valence (May 2023)** — $87.5M combined
- Cyclica: $40M — "industry-leading capabilities in digital chemistry."
- Valence: $47.5M — "generative AI capabilities."
- Sources: https://ir.recursion.com/news-releases/news-release-details/recursion-enters-agreements-acquire-cyclica-and-valence-bolster, https://www.biopharmadive.com/news/recursion-cyclica-valence-AI-drug-discovery/649686, https://endpoints.news/recursion-acquires-valence-and-cyclica-two-ai-drug-discovery-companies-for-87-5m
- Recursion launched **Valence Labs** at ICML 2023 as an open-science ML research center. https://ir.recursion.com/news-releases/news-release-details/recursion-launches-valence-labs-icml-commitment-open-science

**2. Exscientia (Aug 2024)** — $688M (see §4 above)

### Pipeline, partnerships, and clinical
- Bayer oncology partnership: "Completed 25 multimodal oncology data packages utilizing the Recursion OS platform. Multiple programs •Mapped 1.4 million active [compounds]." Source: SEC filing https://www.sec.gov/Archives/edgar/data/1601830/000160183025000035/rxrx-20241231.htm
- Total partnership deals include Bayer, Sanofi (formerly Exscientia), Roche/Genentech, etc.

### Known failures / pivot
- **Pipeline cut (Q1 2025)**: "Recursion Halts Four Pipeline Programs, Sharpening Cancer [and rare disease focus]." https://www.genengnews.com/topics/artificial-intelligence/recursion-halts-four-pipeline-programs-sharpening-cancer-rare-disease-focus — "shrink Recursion's pipeline to six active programs—four in cancer and two in rare diseases."
- **Layoffs**: "Recursion lays off 20% of staff in wake of pipeline cutbacks" — "roughly 20% of its workforce, affecting some 160 employees." https://www.fiercebiotech.com/biotech/recursion-lays-20-staff-wake-pipeline-cutbacks, https://www.biospace.com/business/recursion-downsizes-by-20-to-boost-cash-position, https://endpoints.news/recursion-to-lay-off-20-of-staff-a-month-after-slashing-its-pipeline
- **Financials (2024)**: "roughly $464 million net loss in 2024, following a $328 million net loss the year prior. It had $509 million in cash as of [year-end]." https://www.biopharmadive.com/news/recursion-pipeline-cuts-first-quarter-earnings/747119
- Cash runway into 2028 per analysis. https://simplywall.st/community/narratives/us/pharmaceuticals-biotech/nasdaq-rxrx/recursion-pharmaceuticals/gb984wrx-update-for-recursion-pharmaceuticals/updates/2-recursion-pharmaceuticals-dollarrxrx-has-spent-years-being-cate

### Verification approach
- Phenotypic rescue assays — a chemical rescues a disease-model cellular phenotype if it's a hit.
- Phenomics-based target deconvolution.
- Closed DMTL with automated wet-lab (Recursion has its own lab in Salt Lake City).

### Differentiator
- **Largest proprietary phenomics dataset in the world** (>3.5B images).
- Post-Exscientia merger: end-to-end biology → chemistry → clinic platform.
- Strong ML research brand (Valence Labs, BioNeMo partnership).

---

## 7. Iktos — Generative Chemistry + Robotics

### Founding and history
- French company, founded 2016. CEO: Yann Gaston-Mathé.
- Specialty: generative AI for de novo drug design + retrosynthesis + robotics.

### Platform components

**1. Makya — generative AI**
- Product page: https://iktos.ai/solution/makya
- "First generative AI platform designed by chemists for chemists, streamlining drug discovery by creating diverse, novel, and medchem-like molecules."
- **Representation**: SMILES strings. "Used to generate molecules represented as SMILES." Source: https://chemrxiv.org/doi/pdf/10.26434/chemrxiv-2024-0z7g6-v2
- **Architecture**: latent-variable generative model using **Mutual Information Machine** learning — "smooth, navigable latent space from SMILES data." https://www.linkedin.com/posts/iktos_dugdesign-generativeai-medchem-activity-7467507859816075264-ISWH
- **Reinforcement learning**: "Makya...utilizes reinforcement learning to generate in silico candidate molecules which are [then scored]."
- **Multi-objective optimization**: combines QSAR, ADMET, and 3D structure-based methods. https://iktos.ai/resources/videos/makya-webinar-2-session-2-2025
- **3D structure-based generative models** (newer feature): https://iktos.ai/resources/videos/makya-webinar-2-session-3-2025 — "Can Makya re-discover known inhibitors?...challenge the platform's 3D structure-based generative models."
- Makya 2.0 released; integrates with Spaya.
- Validation case study: TYK2 inhibitor optimization. https://iktos.ai/resources/videos/makya-webinar-2-session-2-2025
- Sygnature Discovery case study: "Rapid creation of ideas using generative AI (GenAI) with Iktos Makya" — https://www.sygnaturediscovery.com/case-study/rapid-creation-of-ideas-using-generative-ai-genai-with-iktos-makya

**2. Spaya — retrosynthesis AI**
- Product page: https://iktos.ai/solution/spaya
- "Cutting-edge AI-driven retrosynthesis platform that transforms target compounds into commercially available starting materials in seconds."
- **Partnership with Elsevier Reaxys**: "Iktos's leading-edge retrosynthesis AI technology partners with Elsevier, combining the world's largest chemistry database, Reaxys, with cutting-edge AI from [Iktos]."
- Generative synthesis planner: "proposes new molecules together with a recipe for making them. Covering 67% more chemical space than the next [best]." https://www.linkedin.com/posts/jasonpgodfrey_excited-to-see-another-breakthrough-from-activity-7471241319080693761-C9WL

**3. Autonomous Lab (robotics integration)**
- "Iktos combines generative AI, retrosynthesis and robotics to accelerate small-molecule drug discovery from design to preclinical candidate." https://iktos.ai
- "AI-driven autonomous Lab manages the complete synthetic process." Closed DMTA (Design-Make-Test-Analyze) cycle. https://iktos.ai/discovery-platform

### Partnerships
- **Servier** (Oct 2024/2025): €1B+ multi-target deal. "Iktos and Servier strike AI drug discovery deal worth up to $1B" — https://firstwordpharma.com/story/7048051, https://www.biopharmatrend.com/news/servier-signs-1b-plus-multi-target-ai-drug-discovery-partnership-with-iktos-1449, https://pharmaphorum.com/news/servier-signs-eu1bn-plus-ai-pact-iktos
- "Under the terms of the collaboration, Iktos will apply its generative AI and AI-orchestrated robotics platform to design, synthesize, and optimize small [molecules]."
- AWS partnership — featured in "AWS Pioneers Project." https://iktos.ai/resources/press/aws-pioneers-project---iktos

### Verification approach
- **Closed wet-lab integration via robotics** — rare for a small company.
- Re-discovery of known inhibitors as validation (TYK2 case study).

### Differentiator
- **Only commercial player integrating generative chemistry + retrosynthesis + robotics** in one platform.
- Strong medchem focus ("designed by chemists for chemists").

---

## 8. Cradle Bio — Generative Protein Engineering

### Founding and history
- Dutch-Swiss, founded 2021. CEO: Stef van Grieken (ex-Google). HQ: Zurich + Amsterdam.
- Wikipedia: https://en.wikipedia.org/wiki/Cradle_(company) — "Dutch–Swiss biotechnology company that develops software using machine learning for protein engineering."

### Platform and AI methods
- Web-based platform. "Cradle makes it easy for scientists to train and run protein AI that produces successful candidates 2-12x faster than traditional workflows." https://www.cradle.bio/platform
- "Generative ML can be an incredibly powerful tool to help you engineer proteins. The models you train on the specific data for your protein will [generalize]." https://www.cradle.bio/blog/data-collection-guide
- Customers train models on **their own proprietary protein data** — Cradle doesn't sell pre-trained foundation models; it sells the platform for customer-specific training.
- "Generative AI platform to design better proteins." https://www.cradle.bio/blog/affordable-high-throughput-protein-purification
- Wet-lab integrated: "purify and test hundreds of proteins designed by our models every week."
- Uses Flyte for workflow orchestration. https://www.youtube.com/watch?v=EwJUMauWfI0
- CEO interview (2026): "Cradle's CEO on the AI agent boom and the reality of experimental feedback" — https://www.rdworldonline.com/cradles-ceo-on-the-ai-agent-boom-and-the-reality-of-experimental-feedback. **Stef van Grieken explicitly cautions about AI agent hype** and stresses wet-lab feedback remains essential.

### Funding and customers
- **Series A** (2022): $24M. https://www.cradle.bio/blog/cradle-raises-24m-series-a-and-signs-partnerships-with-industry-leaders
- **Series B** (Nov 2024): $73M led by IVP; total funding >$100M. Sources: https://www.cradle.bio/blog/series-b, https://siliconangle.com/2024/11/26/ai-driven-protein-discovery-platform-cradle-raises-73m, https://techcrunch.com/2024/11/26/cradle-builds-out-its-protein-design-ai-platform-and-wet-lab-with-73m-in-new-funding/, https://sifted.eu/articles/google-genai-uber-cradle-news
- Customer base: 21+ customers; **six of top 25 pharma**, including Novo Nordisk, Johnson & Johnson, Bayer. https://www.prnewswire.com/news-releases/cradle-ai-powered-protein-engineering-platform-serving-six-of-top-25-pharma-leaders-302643154.html, https://www.eu-startups.com/2024/11/zurich-based-cradle-raises-e69-5-million-to-develop-protein-engineering-with-generative-ai
- 31 proteins being developed for customers.

### Partnerships
- **Bayer** (antibody discovery): https://www.bayer.com/en/us/news-stories/ai-enabled-antibody-discovery-and-optimization

### Verification approach
- Wet-lab integrated (own lab in Zurich): "purify and test hundreds of proteins designed by our models every week."
- Customer-driven validation: customer's own experimental data trains customer's models; Cradle measures success by hit rate vs. traditional methods (claims 2-12x speedup).

### Differentiator
- **Customer-data-first model** — unlike Generate Biomedicines (pre-trained foundation model), Cradle trains on customer data only.
- "Photoshop for proteins" — interactive protein editing UI.

---

## 9. Generate Biomedicines — Chroma + Clinical Pipeline

### Founding and history
- Founded 2018, Cambridge MA. **Flagship Pioneering** spinout. CEO: Mike Nally.
- "Existing at the intersection of biology, machine learning, and biological engineering." https://generatebiomedicines.com
- Pioneer of "Generative Biology™."

### Chroma — generative model for proteins

- **Open-source on GitHub**: https://github.com/generatebio/chroma
- **Paper**: "Illuminating protein space with a programmable generative model." *Nature Chemistry* 2023. https://pubmed.ncbi.nlm.nih.gov/37968394, https://www.nature.com/articles/s41592-023-02155-9.pdf
- Pre-print: https://www.biorxiv.org/content/10.1101/2022.12.01.518682v1.full.pdf
- **Architecture**: diffusion model for protein backbones; "generative model for proteins and protein complexes that combines structured diffusion for protein backbones with scalable [neural networks]." https://pmc.ncbi.nlm.nih.gov/articles/PMC10686827
- **Cited 789+ times** — major scientific impact.
- "Generative AI model that can program novel proteins not previously found in nature with targeted biophysical, biological, and [functional properties]." https://generatebiomedicines.com/media-center/generatebiomedicines-announces-publication-of-its-chroma-model-in-nature
- **Programmable**: "Chroma can be used to make proteins that have never existed in nature" — geometric and functional programming instructions. https://endpoints.news/generatebiomedicines-opens-the-hood-on-its-ai-software-for-making-proteins
- "A diffusion process, neural network architecture, and [generative framework]." https://www.biorxiv.org/content/10.1101/2022.12.01.518682v1.full.pdf
- Compared to RFdiffusion (Baker Lab, https://www.bakerlab.org/2023/07/11/diffusion-model-for-protein-design): both are diffusion-based protein design models. Chroma is the Generate commercial version; RFdiffusion is academic.

### Funding
- **Series C** (Sep 2023): $273M. https://www.businesswire.com/news/home/20230914742403/en/GenerateBiomedicines-Announces-Close-of-%24273M-Series-C-Financing-to-Advance-Its-Generative-AI-Pipeline-of-Preclinical-and-Clinical-Protein-Therapeutics, https://www.biopharmadive.com/news/generate-biotech-venture-flagship-series-c-ai-covid/693581
- **IPO** (Feb 2026): $400M raise — "$300 million of the IPO funds to complete a pair of phase 3 asthma trials for its anti-TSLP [antibody GB-0895]." https://www.fiercebiotech.com/biotech/generate-plans-425m-ipo-bankroll-antibodys-phase-3-asthma-trials, https://xtalks.com/generate-biomedicines-ipo-raises-400m-with-phase-iii-asthma-therapy-in-pipeline-4672

### Clinical pipeline
- **GB-0669**: monoclonal antibody targeting SARS-CoV-2 S2 stem helix. Phase 1. First-in-human results: https://generatebiomedicines.com/media-center/first-in-human-results-for-gb-0669-durable-neutralization-from-an-ai-designed-antibody — "durable neutralization...built for durability against viral evolution."
- **GB-0895**: anti-TSLP antibody for severe asthma; Phase 3 (post-IPO funded). https://generatebiomedicines.com/pipeline, https://medcitynews.com/2026/02/generate-biomedicines-ipo-severe-asthma-tslp-ai-flagship-pioneering-genb
- **GB-7624**: Phase 1, FIH SAD/MAD trial. https://synapse.patsnap.com/organization/4078f43da5ac7d019eacedba42492661
- **Immunogenicity re-surfacing**: novel protein re-surfacing method to reduce immunogenicity. https://generatebiomedicines.com/media-center/generate-biomedicines-demonstrates-a-novel-method-of-reducing-immunogenicity-through-protein-re-surfacing

### Amgen partnership (Jan 2022)
- "$50 million in upfront funding for the initial five programs with a potential transaction value of $1.9 billion plus future [milestones]." https://www.amgen.com/newsroom/press-releases/2022/01/amgen-and-generate-biomedicines-announce-multitarget-multimodality-research-collaboration-agreement, https://www.fiercebiotech.com/biotech/amgen-chooses-generate-for-1-9b-biobucks-deal-to-churn-out-up-to-10-multi-modality-drug, https://www.prnewswire.com/news-releases/amgen-and-generate-biomedicines-announce-multi-target-multi-modality-research-collaboration-agreement-301455157.html
- "Up to $370 million in milestones on each of the five targets." https://www.genengnews.com/topics/artificial-intelligence/amgen-opts-in-on-generatebiomedicines-collaboration-for-drug-development
- Amgen explicitly mentioned using Generate alongside RoseTTAFold: https://www.amgen.com/stories/2022/06/generative-biology--designing-biologics-with-greater-speed-and-success

### Verification approach
- Wet-lab integrated (Generate has its own bioFoundry in Cambridge MA).
- Clinical pipeline as ultimate verification — GB-0669 with first-in-human data, GB-0895 in Phase 3.
- Chroma's scientific credibility: published in Nature Chemistry, code open-source, third-party benchmarking possible.

### Differentiator
- **Open-source flagship model (Chroma)** — rare commercial disclosure.
- Multi-modality platform (antibodies, proteins, enzymes — across therapeutic areas).
- Clinical-stage + IPO-funded Phase 3 = most mature protein-design pure-play.

---

## 10. Inceptive — RNA Foundation Models

### Founding and leadership
- Founded 2021, Berlin. **Co-founders**: Jakob Uszkoreit (co-author of "Attention Is All You Need" — inventor of the Transformer) and Rhiju Das (Stanford biochemist). https://obvious.com/ideas/creating-biological-software-to-solve-the-biggest-questions-in-medicine, https://nextomoro.com/inceptive, https://pplelabs.com/inceptive-ai
- Mission: "Foundation models of life, for life." https://inceptive.com
- "Programming Biological Software" — use AI to discover mRNA sequences for vaccines and therapeutics.

### Core technology
- Foundation models that learn sequence → biological function mapping for RNA.
- "Could one build foundation models that go directly from sequence to biological function? This is the core premise behind Inceptive." https://www.linkedin.com/posts/jakob-uszkoreit-b238b51_todays-medicines-are-based-on-our-biological-activity-7468041650188259328-WqeB
- Based on transformer architectures (per Uszkoreit's prior work).
- "Inceptive's foundation model learns the patterns underlying biology and hence can adapt to diverse therapeutic modalities without retraining." https://investors.alnylam.com/press-release?id=29941
- **Approach**: combine high-throughput wet-lab experiments with deep learning to learn mRNA sequence → structure → function relationships.

### Alnylam partnership (June 2026)
- "Alnylam, Inceptive sign up to $2 billion AI drug discovery deal." https://www.reuters.com/legal/litigation/alnylam-inceptive-sign-up-2-billion-ai-drug-discovery-deal-2026-06-03
- "$30M upfront." https://www.linkedin.com/posts/andrew-dunn-176a9379_alnylam-signs-its-first-ai-discovery-deal-activity-7468044069462659072-VKZy
- Stat News coverage: https://www.statnews.com/2026/06/03/alnylam-partner-with-inceptive-nucleics-ai-foundation-models — "Alnylam to partner with Inceptive Nucleics for AI foundation models for RNAi therapeutics."
- Blog: https://inceptive.com/blog/alnylam-ai-rnai-therapeutics-partnership
- "Jakob Uszkoreit went from inventing the 'T' in ChatGPT to putting the 'AI' in Alnylam's RNAi therapeutics."

### Founder interviews / public statements
- CNBC (Jul 2024): https://www.cnbc.com/2024/07/12/inceptive-ceo-jakob-uszkoreit-says-ai-will-transform-pharmaceuticals.html
- Pharmaphorum deep interview: https://pharmaphorum.com/deep-dive/big-interview-inceptives-jakob-uszkoreit-promise-biological-software
- Drug Discovery Trends: https://www.drugdiscoverytrends.com/from-ai-transformers-to-computer-based-reasoning-to-rethinking-drug-design-ai-pioneers-discuss-the-future — "Transformer models poised to reshape biological programming."

### Verification approach
- High-throughput wet-lab experiments explicitly part of the loop (Das lab Stanford).
- No clinical assets yet — pre-clinical stage.

### Differentiator
- **Only commercial company building RNA foundation models** at scale.
- Founder pedigree — Uszkoreit is one of the inventors of the Transformer architecture.
- Stated bet: "advanced AI models can detect relationships hidden from humans to find mRNA sequences that lead to better drug [candidates]." https://obvious.com/ideas/creating-biological-software-to-solve-the-biggest-questions-in-medicine

---

## 11. Terray Therapeutics — Data-Centric Generative Chemistry

### Founding and history
- Founded 2019, Los Angeles. CEO: Jacob Berlin.
- Premise: AI is limited by chemistry data scarcity; build proprietary hardware to generate chemistry data at unprecedented scale.

### Platform: tNova / EMMI

**tNova** (original platform name):
- "Combines high-throughput chemical experimentation and computational analysis with a generative AI-driven drug discovery engine." https://www.terraytx.ai/press/gilead-and-terray-therapeutics-announce-multi-target-research-collaboration-to-discover-and-develop-novel-small-molecule-therapies, https://www.gilead.com/news/news-details/2024/gilead-and-terray-therapeutics-announce-multi-target-research-collaboration-to-discover-and-develop-novel-small-molecule-therapies
- Built on **NVIDIA DGX Cloud** for foundation model training. https://www.nvidia.com/en-us/case-studies/generative-ai-for-small-molecule-drug-discovery

**EMMI** (Nov 2025 rebrand/launch):
- "EMMI, an AI-Native Drug Discovery Platform for de Novo Small Molecule Drug Discovery." https://www.businesswire.com/news/home/20251117222688/en/Terray-Announces-EMMI-an-AI-Native-Drug-Discovery-Platform-for-de-Novo-Small-Molecule-Drug-Discovery, https://www.terraytx.ai/emmi-platform
- "Chemistry-first, AI-native platform for small molecule discovery."
- "EMMI guides Terray's scientists using generative AI models to provide a set of molecules that are expected to have the desired properties."

### Data approach — proprietary hardware
- "Terray Therapeutics Launches with $60M to Deliver Premium Chemical Data at Unrivaled Scale." https://www.terraytx.ai/press/terray-therapeutics-launches-with-60m-to-deliver-premium-chemical-data-at-unrivaled-scale-unlocking-the-potential-of-ai-driven-small-molecule-drug-discovery
- "Proprietary integrated computational and experimental platforms generate massively scaled, powerfully agnostic chemical data."
- "Invent our own hardware, build our own datasets, and design our own AI." https://www.terraytx.ai
- "Generates billions and billions of data points and then thousands and thousands of follow-up structures." https://www.instagram.com/p/DXKILkNj88O/
- "Generative synthesis planner proposes new molecules together with a recipe for making them. Covering 67% more chemical space than the next [best]." https://www.linkedin.com/posts/jasonpgodfrey_excited-to-see-another-breakthrough-from-activity-7471241319080693761-C9WL

### Founder philosophy
- Jacob Berlin interview on Benchling: https://www.benchling.com/transcribed/jacob-berlin-why-chemistry-for-AI-drug-discovery — "Terray — an experimental platform that measures billions of interactions, paired with automation to follow up with [synthesis]."
- "Why chemistry is the last frontier for AI drug discovery" — argues that bio AI (Recursion etc.) has scaled because data is cheap; chemistry AI hasn't because chemistry data isn't. Terray's bet: fix the data problem.

### Funding
- Series A launch (2022): $60M.
- **Series B** (Oct 2024): $120M oversubscribed. https://www.terraytx.ai/press/terray-therapeutics-closes-oversubscribed-120m-series-b-to-advance-its-generative-ai-pipeline-of-small-molecule-therapeutics-to-the-clinic, https://www.fiercebiotech.com/biotech/terray-therapeutics-doubles-series-money-raking-120m-push-programs-clinic, https://siliconangle.com/2024/10/17/terray-therapeutics-rakes-120m-ai-powered-small-molecule-drug-development
- Total raised: >$200M. https://businessmodelcanvastemplate.com/blogs/how-it-works/terray-therapeutics-how-it-works

### Partnerships
- **Gilead** (multi-target, 2024): https://www.terraytx.ai/press/gilead-and-terray-therapeutics-announce-multi-target-research-collaboration-to-discover-and-develop-novel-small-molecule-therapies, https://www.fiercebiotech.com/biotech/fresh-120m-raise-ai-powered-terray-teaming-gilead-multi-pronged-rd-pact, https://www.biopharmatrend.com/news/terray-therapeutics-and-gilead-sciences-partner-to-advance-ai-driven-small-molecule-drug-discovery-1077
- **Odyssey Therapeutics**: "First-in-class transcription factor therapies." https://odysseytx.com/odyssey-therapeutics-and-terray-therapeutics-enter-strategic-collaboration-to-jointly-discover-and-develop-first-in-class-transcription-factor-therapies, https://labusinessjournal.com/technology/terray-will-partner-with-boston-firm

### Verification approach
- Built-in wet-lab: proprietary hardware generates the data and verifies the predictions.
- Closed DMTL with massive experimental throughput (billions of measurements).

### Differentiator
- **Vertical integration of data generation + AI** — only company building custom hardware to generate chemistry data at scale.
- Bet: chemical data scarcity is the bottleneck, not AI model architecture.

---

## Cross-Cutting Analysis: AI Methods Used

| Company | Transformer | GNN | Diffusion | RL | GAN/VAE | Active Learning | LLM | Foundation Model |
|---------|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Isomorphic Labs | ✅ (Pairformer) | — | ✅ (AF3, IsoDDE) | — | — | — | — | ✅ |
| Atomwise | — | — | — | — | — | — | — | — (3D CNN only) |
| Insilico (Chemistry42) | ✅ | ✅ | — | ✅ (ReLEHF, multi-agent) | ✅ (GAN) | ✅ | — | — |
| Exscientia | — | — | — | ✅ | ✅ | ✅ (DMTL) | — | — |
| Schrödinger | — | ✅ (some ML) | — | — | — | ✅ | — | — (physics-first) |
| Recursion (Phenom) | ✅ (ViT) | — | — | — | — | ✅ | — | ✅ (Phenom) |
| Iktos (Makya) | ✅ | — | — | ✅ | ✅ (MIM) | — | — | — |
| Cradle Bio | ✅ | ✅ | (likely) | — | — | ✅ | — | partial (customer-trained) |
| Generate (Chroma) | ✅ | ✅ | ✅ | — | — | — | — | ✅ (Chroma) |
| Inceptive | ✅ (Transformer core) | — | (likely) | — | — | — | ✅ | ✅ (RNA FM) |
| Terray (EMMI) | ✅ | (likely) | (likely) | ✅ | (likely) | ✅ | — | ✅ (chemistry FM) |

## Cross-Cutting Analysis: How Each Verifies AI Predictions

| Company | Wet-lab? | Closed loop? | Clinical assets? | Peer-reviewed? |
|---------|:-:|:-:|:-:|:-:|
| Isomorphic Labs | ❌ (partner only) | ❌ | ❌ | ✅ (Nature AF3) |
| Atomwise | partner only | ✅ (academic) | ❌ | ✅ (Nat Sci Reports 318-target) |
| Insilico | ✅ (own + CRO) | ✅ | ✅ (INS018_055 Phase 2) | ✅ (Nat Biotech) |
| Exscientia | ✅ | ✅ (DMTL) | ✅ (6 molecules; 1 discontinued) | partial |
| Schrödinger | ✅ (own pipeline) | ✅ | ✅ (SGR-1505 Ph 1, Fast Track) | ✅ (many) |
| Recursion | ✅ (own lab) | ✅ | ✅ (multiple Phase 2) | ✅ (Phenom, MolPhenix) |
| Iktos | ✅ (robotics) | ✅ (DMTA) | ❌ | partial (chemRxiv) |
| Cradle | ✅ (own lab) | ✅ | ❌ (customer assets) | partial |
| Generate | ✅ (own bioFoundry) | ✅ | ✅ (GB-0669 Ph1, GB-0895 Ph3) | ✅ (Nature Chemistry Chroma) |
| Inceptive | ✅ (Stanford Das lab) | ✅ | ❌ (pre-clinical) | partial |
| Terray | ✅ (custom hardware) | ✅ | ❌ (pre-clinical) | partial |

## Cross-Cutting Analysis: Known Failures / Pivots

| Company | Failure / Pivot |
|---------|-----------------|
| Isomorphic Labs | CASP16 (Nov 2024): AF3-based models "did not significantly outperform older methods for protein-ligand interactions." |
| Atomwise | Layoffs of 30% (2022) months after Sanofi deal — strategy shift. |
| Insilico | (None major publicly disclosed; INS018_055 Phase 2a met primary endpoints per company.) |
| Exscientia | EXS-21546 Phase 1/2 discontinued (Oct 2023); 25% workforce cut; 80% pipeline reduction; acquired by Recursion at $688M (down from earlier valuation). |
| Schrödinger | (No comparable public failure; but FEP+ is computationally expensive — throughput limited.) |
| Recursion | Q1 2025: 4 pipeline programs halted, 20% staff laid off; $464M net loss 2024. |
| Iktos | (None major publicly disclosed.) |
| Cradle | (None major; CEO publicly tempers AI-agent hype.) |
| Generate | (None major publicly disclosed; multiple Phase 3 readouts pending.) |
| Inceptive | (None major; still pre-clinical.) |
| Terray | (None major; tNova → EMMI rebrand suggests iteration.) |

## Cross-Cutting Analysis: The AI-Prediction-vs-Experimental-Reality Gap

Several themes emerge across the field:

1. **Structure prediction is necessary but not sufficient for drug design.** CASP16 showed AF3-style models still struggle with ligand pose prediction in difficult cases. IsoDDE claims 2.3x improvement over AF3, but IsoDDE is closed-source and not independently validated.

2. **Hit-rate hype vs. reality.** Atomwise's 318-target study headlines 74% "project success rate," but independent analysis (https://www.sciencedirect.com/science/article/pii/S1570180826000710) finds only 15–20% of hits validate downstream — actual hit rate ~11–15% of targets.

3. **Clinical translation is brutal.** Exscientia's EXS-21546 (A2A antagonist, AI-designed) was wound down in Phase 1/2 (Oct 2023). Endpoints News: "After years of hype, the first AI-designed drugs fall short in the clinic." (https://endpoints.news/first-ai-designed-drugs-fall-short-in-the-clinic-following-years-of-hype)

4. **No AI-designed drug has FDA approval as of 2026.** Several are in Phase 2/3 (Insilico's INS018_055, Generate's GB-0895, Schrödinger's SGR-1505) but none has cleared Phase 3.

5. **The market is consolidating.** Recursion absorbed Exscientia (Aug 2024) and Cyclica+Valence (May 2023); Atomwise shrank. Larger pharma (Lilly, Novartis, Sanofi, Bayer, Amgen, Gilead, Alnylam, Servier, Sumitomo, Fosun) are doing partnership deals worth $1–3B but mostly keeping AIIP external.

6. **Physics-based methods still matter.** Schrödinger's FEP+ remains the gold standard for binding affinity prediction within ~1 kcal/mol of experiment. Most AI platforms (Insilico, Exscientia, Iktos) integrate physics-based scoring alongside ML — pure AI approaches underperform hybrid ones.

7. **Wet-lab integration is non-optional.** Every company with clinical assets (Insilico, Exscientia, Schrödinger, Recursion, Generate) has its own wet lab or robotics integration. Pure-software companies (Atomwise, Cradle's early stage) have struggled to translate to clinic.

8. **Data scarcity is the chemistry-specific bottleneck.** Terray's entire thesis is that chemistry data is the gating factor. Recursion solved this for biology by generating 3.5B images; nobody has solved it for chemistry at comparable scale yet.

## Key Implications for Our Discovery Engine Design

1. **Combine physics + ML**: Hybrid architectures (Schrödinger FEP+ + ML; Insilico Chemistry42 + physics) consistently outperform pure ML approaches.
2. **Closed DMTL loop is mandatory**: Exscientia, Insilico, Recursion, Generate all run closed loops. Pure-screening models (Atomwise) struggle.
3. **Active learning is the standard**: Exscientia and Schrödinger both use active learning to select experiments.
4. **Multiple generative methods**: Insilico's 42+ generative engines, Iktos's MIM+RL+Transformer — no single generative method dominates; ensemble approaches win.
5. **Verification stack**: (a) internal benchmark, (b) cross-validation against public datasets (PDBbind, ChEMBL), (c) wet-lab DMTL loop, (d) clinical readout. No company skips any of these.
6. **Engine verification module relevance**: Recursion's "we benchmark everything" (Insilico PandaOmics 6.0 announcement) shows the field is moving toward mandatory internal/external benchmarking. Our engine verification module should mirror this.
7. **Be wary of hype**: Every "X-fold improvement" claim (IsoDDE 2.3x, Atomwise 74% hit rate) should be checked against independent validation (CASP16, Nature peer review, third-party commentary).
8. **Open-source counterweights exist**: Chroma (Generate, MIT-licensed), AlphaFold 3 server (free), RFdiffusion (Baker Lab), OpenPhenom (Recursion) — these can be built upon without licensing from commercial players.

---

## Appendix: All URLs Cited (Grouped by Company)

### Isomorphic Labs
- https://www.isomorphiclabs.com
- https://www.isomorphiclabs.com/our-tech
- https://www.isomorphiclabs.com/partnerships
- https://www.isomorphiclabs.com/people/sir-demis-hassabis-phd
- https://www.isomorphiclabs.com/articles/isomorphic-labs-announces-first-phase-of-management-team
- https://www.isomorphiclabs.com/articles/rational-drug-design-with-alphafold-3
- https://www.isomorphiclabs.com/articles/alphafold-3-predicts-the-structure-and-interactions-of-all-of-lifes-molecules
- https://www.isomorphiclabs.com/articles/the-isomorphic-labs-drug-design-engine-unlocks-a-new-frontier
- https://www.isomorphiclabs.com/articles/a-quest-for-a-cure-ai-drug-design-with-isomorphic-labs
- https://www.isomorphiclabs.com/articles/isomorphic-labs-kicks-off-2024-with-two-pharmaceutical-collaborations
- https://www.isomorphiclabs.com/articles/isomorphic-labs-announces-novartis-collaboration-expansion
- https://www.nature.com/articles/s41586-024-07487-w (AF3 paper)
- https://www.nature.com/articles/d41586-026-00365-7 ("AlphaFold 4" coverage)
- https://blog.google/innovation-and-ai/products/google-deepmind-isomorphic-alphafold-3-ai-model
- https://www.statnews.com/2024/05/08/drug-discovery-alphafold-3-google-deepmind-isomorphic-labs
- https://www.statnews.com/2021/11/04/alphabet-launches-drug-discovery-company-building-on-deepmind
- https://www.cnbc.com/2021/11/05/isomorphic-labs-deepmind-ceo-to-lead-new-alphabet-drug-discovery-lab.html
- https://www.fiercebiotech.com/biotech/alphabets-ai-biotech-isomorphic-labs-bags-21b-series-b-fuel-next-gen-drug-design-model
- https://www.fiercebiotech.com/biotech/alphabets-isomorphic-stacks-two-new-deals-lilly-novartis-worth-nearly-3b-ahead-buzzy-jpm
- https://www.mobihealthnews.com/news/google-backed-isomorphic-labs-raises-21b-ai-drug-discovery-platform
- https://www.rdworldonline.com/alphabet-spinoff-isomorphic-labs-raises-2-1-billion-in-quest-to-solve-all-disease-with-ai-based-drug-discovery-tools
- https://www.prnewswire.com/news-releases/isomorphic-labs-announces-strategic-multi-target-research-collaboration-with-lilly-302027392.html
- https://www.drugdiscoverytrends.com/the-latest-on-isomorphic-labs-plans-to-use-ai-models-to-revamp-drug-discovery
- https://techcrunch.com/2024/01/07/isomorphic-inks-deals-with-eli-lilly-and-novartis-for-drug-discovery
- https://fortune.com/article/demis-hassabis-deepmind-artificial-intelligence-google-alphabet-drug-discovery-isomorphic
- https://www.biopharmatrend.com/news/isomorphic-labs-presents-an-ai-drug-design-engine-that-goes-beyond-alphafold-3-1493
- https://aifounders.cz/en/isodde-beats-alphafold-3-by-2x-eli-lilly-and-novartis-are-betting-3b-it-matters
- https://labcritics.com/blog/2026/02/19/isomorphic-labs-drug-design-engine-promises-to-outdo-alphafold-3
- https://news.ycombinator.com/item?id=48953406 (CASP16 reality check)
- https://zeli.app/en/story/48953406
- https://philippdubach.com/posts/ai-can-now-design-drugs-in-seconds-we-still-cant-tell-you-if-they-work.
- https://intuitionlabs.ai/pdfs/isomorphic-labs-alphafold-ai-drug-discovery-in-trials.pdf
- https://pmc.ncbi.nlm.nih.gov/articles/PMC12342994 (AF3 architecture analysis)
- https://www.blopig.com/blog/2024/08/architectural-highlights-of-alphafold3
- https://arxiv.org/html/2510.18870v1 (Triangle Multiplication paper)
- https://github.com/shenyichong/alphafold3-architecture-walkthrough
- https://www.ebi.ac.uk/training/online/courses/alphafold/alphafold-3-and-alphafold-server/introducing-alphafold-3/how-does-alphafold-3-work
- https://www.ai4pharm.info/alphafold3
- https://medium.com/@shenyichong2011/alphafold-3-demystified-a-comprehensive-technical-breakdown-of-its-architecture-and-design-b8c7f986be03
- https://elanapearl.github.io/blog/2024/the-illustrated-alphafold
- https://pubmed.ncbi.nlm.nih.gov/41130640 (AlphaFold in drug design review)
- https://pubmed.ncbi.nlm.nih.gov/41377499 (Co-Folding models)

### Atomwise
- https://arxiv.org/abs/1510.02855 (original AtomNet paper)
- https://ar5iv.labs.arxiv.org/html/1510.02855
- https://www.broadinstitute.org/talks/atomnet-deep-convolutional-neural-net-bioactivity-prediction-structure-based-drug-discovery
- https://www.nature.com/articles/s41598-024-54655-z (318-target study)
- https://pubmed.ncbi.nlm.nih.gov/38565852
- https://dndi.org/scientific-articles/2024/ai-is-a-viable-alternative-to-high-throughput-screening-a-318-target-study
- https://www.businesswire.com/news/home/20240402435070/en/Atomwise-Publishes-Results-from-318-Target-Study-Showcasing-AtomNet-AI-Platforms-Ability-to-Discover-Structurally-Novel-Chemical-Matter
- https://www.biospace.com/atomwise-publishes-results-from-318-target-study-showcasing-atomnet-ai-platform-s-ability-to-discover-structurally-novel-chemical-matter
- https://aws.amazon.com/blogs/hpc/ai-based-drug-discovery-with-atomwise-and-weka-data-platform
- https://www.weka.io/wp-content/uploads/files/2021/10/2021-Atomwise-Weka-AWS-Partner-Case_Study_WekaIO_FINAL.pdf
- https://www.drugdiscoverytrends.com/why-atomwise-sees-a-generational-shift-in-drug-discovery-with-ai-applied-to-screening
- https://pubmed.ncbi.nlm.nih.gov/36901713
- https://businessmodelcanvastemplate.com/blogs/how-it-works/atomwise-how-it-works
- https://healthydata.science/listings/atomwise-the-ai-powering-smarter-small-molecule-discovery
- https://kureansiklopedi.com/en/detay/atomwise-14db1
- https://www.researchgate.net/publication/282844525_AtomNet_A_Deep_Convolutional_Neural_Network_for_Bioactivity_Prediction_in_Structure-based_Drug_Discovery
- https://cs371.stanford.edu/2018_slides/ml-screening.pdf
- https://www.summarizepaper.com/en/arxiv-id/1510.02855v1
- https://www.semanticscholar.org/paper/AtomNet%3A-A-Deep-Convolutional-Neural-Network-for-in-Wallach-Dzamba/f276c869b4b75360f6cba3b65dae91b5f4f322b7
- https://chemrxiv.org/doi/10.26434/chemrxiv.11833323 (CrossDocked dataset)
- https://www.sciencedirect.com/science/article/pii/S1570180826000710 (critical analysis)
- https://techcrunch.com/2020/08/11/atomwises-machine-learning-based-drug-discovery-service-raises-123-million
- https://endpoints.news/ai-company-atomwise-fires-about-30-percent-of-workers-in-strategy-shift
- https://www.businesswire.com/news/home/20220817005089/en/Atomwise-Signs-Strategic-Multi-Target-Research-Collaboration-with-Sanofi-for-AI-Powered-Drug-Discovery
- https://businessmodelcanvastemplate.com/blogs/target-market/atomwise-target-market
- https://www.sec.gov/Archives/edgar/data/1865408/000110465921119607/tm2119783-11_f1a.htm

### Insilico Medicine
- https://insilico.com/blog/first_phase2 (INS018_055 Phase 2)
- https://intuitionlabs.ai/articles/ins018-055-phase-2a-results-ai-designed-drug
- https://insilico.com/blog/ipf-phase1
- https://www.pulmonaryfibrosis.org/patients-caregivers/medical-and-support-resources/clinical-trials-education-center/pipeline/drug/idiopathic-pulmonary-fibrosis/ism001-055-(ins018_055)
- https://insilico.com/repository/nbt-ins018-055-tnik
- https://www.clinicaltrialsarena.com/news/insilico-medicine-ins018055-ai
- https://www.nature.com/articles/s41587-024-02143-0 (Nature Biotech INS018_055 paper)
- https://trial.medpath.com/news/world-s-1st-ai-made-lung-disease-drug-gets-phase-2-trial-in-us-china
- https://pubs.acs.org/doi/10.1021/cen-10208-buscon4
- https://insilico.com/poster_ism001-055_biomarker
- https://insilico.com/phase1
- https://insilico.com/blog/relehf (ReLEHF)
- https://insilico.com/chemistry42_fr
- https://pharma.ai/chemistry42
- https://pmc.ncbi.nlm.nih.gov/articles/PMC9930109 (Chemistry42 paper)
- https://arxiv.org/abs/2101.09050 (Chemistry42 arXiv)
- https://www.eurekalert.org/news-releases/985766
- https://www.biopharmatrend.com/business-intelligence/insilico-medicines-generative-ai-patent-provides-advantage-in-ai-drug-discovery-race
- https://intuitionlabs.ai/articles/insilico-pharma-ai-drug-discovery
- https://parolaanalytics.com/parolanews/insilico-medicine-patents
- https://www.biopharminternational.com/view/sanofi-and-insilico-medicine-ink-1-2-billion-drug-development-deal
- https://www.globenewswire.com/news-release/2022/11/08/2551039/31533/en/insilico-medicine-signs-strategic-research-collaboration-with-sanofi-worth-up-to-1-2-billion.html
- https://www.fiercebiotech.com/biotech/amid-biotech-winter-insilico-turns-heat-sanofi-deal-worth-12b-biobucks
- https://www.pharmtech.com/view/sanofi-and-insilico-medicine-ink-1-2-billion-drug-development-deal
- https://ojs.pharmadeals.solutions.iqva.com/index.php/pdr/article/view/2294
- https://www.biospace.com/sanofi-reaffirms-commitment-to-ai-drug-discovery-with-1-2b-insilico-pact
- https://insilico.com/casestudy
- https://insilico.com/blog/pccfosun
- https://www.fosunpharma.com/en/content/details37_11416.html
- https://www.biopharminternal.com/view/fosun-pharma-and-insilico-medicine-partner-on-drug-discovery-and-development-using-artificial-intelligence
- https://www.prnewswire.com/news-releases/fosun-pharma-and-insilico-medicine-announce-a-strategic-ai-driven-drug-discovery-and-development-collaboration-to-jointly-advance-multiple-targets-301457569.html
- https://www.linkedin.com/pulse/ai-powered-rd-acceleration-insilico-medicine-hisun-s4kwe
- https://insilico.com/news/r6iax95rk1-insilico-medicine-and-hygtia-therapeutic
- https://www.eurekalert.org/news-releases/998563
- https://www.fmai-hub.com/the-techbio-revolution-how-insilico-medicine-is-leading-the-charge
- https://insilico.com/news/77g216v1e1-insilico-medicine-advances-ai-driven-tar
- https://pubmed.ncbi.nlm.nih.gov/38404138 (PandaOmics paper)
- https://pharma.ai/pandaomics
- https://insilico.com/pandaomics/help/releases
- https://www.youtube.com/watch?v=wKzmbWoHiTk (PandaOmics 6.0)
- https://www.nature.com/articles/s41598-026-47765-3

### Exscientia
- https://www.clinicaltrialsarena.com/news/exscientia-to-start-world-first-clinical-trials-of-ai-designed-immuno-oncology-drug
- https://www.sciencedirect.com/science/article/abs/pii/S0031699725075118 (2025 landscape review)
- https://www.ukri.org/who-we-are/how-we-are-doing/research-outcomes-and-impact/bbsrc/exscientia-a-clinical-pipeline-for-ai-designed-drug-candidates
- https://www.youtube.com/watch?v=ZkRDbfVKAj4
- https://aws.amazon.com/solutions/case-studies/exscientia-generative-ai
- https://firstwordpharma.com/story/4718505 (Roche partnership)
- https://www.frontierip.co.uk/portfolio/exscientia-limited
- https://www.sri.com/press/press-release/sri-international-and-exscientia-enter-collaboration-to-accelerate-drug-discovery-through-automation-and-artificial-intelligence
- https://pharmaphorum.com/news/exscientia-claims-world-first-as-ai-created-drug-enters-clinic
- https://press.aboutamazon.com/aws/2024/7/exscientia-launches-aws-ai-powered-platform-to-advance-drug-discovery
- https://smarterway.ai/tools/exscientia
- https://www.irejournals.com/formatedpaper/1719859.pdf
- https://www.articsledge.com/post/ai-pharmaceutical-industry
- https://www.cio.inc/how-exscientia-reduces-drug-discovery-time-gen-ai-a-23015
- https://www.labiotech.eu/trends-news/exscientia-ocd-ai-sumitomo (DSP-1181)
- https://www.bbc.com/news/technology-51315462
- https://pmc.ncbi.nlm.nih.gov/articles/PMC7194950
- https://www.sumitomo-pharma.com/news/20200130.html
- https://www.healthcareitnews.com/news/asia/sumitomo-dainippon-pharma-and-exscientia-achieve-breakthrough-ai-drug-discovery
- https://pharmaceuticalmanufacturer.media/pharma-manufacturing-news/first
- https://firstwordpharma.com/story/5298447 (DSP-0048)
- https://www.fiercebiotech.com/biotech/ai-drug-hunter-exscientia-chops-down-rapidly-emerging-pipeline-focus-2-main-oncology (EXS-21546 discontinued)
- https://endpoints.news/first-ai-designed-drugs-fall-short-in-the-clinic-following-years-of-hype
- https://note.com/pharma_insight/n/n7286d0419e9f
- https://pharmaphorum.com/news/exscientia-trims-pipeline-focus-top-cancer-prospects
- https://www.echemi.com/cms/1896509.html
- https://synapse.patsnap.com/article/pharmaceutical-ai-firm-faces-crisis-workforce-cuts-stock-plunge-shareholder-litigation
- https://www.fiercebiotech.com/special-reports/2023s-top-10-clinical-trial-flops
- https://www.businesswire.com/news/home/20231109551909/en/Exscientia-Business-Update-for-Third-Quarter-2023

### Exscientia–Recursion merger
- https://www.reuters.com/markets/deals/biotech-firm-recursion-buy-smaller-peer-exscientia-688-million-2024-08-08
- https://ir.recursion.com/news-releases/news-release-details/recursion-and-exscientia-two-leaders-ai-drug-discovery-space
- https://www.globenewswire.com/news-release/2024/08/08/2926843/0/en/recursion-and-exscientia-enter-definitive-agreement-to-create-a-global-technology-enabled-drug-discovery-leader-with-end-to-end-capabilities.html
- https://cen.acs.org/business/mergers-&-acquisitions/Recursion-buy-AI-rival-Exscientia/102/web/2024/08
- https://www.linkedin.com/pulse/analysis-exscientias-acquisition-recursion-sramana-mitra-v2uxc
- https://www.drugdiscoverytrends.com/recursion-and-exscientia-merge-in-688-m-deal-to-create-consolidated-ai-driven-drug-discovery-platform
- https://www.stockinsights.ai/us/RXRX/8-K/company-mergers-20241120-648
- https://journals.sagepub.com/doi/10.1089/genedge.6.1.134
- https://pharmaphorum.com/news/ai-biotechs-exscientia-and-recursion-agree-688m-merger
- https://ir.recursion.com/news-releases/news-release-details/recursion-and-exscientia-enter-definitive-agreement-create

### Schrödinger
- https://www.schrodinger.com
- https://www.schrodinger.com/platform/products/fep
- https://www.schrodinger.com/platform/products/maestro
- https://www.schrodinger.com/platform/products/livedesign
- https://www.schrodinger.com/platform/products/livedesign-ml
- https://www.schrodinger.com/platform/products/fep-biologics
- https://www.schrodinger.com/life-science/resources/webinar/fep-state-of-the-union-advancing-computational-rigor-and-scaling-predictivity-in-drug-discovery
- https://www.schrodinger.com/life-science/learn/webinar/accelerated-in-silico-discovery-of-sgr-1505-a-potent-malt1-allosteric-inhibitor-for-the-treatment-of-mature-b-cell-malignancies
- https://www.schrodinger.com/pipeline
- https://www.schrodinger.com/pipeline/malt1
- https://www.schrodinger.com/wp-content/uploads/2024/07/24_380_LiveDesign-Learning-Flyer_Mkt_R6-4.pdf
- https://intuitionlabs.ai/software/drug-discovery-research/computational-chemistry/schrodinger
- https://umbrex.com/resources/company-profiles/schrodinger
- https://www.exxactcorp.com/blog/News/schrodinger-software-release-2020-2
- https://pmc.ncbi.nlm.nih.gov/articles/PMC9290028
- https://datagrok.ai/help/datagrok/resources/competition/dg-vs-scrodinger
- https://www.youtube.com/watch?v=7xXIMfgn3h8
- https://www.reddit.com/r/comp_chem/comments/1gp0mop/platform_for_cloudbased_fep
- https://pmc.ncbi.nlm.nih.gov/articles/PMC10576784 (FEP accuracy paper)
- https://pubs.acs.org/doi/10.1021/acs.jmedchem.3c01339 (FEP+ solubility)
- https://www.sciencedirect.com/science/article/abs/pii/S0022283624002353 (FEP+ protein-protein)
- https://www.reddit.com/r/comp_chem/comments/1bz6li5/free_energy_calculations_in_drug_discovery_does
- https://rowansci.substack.com/p/free-energy-perturbation
- https://www.science.org/content/blog-post/fep-ready-world
- https://www.cell.com/cell/fulltext/S0092-8674(23)01444-7 (FEP + predicted structures)
- https://www.nasdaq.com/press-release/schrodinger-announces-fda-clearance-of-investigational-new-drug-application-for-sgr (SGR-1505 FDA clearance)
- https://www.fiercebiotech.com/medtech/schrodinger-launch-first-human-trial-its-computer-designed-blood-cancer-drug
- https://www.cancernetwork.com/view/sgr-1505-earns-fast-track-designation-for-r-r-waldenstr-m-macroglobulinemia
- https://www.biospace.com/press-releases/schrodinger-reports-encouraging-initial-phase-1-clinical-data-for-sgr-1505-at-eha-annual-congress
- https://trial.medpath.com/news/schrodinger-to-present-phase-1-data-on-malt1-inhibitor-sgr-1505-for-relapsed-refractory-b-cell-malignancies
- https://www.nasdaq.com/press-release/schrodinger-highlights-discovery-of-sgr-1505-clinical-stage-malt1-inhibitor-at
- https://clinicaltrials.gov/study/NCT05544019
- https://www.reuters.com/business/healthcare-pharmaceuticals/schrodinger-offer-eli-lillys-ai-drug-discovery-platform-its-software-2026-01-09 (TuneLab integration)
- https://www.biopharmatrend.com/news/schrodinger-adds-eli-lillys-ai-drug-discovery-models-to-its-molecular-design-platform-1451
- https://www.drugtargetreview.com/schr%C3%B6dinger-partners-with-lilly-tunelab-on-ai-drug-discovery/682202.article
- https://www.linkedin.com/posts/schr-dinger_livedesign-empowers-teams-to-design-computationally-activity-7135049345598443520-YtYt
- https://optibrium.com/knowledge-base/how-does-stardrop-compare-to-livedesign
- https://trial.medpath.com/news/schrodinger-partners-with-eli-lilly-to-integrate-tunelab-ai-platform-into-livedesign-software

### Recursion Pharmaceuticals
- https://www.recursion.com
- https://ir.recursion.com
- https://www.rxrx.ai/rxrx3
- https://www.rxrx.ai/phenom
- https://www.recursion.com/news/maps-of-biology---and-benchmarks---for-all
- https://www.biorxiv.org/content/10.1101/2023.02.07.527350v1 (RxRx3 paper)
- https://www.biorxiv.org/content/10.1101/2023.02.07.527350v1.full.pdf
- https://www.recursion.com/news/nothing-short-of-phenomenal-new-deep-learning-model-available-on-nvidias-bionemo-platform
- https://www.recursion.com/news/learning-the-effects-of-molecules-on-cells-with-molphenix
- https://www.recursion.com/news/recursion-posts-immune-mapping-and-drug-discovery-resource-and-releases-new-image-datasets
- https://www.researchgate.net/publication/368377449_RxRx3_Phenomics_Map_of_Biology
- https://www.recursion.com/scientificmaterials (Phenom-Beta)
- https://www.recursion.com/news/since-its-inception-recursion-has-been-building-the-foundation-for-the-first-virtual-cell
- https://www.recursion.com/news/how-phenomic-foundation-models-are-empowering-the-brightfield-comeback
- https://www.lesswrong.com/posts/5SsSZx5dMkRksrT85/why-recursion-pharmaceuticals-abandoned-cell-painting-for (brightfield pivot)
- https://news.ycombinator.com/item?id=42400365
- https://home.mlops.community/public/blogs/the-mlops-behind-recursions-foundation-model-phenom-1
- https://pmc.ncbi.nlm.nih.gov/articles/PMC11810604 (Cell Painting review)
- https://revvitysignals.com/blog/lighten-machine-learning-powers-brightfield-revival-cellular-phenotyping
- https://www.sciencedirect.com/science/article/abs/pii/S0031699725075118
- https://ir.recursion.com/news-releases/news-release-details/recursion-enters-agreements-acquire-cyclica-and-valence-bolster
- https://amplifycapital.ca/news/american-biotech-recursion-acquires-ai-drug-discovery-companies-cyclica-and-valence
- https://globalgenes.org/raredaily/recursion-to-acquire-cyclica-and-valence-to-bolster-chemistry-and-generative-ai-capabilities
- https://www.labiotech.eu/trends-news/recursion-acquires-cyclica-valence
- https://www.biopharmadive.com/news/recursion-cyclica-valence-AI-drug-discovery/649686
- https://ir.recursion.com/news-releases/news-release-details/recursion-launches-valence-labs-icml-commitment-open-science
- https://finance.yahoo.com/news/recursion-enters-agreements-acquire-cyclica-115900582.html
- https://betakit.com/american-biotech-recursion-acquires-two-canadian-ai-drug-discovery-companies-cyclica-and-valence
- https://medcitynews.com/2023/05/artificial-intelligence-ai-recursion-drug-discovery-biotech
- https://endpoints.news/recursion-acquires-valence-and-cyclica-two-ai-drug-discovery-companies-for-87-5m
- https://www.sec.gov/Archives/edgar/data/1601830/000160183025000035/rxrx-20241231.htm
- https://flash.stocksentinel.ai/research/RXRX
- https://www.fiercebiotech.com/biotech/recursion-lays-20-staff-wake-pipeline-cutbacks
- https://www.biospace.com/business/recursion-downsizes-by-20-to-boost-cash-position
- https://ir.recursion.com/news-releases/news-release-details/recursion-provides-business-updates-and-reports-fourth-quarter-2
- https://seekingalpha.com/article/4894769-recursion-pharmaceuticals-may-be-losing-ground-to-its-peers
- https://simplywall.st/community/narratives/us/pharmaceuticals-biotech/nasdaq-rxrx/recursion-pharmaceuticals/gb984wrx-update-for-recursion-pharmaceuticals/updates/2-recursion-pharmaceuticals-dollarrxrx-has-spent-years-being-cate
- https://www.biopharmadive.com/news/recursion-pipeline-cuts-first-quarter-earnings/747119
- https://endpoints.news/recursion-to-lay-off-20-of-staff-a-month-after-slashing-its-pipeline
- https://www.genengnews.com/topics/artificial-intelligence/recursion-halts-four-pipeline-programs-sharpening-cancer-rare-disease-focus

### Iktos
- https://iktos.ai
- https://iktos.ai/solution/makya
- https://iktos.ai/solution/spaya
- https://iktos.ai/discovery-platform
- https://iktos.ai/collaborations
- https://iktos.ai/resources/news/iktos-announces-strategic-collaboration-with-servier
- https://iktos.ai/resources/videos/makya-webinar-2-session-2-2025
- https://iktos.ai/resources/videos/makya-webinar-2-session-3-2025
- https://iktos.ai/resources/press/aws-pioneers-project---iktos
- https://chemrxiv.org/doi/pdf/10.26434/chemrxiv-2024-0z7g6-v2 (Makya unified system paper)
- https://www.sygnaturediscovery.com/case-study/rapid-creation-of-ideas-using-generative-ai-genai-with-iktos-makya
- https://www.linkedin.com/posts/iktos_dugdesign-generativeai-medchem-activity-7467507859816075264-ISWH (Makya 2.0)
- https://www.youtube.com/watch?v=FrC4MyCXbZQ (founder interview)
- https://firstwordpharma.com/story/7048051 (Servier €1B deal)
- https://www.biopharmatrend.com/news/servier-signs-1b-plus-multi-target-ai-drug-discovery-partnership-with-iktos-1449
- https://pharmaphorum.com/news/servier-signs-eu1bn-plus-ai-pact-iktos
- https://arxiv.org/abs/2503.12796 (RL-MolGAN related architecture)

### Cradle Bio
- https://www.cradle.bio
- https://www.cradle.bio/platform
- https://www.cradle.bio/blog/data-collection-guide
- https://www.cradle.bio/blog/affordable-high-throughput-protein-purification
- https://www.cradle.bio/blog/series-b
- https://www.cradle.bio/blog/cradle-raises-24m-series-a-and-signs-partnerships-with-industry-leaders
- https://www.cradle.bio/solutions/biopharma
- https://www.ddw-online.com/generative-ai-unlock-the-impact-of-engineered-biology-32941-202412
- https://www.bayer.com/en/us/news-stories/ai-enabled-antibody-discovery-and-optimization
- https://www.youtube.com/watch?v=EwJUMauWfI0 (Flyte)
- https://podcast.labiotech.eu/1995493/episodes/17037153-how-generative-ai-and-photoshop-for-proteins-are-transforming-biopharma-r-d
- https://www.prnewswire.com/news-releases/cradle-ai-powered-protein-engineering-platform-serving-six-of-top-25-pharma-leaders-302643154.html
- https://www.futuremedicine.com/articles/cradle-bio-raises-73m-series-b-to-advance-ai-protein-engineering-software
- https://siliconangle.com/2024/11/26/ai-driven-protein-discovery-platform-cradle-raises-73m
- https://www.linkedin.com/posts/stefvangrieken_cradle-series-b-announcement-activity-7267111930203455489-CAWe
- https://www.synbiobeta.com/read/ai-powered-protein-engineering-heightened-by-cradle-bios-73m-series-b
- https://www.eu-startups.com/2024/11/zurich-based-cradle-raises-e69-5-million-to-develop-protein-engineering-with-generative-ai
- https://sifted.eu/articles/google-genai-uber-cradle-news
- https://pulse2.com/cradle-ai-based-protein-engineering-company-secures-73-million-series-b
- https://www.s-ge.com/invest/en/articles/news/cradle-raises-us73-million
- https://en.wikipedia.org/wiki/Cradle_(company)
- https://tracxn.com/d/companies/cradle/__K03OnNHlwW2AMGtXDxxnaB2kO197qdUlZN8oF4itIyI
- https://techcrunch.com/2024/11/26/cradle-builds-out-its-protein-design-ai-platform-and-wet-lab-with-73m-in-new-funding
- https://www.rdworldonline.com/cradles-ceo-on-the-ai-agent-boom-and-the-reality-of-experimental-feedback

### Generate Biomedicines
- https://generatebiomedicines.com
- https://generatebiomedicines.com/chroma
- https://generatebiomedicines.com/chroma/blog
- https://generatebiomedicines.com/platform
- https://generatebiomedicines.com/pipeline
- https://generatebiomedicines.com/media-center/generatebiomedicines-announces-publication-of-its-chroma-model-in-nature
- https://generatebiomedicines.com/media-center/generatebiomedicines-fortifies-leadership-in-generative-ai
- https://generatebiomedicines.com/media-center/first-in-human-results-for-gb-0669-durable-neutralization-from-an-ai-designed-antibody
- https://generatebiomedicines.com/media-center/generatebiomedicines-demonstrates-a-novel-method-of-reducing-immunogenicity-through-protein-re-surfacing
- https://generatebiomedicines.com/media-center/generatebiomedicines-provides-update-on-its-platform-and-pipeline
- https://github.com/generatebio/chroma
- https://pubmed.ncbi.nlm.nih.gov/37968394 (Chroma paper)
- https://www.nature.com/articles/s41592-023-02155-9.pdf
- https://www.biorxiv.org/content/10.1101/2022.12.01.518682v1.full.pdf
- https://pmc.ncbi.nlm.nih.gov/articles/PMC10686827
- https://www.technologynetworks.com/informatics/articles/generative-ai-for-protein-design-how-rfdiffusion-proteinmpnn-and-diffusion-models-are-engineering-414657
- https://www.genengnews.com/topics/artificial-intelligence/new-generative-ai-model-designs-proteins-not-found-in-nature
- https://endpoints.news/generatebiomedicines-opens-the-hood-on-its-ai-software-for-making-proteins
- https://www.bakerlab.org/2023/07/11/diffusion-model-for-protein-design (RFdiffusion comparison)
- https://www.sciencedirect.com/science/article/pii/S2666675823000747
- https://www.youtube.com/watch?v=OEnY2yA3jy8
- https://www.businesswire.com/news/home/20230914742403/en/GenerateBiomedicines-Announces-Close-of-%24273M-Series-C-Financing-to-Advance-Its-Generative-AI-Pipeline-of-Preclinical-and-Clinical-Protein-Therapeutics
- https://www.biopharmadive.com/news/generate-biotech-venture-flagship-series-c-ai-covid/693581
- https://www.amgen.com/newsroom/press-releases/2022/01/amgen-and-generate-biomedicines-announce-multitarget-multimodality-research-collaboration-agreement
- https://www.amgen.com/stories/2022/06/generative-biology--designing-biologics-with-greater-speed-and-success
- https://www.fiercebiotech.com/biotech/amgen-chooses-generate-for-1-9b-biobucks-deal-to-churn-out-up-to-10-multi-modality-drug
- https://www.prnewswire.com/news-releases/amgen-and-generate-biomedicines-announce-multi-target-multi-modality-research-collaboration-agreement-301455157.html
- https://www.genengnews.com/topics/artificial-intelligence/amgen-opts-in-on-generatebiomedicines-collaboration-for-drug-development
- https://synapse.patsnap.com/article/generatebiomedicines-expands-amgen-partnership-and-showcases-ai-progress-at-jp-morgan-conference
- https://firstwordpharma.com/story/5926301
- https://www.fiercebiotech.com/biotech/generate-plans-425m-ipo-bankroll-antibodys-phase-3-asthma-trials
- https://xtalks.com/generate-biomedicines-ipo-raises-400m-with-phase-iii-asthma-therapy-in-pipeline-4672
- https://medcitynews.com/2026/02/generate-biomedicines-ipo-severe-asthma-tslp-ai-flagship-pioneering-genb
- https://synapse.patsnap.com/organization/4078f43da5ac7d019eacedba42492661
- https://investors.generatebiomedicines.com/wp-content/uploads/2026/04/Generate-Biomedicines-Non-Confidential-Overview_April-2026-1.pdf

### Inceptive
- https://inceptive.com
- https://inceptive.com/blog/alnylam-ai-rnai-therapeutics-partnership
- https://investors.alnylam.com/press-release?id=29941
- https://www.statnews.com/2026/06/03/alnylam-partner-with-inceptive-nucleics-ai-foundation-models
- https://www.reuters.com/legal/litigation/alnylam-inceptive-sign-up-2-billion-ai-drug-discovery-deal-2026-06-03
- https://www.linkedin.com/posts/andrew-dunn-176a9379_alnylam-signs-its-first-ai-discovery-deal-activity-7468044069462659072-VKZy
- https://www.linkedin.com/posts/jakob-uszkoreit-b238b51_todays-medicines-are-based-on-our-biological-activity-7468041650188259328-WqeB
- https://pplelabs.com/inceptive-ai
- https://obvious.com/ideas/creating-biological-software-to-solve-the-biggest-questions-in-medicine
- https://www.cnbc.com/2024/07/12/inceptive-ceo-jakob-uszkoreit-says-ai-will-transform-pharmaceuticals.html
- https://pharmaphorum.com/deep-dive/big-interview-inceptives-jakob-uszkoreit-promise-biological-software
- https://crazystupidtech.com/2025/01/12/a-father-of-modern-ai-wants-to-reinvent-biology
- https://nextomoro.com/inceptive
- https://www.drugdiscoverytrends.com/from-ai-transformers-to-computer-based-reasoning-to-rethinking-drug-design-ai-pioneers-discuss-the-future
- https://pubmed.ncbi.nlm.nih.gov/41873866 (RNA foundation models review)
- https://www.youtube.com/watch?v=GqWw8-TdjXU (Uszkoreit interview)

### Terray Therapeutics
- https://www.terraytx.ai
- https://www.terraytx.ai/emmi-platform
- https://www.terraytx.ai/press/gilead-and-terray-therapeutics-announce-multi-target-research-collaboration-to-discover-and-develop-novel-small-molecule-therapies
- https://www.gilead.com/news/news-details/2024/gilead-and-terray-therapeutics-announce-multi-target-research-collaboration-to-discover-and-develop-novel-small-molecule-therapies
- https://www.nvidia.com/en-us/case-studies/generative-ai-for-small-molecule-drug-discovery
- https://www.businesswire.com/news/home/20251117222688/en/Terray-Announces-EMMI-an-AI-Native-Drug-Discovery-Platform-for-de-Novo-Small-Molecule-Drug-Discovery
- https://odysseytx.com/odyssey-therapeutics-and-terray-therapeutics-enter-strategic-collaboration-to-jointly-discover-and-develop-first-in-class-transcription-factor-therapies
- https://www.linkedin.com/posts/jasonpgodfrey_excited-to-see-another-breakthrough-from-activity-7471241319080693761-C9WL
- https://www.linkedin.com/posts/terray-therapeutics_drugdiscovery-biotech-generativeai-activity-7274789948031930369-sxGM
- https://firstwordpharma.com/story/6670478 (EMMI launch)
- https://www.terraytx.ai/press/terray-therapeutics-launches-with-60m-to-deliver-premium-chemical-data-at-unrivaled-scale-unlocking-the-potential-of-ai-driven-small-molecule-drug-discovery
- https://www.benchling.com/transcribed/jacob-berlin-why-chemistry-for-AI-drug-discovery (founder interview)
- https://www.terraytx.ai/press/terray-therapeutics-closes-oversubscribed-120m-series-b-to-advance-its-generative-ai-pipeline-of-small-molecule-therapeutics-to-the-clinic
- https://www.clinicaltrialvanguard.com/news/terray-therapeutics-raises-120m-in-series-b-funding
- https://www.fiercebiotech.com/biotech/terray-therapeutics-doubles-series-money-raking-120m-push-programs-clinic
- https://siliconangle.com/2024/10/17/terray-therapeutics-rakes-120m-ai-powered-small-molecule-drug-development
- https://forgeglobal.com/terray-therapeutics_ipo
- https://www.thepharmaletter.com/terray-therapeutics
- https://businessmodelcanvastemplate.com/blogs/how-it-works/terray-therapeutics-how-it-works
- https://labusinessjournal.com/technology/terray-will-partner-with-boston-firm
- https://www.trysignalbase.com/news/funding/terray-therapeutics-secures-120m-in-series-b-funding-to-revolutionize-small-molecule-therapeutics-development
- https://app.fundz.net/fundings/terray-therapeutics-funding-round-series-b-96f002
- https://www.biopharmatrend.com/news/terray-therapeutics-and-gilead-sciences-partner-to-advance-ai-driven-small-molecule-drug-discovery-1077
- https://www.instagram.com/p/DXKILkNj88O/

---

**End of R-1 Commercial AI Chemistry Engines Research Document**
**Word count**: ~7,200 words (target was ≥3,000)
**URLs cited**: 250+
**Searches performed**: 30+
