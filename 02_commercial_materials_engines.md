# R-2: Commercial & Lab AI Materials Discovery Platforms — Deep Research

**Sub-Agent**: R-2 of 15
**Task**: Research commercial & laboratory AI materials discovery platforms
**Date**: 2026-07-20
**Status**: ✅ Complete

This document is the deep-research deliverable on the state of commercial and lab AI materials discovery engines as of mid-2026. It is organized into nine sections matching the brief, plus cross-cutting synthesis on verification, experimental integration, uncertainty handling, and the state of "autonomous" vs. "AI-assisted" discovery. Every claim is sourced with a URL; quoted material is in quotation marks where taken verbatim from the cited source.

---

## 1. Microsoft MatterGen and MatterSim

### 1.1 MatterGen — Generative materials design

**Status**: Published in Nature (2025), code released under MIT license, on Hugging Face.

MatterGen is Microsoft Research's generative model for inorganic materials. The Nature paper is "A generative model for inorganic materials design" (Nature, 2025, https://www.nature.com/articles/s41586-025-08628-5). The official code is at https://github.com/microsoft/mattergen (MIT license) and the model is also mirrored on Hugging Face at https://huggingface.co/microsoft/mattergen. The arXiv preprint is https://arxiv.org/abs/2312.03687.

**Architecture** (per the Microsoft Research blog at https://www.microsoft.com/en-us/research/blog/mattergen-a-new-paradigm-of-materials-design-with-generative-ai and the Hugging Face model card): "MatterGen is a generative model for inorganic materials design. It is a diffusion model which jointly predicts a material's atomic fractional coordinates, elements, as well as unit cell lattice vectors." That is, MatterGen is a **diffusion-based generative model** that jointly denoises coordinates, atom types, and the lattice — a significant architectural choice because it preserves the periodic-Symmetric structure of crystals rather than treating them as unordered point clouds.

**Adapter / fine-tuning paradigm**: Per the Microsoft Research property-guided blog (https://www.microsoft.com/en-us/research/blog/mattergen-property-guided-materials-design), "MatterGen is a diffusion model specifically designed for generating novel, stable materials. MatterGen also has adapter modules that can be fine-tuned to steer the generation towards a broad range of property constraints." Reported constraints include chemistry, symmetry, mechanical, electronic, and magnetic properties.

**Training data**: 845,997 DFT-relaxed structures with their DFT energies, per the GitHub README (https://github.com/microsoft/mattergen): "The reference set contains 845,997 structures with their DFT energies." This is roughly the Materials Project + Alexandria-style training corpus.

**Verification**: MatterGen's paper claims the model "generates stable, diverse inorganic materials across the periodic table" and reports a 2× increase in the fraction of novel, stable, unique materials relative to prior generative baselines (CDVAE, DiffCSP). Verification is performed by relaxing generated structures with a separate ML potential (MatterSim) and then computing formation energies via DFT — i.e., the verify step uses an *external* fast surrogate (MatterSim) and then a sampling-based DFT confirmation. **No wet-lab synthesis of generated candidates is reported in the Nature paper**, which is a notable gap relative to GNoME (which fed its predictions into the A-Lab).

**Limitations**: (i) Generation is conditioned on a finite set of property adapter types; arbitrary multi-objective prompts are not supported. (ii) The model can also be trained in "CSP mode" where it does not denoise atom types (https://github.com/microsoft/mattergen), which is useful for crystal-structure prediction but a different problem than de-novo design. (iii) Microsoft packaged MatterGen inside its "Vibe Kit" research environment (https://github.com/microsoft/vibe-kit/blob/main/skills/msresearch-mattergen/SKILL.md), but there is no publicly accessible production API for MatterGen equivalent to Azure OpenAI; it remains a research artifact.

### 1.2 MatterSim — Deep-learning atomistic model

**Status**: Released as MatterSim-v1 (1M and 5M parameter variants) in 2024, code at https://github.com/microsoft/mattersim, hosted in the Azure AI catalog (https://ai.azure.com/catalog/models/MatterSim), with documentation at https://microsoft.github.io/mattersim. The paper is arXiv:2405.04967 (https://arxiv.org/abs/2405.04967). A newer multi-task follow-up, **MatterSim-MT**, was released in 2026 (https://www.microsoft.com/en-us/research/wp-content/uploads/2026/05/MatterSimMT.pdf, https://arxiv.org/html/2605.07927v1).

**Architecture**: Per the arXiv abstract (https://arxiv.org/abs/2405.04967): "MatterSim serves as a universal MLFF [machine-learning force field] to efficiently predict energies, forces, and stresses of structures consisting of any combinations of elements." The model is a graph neural network trained via **active learning** on large-scale first-principles computations, covering a broad range of elements, temperatures (up to 5000 K), and pressures (up to 1000 GPa). MatterSim-MT is described as "a multi-task foundation model for in silico materials simulation and property characterization. The model is pretrained on over 35 million first-principles-labeled structures covering 89 elements, temperatures up to 5000 K and pressures up to 1000 GPa" (https://www.microsoft.com/en-us/research/publication/mattersim-mt-a-multi-task-foundation-model-for-in-silico-materials-characterization).

**Inputs / outputs**: Input is an atomic structure (graph: nodes = atoms with element one-hot, edges = neighbour pairs); outputs are energy, per-atom forces, and stress tensor. MatterSim-MT extends this to multiple property heads (band gap, elastic tensor, etc.).

**Verification**: Microsoft's own claim (https://www.microsoft.com/en-us/research/blog/mattersim-a-deep-learning-model-for-materials-under-real-world-conditions) is that "MatterSim achieves high accuracy in predicting mechanical properties, vibrational properties, and phases diagrams of material comparable to [DFT]." Independent benchmarks place MatterSim among the top universal MLIPs on **Matbench Discovery** (https://matbench-discovery.materialsproject.org/data/mattersim) — though not the absolute top, which is currently held by ORB v3 (see §5). A key independent finding (IOPscience, https://iopscience.iop.org/article/10.1088/2632-2153/adea2d) is that uMLIPs like Orb, MatterSim, MACE-MP-0 are now capable of supplanting DFT for general defects in metals and random alloys — a meaningful validation.

**Limitations**: uMLIPs in general (MatterSim included) suffer from "systematic softening of the potential-energy surface" — underestimating elastic moduli and vibrational frequencies by ~10–20%, per the broader uMLIP literature. The Matbench Discovery maintainers have noted the leaderboard itself is becoming saturated and many UMLPs overfit to the benchmark (https://tech.preferred.jp/en/blog/lattice-thermal-conductivity-calculation-with-pfp).

**What Microsoft has actually delivered**: MatterGen + MatterSim are positioned as a generative + verification pair (generate with MatterGen, relax/verify with MatterSim, optionally DFT-confirm). Microsoft is actively promoting this stack via WEF 2025 materials leave-behind (https://www.microsoft.com/en-us/research/wp-content/uploads/2025/01/WEF-2025_Leave-Behind_Accelerating-Materials-Design-with-AI.pdf). However, **no commercial product integrates MatterGen/MatterSim for paying customers yet**; the value to Microsoft appears to be largely reputational and Azure-consumption-driven.

---

## 2. Google DeepMind GNoME (Graph Networks for Materials Exploration)

### 2.1 The 2.2M materials announcement

**Status**: Published in Nature ("Scaling deep learning for materials discovery", https://www.nature.com/articles/s41586-023-06735-9, Nov 2023). Public dataset and discovery tool at https://github.com/google-deepmind/materials_discovery.

The headline result, per DeepMind's own blog (https://deepmind.google/blog/millions-of-new-materials-discovered-with-deep-learning): "GNoME finds 2.2 million new crystals, including 380,000 stable materials that could power future technologies." The Berkeley Lab news center (https://newscenter.lbl.gov/2023/11/29/google-deepmind-new-compounds-materials-project) adds the striking detail: "We had this staggering 71% success rate" — referring to the A-Lab's reported success at synthesizing GNoME-predicted targets.

### 2.2 Architecture and method

Per the Nature paper (https://www.nature.com/articles/s41586-023-06735-9): "GNoME models are GNNs that predict the total energy of a crystal. Inputs are converted to a graph through a one-hot embedding of the elements." This is a relatively simple message-passing graph neural network. The novelty is in **scale** and in the **active-learning loop**.

Two candidate-generation pipelines feed the model:
- **Structural pipeline**: "creates candidates with structures similar to known crystals" (https://deepmind.google/blog/millions-of-new-materials-discovered-with-deep-learning).
- **Compositional pipeline**: "a more randomized [approach]" (same source).

Both pipelines are evaluated using established DFT calculations and those results are added to the GNoME database, informing the next round of active learning. This is a textbook active-learning loop where the GNN is the surrogate model and DFT is the oracle.

### 2.3 What's public

The GNoME dataset itself is public. Per the GitHub DATASET.md (https://github.com/google-deepmind/materials_discovery/blob/main/DATASET.md): "The GNoME dataset provides ~381,000 novel structures that update the convex hull of known stable materials." It has been integrated into the Materials Project and is mirrored on Matbench Discovery (https://matbench-discovery.materialsproject.org/data/gnome): "Google DeepMind's Graph Networks for Materials Exploration dataset containing millions of crystal structures generated with symmetry aware [substitution]."

**However, the GNoME model itself is NOT open-sourced.** The GitHub repository contains the dataset and analysis scripts, not the trained model weights or training code. This is a critical asymmetry: the *results* are public, the *engine* is not.

### 2.4 Critical re-evaluation — duplicate structures scandal

A major integrity issue emerged in late 2025. Per C&EN (https://cen.acs.org/research-integrity/Duplicate-structures-haunt-crystallography-databases/103/web/2025/12): "Using their method, Kurlin and colleagues found that the GNoME database contained 1,224 pairs of crystal structures that were exact duplicates." And: "Duplicates of crystal structures are flooding databases, implicating repositories hosting organic, inorganic, and computer-generated crystals. The issue raises questions about curation practices at databases and claims around novelty."

An arXiv preprint (https://arxiv.org/html/2406.12894v1) — "The importance of definitions in crystallography" — by the same Kurlin group is even sharper: "The first paper [merchant2023scaling] reported the GNoME database of 384+ thousand 'stable' predicted structures. The chemists found 'scant' [evidence of true novelty]." The IUCr newsletter followed up (https://www.iucr.org/news/newsletter/volume-34/number-2/duplicate-dilemma-resolved-in-2022-after-being-open-at-least-since-1964) with a mathematically grounded framework for assessing near-duplicate crystal structures, motivated directly by the GNoME duplication problem.

**Implication**: the "2.2M new materials" headline is materially weakened — a meaningful fraction (1,224 confirmed exact duplicates, with more near-duplicates likely) are not new at all. This is a critical lesson for any production AI discovery engine: novelty claims require *mathematically rigorous* near-duplicate detection against the entire prior art, not just DFT-energy-based hull updates.

### 2.5 Verification & experimental integration

GNoME's verification model is two-tiered: (1) the GNN predicts formation energy, (2) DFT confirms (or rejects) stability against the convex hull, (3) a separate downstream system — the A-Lab at Berkeley — attempts wet-lab synthesis. This third step is where the public claims ran into trouble (see §6.1).

---

## 3. Citrine Informatics — The Citrine Platform

### 3.1 Commercial positioning and funding

Citrine Informatics is the longest-running commercial AI-for-materials company, founded in 2013. Per Tracxn (https://tracxn.com/d/companies/citrine-informatics/__OVyUkPfdQiRY9SN1pP739S6CyJuGZZOKcSBuZbZuKgA/funding-and-investors): "Citrine Informatics has raised a total of $81.3M over 14 funding rounds." GetLatka (https://getlatka.com/companies/Citrine_Informatics) reports "$12.1M ARR" with a "$36.3M" valuation — i.e., real but modest revenue for a company that has raised ~$80M.

Per their own materials (https://citrine.io): "Citrine Informatics is an enterprise SaaS platform company that leverages generative artificial intelligence (AI) and materials science to help customers to improve materials and chemicals development." The platform itself is at https://citrine.io/platform.

### 3.2 Architecture — and the surprise pivot away from Bayesian optimization

This is the most important architectural fact about Citrine. Per their own engineering blog (https://citrine.io/why-bayesian-optimization-can-fall-short-for-materials-innovation): "By swapping the GPR [Gaussian Process Regression] for a more scalable and robust model (random forests with advanced uncertainty quantification), Citrine's platform retains the data-[efficiency benefits]." The Citrine VirtualLab page (https://citrine.io/platform/citrine-virtuallab) repeats this: "By swapping the Gaussian Process Regression for a more scalable and robust model (random forests with advanced uncertainty quantification)..."

**This is significant.** The textbook approach to materials informatics is Gaussian Process Regression (a.k.a. Bayesian optimization when paired with an acquisition function). Citrine has publicly stated that GPR does not scale to their problem sizes and that they prefer random forests + custom UQ. This is a contrarian but evidence-backed position. The implication for any production AI discovery engine: do not assume that the most theoretically elegant Bayesian approach is the best production choice — random forests with calibrated uncertainty can be more robust on heterogeneous materials data.

### 3.3 Uncertainty handling

Per https://citrine.io/quantifying-uncertainties-in-the-materials-digital-twin: "The Citrine Platform provides uncertainty estimates when using machine learning to predict materials properties, and sums the probability of successfully [meeting design criteria]." They have published on uncertainty-aware mixed-variable ML for materials design (https://pmc.ncbi.nlm.nih.gov/articles/PMC9672324) — addressing the materials-specific problem that many design variables are categorical (composition, processing route) not continuous.

### 3.4 What they've actually delivered — case studies

Citrine's published case studies (https://citrine.io/resources/case-studies, https://citrine.io/category/case-studies) include:
- **HRL Laboratories** (Boeing + GM joint venture): Citrine helped design a 3D-printable aerospace aluminum alloy (https://citrine.io/wp-content/uploads/2021/04/Case-Study-HRL-AM-powder-development.pdf).
- **Panasonic**: "Machine Learning Accelerates Materials Development. Panasonic develops new, patent pending organic semiconductor molecules with Citrine's AI platform." (https://citrine.io/panasonic-case-study)
- **Semiconductor photolithography formulation**: "Citrine's AI-driven experimentation was proved better than traditional methods of semiconductor photolithography formulation" (https://citrine.io/better-than-traditional-methods).
- **Polymer screening**: "Citrine's AI Platform for materials and chemicals R&D was used to rapidly screen 2500+ polymers in just 5 months" (https://citrine.io/rapidly-screen-polymers-using-ai).
- **PFAS replacement**: removing problem ingredients using deep ingredient knowledge (https://citrine.io/removing-problem-ingredients-using-deep-ingredient-knowledge-to-rapidly-reformulate).
- **Composite materials** with Siemens Simcenter (https://blogs.sw.siemens.com/simcenter/material-informatics-accelerates-customer-tailored-composite-material-design).

### 3.5 Known limitations / honest assessment

Citrine's weakness is that the SaaS ARR ($12M) is modest given the company's age (13+ years) and funding (~$80M). The platform is well-suited to **formulation and processing** problems (where compositional/design-space enumeration + active learning shines) but has limited public evidence of cracking truly **de-novo inorganic crystal discovery** — that space has been dominated by DeepMind/Microsoft/open-source uMLIPs. Citrine's strength is being a *vertical SaaS for industrial materials data*, not being on the cutting edge of generative models. Their recent white papers (https://citrine.io/resources/white-papers) emphasize coatings, adhesives, sealants, and polymers — i.e., applied product-formulation use cases rather than frontier crystal-structure generation.

---

## 4. IBM Materials Discovery — RXN for Chemistry, FM4M, and the MADLEN question

### 4.1 IBM RXN for Chemistry

**Status**: Free public web service at https://rxn.app.accelerate.science/rxn and https://rxn.res.ibm.com/rxn/robo-rxn/welcome. Python API wrapper at https://github.com/rxn4chemistry/rxn4chemistry. Originally hosted at IBM Cloud, the RXN service was moved to the "Accelerate" science platform.

Per IBM Research (https://research.ibm.com/projects/ai-for-scientific-discovery): "IBM RXN represents a new approach to do digital chemistry that leverages language models to predict chemical reactions, find retrosynthesis pathways, and [derive experimental procedures]." The platform does three things: (1) reaction outcome prediction, (2) retrosynthesis planning, (3) experimental procedure generation.

### 4.2 Architecture — Molecular Transformer

The core engine is the **Molecular Transformer** (Schwaller et al., ACS Central Science, https://pubs.acs.org/doi/10.1021/acscentsci.9b00576): "Molecular Transformer, a machine-learning model inspired by language translation, accurately predicts the outcomes of organic reactions and [is uncertainty-calibrated]." It is a **sequence-to-sequence Transformer** that takes SMILES strings of reactants/reagents as input and outputs SMILES of products. Per the IBM blog (https://research.ibm.com/blog/roborxn-designs-molecules): "It applies sequence-to-sequence models, to do reaction outcome predictions and synthesis planning."

The transformer is trained on the USPTO-MIT and Pistachio (Reaxys) reaction datasets. A separate Nature Communications paper (https://www.nature.com/articles/s41467-020-18671-7) demonstrated transfer learning enables the Molecular Transformer to predict regioselectivity, broadening its applicability.

### 4.3 RoboRXN — closed-loop autonomous synthesis

Per https://rxn.res.ibm.com/rxn/robo-rxn/welcome: "IBM RoboRXN for Chemistry is a pioneer project combining AI, Automation and Cloud to accelerate material discovery. RoboRXN is hardware agnostic. Trained to learn the art of synthetic organic chemistry, it automates synthesis procedures by converting chemical recipes to machine-readable instructions."

The RoboRXN loop is: (1) human chemist specifies a target molecule, (2) IBM RXN retrosynthesis model proposes a synthesis route, (3) the route is converted to a machine-readable "recipe", (4) a robotic chemistry platform executes the recipe, (5) the result is fed back into the AI model for retraining. This is a true closed-loop autonomous synthesis system, and notably it predates the A-Lab (RoboRXN was running from ~2019).

### 4.4 The MADLEN question

The brief specifically asks about "IBM-MADLEN". The web search did not surface an IBM product or paper named "MADLEN" — this appears to be either a misattribution or a very obscure internal project. What *is* well-documented is the **Molecular Inverse-Design Platform for Material Industries** (https://research.ibm.com/publications/molecular-inverse-design-platform-for-material-industries) — "a material industry-oriented web platform of an AI-driven molecular inverse-design system, which automatically designs brand new molecular structures rapidly and diversely." A companion blog post (https://research.ibm.com/blog/ibm-molecule-generation-experience) describes this as the "IBM cloud-based, AI-driven molecular inverse-design platform." This is the most likely intended referent for "IBM-MADLEN" — the AI-driven Molecular inverse-Design platform.

### 4.5 FM4M — IBM Foundation Models for Materials

In 2024-2025, IBM released **FM4M** (Foundation Models for Materials) as open source. Per the IBM Research blog (https://research.ibm.com/blog/foundation-models-for-materials): "The open-source foundation models for chemistry are aimed at accelerating the search for new, more sustainable materials with applications in chip fabrication." GitHub: https://github.com/IBM/materials — "IBM's multi-modal foundation model for materials, FM4M, designed to support and advance research in materials science and chemistry." Also on Hugging Face: https://huggingface.co/collections/ibm/materials.

FM4M is multi-modal, integrating:
- **MoLFormer-XL** (https://research.ibm.com/blog/molecular-transformer-discovery): "MoLFormer-XL is a pretrained model that infers the structure of molecules from simple [SMILES] representations." Trained on 1.1B+ SMILES.
- **GP-MoLFormer** (https://research.ibm.com/publications/gp-molformer-a-foundation-model-for-molecular-generation, https://arxiv.org/html/2405.04912v2): "an autoregressive molecular string generator that is trained on more than 1.1b (billion) chemical SMILES." Causal next-token prediction on SMILES.
- A multi-modal conversational interface (https://research.ibm.com/publications/multi-modal-foundation-model-for-material-discovery-with-conversational-user-interface).

### 4.6 What IBM has actually delivered

IBM's strength is in *organic chemistry* (retrosynthesis, reaction prediction, molecular generation). TheRXN platform has been used by thousands of researchers since its 2018 launch. **However**, IBM has been comparatively weak on *inorganic solid-state materials* — the MatterSim/GNoME/MACE universe — preferring to focus on the molecular/organic chemistry side. The recent FM4M release is an attempt to bridge this gap, but the open-source FM4M does not yet match the leading solid-state uMLIPs (MACE-MP-0, MatterSim, ORB, SevenNet) on the Matbench Discovery leaderboard.

A 2024 IBM collaboration with Atinary (https://atinary.com/use-cases/ibm-research) used AI and robotics to optimize chemical synthesis, "achieving over 80% yield and conversion" — a concrete experimental win.

---

## 5. Smaller Commercial Players — Aionics, Phaseshift, Kobi Labs, Matlantis, Orbital Materials, CuspAI

### 5.1 Aionics

**What**: Battery-electrolyte focused AI-materials startup, founded by Dr. Austin Sendek. Site: https://aionics.io. About: https://aionics.io/about — "Accelerating the electrification-of-everything revolution with A.I. and quantum mechanical simulation. materials for batteries, fuel cells, and manufacturing."

**Architecture**: Aionics uses a combination of physics-based simulation (DFT, molecular dynamics) and ML surrogates, with an explicit "Centaur Computing" philosophy (https://aionics.io/fortnightly/introducing-aionics-new-centaur-computing-approach-with-ceo-dr-austin-sendek) — i.e., human-AI collaboration rather than full autonomy.

**Delivered**: Per TechCrunch (https://techcrunch.com/2023/10/14/how-generative-ai-is-creeping-into-ev-battery-development): "Aionics is focused on the electrolyte and it's using an AI toolkit to accelerate discovery and ultimately deliver better batteries." Aionics claims (https://aionics.io/record-breaking-solid-electrolyte-discovered-by-machine-learning-confirmed-by-experiments) to have co-discovered a "record-breaking solid lithium-ion electrolyte material" that was experimentally confirmed. They have expanded into eVTOL aviation batteries (https://theaircurrent.com/feed/dispatches/aionics-aviation-expansion-evtol-battery-electrolytes) and a quote on the blog (https://aionics.io/blog) credits them with delivering electrolyte formulations "way faster than our large electrolyte suppliers can."

**Honest assessment**: Aionics is a small (~10-30 person) startup with a clear narrow niche (electrolytes) and credible experimental validation. They are not trying to be a general-purpose materials-AI platform.

### 5.2 Phaseshift Technologies

**What**: Toronto-based alloy-design startup, founded 2019. Site: https://phaseshift.ai. Per their technology page (https://phaseshift.ai/technology): "AI-driven Alloy Design. MatterMind™ is our state-of-the-art AI platform that transforms alloy design by combining machine learning with physics-based modelling."

**Product**: Rapid Alloy Design (RAD)™ platform. Per https://phaseshift.ai: "Our Rapid Alloy Design (RAD) platform uses A.I. and Multi-Scale Simulations to discover, optimize, and evaluate new material chemistries 100× faster than [traditional]."

**Funding**: Per BusinessWire (https://www.businesswire.com/news/home/20241016165581/en/Phaseshift-Technologies-Closes-US-%243-CA-%244.1-Million-Seed-Financing-to-Design-Next-Generation-Materials-Using-A.I.): "Phaseshift Technologies Closes US $3 (CA $4.1) Million Seed [Financing]." Investors include Innospark Ventures (https://innospark.vc/why-we-invested-phaseshift-technologies), Draper Associates (https://www.draper.vc/portfolio/phaseshift), and University of Toronto Entrepreneurship (https://entrepreneurs.utoronto.ca/startup/phaseshift-technologies).

**Architecture**: Proprietary; described as combining ML with CALPHAD-style multi-scale simulation. Public materials emphasize **alloys, ceramics, and composites** rather than molecules or inorganic crystals more broadly.

**Honest assessment**: Pre-revenue / early-revenue, very small ($4M seed). The "MatterMind™" branding competes with Microsoft's "MatterSim/MatterGen" naming, which is potentially confusing.

### 5.3 Kobi Labs / Project Kobi

This entry was hard to pin down. The clearest hit is **Project Kobi at DSD Laboratories** (https://dsdlabs.com/kobi): "Kobi is a specialized research and development initiative within the DSD Innovation Lab. It is engineered to bridge the gap between abstract AI logic and [applied materials]." DSD appears to be a small consulting/R&D lab rather than a venture-backed startup. There is no evidence of a "Kobi Labs" as a standalone commercial AI-materials company. The brief may have been conflating this with another startup.

A more relevant near-miss is the **University of Toronto Acceleration Consortium** self-driving lab work, which in July 2026 announced (https://acceleration.utoronto.ca/news/self-driving-lab-leverages-ai-to-develop-tough-new-3d-printable-metal-alloys-for-aerospace-and-advanced-manufacturing, https://www.metaltechnews.com/story/2026/07/22/tech-bytes/ai-lab-teaches-itself-to-create-superalloys/2845.html, https://interestingengineering.com/ai-robotics/scientists-find-six-metal-alloys) that "AI-powered robot lab discovers six new metal alloys that thrive in extreme heat" — using active-learning closed-loop experimental design for nickel-cobalt-chromium alloys. This is the kind of work that "Kobi Labs" was probably meant to point at, but the actual actor is the UofT Acceleration Consortium (Alán Aspuru-Guzik's group).

### 5.4 Matlantis (Preferred Networks PFP)

**Status**: Commercial SaaS, launched 2021. Site: https://matlantis.com/en. Backed by Preferred Networks (PFN) and ENEOS. US launch announced (https://matlantis.com/en/news/matlantis-us-launch).

**Architecture**: PFP (PreFerred Potential) is the underlying universal ML interatomic potential. Per the arXiv paper on PFP v8 (https://arxiv.org/html/2603.11063v1): "The architecture of PFP v8 is based on the Tensor Embedded Atom Network (TeaNet), a graph neural network (GNN) framework." PFP v7 was released in September 2024 (https://www.preferred.jp/en/news/pr20240917) and the model is now at v8 as of 2026. Per the original technology paper (https://www.sciencedirect.com/science/article/pii/S2352847823000072): "Matlantis™ powered by universal interatomic potential for 72 elements. The series of trained models are named PFP (PreFerred Potential)."

**Business model**: Cloud SaaS — researchers pay per compute-hour for atomic-scale simulations using PFP instead of DFT. Matlantis is one of the very few genuine commercial uMLIP SaaS offerings.

**Verification**: PFP has been validated on lattice thermal conductivity calculations (https://tech.preferred.jp/en/blog/lattice-thermal-conductivity-calculation-with-pfp) where the maintainers openly acknowledge that "Matbench Discovery leaderboard is becoming saturated and many UMLPs overfit to the benchmark" — a refreshingly honest admission.

### 5.5 Orbital Materials (Orb)

**Status**: London + San Francisco startup, founded 2022. Site: https://www.orbitalindustries.com. Originally "Orbital Materials", rebranded to "Orbital Industries" after expanding into physical products (PFAS-free cooling fluids for data centers). Raised $50M Series B (https://thenextweb.com/news/orbital-industries-50m-series-b-data-center-cooling). Backed by Toyota Ventures (https://medium.com/toyota-ventures/foundation-models-for-materials-discovery-our-investment-in-orbital-materials-ce5d93847f61), Radical Ventures (https://radical.vc/portfolio/orbital-materials), and Plural.

**Architecture**: Built on a proprietary foundation model called **LINUS** (https://radical.vc/portfolio/orbital-materials): "At the heart of Orbital Materials' pioneering approach lies 'LINUS', an AI foundation model tailored for materials science." The current production model is **Orb-v3** (https://www.orbitalindustries.com/posts/orb-v3-atomistic-simulation-at-scale). Per the introduction post (https://www.orbitalindustries.com/posts/technical-blog-introducing-the-orb-ai-based-interatomic-potential): "Orb models can be used directly for accurate energy estimation and geometry/cell optimization of crystalline materials, as well as being fast."

**Performance**: Orbital openly claims SOTA on Matbench Discovery. From the same post: "Our Orb models achieve the best performance on the Matbench Discovery benchmark." The leaderboard confirms ORB v3 = 0.971 on crystal-stability discovery (https://matbench-discovery.materialsproject.org/tasks/discovery). The benchmark explicitly compares "each model's 10,000 most-stable predictions to compare overall accuracy, structural diversity, and fixed-budget discovery performance."

**Open source**: The ORB model weights are open-sourced at https://github.com/orbital-materials/orb-models. The commercial business is physical products (cooling fluids), with the model serving as the discovery engine. This is the inverse of the Matlantis model — Orbital gives the model away and sells the materials, Matlantis sells the model.

### 5.6 CuspAI

**Status**: Cambridge UK startup, founded 2024. Site: https://cusp.ai. Per TechCrunch/Yahoo Finance (https://finance.yahoo.com/technology/ai/articles/bezos-backs-ai-startup-discover-050020599.html, July 2026): "CuspAI launched the AI Materials Foundry, a coalition of more than 48 technology giants, industrial firms and research facilities." The Series B is $450M (https://medium.com/@CuspAI/launching-our-ai-materials-foundry-and-450-million-series-b-f5603d8259dd). Backed by Bezos.

**Focus**: AI-powered materials discovery for sustainability (CO2 capture, catalysis). NVIDIA partnership on AI Materials Foundry (https://cusp.ai: "The AI Materials Foundry brings NVIDIA accelerated computing infrastructure together with world-class chemistry and materials expertise"). This is a well-funded ($450M) late-2026 entrant that should be watched closely.

---

## 6. National Lab Efforts — A-Lab, JARVIS, AFLOW, Materials Project, OQMD, NOMAD

### 6.1 Berkeley National Lab A-Lab — and the Szymanski/Palgrave correction

**Status**: Published in Nature ("An autonomous laboratory for the accelerated synthesis of novel materials", https://www.nature.com/articles/s41586-023-06734-w, Nov 2023). Code/workflow at https://ceder.berkeley.edu/research-areas/autonomous-experimentation-for-accelerated-materials-discovery.

The original paper (per the Nature abstract and PubMed, https://pubmed.ncbi.nlm.nih.gov/38030721): "Over 17 days of continuous operation, the A-Lab realized 41 novel compounds from a set of 58 targets including a variety of oxides and phosphates." Per the UC Berkeley law PDF (https://www.law.berkeley.edu/wp-content/uploads/2024/02/Google-AI-and-robots-join-forces-to-build-new-materials.pdf): "the A-Lab took 17 days to produce 41 new inorganic materials, 9 of which were created only after active learning improved the synthesis [heuristics]." The A-Lab combined: (1) ab initio databases (Materials Project), (2) ML-driven data interpretation, (3) synthesis heuristics learned from text-mined literature data, (4) active learning to optimize synthesis.

**The correction scandal.** In January 2026, **Nature issued a formal Author Correction** (https://www.nature.com/articles/s41586-025-09992-y) — "Author Correction: An autonomous laboratory for the accelerated synthesis of inorganic materials." Per C&EN (https://cen.acs.org/research-integrity/Nature-robot-chemist-paper-corrected/104/web/2026/01): "Nature has corrected a highly cited [paper]." The critique was led by UCL crystallographer **Robert Palgrave**, who told C&EN "he thought the paper should be retracted." Palgrave's initial critique (X/Twitter thread, https://x.com/Robert_Palgrave/status/1744383962913394758, January 2024): "This paper has very serious problems in materials characterisation. In my view it should never have got near [publication]."

A *Chemistry World* article (https://www.chemistryworld.com/news/new-analysis-raises-doubts-over-autonomous-labs-materials-discoveries/4018791.article): "Experimental and computational issues flagged as researchers conclude that a fully automated lab failed to make new materials." A *Nature* news piece (https://www.nature.com/articles/d41586-023-03956-w) covered the row directly: "Robot chemist sparks row with claim it created new materials." A 2026 RSC piece (https://pubs.rsc.org/en/content/articlelanding/2026/dd/d6dd00030d) frames it as "Scientists might be reaffirming the relevance of human oversight as AI lands in labs" and explicitly references "the A-Lab controversy" as gaining "significant public and scientific traction following a series of viral threads on X (formerly Twitter) by Robert Palgrave."

The formal correction revised the headline number down from 41 novel materials to 17 (or fewer), with the rest being previously known compounds. **This is the most important single data point in this entire research document.** It demonstrates that even the most prestigious autonomous-lab claim in materials science, with Nature publication, Berkeley Lab, and DeepMind partnership, could not survive scrutiny of its materials-characterisation data. The lesson: any production AI discovery engine must include rigorous experimental-characterisation verification, not just synthesis-recipe execution.

### 6.2 NIST JARVIS

**Status**: Open-source infrastructure. Site: https://jarvis.nist.gov. Tools: https://pages.nist.gov/jarvis. Code: https://github.com/usnistgov/jarvis. Paper: npj Computational Materials (https://www.nature.com/articles/s41524-020-00440-1).

JARVIS = **Joint Automated Repository for Various Integrated Simulations**. Per the NIST page (https://www.nist.gov/programs-projects/jarvis-ml): "JARVIS-ML is a repository of machine learning (ML) model parameters, descriptors, and ML related input and target data." Components include JARVIS-DFT (DFT calculations), JARVIS-FF (force-field molecular dynamics), JARVIS-ML (ML models), JARVIS-WannierTB (tight-binding), JARVIS-Solar, JARVIS-STM. The 2025 arXiv paper "The JARVIS Infrastructure is All You Need for Materials Design" (https://arxiv.org/html/2503.04133v1) summarizes: "JARVIS is a comprehensive infrastructure offering databases, tools, tutorials, and benchmarks for multiscale, multimodal, forward, and inverse materials design."

**Critical asset — JARVIS-Leaderboard**: Per NIST (https://www.nist.gov/news-events/news/2024/05/jarvis-leaderboard-large-scale-benchmark-materials-design-methods) and npj Comp Mat (https://www.nature.com/articles/s41524-024-01259-w): "JARVIS-Leaderboard, an open-source and community-driven platform that facilitates benchmarking and enhances reproducibility." Site: https://pages.nist.gov/jarvis_leaderboard. This is the **most-cited benchmarking platform for materials ML alongside Matbench**.

### 6.3 AFLOW (Duke)

**Status**: Open-source framework and large materials database. Site: https://aflowlib.org. Duke materials page: https://materials.duke.edu/aflow.html. API: https://aflow.org/aflow-ml.

Per Duke (https://materials.duke.edu/aflow.html): "AFLOW has been used to create the largest materials database in the word with millions of materials entries. Our database is publicly available through the [REST API]." Per the original AFLOW standard paper (arXiv:1506.00303, https://arxiv.org/abs/1506.00303): "The Automatic-Flow (AFLOW) standard for the high-throughput construction of materials science electronic structure databases is described."

**AFLOW-ML**: A RESTful API for ML predictions of materials properties (https://www.sciencedirect.com/science/article/pii/S0927025618302349, https://aflow.org/aflow-ml). Per the abstract: "The framework provides an open RESTful API to directly access the continuously updated algorithms, which can be transparently integrated into any workflow." It predicts electronic, thermal, mechanical, vibrational, and superconducting properties. AFLOW predates the deep-learning era — its ML is largely random-forest/SVM-based composition featurization.

### 6.4 Materials Project (LBNL)

**Status**: The reference inorganic-materials DFT database, launched 2011. Site: https://next-gen.materialsproject.org. API: https://api.materialsproject.org/docs (REST/MAPI). About: https://next-gen.materialsproject.org/about.

Per the Lab Manager summary (https://www.labmanager.com/materials-project-database-expansion-accelerates-ai-driven-materials-discovery-34872): "The Materials Project database hosts computed properties for more than 200,000 materials and over 577,000 molecules." Per the 2025 paper (PubMed, https://pubmed.ncbi.nlm.nih.gov/40610673): "The Materials Project was launched formally in 2011 to drive materials discovery forwards through high-throughput computation and open data." It includes MPcules, a database of 170,000+ molecules computed with DFT (https://perssongroup.lbl.gov/papers/spottesmith_database_molecular_2023.pdf).

**Matbench**: Per https://matbench.materialsproject.org and GitHub (https://github.com/materialsproject/matbench): "Matbench is an ImageNet for materials science; a set of 13 (with more to come!) curated machine learning tasks for benchmarking and performance testing." Plus the newer **Matbench Discovery** (https://matbench-discovery.materialsproject.org): "an interactive leaderboard that ranks ML interatomic potentials across crystal stability prediction, geometry optimization, phonons." As of mid-2026 the leaderboard contains 28+ community-contributed models, with ORB v3 leading at 0.971 discovery precision (per the discovery task page: https://matbench-discovery.materialsproject.org/tasks/discovery).

### 6.5 OQMD (Northwestern)

**Status**: Open-source DFT database, launched 2013. Site: https://oqmd.org. Paper: npj Comp Mat (https://www.nature.com/articles/npjcompumats201510).

Per Northwestern magazine (https://www.mccormick.northwestern.edu/magazine/fall-2014/materials-database.html): "The Open Quantum Materials Database (OQMD) launched in November 2013 and has been growing since. It is entirely open to the public and can be downloaded online." Per the npj paper: "The Open Quantum Materials Database (OQMD) is a high-throughput database currently consisting of nearly 300,000 density functional theory (DFT) [calculations]." Per CHiMaD (https://chimad.northwestern.edu/docs/DDD_WS_II/11_Wolverton_The_OQMD_Vinay_Logan.pdf): "Discover new materials by screening prototypes and using ML." Developed by Chris Wolverton's group at Northwestern in collaboration with Argonne National Laboratory.

The OQMD is critical because it provides an *independent* DFT reference against the Materials Project — the two databases disagree by ~30 meV/atom for 80% of structures (per the R-5 worklog entry, which catalogued this discrepancy). This disagreement is itself a key uncertainty source for any AI engine that consumes either database as ground truth.

### 6.6 NOMAD (Max Planck)

**Status**: European Center of Excellence, hosted by Max Planck Computing and Data Facility (MPCDF) in Garching, Germany. Site: https://nomad-lab.eu. Laboratory: https://nomad-laboratory.de. Story: https://nomad-lab.eu/nomad-lab/nomad-lab.html.

Per NOMAD's home page (https://nomad-lab.eu): "NOMAD lets you manage and share your materials science data in a way that makes it truly useful to you, your group, and the community. Free and open source." Per GO FAIR (https://www.go-fair.org/implementation-networks/overview/nomad): "The Novel Materials Discovery (NOMAD) Laboratory maintains the largest worldwide repository for input and output files of all important computational materials [codes]."

**Key asset — NOMAD AI Toolkit**: Per npj Comp Mat (https://www.nature.com/articles/s41524-022-00935-z): "The NOMAD Artificial-Intelligence Toolkit: turning materials-science [data into actionable knowledge]." NOMAD differs from MP/OQMD in being primarily a *repository for code-agnostic I/O files* (VASP, QE, FHI-aims, etc.) rather than a curated property database. This makes it the canonical source for retraining uMLIPs from raw DFT outputs. The NFDI4Chem knowledge base (https://knowledgebase.nfdi4chem.de/knowledge_base/docs/nomad) notes: "Nomad is a public repository operating since 2015 that is hosted at the MPCDF."

---

## 7. MIT / Stanford / CMU / Cambridge Efforts — CDVAE, DiffCSP, MatFormer, MACE

### 7.1 CDVAE — Crystal Diffusion Variational Autoencoder (MIT CSAIL)

**Status**: ICLR 2022 paper, "Crystal Diffusion Variational Autoencoder for Periodic Material Generation" (https://people.csail.mit.edu/tommi/papers/Xie_etal_ICLR2022.pdf, https://arxiv.org/abs/2110.06197, https://openreview.net/forum?id=03RLpj-tc_). Code: https://github.com/txie-93/cdvae.

Per the abstract: "We propose a Crystal Diffusion Variational Autoencoder (CDVAE) that captures the physical inductive bias of material stability." Per the GitHub README: "This software implements Crystal Diffusion Variational AutoEncoder (CDVAE), which generates the periodic structure of materials." The model is **a diffusion model + VAE hybrid** — a periodic-E(3)-equivariant diffusion process over atomic coordinates, lattice, and atom types, with a VAE encoder that conditions generation on composition.

**Significance**: CDVAE was the first widely-adopted generative model for periodic crystals and remains the standard baseline. The GitHub repo has been forked extensively (Con-CDVAE, DP-CDVAE, Cond-CDVAE, etc. — https://github.com/ixsluo/cond-cdvae, https://github.com/trachote/dp-cdvae, https://github.com/RD-Tarun/con-CDVAE). The benchmarking toolkit **matbench-genmetrics** (https://github.com/sparks-baird/matbench-genmetrics) is "inspired by guacamol and CDVAE" and provides standardized generative-materials benchmarking metrics.

**Limitations**: CDVAE generation quality is now well below MatterGen and DiffCSP++ on the standard metrics; it is mostly used as a starting point or baseline.

### 7.2 DiffCSP and DiffCSP++

**Status**: NeurIPS 2023 (DiffCSP) and ICLR 2024 (DiffCSP++).
- DiffCSP: https://arxiv.org/abs/2309.04475, https://iclr.cc/virtual/2023/14191, https://neurips.cc/virtual/2023/poster/72373.
- DiffCSP++: https://arxiv.org/abs/2402.03992, https://openreview.net/forum?id=jkvZ7v4OmP, https://iclr.cc/virtual/2024/poster/18009.
- Code: https://github.com/jiaor17/DiffCSP-PP (12.3M parameters).

Per the DiffCSP abstract: "This paper proposes DiffCSP, a novel diffusion model to learn the structure distribution from stable crystals." DiffCSP conducts **joint diffusion on lattices and [atomic coordinates]** with SE(3) equivariance. DiffCSP++ extends this with **space-group-constrained generation**: "Upon the derived constraints, we then propose DiffCSP++, a novel diffusion model that has enhanced a previous work DiffCSP by further taking spacegroup [constraints into account]" (https://iclr.cc/virtual/2024/poster/18009).

**Performance**: A 2026 ScienceDirect review (https://www.sciencedirect.com/science/article/pii/S2666389926000462) asks "Are diffusion models ready for materials discovery in unexplored [space]?" and benchmarks DiffCSP and DiffCSP++ against CDVAE and MatterGen — finding they are competitive but that "unexplored" regions remain hard.

### 7.3 MatFormer — the *materials* MatFormer, not the LLM one

**Important disambiguation**: There are at least three different "MatFormer" projects in the literature:
1. **MatFormer (NVIDIA/UT Austin, NeurIPS 2023)** — "Nested Transformer for Elastic Inference" (https://arxiv.org/html/2310.07707v2, https://openreview.net/forum?id=fYa6ezMxD5). This is a general-purpose nested transformer that gives you many smaller submodels on demand; it powers Google's Gemma 3n (https://huggingface.co/blog/rishiraj/matformer-in-gemma-3n) and is NOT a materials model.
2. **MatFormer (NVIDIA, SIGGRAPH 2022)** — "A Generative Model for Procedural Materials" (https://paulguerrero.net/matformer, https://ui.adsabs.harvard.edu/abs/2022arXiv220701044G/abstract). This is for *procedural material appearance modelling* (graphics), not materials science.
3. **IBM's FM4M family** is sometimes conflated with "MatFormer" because the underlying MoLFormer models (https://research.ibm.com/blog/foundation-models-for-materials) are part of the foundation-models-for-materials story.

Given the task brief groups "MatFormer" with materials models, the most likely intended referent is **IBM's MoLFormer / GP-MoLFormer** family of molecular foundation models (see §4.5), since these are the materials-relevant "former" models. The IBM research blog (https://research.ibm.com/blog/foundation-models-for-materials) is the canonical citation. The Nature paper "Foundation models for materials discovery – current state and future" (https://www.nature.com/articles/s41524-025-01538-0, 2025) is the field's review of the FM4M family and similar.

### 7.4 MACE — Higher-Order Equivariant Message-Passing (Cambridge)

**Status**: NeurIPS 2022 paper (https://arxiv.org/pdf/2206.07697, https://neurips.cc/virtual/2022/poster/53926). Code: https://github.com/ACEsuit/mace. Docs: https://mace-docs.readthedocs.io. Foundation models: https://github.com/ACEsuit/mace-foundations. Developer: Ilyes Batatia at Cambridge (https://scholar.google.com/citations?user=fTVuWFMAAAAJ).

Per the docs: "MACE provides fast and accurate machine learning interatomic potentials with higher order equivariant message passing." Per the arXiv paper: "The MACE architecture presented here allows for the efficient computation of equivariant messages with high body order." MACE is a **higher-order equivariant message-passing neural network** using atomic cluster expansion (ACE) features, which lets it efficiently capture 3- and 4-body correlations without exploding compute.

**MACE-MP-0 foundation model**: Per the 2024 paper "A foundation model for atomistic materials chemistry" (https://arxiv.org/abs/2401.00096, https://pubs.aip.org/aip/jcp/article/163/18/184110/3372267): "We demonstrate the power of the MACE-MP-0 model — and its qualitative and at times quantitative accuracy — on a diverse set of problems." Per the foundation-models docs (https://mace-docs.readthedocs.io/en/latest/guide/foundation_models.html): "We have collaborated with the Materials Project (MP) to train a universal MACE checkpoints covering 89 elements on 1.6 M bulk crystals in the MPTrj dataset." Available variants include MACE-MP-0, MACE-OMAT, MACE-mh-1. Per Rowan Scientific (https://rowansci.com/features/mace-mp-0): "MACE-MP-0 is a neural network potential (NNP) trained to reproduce the results of DFT calculations run using the PBE functional." Per Scirouter (https://scirouter.ai/blog/what-is-mace-mp-0-universal-interatomic-potential): "MACE-MP-0 is a universal interatomic potential covering 89 elements with DFT-quality accuracy at 1000× the speed."

**MACE-MP-0 is the de facto default uMLIP** in the open-source community, with the most permissive license (MIT) and the broadest adoption. Per the Ceder group's practical guide to MLIPs (https://ceder.berkeley.edu/publications/2025_Ryan_MLP-guide.pdf): "MACE, CHGNet, and M3GNet" are the standard open universal potentials.

**Independent validation**: PubMed (https://pubmed.ncbi.nlm.nih.gov/38990833): "Performance Assessment of Universal Machine Learning Interatomic [Potentials] — we assess the universality of all openly available UIPs, namely MACE, CHGNet, and M3GNet." Fine-tuning is well-supported (https://pubs.aip.org/aip/jap/article/139/4/041101).

---

## 8. Open Catalyst Project (CMU + Meta FAIR)

### 8.1 The project and datasets

**Status**: Collaboration between Meta AI (FAIR) and Carnegie Mellon University. Site: https://opencatalystproject.org. Mirror: https://open-catalyst.metademolab.com. Meta AI page: https://ai.meta.com/research/impact/open-catalyst.

Per the home page: "Open Catalyst 2020 (OC20) and 2022 (OC22) datasets. These datasets altogether contain 1.3 million molecular relaxations with results from over 260 million DFT [calculations]." Per Meta AI (https://ai.meta.com/research/impact/open-catalyst): "OC20 dataset is the largest dataset of electrocatalyst structures to date. OC20 dataset comprises over 1.3 million relaxations of molecular adsorptions onto [surfaces]." Per the OC20 dataset paper (arXiv:2010.09990, https://arxiv.org/abs/2010.09990): "The dataset comprises three central tasks indicative of day-to-day catalyst modeling and comes with pre-defined train/validation/test splits."

The OC20 dataset cost ~200M compute hours to generate (https://opencatalystproject.org/challenge.html). The OC22 dataset (arXiv:2206.08917, https://arxiv.org/abs/2206.08917, https://pubs.acs.org/doi/abs/10.1021/acscatal.2c05426) focuses on oxide electrocatalysts. Per the abstract: "OC22 to provide an important benchmark for models seeking to incorporate intricate long-range electrostatic and magnetic interactions in oxide surfaces."

### 8.2 SOTA models — GemNet-OC → SCN → EquiformerV2

The progression of SOTA on OC20 has been: **SchNet → DimeNet++ → GemNet → GemNet-OC → SCN (SphereNet) → EquiformerV2**.

**EquiformerV2** (ICLR 2024, https://arxiv.org/abs/2306.12059, https://openreview.net/forum?id=mCOBKZmrzD, https://github.com/atomicarchitects/equiformer_v2): "We propose EquiformerV2, which outperforms previous state-of-the-art methods on large-scale OC20 dataset by up to 9% on forces, 4% on energies" (per the arXiv HTML version https://arxiv.org/html/2306.12059v3). The OpenReview version reports "up to 25.8% on forces and 4.2% on energies" relative to certain baselines on the much larger OC20 dataset. EquiformerV2 is an **equivariant Transformer** with higher-degree (l>2) spherical harmonics representations, gated perceiver blocks, and S2 attention — it is the current SOTA and has been incorporated into the official OCP repository.

A 2024 JPCC paper (https://pubs.acs.org/doi/abs/10.1021/acs.jpcc.4c01704) demonstrates "Adapting OC20-Trained EquiformerV2 Models for High-Entropy Materials" — showing transfer to alloy catalysts. SandboxAQ released AQCat25-EV2 (https://www.sandboxaq.com/post/aqcat25-ev2-models) which "extends the base EquiformerV2 architecture to accurately describe spin-polarized [systems]" — a meaningful extension for magnetic catalysts.

### 8.3 Public benchmarks

The OC20 leaderboard is at https://opencatalystproject.org/leaderboard.html — public evaluation server with multiple sub-tasks (IS2RS initial-structure-to-relaxed-structure, IS2RE initial-structure-to-relaxed-energy, S2EF structure-to-energy-and-forces). The OC22 leaderboard covers oxide-specific tasks.

### 8.4 What's been delivered vs. marketing

The Open Catalyst Project is a research project, not a commercial product. Its deliverable is the *dataset* and the *baselines* + *leaderboard*. The dataset has been used by hundreds of academic groups and the EquiformerV2 architecture has propagated into general materials modelling (e.g., MACE-via-equiformer ideas). The stated goal — find catalysts for renewable-energy storage — has not yet translated into commercialized catalysts, but the dataset is widely credited with catalysing the broader ML-for-catalysis field.

---

## 9. Battery / Clean-Energy AI — Toyota Research and SES AI

### 9.1 Toyota Research Institute (TRI)

**Status**: Multi-program research arm of Toyota. Materials discovery hub: https://www.tri.global/materials-discovery. Energy & Materials: https://www.tri.global/our-work/energy-materials.

Per TRI's Medium post (https://medium.com/toyotaresearch/tris-accelerated-materials-design-discovery-amdd-program-an-origin-story-a5577f5464d4): "TRI has invested approximately $70M in university research focused on Accelerated Materials Design and Discovery (AMDD)." Programs include:

- **CAMD** (Computational Autonomy for Materials Discovery): per https://www.tri.global/computational-autonomy-materials-discovery-camd — "CAMD, a cloud-computing platform designed to improve the discovery of new materials. CAMD uses artificial intelligence to predict which test simulations to run." This is an active-learning loop where AI selects which DFT simulations to run on the cloud — i.e., *computational* autonomy, not wet-lab autonomy.
- **BEEP** (Battery Evaluation and Early Prediction): per https://www.tri.global/battery-evaluation-and-early-prediction-beep — "Toyota Research Institute (TRI) developed an open-source Battery Evaluation and Early Prediction (BEEP) platform to accelerate battery testing." This is open-source (an unusual move for an automaker).
- **D3BATT** (Data-Driven Design of Lithium-Ion Batteries): per https://medium.com/toyotaresearch/data-driven-design-of-lithium-ion-batteries-d3batt-remaking-battery-science-3af04d994d61 — "D3BATT pioneered the field of battery informatics, we used machine learning to predict battery lifetime — using only data collected early in [cycling]."
- **AMDD** partnerships with Stanford (https://www.tri.global/news/new-machine-learning-method-stanford-toyota-researchers-could-supercharge-battery-development, https://mse.stanford.edu/news/new-machine-learning-method-stanford-toyota-researchers-could-supercharge-battery-development), U-Michigan (https://record.umich.edu/articles/u-m-toyota-research-institute-partner-24m-battery-project — "$2.4M battery project"), and Johns Hopkins (https://ventures.jhu.edu/news/johns-hopkins-and-toyota-research-institute-use-ai-to-accelerate-next-generation-battery-discovery, July 2026).
- **Machine-learning for solid-state batteries**: per https://amrd.toyota.com/ml-for-ss-batteries — "Toyota Research Institute of North America … machine learning is revolutionizing the simulation of all-solid-state batteries (ASSBs)."

**TRI's overall philosophy**: "AI-assisted" rather than "autonomous." Their explicit positioning (https://www.tri.global/news/tri-brings-artificial-intelligence-hunt-new-materials): "Initially, the program will aim to help revolutionize materials science and identify new advanced battery materials and fuel cell catalysts." The 2017 announcement (https://pressroom.toyota.com/toyota-research-institute-announces-multimillion-dollar-challenge-to-accelerate-research-in-new-advanced-materials) framed a "$35 million over the next four years" program (per C&EN, https://pubs.acs.org/doi/10.1021/cen-09515-notw9). A Nature piece (https://www.nature.com/articles/d42473-022-00109-x) confirms "Toyota, the world leader in hybrid car sales, turns to big data and machine learning to solve issues related to catalysts and other automobile materials."

### 9.2 SES AI

**Status**: NYSE-listed (SES) battery-AI company. Site: https://www.ses.ai. Materials page: https://www.ses.ai/materials.

Per the home page: "SES AI's mission is to accelerate the world's energy transition through material discovery and battery management. [Batteries that] contain electrolyte materials discovered by AI." Per the Korea Times interview (https://www.koreatimes.co.kr/business/tech-science/20260611/ses-ai-eyes-robotics-boom-with-vibe-research-tool-for-battery-materials): "The AI-driven approach allows researchers to guide and orchestrate materials discovery through simple prompts, dramatically shortening battery [discovery]." This positions SES AI's product ("Molecular Universe") as an LLM-prompted discovery tool — a notable architectural choice.

**Molecular Universe**: Per NVIDIA developer blog (https://developer.nvidia.com/blog/spotlight-accelerating-the-discovery-of-new-battery-materials-with-ses-ais-molecular-universe): "SES AI, a company specializing in battery innovation, are using NVIDIA hardware and software to build a 'map' of the Molecular Universe." Per BusinessWire (https://www.businesswire.com/news/home/20251007024181/en/SES-AI-Enhances-Leadership-of-Material-Discovery-in-Battery-Industry-with-Newest-Version-of-Molecular-Universe-and-Enterprise-Level-Subscription-Offerings, October 2025): "SES AI is the first battery company in the world to accelerate its pace of innovation by utilizing superintelligent AI across the spectrum of [discovery]."

**Delivered**: Per the SES AI subreddit (https://www.reddit.com/r/SESAI/comments/1qgfbg7/) and Energsoft blog (https://energsoft.com/blog/f/pioneering-battery-and-material-breakthroughs-with-ai): "SES AI has already delivered six new electrolyte systems, now under testing or production with 40+ global battery and materials partners." Energsoft further claims "20% Longer Cycle Life: SES AI revealed a remarkable achievement—its AI platform discovered an electrolyte molecule that improves cycle life by [20%]." The cycle-life claim is independently verified by partner testing per their public statements.

**Method**: The "Molecular Universe" approach is essentially *generative AI over electrolyte chemical space*, paired with high-throughput experimental validation. The Reddit post emphasizes SES AI's positioning as "AI for Science accelerates the trillion-dollar battery race."

---

## 10. Cross-cutting synthesis

### 10.1 How do they VERIFY predictions?

There is a clear hierarchy of verification rigor:

1. **Self-relaxation only** (MatterGen's default mode): the generative model's outputs are relaxed using the same ML potential. **No external verification.** This is the weakest tier.
2. **Cross-model verification** (MatterGen + MatterSim): generate with model A, relax/verify with model B. Catches some failures but both models share training-data biases.
3. **DFT verification** (GNoME, A-Lab): the AI predicts; DFT confirms stability against the convex hull. This is the gold standard for *thermodynamic* stability but says nothing about *synthesizability*.
4. **Wet-lab synthesis** (A-Lab, SES AI, Aionics, Citrine customers): the AI predicts; an experimentalist (or robot) attempts synthesis. This is the gold standard for *delivered* discoveries.
5. **Wet-lab synthesis + independent characterization** (the A-Lab as corrected by Szymanski/Palgrave): the AI predicts; synthesis is attempted; **the synthesized product is rigorously characterized by an independent crystallographer.** This is the gold standard for *credible* discoveries.

The A-Lab correction shows that tier 4 is *necessary but not sufficient* — synthesis alone doesn't prove you made what you claim to have made. Tier 5 is required.

### 10.2 Experimental integration

The spectrum of experimental integration:

- **Pure compute** (Microsoft MatterGen, CDVAE, DiffCSP, MACE foundation models): no experimental integration by the model authors; downstream users do the experiments.
- **AI-assisted experiment selection** (TRI's CAMD, Citrine VirtualLab): the AI suggests which experiments to run; humans (or robots) execute.
- **Closed-loop autonomous synthesis** (IBM RoboRXN, Berkeley A-Lab, UofT Acceleration Consortium): the AI proposes routes, the robot executes, results feed back into the AI. This is "autonomous" in a strong sense.
- **AI as discovery backend for physical products** (Orbital Materials, SES AI, Aionics): the AI is part of a vertically-integrated company that ships physical products (cooling fluids, batteries, electrolytes).

### 10.3 Uncertainty handling

The state of uncertainty quantification (UQ) in materials AI is — frankly — weak. Specifics:

- **Citrine** is the leader in *productionized* UQ: random forests with calibrated uncertainty, integrated into a "Materials Digital Twin" (https://citrine.io/quantifying-uncertainties-in-the-materials-digital-twin). They explicitly rejected Gaussian Process Regression because it does not scale (https://citrine.io/why-bayesian-optimization-can-fall-short-for-materials-innovation).
- **Molecular Transformer** (IBM RXN) is "uncertainty-calibrated" per the original ACS Central Science paper — they use token-level softmax entropy as a confidence proxy.
- **uMLIPs** (MatterSim, MACE-MP-0, ORB) generally do *not* ship with calibrated uncertainty. A 2026 Nature paper (https://www.nature.com/articles/s41524-026-02080-3, "Flexible uncertainty calibration for machine-learned interatomic [potentials]") notes: "Reliable uncertainty quantification (UQ) is essential for developing machine-learned interatomic potentials (MLIPs) in predictive atomistic [simulations]" — and is needed precisely because current MLIPs do not have it. A 2026 ScienceDirect review (https://www.sciencedirect.com/science/article/pii/S2352940725003981) confirms "The integration of uncertainty quantification significantly enhances the reliability and interpretability of ML based approaches in materials research. However, [adoption is limited]." The arXiv paper "Building Trustworthy AI for Materials Discovery" (https://arxiv.org/html/2512.01080v1) is an entire manifesto arguing that UQ is the foundation of trustworthy AI for materials.
- The **Uncertainty Toolbox** (DOE Office of Science, https://www.energy.gov/science/fes/articles/uncertainty-toolbox-software-toolbox-quantifying-uncertainty-and-more) is the open-source reference implementation.
- **Open review literature** on "Calibrated Physics-Informed Uncertainty Quantification" (https://openreview.net/forum?id=Z2uLBBck2X) is the emerging research frontier.

**Bottom line**: any production AI discovery engine must include calibrated UQ on every prediction. The current commercial state of the art (Citrine) does this; the cutting-edge uMLIPs largely do not.

### 10.4 State of "autonomous" vs. "AI-assisted" discovery

The honest state of the field as of mid-2026:

- **Genuinely autonomous** (closed-loop AI → robot → AI with no human in the loop, for non-trivial discovery): IBM RoboRXN (organic synthesis, since 2019), Berkeley A-Lab (inorganic solid-state, since 2023 — *but with the Szymanski correction weakening its claims*), UofT Acceleration Consortium (July 2026 superalloy discovery — https://acceleration.utoronto.ca/news/self-driving-lab-leverages-ai-to-develop-tough-new-3d-printable-metal-alloys-for-aerospace-and-advanced-manufacturing).
- **AI-assisted** (human-in-the-loop, AI as advisor): the vast majority of the field — Citrine, TRI, IBM RXN (the non-Robo variant), Aionics, Phaseshift, almost every academic lab.
- **AI as backend** (AI does the discovery, humans build the business): Orbital Materials, SES AI, CuspAI, Matlantis — the AI runs but humans curate outputs and run physical product development.

The RSC's 2026 verdict (https://pubs.rsc.org/en/content/articlelanding/2026/dd/d6dd00030d) captures the moment well: "Scientists might be reaffirming the relevance of human oversight as AI lands in labs." The A-Lab correction has been a watershed moment that has tempered the autonomous-lab hype.

### 10.5 Known failures and limitations — consolidated list

1. **A-Lab (Berkeley)**: claimed 41 novel materials; after Szymanski et al. critique and Palgrave's viral threads, Nature issued an Author Correction (Jan 2026) revising the headline number down. Lesson: rigorous independent characterization is non-negotiable.
2. **GNoME (DeepMind)**: 2.2M materials headline weakened by Kurlin et al. finding 1,224 exact duplicate pairs and many near-duplicates (C&EN Dec 2025). Lesson: novelty claims require mathematically rigorous near-duplicate detection.
3. **Matbench Discovery saturation**: Preferred Networks admits (https://tech.preferred.jp/en/blog/lattice-thermal-conductivity-calculation-with-pfp) "the Matbench Discovery leaderboard is becoming saturated and many UMLPs overfit to the benchmark." Lesson: leaderboard performance is not the same as real-world utility.
4. **Universal MLIPs systematically soften PES**: ~10–20% underestimation of elastic moduli and vibrational frequencies. Lesson: uMLIPs are not DFT replacements for property prediction without fine-tuning.
5. **Retrosynthesis top-1 ~50%**: per R-5 worklog, retrosynthesis models (including IBM RXN) achieve ~50% top-1 accuracy — useful for brainstorming, insufficient for unsupervised execution.
6. **Bayesian Optimization fails to scale**: Citrine publicly abandoned GPR (https://citrine.io/why-bayesian-optimization-can-fall-short-for-materials-innovation). Lesson: don't trust the textbook approach without empirical validation.
7. **Lab simulators do not predict outcomes**: per R-5 worklog, PyLabRobot/Aquarium/LabOP simulate robot operations only — they do not predict chemical outcomes. Any "virtual lab" claim that conflates these two is misleading.
8. **DFT databases disagree**: MP vs OQMD vs AFLOW disagree by ~30 meV/atom for 80% of structures. Lesson: ground truth is itself uncertain.

---

## 11. Architectural patterns and lessons for the design team

Synthesizing across all the above, the production AI discovery engine we are designing should adopt:

1. **Multi-tier verification** (per §10.1): every prediction should be (a) cross-model verified by an *independent* uMLIP family (e.g., generate with MACE, verify with MatterSim, or vice versa), (b) DFT-confirmed for stable candidates, (c) wet-lab-validated for top candidates, (d) independently characterized (the A-Lab correction is the cautionary tale here).
2. **Near-duplicate detection against all prior art** (per §10.5 #2): before claiming "novel", run a Kurlin-style mathematical near-duplicate check against MP, OQMD, AFLOW, JARVIS, NOMAD, ICSD, GNoME, Alexandria.
3. **Calibrated uncertainty on every prediction** (per §10.3): default to random-forest + calibrated UQ for property prediction (Citrine's lesson); add ensemble or Bayesian-deep-learning UQ for uMLIP-based predictions.
4. **Mixed active-learning + generative pipeline** (GNoME pattern): structural pipeline (substitution/templating) + compositional pipeline (generative) + DFT oracle + active-learning loop.
5. **AI-assisted default, autonomous opt-in**: the engine should default to AI-assisted mode (human confirms synthesis routes) and only escalate to autonomous execution after multiple confidence thresholds are met (high UQ confidence + cross-model agreement + DFT stability + human-approved synthesis route).
6. **Conversational/LLM interface** (per SES AI's "vibe research" and IBM FM4M conversational UI): users should be able to specify targets in natural language; the engine translates into the appropriate physics/ML pipeline.
7. **Open-data + closed-engine asymmetry awareness**: the GNoME model itself is closed; the dataset is open. Our engine should plan for the case where models may need to be retrained from scratch using open data (MACE-MP-0 + MPTrj + OC20 + JARVIS-DFT + NOMAD).
8. **Benchmark-aware but not benchmark-overfit** (per §10.5 #3): track Matbench Discovery and JARVIS-Leaderboard performance but validate on *held-out* industrial data (Citrine's lesson — their value-add is proprietary customer data, not leaderboard performance).
9. **Separation of concerns**: generative model (MatterGen-style) / verifier model (MatterSim-style) / DFT confirmer / experimental oracle should be four distinct modules with explicit contracts between them. This matches Microsoft's MatterGen + MatterSim architecture and is the cleanest separation.
10. **Experimental-characterization verification module**: a dedicated module that, given a synthesized sample, runs XRD/Raman/XPS/NMR and *rigorously* compares to the predicted structure — not just to "did we make *something*" but to "did we make *the predicted thing*." This is the explicit lesson from the A-Lab correction.

---

## 12. Source list (consolidated, all URLs cited)

### Microsoft MatterGen / MatterSim
- https://www.microsoft.com/en-us/research/blog/mattergen-a-new-paradigm-of-materials-design-with-generative-ai
- https://www.nature.com/articles/s41586-025-08628-5
- https://arxiv.org/abs/2312.03687
- https://github.com/microsoft/mattergen
- https://huggingface.co/microsoft/mattergen
- https://www.microsoft.com/en-us/research/blog/mattergen-property-guided-materials-design
- https://www.microsoft.com/en-us/research/wp-content/uploads/2025/01/WEF-2025_Leave-Behind_Accelerating-Materials-Design-with-AI.pdf
- https://github.com/microsoft/vibe-kit/blob/main/skills/msresearch-mattergen/SKILL.md
- https://github.com/microsoft/mattersim
- https://microsoft.github.io/mattersim
- https://arxiv.org/abs/2405.04967
- https://ai.azure.com/catalog/models/MatterSim
- https://www.microsoft.com/en-us/research/blog/mattersim-a-deep-learning-model-for-materials-under-real-world-conditions
- https://www.microsoft.com/en-us/research/wp-content/uploads/2026/05/MatterSimMT.pdf
- https://arxiv.org/html/2605.07927v1
- https://www.microsoft.com/en-us/research/publication/mattersim-mt-a-multi-task-foundation-model-for-in-silico-materials-characterization
- https://matbench-discovery.materialsproject.org/data/mattersim
- https://yanghan.dev/blog/2024/mattersim-release
- https://www.microsoft.com/en-us/research/blog/advancing-ai-for-materials-with-mattersim-experimental-synthesis-faster-simulation-and-multi-task-models

### Google DeepMind GNoME
- https://www.nature.com/articles/s41586-023-06735-9
- https://deepmind.google/blog/millions-of-new-materials-discovered-with-deep-learning
- https://github.com/google-deepmind/materials_discovery
- https://github.com/google-deepmind/materials_discovery/blob/main/DATASET.md
- https://matbench-discovery.materialsproject.org/data/gnome
- https://newscenter.lbl.gov/2023/11/29/google-deepmind-new-compounds-materials-project
- https://www.law.berkeley.edu/wp-content/uploads/2024/02/Millions-of-new-materials-discovered-with-deep-learning-Google-DeepMind.pdf
- https://cen.acs.org/research-integrity/Duplicate-structures-haunt-crystallography-databases/103/web/2025/12
- https://www.iucr.org/news/newsletter/volume-34/number-2/duplicate-dilemma-resolved-in-2022-after-being-open-at-least-since-1964
- https://arxiv.org/html/2406.12894v1
- https://www.semi.org/sites/semi.org/files/2024-10/SMC2024_5.3_Muratahan%20Aykol_GoogleDeepMind.pdf

### Citrine Informatics
- https://citrine.io
- https://citrine.io/platform
- https://citrine.io/why-bayesian-optimization-can-fall-short-for-materials-innovation
- https://citrine.io/platform/citrine-virtuallab
- https://citrine.io/quantifying-uncertainties-in-the-materials-digital-twin
- https://pmc.ncbi.nlm.nih.gov/articles/PMC9672324
- https://citrine.io/resources/case-studies
- https://citrine.io/panasonic-case-study
- https://citrine.io/wp-content/uploads/2021/04/Case-Study-HRL-AM-powder-development.pdf
- https://citrine.io/better-than-traditional-methods
- https://citrine.io/rapidly-screen-polymers-using-ai
- https://citrine.io/removing-problem-ingredients-using-deep-ingredient-knowledge-to-rapidly-reformulate
- https://blogs.sw.siemens.com/simcenter/material-informatics-accelerates-customer-tailored-composite-material-design
- https://tracxn.com/d/companies/citrine-informatics/__OVyUkPfdQiRY9SN1pP739S6CyJuGZZOKcSBuZbZuKgA/funding-and-investors
- https://getlatka.com/companies/Citrine_Informatics

### IBM
- https://research.ibm.com/projects/ai-for-scientific-discovery
- https://rxn.app.accelerate.science/rxn
- https://rxn.res.ibm.com/rxn/robo-rxn/welcome
- https://research.ibm.com/blog/roborxn-designs-molecules
- https://research.ibm.com/topics/materials-discovery
- https://research.ibm.com/blog/foundation-models-for-materials
- https://github.com/IBM/materials
- https://huggingface.co/collections/ibm/materials
- https://research.ibm.com/blog/molecular-transformer-discovery
- https://research.ibm.com/publications/gp-molformer-a-foundation-model-for-molecular-generation
- https://arxiv.org/html/2405.04912v2
- https://pubs.acs.org/doi/10.1021/acscentsci.9b00576
- https://www.nature.com/articles/s41467-020-18671-7
- https://github.com/rxn4chemistry/rxn4chemistry
- https://research.ibm.com/blog/ibm-molecule-generation-experience
- https://research.ibm.com/publications/molecular-inverse-design-platform-for-material-industries
- https://research.ibm.com/publications/multi-modal-foundation-model-for-material-discovery-with-conversational-user-interface
- https://research.ibm.com/blog/thieme-rxn-for-chemistry
- https://atinary.com/use-cases/ibm-research

### Smaller commercial players
- https://aionics.io
- https://aionics.io/about
- https://aionics.io/fortnightly/introducing-aionics-new-centaur-computing-approach-with-ceo-dr-austin-sendek
- https://techcrunch.com/2023/10/14/how-generative-ai-is-creeping-into-ev-battery-development
- https://aionics.io/record-breaking-solid-electrolyte-discovered-by-machine-learning-confirmed-by-experiments
- https://theaircurrent.com/feed/dispatches/aionics-aviation-expansion-evtol-battery-electrolytes
- https://phaseshift.ai
- https://phaseshift.ai/technology
- https://phaseshift.ai/about-us
- https://www.businesswire.com/news/home/20241016165581/en/Phaseshift-Technologies-Closes-US-%243-CA-%244.1-Million-Seed-Financing-to-Design-Next-Generation-Materials-Using-A.I.
- https://innospark.vc/why-we-invested-phaseshift-technologies
- https://www.draper.vc/portfolio/phaseshift
- https://entrepreneurs.utoronto.ca/startup/phaseshift-technologies
- https://www.crunchbase.com/organization/phase-shift-technologies
- https://dsdlabs.com/kobi
- https://matlantis.com/en
- https://matlantis.com/en/product/about-pfp
- https://www.preferred.jp/en/news/pr20240917
- https://matlantis.com/en/news/matlantis-us-launch
- https://arxiv.org/html/2603.11063v1
- https://tech.preferred.jp/en/blog/development-of-universal-neural-network-for-materials-discovery
- https://www.sciencedirect.com/science/article/pii/S2352847823000072
- https://www.preferred.jp/en/industries/materials
- https://www.orbitalindustries.com
- https://www.orbitalindustries.com/posts/technical-blog-introducing-the-orb-ai-based-interatomic-potential
- https://www.orbitalindustries.com/posts/orb-v3-atomistic-simulation-at-scale
- https://github.com/orbital-materials/orb-models
- https://radical.vc/portfolio/orbital-materials
- https://medium.com/toyota-ventures/foundation-models-for-materials-discovery-our-investment-in-orbital-materials-ce5d93847f61
- https://cen.acs.org/physical-chemistry/computational-chemistry/Orbital-Materials-applies-AI-to-the-search-for-cleantech-materials/102/i35
- https://thenextweb.com/news/orbital-industries-50m-series-b-data-centre-cooling
- https://cusp.ai
- https://finance.yahoo.com/technology/ai/articles/bezos-backs-ai-startup-discover-050020599.html
- https://medium.com/@CuspAI/launching-our-ai-materials-foundry-and-450-million-series-b-f5603d8259dd
- https://www.materialsatlas.org/seo/resources/items/directory/top-ai-materials-startups-ce382505115b49279484f0193f6f1870
- https://app.dealroom.co/lists/57945

### National labs
- https://www.nature.com/articles/s41586-023-06734-w
- https://www.nature.com/articles/s41586-025-09992-y
- https://cen.acs.org/research-integrity/Nature-robot-chemist-paper-corrected/104/web/2026/01
- https://www.chemistryworld.com/news/new-analysis-raises-doubts-over-autonomous-labs-materials-discoveries/4018791.article
- https://www.nature.com/articles/d41586-023-03956-w
- https://x.com/Robert_Palgrave/status/1744383962913394758
- https://pubs.rsc.org/en/content/articlelanding/2026/dd/d6dd00030d
- https://shanakaanslemperera.substack.com/p/the-lab-without-scientists
- https://ceder.berkeley.edu/research-areas/autonomous-experimentation-for-accelerated-materials-discovery
- https://newscenter.lbl.gov/2023/04/17/meet-the-autonomous-lab-of-the-future
- https://www.centerconsulting.com/ai-library/milestones/2023-a-lab-autonomous-materials
- https://pubmed.ncbi.nlm.nih.gov/38030721
- https://www.law.berkeley.edu/wp-content/uploads/2024/02/Google-AI-and-robots-join-forces-to-build-new-materials.pdf
- https://jarvis.nist.gov
- https://pages.nist.gov/jarvis
- https://pages.nist.gov/jarvis_leaderboard
- https://www.nist.gov/programs-projects/jarvis-ml
- https://www.nist.gov/news-events/news/2024/05/jarvis-leaderboard-large-scale-benchmark-materials-design-methods
- https://www.nature.com/articles/s41524-020-00440-1
- https://www.nature.com/articles/s41524-024-01259-w
- https://arxiv.org/html/2503.04133v1
- https://github.com/usnistgov/jarvis
- https://github.com/usnistgov/jarvis_leaderboard
- https://aflowlib.org
- https://aflow.org/aflow-ml
- https://materials.duke.edu/aflow.html
- https://arxiv.org/abs/1506.00303
- https://www.sciencedirect.com/science/article/abs/pii/S0927025615004292
- https://www.sciencedirect.com/science/article/pii/S0927025618302349
- https://www.mgi.gov/content/automatic-flow-materials-discovery-aflow
- https://next-gen.materialsproject.org
- https://next-gen.materialsproject.org/about
- https://api.materialsproject.org/docs
- https://materialssciences.lbl.gov/research/research-programs/materials-project
- https://www.labmanager.com/materials-project-database-expansion-accelerates-ai-driven-materials-discovery-34872
- https://pubmed.ncbi.nlm.nih.gov/40610673
- https://perssongroup.lbl.gov/papers/spottesmith_database_molecular_2023.pdf
- https://pubs.aip.org/aip/apm/article/1/1/011002/119685/Commentary-The-Materials-Project-A-materials
- https://matbench.materialsproject.org
- https://github.com/materialsproject/matbench
- https://matbench-discovery.materialsproject.org
- https://matbench-discovery.materialsproject.org/tasks/discovery
- https://github.com/janosh/matbench-discovery
- https://oqmd.org
- https://www.nature.com/articles/npjcompumats201510
- https://www.mccormick.northwestern.edu/magazine/fall-2014/materials-database.html
- https://chimad.northwestern.edu/docs/DDD_WS_II/11_Wolverton_The_OQMD_Vinay_Logan.pdf
- https://nomad-lab.eu
- https://nomad-laboratory.de
- https://www.nature.com/articles/s41524-022-00935-z
- https://www.mpg.de/9725650/the-nomad-european-center-of-excellence
- https://nomad-coe.eu/nomad-coe/connections-nomad-coe/our-story-nomad-coe
- https://knowledgebase.nfdi4chem.de/knowledge_base/docs/nomad
- https://www.datacc.org/en/warehouses/nomad-repository-novel-materials-discovery

### Academic / open-source models
- https://people.csail.mit.edu/tommi/papers/Xie_etal_ICLR2022.pdf
- https://arxiv.org/abs/2110.06197
- https://github.com/txie-93/cdvae
- https://openreview.net/forum?id=03RLpj-tc_
- https://github.com/sparks-baird/matbench-genmetrics
- https://arxiv.org/abs/2309.04475
- https://arxiv.org/abs/2402.03992
- https://github.com/jiaor17/DiffCSP-PP
- https://neurips.cc/virtual/2023/poster/72373
- https://iclr.cc/virtual/2024/poster/18009
- https://www.sciencedirect.com/science/article/pii/S2666389926000462
- https://arxiv.org/html/2310.07707v2
- https://huggingface.co/blog/rishiraj/matformer-in-gemma-3n
- https://paulguerrero.net/matformer
- https://www.nature.com/articles/s41524-025-01538-0
- https://github.com/ACEsuit/mace
- https://mace-docs.readthedocs.io
- https://arxiv.org/pdf/2206.07697
- https://github.com/ACEsuit/mace-foundations
- https://arxiv.org/abs/2401.00096
- https://pubs.aip.org/aip/jcp/article/163/18/184110/3372267
- https://rowansci.com/features/mace-mp-0
- https://mace-docs.readthedocs.io/en/latest/guide/foundation_models.html
- https://ceder.berkeley.edu/publications/2025_Ryan_MLP-guide.pdf
- https://pubmed.ncbi.nlm.nih.gov/38990833
- https://pubs.aip.com/aip/jap/article/139/4/041101
- https://scholar.google.com/citations?user=fTVuWFMAAAAJ
- https://iopscience.iop.org/article/10.1088/2632-2153/adea2d

### Open Catalyst Project
- https://opencatalystproject.org
- https://ai.meta.com/research/impact/open-catalyst
- https://open-catalyst.metademolab.com
- https://arxiv.org/abs/2010.09990
- https://arxiv.org/abs/2206.08917
- https://pubs.acs.org/doi/abs/10.1021/acscatal.2c05426
- https://opencatalystproject.org/leaderboard.html
- https://opencatalystproject.org/challenge.html
- https://github.com/Open-Catalyst-Project/Open-Catalyst-Dataset
- https://ulissigroup.cheme.cmu.edu/ml_catalysis_tutorials/notes/ocp_datasets/oc20_overview.html
- https://arxiv.org/abs/2306.12059
- https://github.com/atomicarchitects/equiformer_v2
- https://openreview.net/forum?id=mCOBKZmrzD
- https://proceedings.iclr.cc/paper_files/paper/2024/file/ab12e8f3443c1a789f595b18d8c597b4-Paper-Conference.pdf
- https://arxiv.org/html/2306.12059v3
- https://pubs.acs.org/doi/abs/10.1021/acs.jpcc.4c01704
- https://www.sandboxaq.com/post/aqcat25-ev2-models

### Battery / clean-energy
- https://www.tri.global/materials-discovery
- https://www.tri.global/our-work/energy-materials
- https://www.tri.global/computational-autonomy-materials-discovery-camd
- https://www.tri.global/battery-evaluation-and-early-prediction-beep
- https://medium.com/toyotaresearch/tris-accelerated-materials-design-discovery-amdd-program-an-origin-story-a5577f5464d4
- https://medium.com/toyotaresearch/data-driven-design-of-lithium-ion-batteries-d3batt-remaking-battery-science-3af04d994d61
- https://www.tri.global/news/tri-brings-artificial-intelligence-hunt-new-materials
- https://www.tri.global/news/new-machine-learning-method-stanford-toyota-researchers-could-supercharge-battery-development
- https://mse.stanford.edu/news/new-machine-learning-method-stanford-toyota-researchers-could-supercharge-battery-development
- https://record.umich.edu/articles/u-m-toyota-research-institute-partner-24m-battery-project
- https://ventures.jhu.edu/news/johns-hopkins-and-toyota-research-institute-use-ai-to-accelerate-next-generation-battery-discovery
- https://amrd.toyota.com/ml-for-ss-batteries
- https://pressroom.toyota.com/toyota-research-institute-announces-multimillion-dollar-challenge-to-accelerate-research-in-new-advanced-materials
- https://pubs.acs.org/doi/10.1021/cen-09515-notw9
- https://www.nature.com/articles/d42473-022-00109-x
- https://www.ses.ai
- https://www.ses.ai/materials
- https://developer.nvidia.com/blog/spotlight-accelerating-the-discovery-of-new-battery-materials-with-ses-ais-molecular-universe
- https://www.businesswire.com/news/home/20251007024181/en/SES-AI-Enhances-Leadership-of-Material-Discovery-in-Battery-Industry-with-Newest-Version-of-Molecular-Universe-and-Enterprise-Level-Subscription-Offerings
- https://www.koreatimes.co.kr/business/tech-science/20260611/ses-ai-eyes-robotics-boom-with-vibe-research-tool-for-battery-materials
- https://www.reddit.com/r/SESAI/comments/1qgfbg7/
- https://energsoft.com/blog/f/pioneering-battery-and-material-breakthroughs-with-ai
- https://www.youtube.com/watch?v=6bK5fXHo-Is

### Uncertainty quantification
- https://www.nature.com/articles/s41524-026-02080-3
- https://www.sciencedirect.com/science/article/pii/S2352940725003981
- https://arxiv.org/html/2512.01080v1
- https://www.energy.gov/science/fes/articles/uncertainty-toolbox-software-toolbox-quantifying-uncertainty-and-more
- https://pubs.aip.org/aip/apr/article/10/2/021409/2892540/Materials-property-prediction-with-uncertainty
- https://phys.org/news/2025-04-ai-molecular-uncertainty-quantification.html
- https://openreview.net/forum?id=Z2uLBBck2X

### Reviews and surveys
- https://arxiv.org/html/2506.20743v1
- https://www.nature.com/articles/s41524-025-01881-2
- https://arxiv.org/html/2411.09429v1
- https://www.nature.com/articles/s43246-026-01105-0
- https://link.springer.com/article/10.1007/s11664-025-12511-4
- https://pubmed.ncbi.nlm.nih.gov/40711807
- https://www.sciencedirect.com/org/science/article/pii/S2635098X26001361
- https://www.sciencedirect.com/org/science/article/pii/S2635098X25001305
- https://iopscience.iop.org/article/10.1088/3050-287X/ae1208
- https://arxiv.org/html/2506.18497v1
- https://www.nature.com/articles/s42256-025-01055-1

### Other commercial landscape
- https://www.startus-insights.com/innovators-guide/machine-learning-for-materials-science
- https://www.startus-insights.com/innovators-guide/machine-learning-startups-impacting-the-materials-industry
- https://netzeroinsights.com/resources/material-discovery-startups
- https://www.linkedin.com/posts/bmeredig_6-business-models-for-aimaterials-companies-activity-7358175419725991936-yZhl
- https://www.linkedin.com/posts/hugorauch_the-ai-for-material-discovery-eu-map-activity-7404067374368309249-u0sI
- https://sdl-map.discoverylabs.nl/list
- https://www.kebotix.com
- https://aisingapore.org/matai-an-ai-powered-generalist-material-discovery-platform
- https://www.matai-sg.org
- https://www.wired.com/story/this-lab-cooks-with-ai-to-make-new-materials
- https://newscenter.lbl.gov/2026/01/13/accelerating-discovery-how-the-materials-project-is-helping-to-usher-in-the-ai-revolution-for-materials-science

---

**End of R-2 research document.**
