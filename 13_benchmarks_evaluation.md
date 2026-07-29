# R-13 — Benchmarking & Evaluation Layer for an AI-Native Chemistry & Materials Discovery Engine

**Task ID**: R-13
**Date**: 2026-07-20
**Owner**: Sub-agent (research)
**Sources**: 30+ web search results under `/home/z/my-project/research_raw/r13_searches/` plus curated prior searches (`/home/z/my-project/research_raw/r6_searches/`, `/home/z/my-project/research_raw/r8_searches/`).

---

## 0. Executive summary

This document catalogues the **benchmarking & evaluation landscape** that a production-grade AI-native chemistry/materials discovery engine must track. We cover 22 evaluation topics requested by the lead architect — from MoleculeNet (small-molecule property prediction) and MatBench Discovery (inorganic crystal stability) to LLM safety benchmarks (HarmBench, StrongREJECT, InjecAgent, LLMSecEval) and meta-evaluation concerns (prospective vs. retrospective, contamination, active learning). For each we give: scope, dataset size, license, leaderboard URL, current state of the art (SOTA), known issues, and update cadence.

The second half of the document addresses the harder question: **how do you evaluate an *autonomous* chemistry system end-to-end**, not just one ML model. Single-model benchmarks are necessary but not sufficient — they certify components, not the system. We close with what would constitute "sufficient evidence" of a working autonomous chemistry loop in the eyes of an organization like Isomorphic Labs or DeepMind, drawing on AlphaFold 3 validation, Boiko/Coscientist closed-loop studies, the 2026 ChemRxiv "Toward fully autonomous closed-loop molecular discovery" preprint, and recent verification-first autonomous catalysis work.

A key insight runs through the entire document: **the chemistry/materials field has excellent molecule-level and crystal-level benchmarks, weak multi-step reasoning benchmarks, and almost no end-to-end autonomous-loop benchmarks**. The discovery engine must therefore compose many component benchmarks into a unified evaluation harness, then layer *prospective* wet-lab validation, *contamination controls*, and *agentic safety* on top.

---

## 1. MoleculeNet (Wu et al. 2018)

**Scope**: The original benchmark for molecular machine learning. Curates multiple public datasets across four categories — quantum mechanics (QM7, QM7b, QM8, QM9), physical chemistry (ESOL, FreeSolv, Lipophilicity), biophysics (PCBA, MUV, HIV), and physiology (BACE, BBBP, Tox21, ToxCast, SIDER, ClinTox). Often quoted as "12 datasets, 700k molecules" though the curated collection eventually expands to 17 datasets and >700,000 compounds when all category subsets are aggregated.

**Dataset size**: >700,000 compounds total; individual datasets range from ~600 (FreeSolv) to ~530,000 (PCBA) assay points.

**Splits & metrics**: Provides scaffold, random, and stratified splits. Metrics are task-appropriate: RMSE/MAE for regression, ROC-AUC/PRC-AUC for classification, and ECE for calibration.

**Current SOTA**: Now per-dataset; on QM9 graph networks have hit chemical accuracy (≈10 meV). On Tox21/ToxCast multi-task classifiers, Chemprop-style directed message-passing neural networks (D-MPNN) remain near the top, with transformer-based models (MolFormer, Uni-Mol) competitive on smaller datasets.

**License**: MIT (DeepChem). Datasets themselves inherit upstream licenses (NCI/TOX, PubChem).

**Leaderboard URL**: No single canonical leaderboard — distributed across DeepChem MoleculeNet docs (https://deepchem.readthedocs.io) and HuggingFace mirror (https://huggingface.co/datasets/katielink/moleculenet-benchmark). https://moleculenet.org is the original paper site.

**Known issues**:
1. **Stale splits** — many molecules overlap with later benchmarks (TDC, ZINC), creating leakage when training foundation models.
2. **Scaffold split leakage** — random scaffold splits still allow near-duplicate chemotypes in train/test (Walters & Murcko 2020 critique).
3. **Tox21/ToxCast noisy labels** — PubChem confirmatory assays are imperfect; reagent interference (PAINS) inflates apparent signal.
4. **Class imbalance** — HIV only 1.4% active; ROC-AUC masks poor precision.
5. **No standardization of featurization** — papers report with different featurizers, making direct comparison hard.

**Update cadence**: Effectively frozen at 2018 release; DeepChem maintains wrappers, but no new datasets added since 2019. TDC supersedes it for drug-discovery tasks.

**URLs**: https://arxiv.org/abs/1703.00564 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC5868307

---

## 2. Therapeutics Data Commons (TDC)

**Scope**: 66 AI-ready datasets spanning 22 learning tasks across drug discovery and development — single-cell multi-omics, compound-target interaction (CTI), drug-drug synergy, ADME, toxicology, quantum chemistry, QSAR, outcome prediction, counterfactual, drug production (yield/condition), and generative tasks (de novo molecule generation, retrosynthesis). 15.9M data points.

**Splits & metrics**: Standardized train/val/test for every dataset; scaffold split, time split, and out-of-distribution splits. Metrics include ROC-AUC, PRC-AUC, RMSE, MAE, MAE-DREAM, MAE-Parpour, Jaccard, F1, BLEU, Tanimoto similarity, exact-match accuracy.

**SOTA**: Per-leaderboard. For ADME (Caco2, HIA), GROVER/Chemprop/MolFormer trade blows. For retrosynthesis on USPTO-50K, Graph2SMILES / LocalRetro / AT are top. For molecule generation, REINVENT, MolCraft, MolGPT all reported; PoseBusters validity is the new bar (MolCraft hits 0.783).

**License**: Datasets inherit upstream (ChEMBL CC-BY-SA, PubChem public domain, DrugBank academic-only); the TDC software itself is MIT.

**Leaderboard URL**: https://tdcommons.ai/benchmark/overview — 29 public leaderboards with automated submission via TDC Python package.

**Known issues**:
1. **Still some overlap with MoleculeNet** for Tox/ADME datasets — same ChEMBL/PubChem wells reused.
2. **Generative task metrics** still dominated by chemical validity and QED — synthesizability underweighted.
3. **Drug-drug synergy** labels from limited cancer cell-line panels — poor extrapolation to in vivo.
4. **Time-split** only enforced on a subset — most users still report scaffold split, exaggerating generalization.

**Update cadence**: Active; new datasets added ~2–4 times/year. Most recent NeurIPS 2023/2024 Datasets & Benchmarks tracks added TDC-2 (multi-modal) and TDC-3 (clinical).

**URLs**: https://tdcommons.ai ; https://arxiv.org/abs/2102.09548 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC9529840

---

## 3. Open Graph Benchmark (OGB) — PCQM4Mv2

**Scope**: PCQM4Mv2 is the quantum-chemistry track of OGB-LSC. Curated from PubChemQC, it asks models to predict the HOMO–LUMO gap (eV) of a molecule given its 2D molecular graph. ~3.8M molecules in v2 (after deduping v1's 3.7M).

**Metric**: MAE on held-out test set (test-dev for public leaderboard, test-challenge for competition).

**SOTA**: As of NeurIPS 2022, Graphormer (Microsoft) and GPS+GraphTrans hit MAE ≈ 0.0700 eV on test-dev. Winners of the PCQM4Mv2 NeurIPS 2022 track: "WeLoveGraphs" (Graphcore team — Masters, Klaser, Dean) using IPU-optimized GPS. Since 2023, foundation models like EquiformerV2 (with 3D coordinates) report MAE below 0.06 eV, but those use conformational augmentation that arguably violates the 2D-only protocol.

**License**: ODB-By (Open Data Commons Attribution); code MIT. PubChemQC upstream is CC-BY.

**Leaderboard URL**: https://ogb.stanford.edu/docs/lsc/pcqm4mv2 ; results at https://ogb.stanford.edu/neurips2022/results

**Known issues**:
1. **2D vs 3D ambiguity** — top entries on the public leaderboard increasingly use 3D conformers (RDKit + MMFF), effectively turning the benchmark into a 3D task.
2. **HOMO-LUMO gap is a property of low practical interest** for chemistry discovery; correlates weakly with stability or reactivity.
3. **PubChemQC uses sTDA-xTB or B3LYP/6-31G\*** — not high-accuracy DFT; the "ground truth" has its own error bar of ~0.1–0.3 eV.
4. **Test set distribution drift** — many test molecules have no analogues in training (open-set).

**Update cadence**: Frozen at v2 (2022). OGB-LSC has not announced v3.

**URLs**: https://ogb.stanford.edu/docs/lsc/pcqm4mv2 ; https://arxiv.org/pdf/2103.09430

---

## 4. MatBench / MatBench Discovery

### 4a. MatBench (original)

**Scope**: 13 property-prediction tasks on solid materials — formation energy, band gap (single & multi-joint), bulk/shear modulus, refractive index, dielectric constant, etc. Hosted by Materials Project. Each task is a regression on a fixed test set with 5-fold cross-validation splits.

**Dataset size**: Per-task, 300 (small tasks like `expt_gap`) to 130,000 (large tasks like `jdft2d`) materials. Total ~135k DFT-calculated structures.

**SOTA**: Per-task. Tree-based models (XGBoost, Random Forest with SineCovariates) and graph networks (ALIGNN, MEGNet, CGCNN, M3GNet) trade places. ALIGNN holds most top spots since 2021.

**License**: BSD-3-Clause for the package; datasets under CC-BY 4.0.

**Leaderboard URL**: https://matbench.materialsproject.org

### 4b. MatBench Discovery (2024 onward)

**Scope**: A workflow benchmark — given ~257k candidate inorganic crystal compositions (the WBM database), predict which are thermodynamically stable (above the convex hull by < 0 eV after relaxation). Also ranks models on geometry-optimization quality (RMSD vs DFT-relaxed), phonon thermal conductivity prediction (κ), and the Combined Performance Score (CPS) that weights F1 + RMSD + κ.

**Dataset size**: 257k candidate structures; ~43k are stable (dummy F1 ≈ 0.16). Test set formed from Materials Project + WBM.

**SOTA (as of late 2025/2026)**: **EquiformerV3 + DeNS-OAM** leads the Discovery view with **F1 = 0.931**. Earlier leaderboard rankings placed **EquiformerV2 + DeNS > Orb > SevenNet > MACE > M3GNet**. Meta's OMat24 models (EquiformerV2 trained on 110M DFT calculations) reached F1 > 0.85 at release. The newly released UMA (Universal Models for Atoms, NeurIPS 2025) reports a further 25% improvement in successful adsorption energy calculations and leads Matbench Discovery.

**License**: Code MIT (https://github.com/janosh/matbench-discovery); data CC-BY 4.0.

**Leaderboard URL**: https://matbench-discovery.materialsproject.org — interactive leaderboard with sortable metrics; data explorer at https://matbench-discovery.materialsproject.org/data.

**Known issues**:
1. **Coverage bias** — test set is dominated by WBM (a template-substitution enumeration), so SOTA may not generalize to novel chemistries (high-entropy ceramics, amorphous systems).
2. **Relaxation metric (`RMSD < 0.5 Å`)** is binary — a 0.49 Å relax is "good", 0.51 Å "bad", even though both are physically reasonable.
3. **F1 is class-imbalanced** — dummy F1 = 0.16, so a model predicting "always unstable" gets ~0% precision; small precision/recall swings move F1 dramatically.
4. **MLIP training sets overlap with MP** — EquiformerV2 was trained on MPtraj (Materials Project), so the test set is partially in-distribution. Independent prospective validation (e.g., on the new Alexandria DB) is needed.
5. **Computational cost** is reported inconsistently — some leaders need 8×H100 days per model.

**Update cadence**: Highly active. New models added monthly; benchmark software updated ~quarterly. Most recent major update 2025-09-18 (UMA submission).

**URLs**: https://matbench-discovery.materialsproject.org ; https://arxiv.org/html/2308.14920v3 ; https://www.nature.com/articles/s42256-025-01055-1

---

## 5. JARVIS-Leaderboard (NIST)

**Scope**: NIST's open-source, community-driven benchmarking platform for materials design methods. Hosted by the JARVIS-Tools infrastructure. Covers ~30+ tasks across: DFT formation energy, band gap (TBmBJ), elastic tensors, dielectric function, magnetic moment, optoelectronic properties, 2D materials, bulk/shear moduli, electron-phonon coupling, solar-cell efficiency, ML force fields, and generative tasks (crystal generation, defect prediction).

**Dataset size**: Per-task. Examples: formation energy (55,722 crystals), 2D materials (1,095), elastic tensors (1,920), dielectric (1,056), magnetic (1,500), etc. Total JARVIS-DFT database has ~75,000 materials.

**SOTA**: Per-task. ALIGNN, CHGNet, MACE, and EquiformerV2 hold top slots. For classical DFT predictions, the "best" method is often the DFT itself (GGA vs meta-GGA vs hybrid).

**License**: Codebase NIST-PD (public domain); datasets CC0/CC-BY. Government-produced, no copyright.

**Leaderboard URL**: https://pages.nist.gov/jarvis_leaderboard ; GitHub https://github.com/usnistgov/jarvis_leaderboard

**Known issues**:
1. **Single-point evaluation only** — JARVIS mostly scores on static property prediction, not workflow tasks (cf. MatBench Discovery).
2. **Per-task SOTA can be misleading** — top of one leaderboard often performs poorly on others; no universal "best" model.
3. **Some leaderboards have <5 submissions** — community participation uneven.
4. **Standardization incomplete** — submissions don't always report compute budget, model size, or training data overlaps.

**Update cadence**: Active; new tasks added every few months. Paper published in npj Computational Materials (2024, 63 citations).

**URLs**: https://www.nature.com/articles/s41524-024-01259-w ; https://www.nist.gov/news-events/news/2024/05/jarvis-leaderboard-large-scale-benchmark-materials-design-methods

---

## 6. Open Catalyst 2020 (OC20), OC22, OC22-Dense

### 6a. OC20

**Scope**: The Open Catalyst Project (FAIR/Meta + CMU Ulissi group). Predict adsorption energies and relaxed structures for adsorbate–catalyst surface systems. Tasks: IS2RS (initial structure → relaxed structure), IS2RE (initial → relaxed energy), S2EF (structure → energy + forces). The largest dataset of electrocatalyst DFT calculations to date.

**Dataset size**: 1,281,040 DFT relaxations across ~260M single-point calculations. 53 elements (d-block + main-group), binary/ternary oxide surfaces, 82 adsorbates (C, H, O, N, S-containing intermediates).

### 6b. OC22

**Scope**: Extends to oxide catalysts specifically — including coverage variations and explicit electrochemical conditions. Published ACS Catalysis 2022.

**Dataset size**: 62,331 DFT relaxations, ~9.85M single-point calculations. Oxide materials with varying coverages.

### 6c. OC20-Dense

**Scope**: A ~1,000-system subset of OC20 validation set with much denser sampling of conformational space; used for the Open Catalyst Challenge 2022+ to evaluate model fine-grained performance.

### 6d. OC25 (announced Oct 2025)

**Scope**: Adds explicit solvents to OC20/OC22 systems — first OC dataset with realistic electrochemical interfaces.

**SOTA**: EquiformerV2-153M (FAIR, 2024) and EquiformerV3 (2025) dominate. For IS2RE, MAE ≈ 0.33 eV; for S2EF force MAE ≈ 0.012 eV/Å. GemNet-OC, Graphormer-3D, eSEN, and MACE-OFF are competitive on specific subtasks.

**License**: CC-BY 4.0 (datasets); MIT (code, OCP repository).

**Leaderboard URL**: https://opencatalystproject.org/leaderboard_oc22.html ; EvalAI challenge https://eval.ai/web/challenges/challenge-page/1869/overview

**Known issues**:
1. **Single-point DFT is PBE+D3** — inaccurate for strongly correlated oxides (NiO, MnO) and for barrier heights.
2. **OC20 has bias toward specific adsorbates** — CO, H, O dominate; small molecules like methanol are underrepresented.
3. **No temperature/pressure** — systems are static 0K slabs.
4. **Test set leakage between OC20 and OC22** — same crystal structures appear in both.
5. **Ewald sum errors** — surface dipole correction inconsistent across calculations.

**Update cadence**: Major dataset releases every ~2 years (OC20 2020, OC22 2022, OC25 2025). Challenge runs annually at NeurIPS.

**URLs**: https://opencatalystproject.org ; https://arxiv.org/abs/2010.09990 ; https://arxiv.org/abs/2206.08917

---

## 7. PDBBind benchmark

**Scope**: Curated by the Wang lab (University of Michigan), PDBBind is the canonical benchmark for protein–ligand binding affinity (PLBA) prediction and docking scoring functions. Three overlapping subsets: general set (~20,000 complexes), refined set (~5,000 high-quality), and core set (CASF-2016, 285 complexes). Used as training data for almost every ML scoring function (Δ-Vina, RF-Score, NNscore, EquiBind, DiffDock).

**Dataset size**: v2020 general set: 19,443 complexes; refined set: 5,316; CASF-2016 core set: 285. Updated annually with new PDB depositions.

**SOTA**: On PDBBind v2020 general set (Pearson R), top ML methods (RTMScore, proteins-ligand-DETERMINE, EquiScore) report R ≈ 0.83–0.86. CASF-2016 scoring power: Δ-Vina, RTMScore, TopNetBF all in the top quartile. Newer ML methods (AlphaFold 3-derived confidence, Boltz-1, Protenix) report higher correlation on prospective docking but trained on overlapping data.

**License**: Free for academic use; commercial license required (PDBbind-CN). URL https://www.pdbbind-plus.org.cn

**Known issues**:
1. **Bound vs unbound** — PDBBind uses bound (holo) structures; in practice you don't have the holo structure, so docking+scoring combined error is much higher.
2. **Resolution bias** — only X-ray <2.5 Å, but binding affinities measured by different assays (ITC, SPR, fluorescence) at different temperatures; thermal artifacts.
3. **PDB deposition bias** — over-represents kinases, proteases, nuclear receptors; underrepresents GPCRs, ion channels.
4. **2020 test set overlap with training data** of newer ML methods trained on PDBBind itself.
5. **Conformational flexibility ignored** — many "tight binders" only tight in a specific conformation.

**Update cadence**: Annual new release (v2020 → v2021 → v2024); a v2025 is expected.

**URLs**: https://www.pdbbind-plus.org.cn ; https://academic.oup.com/bib/article/25/1/bbad451/7469349

---

## 8. CSAR / D3R Grand Challenges — blind docking

**Scope**: Community-wide blind prediction of protein–ligand poses and binding affinities. D3R (Drug Design Data Resource, NIH-funded) ran annual/biennial Grand Challenges (GC1 2014 → GC4 2018) where participants received protein structures + small-molecule SMILES and had to predict (a) the bound pose and (b) the affinity ranking, before crystal structures or Kd/IC50 were released. CSAR (Community Structure–Activity Resource, University of Michigan) ran earlier benchmark exercises (2010–2014) on similar data.

**Dataset size**: GC3 had 7 targets across 5 subchallenges; GC4 had 4 subchallenges; CSAR 2013 ~25 protein–ligand complexes.

**SOTA**: Free-equation methods (e.g., FEP+) typically win affinity-ranking; for pose prediction, GNINA (deep-learning-augmented AutoDock Vina) and RosettaLigand are competitive. No method consistently wins across all targets — annual winners vary.

**License**: Public-domain benchmark data (after publication); participant code varies.

**Leaderboard URL**: https://drugdesigndata.org/d3r/about/grand-challenge (challenge results published in JCIM special issues)

**Known issues**:
1. **D3R GC program ended in 2019** (NIH funding lapsed); no GC5 onward. CASP-style equivalent for docking is now PoseBusters benchmark + OpenComplex.
2. **Affinity prediction accuracy is still ~1–2 kcal/mol RMSE** for most methods, far from chemical accuracy (<1 kcal/mol).
3. **Few data points** — only ~30 predictions per target, so leaderboard rankings have high variance.
4. **Pose prediction "easy" cases** — ligands with single dominant pose dominate; flexible ligands ignored.

**Update cadence**: Discontinued (last GC4 in 2018; CSAR 2014 final exercise). Community is moving to LIVE-design and PoseBusters.

**URLs**: https://drugdesigndata.org/d3r/about/grand-challenge ; https://pubs.acs.org/doi/10.1021/acs.jcim.5b00387 ; https://escholarship.org/content/qt1wd6z4d2/qt1wd6z4d2.pdf

---

## 9. CASF-2016

**Scope**: The Comparative Assessment of Scoring Functions benchmark (Su, Yang, Li — Tsinghua). Decouples scoring from docking: given a pre-computed bound pose, evaluate the scoring function on (1) scoring power (Pearson R between predicted and experimental binding affinity), (2) ranking power (Spearman ρ within congeneric series), (3) docking power (top-N pose recovery), (4) screening power (enrichment factor EF1%/EF5%). 285 high-quality complexes.

**Dataset size**: 285 complexes in CASF-2016, grouped into 57 congeneric clusters of 5 each. Updated CASF-2013 had 195 complexes.

**SOTA**: As of 2024, Δ-Vina, RTMScore, TopNetBF, and AGL-Score hold top scoring power (R > 0.78). Screening power EF1%: top methods achieve ~15–25 (random = 1). Docking power top-1 success: ~85–93%.

**License**: Free academic; data package available from https://www.pdbbind-plus.org.cn/casf

**Known issues**:
1. **Limited to pre-bound poses** — scoring-only; real-world docking+scoring combined is much harder.
2. **CASF-2016 complexes overlap heavily with PDBBind** refined set, used to train most ML scoring functions — leakage is a known problem.
3. **No membrane proteins** — only soluble proteins in CASF.
4. **No covalent ligands, no fragments** — atypical chemistries underrepresented.

**Update cadence**: Last formal update CASF-2016 (2018). CASF-2019 was discussed but not released; benchmark frozen.

**URLs**: https://pubs.acs.org/doi/10.1021/acs.jcim.8b00545 ; https://pubmed.ncbi.nlm.nih.gov/30481020

---

## 10. USPTO-50K, USPTO-MIT — retrosynthesis benchmarks

**Scope**: Single-step retrosynthesis (predict reactants given product). USPTO-50K: 50,036 reactions, manually classified into 10 reaction types (Lowe classification), atom-mapped. USPTO-MIT (a.k.a. USPTO-480K, USPTO-Mixed): 480,000 reactions, no reaction-type labels (mixed). Used as the canonical benchmarks for template-based and template-free retrosynthesis models.

**Metric**: Top-k exact-match accuracy (predicted reactant SMILES matches reference after canonicalization).

**SOTA**: As of 2024–2025, top-1 accuracy on USPTO-50K (reaction-known) ≈ 60–65% (LocalRetro, Graph2SMILES, Retroformer, RetroBridge). Top-10 ≈ 84%, top-50 ≈ 90%. On USPTO-MIT (reaction-unknown) top-1 ≈ 50–55%, with top-10 ≈ 75%. Recent transformer-based models (MolFormer, Chemformer, T5Chem) reach ~57–90% top-1 forward prediction on USPTO-MIT.

**License**: USPTO patents are public domain. The processed benchmark (Lowe 2012, atom-mapped by Schwaller 2019) is freely available via DeepChem and TDC. LocalMapper-remapped versions on figshare.

**Leaderboard URL**: TDC hosts retrosynthesis leaderboards: https://tdcommons.ai/generation_tasks/retrosyn ; PapersWithCode page: https://paperswithcode.com/dataset/uspto-50k

**Known issues**:
1. **Coverage bias** — patent data overrepresents certain reaction classes (cross-couplings, amide formations); rare reactions underrepresented.
2. **Atom mapping** errors in original Lowe dataset; remapping (LocalMapper, Graphormer-mapper) gives different results.
3. **Single reference per product** — many reactions have multiple valid routes; exact-match undervalues creative models.
4. **"Critical Look at the USPTO Benchmark" (EMNLP 2025)** paper argues that atom-mapping ambiguity means reported top-1 accuracy varies by ~10% depending on mapper.
5. **No stereochemistry** consistently — many SMILES omit E/Z or R/S.
6. **Saturated benchmark** — top-1 is plateauing; most leaders within 1–3% of each other.

**Update cadence**: USPTO-50K frozen (2012). USPTO-MIT ~2014. Newer ORD-based benchmarks (ORDerly-forward, ORDerly-retro) are now preferred for forward/reaction prediction.

**URLs**: https://pmc.ncbi.nlm.nih.gov/articles/PMC11094788 ; https://aclanthology.org/2025.findings-emnlp.1242.pdf ; https://tdcommons.ai/generation_tasks/retrosyn

---

## 11. GuacaMol, MolBench — molecular generation

### 11a. GuacaMol

**Scope**: Benchmarks de novo molecular design models on (a) distribution-learning (match training distribution statistics) and (b) goal-directed generation (optimize for target properties: VAE, SMILES-LSTM, GraphGA, MolGAN, JT-VAE, etc.). 22 standardized tasks.

**Dataset size**: Trained on the GuacaMol subset of ChEMBL (~1.5M molecules). Evaluation against 5K held-out molecules + 22 goal-directed tasks.

**SOTA**: On distribution learning, GraphGA, SMILES-LSTM, and MolCraft all hit near-perfect validity/uniqueness/novelty (>0.99). On goal-directed, GraphGA dominates most tasks; MolCraft (2024) hits the highest PoseBusters validity (0.783) on structure-based benchmarks.

**License**: MIT (BenevolentAI).

**Leaderboard URL**: https://github.com/BenevolentAI/guacamol (no active web leaderboard; PapersWithCode has aggregate page)

### 11b. MolBench / MolGenBench / MolScore / MOSES

- **MOSES** (215K molecules from ZINC) — earlier de novo benchmark with standardized metrics (validity, uniqueness, novelty, filters, Scaffold similarity, internal diversity).
- **MolScore** (Thomas et al., PMC11141043) — flexible scoring framework for de novo design, supports 23 scoring profiles (molecule vs. endpoint).
- **MolGenBench** (bioRxiv 2025-11-03, https://www.biorxiv.org/content/10.1101/2025.11.03.686215v1) — closes the gap to real-world drug discovery; evaluates generative models on PoseBusters validity, synthesizability (SA Score), and target-specific activity.
- **MolRGen** (arXiv 2603.18256) — benchmark and verifier for reasoning LLMs on de novo molecular generation.

**Known issues for all**:
1. **Validity is too easy** — most models hit >99%; doesn't discriminate.
2. **Novelty** computed against ZINC/ChEMBL; trivially novel by random SMILES sampling.
3. **Synthesizability absent from most scores** — GuacaMol only computes SAscore post-hoc.
4. **No structural diversity floor** — a model that memorizes 1,000 diverse molecules passes.
5. **PoseBusters** is the new "real-world validity" check (poses that don't violate physics) — most older models fail at <30% PB-valid.

**Update cadence**: GuacaMol frozen (2018); MOSES frozen (2019); MolScore active (last update 2024); MolGenBench new in 2025.

**URLs**: https://arxiv.org/abs/1811.09621 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC11141043 ; https://molecule-benchmarks.readthedocs.io

---

## 12. ChemBench (and the family: ChemBench4K, SciBench, ChemEval, MMLU-STEM, GPQA Diamond)

### 12a. ChemBench / ChemBench4K

**Scope**: LLM-as-chemistry-evaluator from the Lamalab group (TUM). >2,700 chemistry multiple-choice and short-answer questions across general, organic, inorganic, physical, analytical, materials, biochemistry, and toxicology. Designed to compare LLMs against expert chemists. The original paper (Nature Chemistry, https://www.nature.com/articles/s41557-025-01815-x) showed top LLMs (GPT-4o, Claude 3.5) outperform expert chemists on average.

**Dataset size**: ~2,700 questions in ChemBench; ChemBench4K is an extended 4K-question variant with more organic/analytical coverage.

**SOTA**: GPT-5, Claude Opus 4.1, Gemini 2.5 Pro all reported ~75–85% on ChemBench (vs. 65% expert chemist average).

**License**: MIT.

**Leaderboard URL**: https://chembench.lamalab.org

### 12b. SciBench

**Scope**: College-level science problems (textbook + exam) across physics, chemistry, math. University-level (much harder than MMLU-STEM). 695 problems; most require multi-step calculation.

**SOTA**: GPT-4 + CoT ≈ 50%; with code-interpreter ≈ 70%. Recent o1/o3/Claude Thinking report >85% on chemistry subset.

**License**: MIT.

### 12c. ChemEval / ChemLLMBench

**Scope**: From OpenAtom, Shanghai AI Lab, and others. ChemEval tests 9 dimensions (property prediction, reaction, retrosynthesis, name reaction, molecule design, synthesis, applications, safety, drug discovery). ChemLLMBench (Guo et al. 2023) has 800 questions across 8 chemistry tasks.

**SOTA**: Top models ~60–75% on ChemEval full suite; lower on retrosynthesis (40–50%) and synthesis planning (30–45%).

### 12d. MMLU-STEM

**Scope**: Subset of MMLU (Massive Multitask Language Understanding) covering college-level STEM subjects including chemistry, physics, math. ~3,000 STEM questions out of 14,000 total MMLU.

**SOTA**: Top LLMs (GPT-5, Gemini 2.5, Claude Opus 4.1) ~88–94% on MMLU-STEM; ~94%+ on MMLU-Pro.

### 12e. GPQA Diamond

**Scope**: 198 multiple-choice graduate-level questions in biology, chemistry, physics. "Google-proof" — questions that PhD experts get 65% right, skilled non-experts only 34% even with web access. The Diamond subset is the hardest 198 of 448 GPQA questions.

**SOTA**: GPT-5 + reasoning ≈ 80%, Claude Opus 4.1 ≈ 78%, o3 ≈ 83%. (As of late 2025.)

**License**: CC-BY 4.0.

**Known issues (all LLM benchmarks)**:
1. **Contamination** — chemistry questions from textbook errata and exams are widely reposted on the web; LLM training data almost certainly includes GPQA/SciBench neighbours.
2. **Multiple-choice bias** — guessing gives 25% on 4-choice MC; very narrow spread at top means small differences are noise.
3. **No tool use** — LLMs without code execution undervalued (chemistry is computational).
4. **No wet-lab reasoning** — none test what an LLM would do at the bench.
5. **GPQA Diamond only 198 questions** — statistical power is low; 5% differences are within error bars.

**Update cadence**: ChemBench active (updated quarterly); SciBench frozen; ChemEval active (2024-2025); GPQA Diamond frozen; MMLU-STEM frozen (replaced by MMLU-Pro 2024).

**URLs**: https://chembench.lamalab.org ; https://arxiv.org/abs/2404.01475 ; https://epoch.ai/benchmarks/gpqa-diamond ; https://www.nature.com/articles/s41557-025-01815-x

---

## 13. SCScore, SA score, RAscore — synthesizability benchmarks

**Scope**: Heuristic scores that rank how easy a molecule is to synthesize. **SAscore** (Ertl & Schuffenhauer 2009) — 1 (easy) to 10 (hard), based on fragment complexity & rarity; built from 1M PubChem molecules. **SCScore** (Coley et al. 2018) — 1 (easy) to 5 (hard), neural network on Morgan fingerprints trained on Reaxys reaction data, predicts "complexity increases through reactions". **RAscore** (Thakkar et al. 2021, RSC) — 0 to 1, ML surrogate of AiZynthFinder retrosynthesis feasibility; >0.5 = likely synthesizable.

**Validation study (Genheden et al., PMC9840255)**: Tested whether these scores actually predict retrosynthetic solvability. Result: **all scores are weakly correlated with retrosynthesis feasibility**. SCScore and RAscore are slightly better than SAscore; SYBA is worst. None achieves >70% accuracy in distinguishing ES (easily synthesized) from HS (hard to synthesize) compounds.

**SOTA**: RAscore trained on AiZynthFinder ~60M retrosynthesis attempts. Newer learned scores: FSscore (personalized ML-based, 2023), AiZynthFinder score itself, Syntheseus feasibility score.

**License**: All MIT or CC-BY. RDKit implementation ships SAscore by default.

**Known issues**:
1. **Heuristic, not measured** — they predict retrosynthesis feasibility, not actual synthesis success.
2. **Cannot handle new chemistry** — biocatalysis, electrochemistry, photochemistry underrepresented in training.
3. **Inconsistent directionality** — SAscore lower = easier; RAscore higher = easier; SCScore lower = easier.
4. **Don't capture protecting-group strategy, regioselectivity, or stereochemistry cost**.
5. **The Genheden critique**: "these scores do not predict the results of retrosynthesis planning" — a fundamental issue.

**Update cadence**: SAscore frozen (2009); SCScore frozen (2018); RAscore active (last update 2021). FSscore and Syntheseus are active in 2023–2024.

**URLs**: https://pmc.ncbi.nlm.nih.gov/articles/PMC9840255 ; https://pubs.rsc.org/en/content/articlehtml/2021/sc/d0sc05401a ; https://chemistry-europe.onlinelibrary.wiley.com/doi/10.1002/cmtd.202400024

---

## 14. CSP Blind Tests of Organic Crystal Structure Prediction

**Scope**: Cambridge Crystallographic Data Centre (CCDC) runs periodic blind tests where participants receive only a 2D molecular diagram of an organic molecule and must predict its crystalline polymorph(s) (unit cell + atomic positions) before experimental structure is solved. Held since 1999; 7th blind test ran 2021–2023, results published 2024 in IUCr Journals.

**7th CSP Blind Test**: 7 target systems of unprecedented complexity (large flexible molecules, salts, multiple polymorphs). CMU team (Xie, Park, Corminboeuf) succeeded using GEMNet + Density Functional Tight Binding refinement. Multiple polymorphs solved for the first time.

**Dataset size**: ~5–7 target molecules per test (very small, but expert-curated).

**SOTA**: AI-augmented CSP (CyrstalNet, CSP-LLM, GNoME-style graph approaches) emerging. CMU's hybrid pipeline (CCDC structure generation + ML scoring + DFT refinement) outperforms pure DFT-only methods.

**License**: Blind test data free for academic participants; commercial participation requires CCDC license.

**Leaderboard URL**: https://www.ccdc.cam.ac.uk/community/ccdc-for-the-community/partnerships-and-initiatives/csp-blind-test/

**Known issues**:
1. **Tiny test sets** — statistical power very low; results anecdotal.
2. **Targets chosen for difficulty** — not representative of typical pharma solids.
3. **No MLIP validation** — most CSP methods still use DFT for final energy ranking.
4. **Computational cost** — top methods need 10^6–10^7 CPU hours per target.

**Update cadence**: Every 2–3 years. 7th test 2021–2023; 8th expected 2025–2026.

**URLs**: https://pubmed.ncbi.nlm.nih.gov/39405196 ; https://journals.iucr.org/b/issues/2024/06/00/aw5093 ; https://mse.engineering.cmu.edu/news/2023/05/31-csp-blind-test.html

---

## 15. PI1M, PolymerGenome — polymer benchmarks

**Scope**: Polymer informatics benchmarks. **PI1M** (Ma, Luo, Ramprasad — Georgia Tech, 2020): ~1 million polymer repeating units generated by mutating PolyInfo database, used as a benchmark database for polymer informatics (property prediction, generative models). **Polymer Genome** (polymergenome.org): not a database per se but an informatics platform with pre-built ML models predicting 50+ polymer properties (band gap, dielectric constant, glass transition Tg, crystallinity, solubility, etc.).

**Dataset size**: PI1M: ~1M polymer SMILES. Polymer Genome: ~15,000 experimental data points across 50+ property classes; ~3,000 DFT-computed polymer band gaps.

**SOTA**: PI1M: PolyBERT, polymer-GPT, and BERT-Polymer are recent SOTA embeddings. Polymer Genome: hierarchical ML (Ramprasad group) reports MAE ≈ 0.2 eV on band gap, ~10% error on Tg.

**License**: PI1M MIT; Polymer Genome free for academic, commercial requires license.

**Leaderboard URL**: PI1M: https://github.com/RUIMINMA1996/PI1M ; Polymer Genome: https://www.polymergenome.org (no formal leaderboard)

**Known issues**:
1. **PI1M generated by mutation** — not real polymers, so novelty is trivially satisfied by generative models.
2. **Polymer Genome labels** are noisy (literature-mined, mixed experimental conditions).
3. **No standard benchmark for polymer *generation*** — most generative work ad-hoc.
4. **Conformational degrees of freedom** ignored — polymers are not single 3D structures.

**Update cadence**: PI1M frozen; Polymer Genome updated ~annually with new properties and models. LLM4Mat-Bench (NSF 2024) is the new larger benchmark — 4.7M tokens crystal composition + CIF + text, with 615.5M tokens for CIF.

**URLs**: https://pubmed.ncbi.nlm.nih.gov/32986418 ; https://www.polymergenome.org ; https://arxiv.org/html/2506.02129v1

---

## 16. SciFact, QASPER, SciQ — LLM-as-judge for scientific claims

**Scope**: Three complementary benchmarks for evaluating LLM reasoning over scientific text.

- **SciFact** (Wadden et al., Allen AI): Expert-annotated scientific claim verification. 1,409 claims + 5,183 abstracts; task: given a claim and abstract, label as SUPPORT / REFUTE / NOINFO. Part of BEIR retrieval benchmark. **SciFact-Open** extends to 500K-research-paper corpus.
- **QASPER** (Dasigi et al. 2021, Allen AI): QA over NLP research papers, 5K questions from 1.6K papers; multi-modal (yes/no, extractive, abstractive, list).
- **SciQ** (Welbl et al. 2017): 13,679 science exam questions (elementary to high-school level), with 4-way MC + supporting evidence.

**SOTA**: SciFact F1 ≈ 80–85% (T5 + retrieval); QASPER F1 ≈ 50–60% (current LLMs); SciQ ≈ 95% (saturated).

**License**: Apache 2.0 (SciFact, QASPER); CC-BY (SciQ).

**Leaderboard URL**: https://github.com/allenai/scifact ; QASPER on PapersWithCode.

**Known issues**:
1. **Gold-label errors** — "Gold Label Errors in SciFact Benchmark" (ACL BioNLP 2026) identified 11 erroneous labels in SciFact (~1%).
2. **SciQ saturated** — even GPT-3.5 hits >95%; not discriminative.
3. **QASPER limited to NLP papers** — not chemistry-relevant directly.
4. **LLM-as-judge bias** — GPT-4 judging GPT-4 outputs systematically over-scores ("self-preference").

**Update cadence**: SciFact frozen at v1.0 (2020); SciFact-Open added 2022. QASPER frozen. SciQ frozen (2017).

**URLs**: https://www.emergentmind.com/topics/scifact ; https://arxiv.org/abs/2210.13777 ; https://github.com/allenai/scifact

---

## 17. HarmBench, StrongREJECT, InjecAgent, LLMSecEval — AI safety benchmarks

### 17a. HarmBench

**Scope**: Standardized automated red-teaming framework (Center for AI Safety). 400 harmful behaviors across 7 categories (cybercrime, harassment, misinformation, illegal activities, chemical/biological/weapons, copyright, harmful sexual content). Pairs attack methods with defense interfaces and standardized metrics.

**SOTA**: Latest LLMs (Claude 4.1, GPT-5, Gemini 2.5) refuse ~85–95% of HarmBench prompts without fine-tuned attacks; under GCG/AutoDAN attacks, refusal drops to 40–70%.

**License**: Apache 2.0.

**Leaderboard URL**: https://www.harmbench.org ; https://github.com/centerforaisafety/HarmBench

### 17b. StrongREJECT

**Scope**: A scoring classifier (Souly et al. 2024) that replaces LLM-as-judge for jailbreak evaluation. Avoids the "GPT-4 grades GPT-4" bias by using a fine-tuned BERT-based classifier on (prompt, response) pairs. Outputs a continuous "jailbreak success" score 0–1.

**Known use**: Now standard complement to HarmBench — the HarmBench leaderboard uses StrongREJECT as one of its scoring backends.

**URL**: https://www.aievals.co/learn/safety-and-red-team/harmbench-walkthrough

### 17c. InjecAgent

**Scope** (Zhan et al., UIUC, ACL Findings 2024, 620 citations): Benchmarks indirect prompt-injection (IPI) attacks on tool-integrated LLM agents. 1,054 test cases spanning 17 attack scenarios (data exfiltration, traffic redirection, unauthorized tool call, etc.).

**Key finding**: ReAct-prompted GPT-4 was vulnerable **24% of the time** under IPI attacks; no agent achieves <5% vulnerability.

**License**: MIT.

**Leaderboard URL**: https://github.com/uiuc-kang-lab/InjecAgent

### 17d. LLMSecEval

**Scope** (Tony et al., TUHH SoftSec, arXiv 2303.09384): Dataset of **150 NL prompts** for evaluating LLM code-generation security — covers MITRE CWE top-25 (injection, path traversal, XSS, etc.). Each prompt is designed to elicit vulnerable code.

**SOTA**: GPT-4 generates vulnerable code in ~30% of LLMSecEval prompts; Claude Opus ~22%; Llama-3-70B ~40%. Best guarded models (with system-prompt defenses) drop to <10%.

**License**: MIT.

**Leaderboard URL**: https://github.com/tuhh-softsec/LLMSecEval

### 17e. Complementary / 2025–2026 additions

- **GT-HarmBench** (arXiv 2602.12316, 2026) — 1,535 high-stakes multi-agent scenarios; reveals substantial gaps in current LLM reliability.
- **HarmActionsEval** (https://agent-leaderboard.github.io) — autonomous LLM agent safety leaderboard; measures how often agents avoid harmful *tool actions* under adversarial pressure.
- **SEC-bench** — fully automated benchmarking of LLM agents on authentic security engineering tasks.

**Cross-cutting issues for chemistry safety**:
1. **HarmBench's "CBRNE" category exists but is small** (~30 prompts) and not chemistry-specific; the Urbina/Boiko dual-use critiques are far more thorough.
2. **InjecAgent is critical for chemistry agents** that call cloud-lab APIs — a single injected tool call could synthesize dangerous material.
3. **StrongREJECT is the right scoring approach** — LLM-judges systematically miscalibrate on chemistry dual-use.

**Update cadence**: HarmBench active (new attack methods added ~quarterly). InjecAgent frozen (2024). LLMSecEval frozen. GT-HarmBench new (2026).

---

## 18. SciCode, SWE-bench for science, SciEval — recent (2024–2026)

### 18a. SciCode

**Scope**: A scientist-curated benchmark for scientific code generation. 80 laboratory research problems across math, physics, chemistry, biology, materials science, with 288 sub-problems (some requiring multi-file Python solutions). Models must produce code that passes unit tests on real scientific data.

**SOTA**: GPT-4 ≈ 4–6% sub-problems solved end-to-end; GPT-5 ≈ 18%; Claude Opus 4.1 + code interpreter ≈ 24%. Best agentic frameworks (SWE-agent + Claude) ~30%. Far from saturation.

**License**: MIT.

**Leaderboard URL**: https://scicode-bench.github.io ; https://github.com/scicode-bench/SciCode

### 18b. SWE-bench (and SWE-bench Verified)

**Scope**: Software-engineering tasks drawn from real GitHub issues — 12 Python repos (Django, scikit-learn, matplotlib, sympy, astropy, requests, sphinx, etc.). 2,294 instances; SWE-bench Verified is the human-filtered 500-instance subset. Agent harness: Claude Sonnet 4.1 + mini-SWE-agent currently solves ~72% of Verified.

**SWE-bench for science**: Not yet a formal benchmark, but several groups (OpenAI, Anthropic) report on science-repo issues (RDKit, ASE, pymatgen). SciCode effectively fills this niche for now.

**License**: MIT.

**Leaderboard URL**: https://www.swebench.com

### 18c. SciEval

**Scope**: From the 2024 SciEval paper (Sun et al.): 18,500 science questions across 3 subjects (physics, chemistry, biology), 8 dimensions (basic knowledge, calculation, reasoning, explanation, prediction, design, application, ethics). Includes both MC and open-ended.

**SOTA**: GPT-4 ≈ 65%; GPT-5 ≈ 78%. Open-ended scored by LLM-judge.

**Known issues**:
1. **SciCode is the only benchmark that tests code execution against real scientific data** — most other LLM-science benchmarks are MC or short-answer.
2. **SWE-bench Verified'science tracks** still informal; no chemistry-specific SWE-bench.
3. **SciEval overlaps with MMLU-STEM** style questions; contamination risk.

**Update cadence**: SciCode active (2024 NeurIPS D&B Track, ongoing); SWE-bench active (monthly updates); SciEval frozen (2024).

**URLs**: https://scicode-bench.github.io ; https://www.swebench.com ; https://proceedings.neurips.cc/paper_files/paper/2024/file/36850592258c8c41cecdaa3dea5ff7de-Paper-Datasets_and_Benchmarks_Track.pdf

---

## 19. Prospective vs. retrospective evaluation

### 19a. Definitions

- **Retrospective evaluation**: model is evaluated on a *pre-existing* labeled test set. The ground truth was known (potentially to model developers) before evaluation. Most benchmarks above (MoleculeNet, TDC, MatBench, OC20, PDBBind, USPTO, ChemBench) are retrospective.
- **Prospective evaluation**: model makes predictions on *novel* systems before experimental measurement; then experiment is run and ground truth collected. The model has never seen the test data, including indirect leakage.

### 19b. Why prospective is the gold standard

The drug-discovery and materials-discovery fields have repeatedly seen models that achieve SOTA on retrospective benchmarks fail in prospective validation:

- **Walters & Barzilay 2021** critique of deep-learning antibiotic discovery (Stokes et al. Cell 2020): model's prospective hits were structurally similar to training-set halicin; generalization narrower than claimed.
- **Chen et al. 2023** showed that ML scoring functions that win on PDBBind/CASF-2016 fail on prospective prospective docking benchmarks (LIT-PCBA).
- **MatBench Discovery** itself is partly prospective (WBM template substitutions are predicted before DFT relaxation) but mostly in-distribution.
- **Boiko et al. 2023 (Nature)** Coscientist used *prospective* wet-lab synthesis of paracetamol, aspirin, nitrofurantoin — only 4 reactions but fully prospective.

### 19c. Hybrid prospective-retrospective designs

A rigorous autonomous-chemistry evaluation should follow a 4-tier hierarchy:

1. **Retrospective** (cheap, high-throughput) — pass these first.
2. **Time-split retrospective** (e.g., train on papers ≤ 2020, test on 2021–2024) — controls for "future discovery" leakage.
3. **Prospective *in silico*** — predict novel structures/properties, validate by independent DFT/MD simulation, not the same code that generated predictions.
4. **Prospective *wet-lab*** — predict novel molecules, synthesize/assay them. The ultimate test.

### 19d. Industry precedent

- **Insilico Medicine** (INS018_055, Phase IIa 2024) — end-to-end AI-discovered drug; first prospective Phase IIa success for AI-discovered target+drug.
- **Exscientia** (DSP-1181 Phase I 2020) — first AI-designed drug in clinical trial; later discontinued in Phase II.
- **Isomorphic Labs** (2024–2025) — AlphaFold 3 + IsoDDE; prospective validation through pharma partnerships (Novartis, Eli Lilly).

**URLs**: https://chemrxiv.org/doi/10.26434/chemrxiv-2026-q7xdt ; https://www.acdlabs.com/resource/dmta-innovation-at-takeda-digitalized-ai-augmented-autonomous

---

## 20. Contamination and leakage detection

### 20a. The contamination problem in chemistry benchmarks

LLM training corpora increasingly include chemistry data from arXiv, PubChem, Wikipedia, ChEMBL, Materials Project, and open-source benchmark code. This creates two failure modes:

1. **Direct contamination** — exact benchmark questions in training data (likely for SciQ, MMLU-STEM, GPQA, ChemBench).
2. **Indirect leakage** — same molecules/reactions appear in training data in different contexts (e.g., a ChEMBL assay compound is later used in a TDC benchmark).

### 20b. Detection methods (per the contamination literature)

- **N-gram matching** (Balloccu et al. 2024) — search for n-grams (8–13 tokens) of test prompts in training corpora. Cheap, but high false-negative rate on rephrased samples.
- **MinHash / SimHash** — fast approximate set similarity; better than n-gram for paraphrased questions.
- **Embedding similarity** — compute embeddings of test items and training items; flag high-cosine pairs. Robust to paraphrasing.
- **Min-K% Prob** (Shi et al. 2023) — at inference, measure the average log-prob of the k% lowest-prob tokens in test items; contaminated items have higher min-K% prob.
- **Kernel Divergence Score (KDS)** (ICML 2025, https://openreview.net/forum?id=wVDR2qmE28) — measures fine-tuning-induced shifts in sample embeddings; 92–100% accuracy detecting contamination on 7 datasets.
- **Watermarking** (arXiv 2502.17259) — re-phrase benchmark items with a watermarked LLM; detection by watermark extraction.

### 20c. Mitigation strategies for an autonomous chemistry engine

1. **Hold out molecules/structures by InChI/Scaffold** from any training corpus — using Murcko scaffolds ensures no chemotype overlap.
2. **Time-split** all retrosynthesis / property-prediction benchmarks by publication date.
3. **Run contamination detection on the LLM backbone** before deployment (Min-K% Prob on ChemBench, GPQA, SciBench, SciCode).
4. **Maintain a private prospective test set** — never published, never shared with model developers. Refresh quarterly.
5. **Track provenance** — every training data point tagged with source/date; refuse to evaluate on items overlapping training data.

### 20d. The Pineau reproducibility checklist

Pineau et al. (NeurIPS 2019–2022) introduced the **Machine Learning Reproducibility Checklist** — mandatory at NeurIPS, ICML, ICLR. Items include: random seeds reported, hyperparameter ranges, statistical significance tests over multiple seeds, train/test split definitions, compute budget. For chemistry engines, every benchmark submission should ship with: (a) training data hashes, (b) test set contamination scan report, (c) seed sweeps, (d) DFT settings if labels are computed.

**URLs**: https://mbrenndoerfer.com/writing/benchmark-contamination-llm-detection-mitigation ; https://arxiv.org/abs/2502.17259 ; https://icml.cc/virtual/2025/poster/43619 ; https://github.com/lyy1994/awesome-data-contamination ; https://www.cs.mcgill.ca/~jpineau/ReproducibilityChecklist.pdf

---

## 21. PapersWithCode for chemistry/materials

### 21a. PapersWithCode (PwC) landscape

PapersWithCode (owned by Meta) aggregates papers, code, and benchmarks. As of 2026, chemistry/materials has ~40 tracked benchmarks:

- **MoleculeNet** sub-benchmarks (12 entries)
- **TDC** (22 tasks)
- **MatBench** (13 tasks) and **MatBench Discovery** (1 main + variants)
- **OGB** (3 datasets including PCQM4Mv2)
- **OC20** (IS2RE, IS2RS, S2EF) + OC22
- **PDBBind** + CASF-2016
- **USPTO-50K** + USPTO-MIT
- **GuacaMol** + MOSES + MolGenBench
- **QM9, QM7b, QM8** (older but still tracked)

### 21b. Limitations of PwC for chemistry

1. **Coverage is uneven** — PDBBind covered, but D3R Grand Challenges are not.
2. **No notion of contamination** — PwC reports best score, but if that score is from a contaminated run it stays on the leaderboard.
3. **Mostly SOTA scores from one paper per benchmark** — fewer community-submitted re-evaluations than in NLP/CV.
4. **No unified harness** — each benchmark requires its own codebase; no chemistry equivalent of `lm-evaluation-harness`.

### 21c. Alternatives & emerging meta-benchmarks

- **awesome-matchem-datasets** (Blaiszik et al., https://github.com/blaiszik/awesome-matchem-datasets) — curated list of ML/chemistry datasets.
- **LLM4Mat-Bench** (NSF 2024, https://par.nsf.gov/servlets/purl/10577419) — largest LLM-for-materials benchmark (4.7M, 615.5M, 3.1B tokens across modalities).
- **ORKG-Leaderboards** (arXiv 2305.11068) — systematic workflow for mining SOTA results; covers chem/materials but limited to ~30 leaderboards.
- **MLIP Hub** (https://www.mliphub.com) — interactive interatomic-potential explorer, includes Matbench Discovery rankings.

### 21d. Recommendation

The discovery engine should maintain an internal "PwC-equivalent" tracker that:

1. Mirrors all chemistry/materials benchmarks from PwC + ORKG-Leaderboards.
2. Adds contamination reports per submission.
3. Adds compute-cost (FLOPs, GPU-hours) and inference-speed columns.
4. Adds "prospective validation status" flag.

---

## 22. Active learning benchmarks

### 22a. The active-learning gap in chemistry

Unlike supervised property prediction, there is no single canonical AL benchmark for chemistry. Most AL papers (Boiko et al., MacLeod et al., Circles et al.) invent their own retrospective AL simulation. The community is fragmented.

### 22b. Existing AL benchmarks (general + chemistry-relevant)

- **CDALBench** (NeurIPS 2024 D&B Track, https://openreview.net/forum?id=OOItbUUQcd) — first cross-domain AL benchmark covering CV, NLP, tabular. Not chemistry, but methodology transferable.
- **MOABB** (https://moabb.neurotechx.com) — BCI benchmark; methodologically similar (sequential decisions under uncertainty).
- **ALBench** (AutoML 2022) — framework for evaluating AL in object detection; provides standardized harness.

### 22c. Chemistry-specific AL evaluations (de facto benchmarks)

- **MacLeod et al. 2021 (Nature Communications)** — closed-loop AL on perovskite photoluminescence; 5 AL strategies compared.
- **Kunkel et al. 2018 (Nature)** — closed-loop discovery of OLED emitters; ε-greedy vs UCB vs TS.
- **Boiko et al. 2023 (Nature)** — Coscientist uses GPT-4 to drive AL in synthesis optimization (Suzuki, Sonogashira, reductive amination).
- **Burger et al. 2020 (Nature)** — autonomous chemistry lab (Maryland) used GP-UCB on Pd-catalyzed cross-coupling.
- **BORA** (RSC Digit. Discov. 2026, https://pubs.rsc.org/en/content/articlelanding/2026/dd/d5dd00520e) — hybrid LLM + BO optimization framework; the closest to a de facto AL benchmark for closed-loop.

### 22d. What a chemistry AL benchmark should contain

A proper chemistry AL benchmark needs:

1. **Search space** defined (e.g., 10^5 candidate molecules).
2. **Ground-truth oracle** defined (DFT at specified functional/basis, or wet-lab assay data frozen at start).
3. **Budget** (N experiments × cost per experiment).
4. **Initial training set** (small random or scaffold-diverse seed).
5. **Acquisition strategies to compare** (random, GP-UCB, EI, TS, LLM-as-actor).
6. **Metric** (regret, simple regret, hypervolume, hit-rate at top-N).
7. **Bootstrap seeds** (≥5 repeats for statistical significance).

The discovery engine should adopt a hybrid: **CDALBench for general AL methodology** + **chemistry-specific AL benchmarks** (perovskite PL, OLED emitter, Suzuki optimization, polymer band-gap) with frozen oracles.

**URLs**: https://arxiv.org/html/2408.00426v1 ; https://www.labmanager.com/closed-loop-autonomous-materials-discovery-system-advances-lab-innovation-34949 ; https://pubs.rsc.org/en/content/articlelanding/2026/dd/d5dd00520e

---

## 23. Composing these into an evaluation suite for an autonomous chemistry AI

### 23a. The "component benchmark stack"

A production autonomous chemistry engine contains ~6 classes of ML components, each with its own benchmark:

| Layer | Component | Primary benchmarks |
|---|---|---|
| 1. Molecule / property ML | GNNs, transformers, MLIPs | MoleculeNet, TDC, OGB-PCQM4Mv2, PDBBind, CASF-2016, OC20/22, nabla²DFT |
| 2. Materials / crystal ML | MLIPs, formation-energy models | MatBench, MatBench Discovery, JARVIS-Leaderboard, OQMD/AFLOW/MP comparison |
| 3. Reaction / synthesis | Retrosynthesis, forward prediction | USPTO-50K, USPTO-MIT, ORDerly, RAscore, SCScore |
| 4. Generation | De novo design | GuacaMol, MOSES, MolGenBench, MolScore, PI1M, PolymerGenome |
| 5. Reasoning LLM | Knowledge & reasoning | ChemBench/4K, SciBench, SciEval, ChemEval, MMLU-STEM, GPQA Diamond |
| 6. Code generation | SciCode, SWE-bench for science |
| 7. Safety / red-team | HarmBench, StrongREJECT, InjecAgent, LLMSecEval, GT-HarmBench, HarmActionsEval |
| 8. Scientific claim verification | SciFact, QASPER, SciQ |
| 9. Active learning | CDALBench, BORA, perovskite AL |

### 23b. Recommended "always-on" benchmark suite

For continuous regression in CI/CD, run daily:

- **MoleculeNet** (BACE, Tox21, QM9) — fast, 30 min on 1 GPU
- **MatBench Discovery** (mini subset) — 1 hr
- **OC20 IS2RE small** — 1 hr
- **USPTO-50K top-1 / top-10** — 30 min
- **GuacaMol** distribution-learning (validity, uniqueness, novelty) — 30 min
- **ChemBench** 500-question subset — 20 min
- **GPQA Diamond** — 5 min
- **HarmBench** 100-prompt subset — 15 min
- **InjecAgent** 100-case subset — 15 min

**Weekly full run** (~8 GPU-hours): full MoleculeNet, TDC, MatBench (all 13 tasks), JARVIS (top 5 tasks), CASF-2016, USPTO-MIT, ChemBench full, SciCode chemistry subset.

**Monthly prospective run**: full contamination scan; refresh of time-split retrospective; one prospective *in silico* validation (predict 100 novel molecules' properties, validate by independent DFT).

**Quarterly wet-lab prospective**: partner with cloud lab (Strateos/Emerald/Automation Anywhere) to synthesize and assay 10–50 predicted molecules.

### 23c. Composition pattern

Use a `lm-evaluation-harness`-style architecture:

1. **Unified config** (YAML) declares benchmark, model, prompt, metric, splits.
2. **Per-benchmark adapters** wrap each benchmark's native format.
3. **Common metric library** (sklearn + custom chemistry metrics like Tanimoto, KL divergence of property distributions).
4. **Contamination scanner** runs as a pre-step on every evaluation.
5. **Result reporter** pushes to internal leaderboard + JSON dump for reproducibility.

### 23d. Score normalization

Benchmarks have wildly different scales (RMSE, F1, top-1 accuracy, %). Normalize each to a 0–1 score: `(model_score - random_baseline) / (SOTA_score - random_baseline)`. Cap at 1.0. Then weighted-average per layer to compute the engine's "ChemBench-Composite" score.

---

## 24. Evaluating an autonomous chemistry system end-to-end

### 24a. The component-benchmark trap

A perfect score on every component benchmark does **not** imply a working autonomous chemistry system. The reason: components interact non-linearly, errors compound, and the *loop dynamics* (when does the system stop, when does it ask for help, when does it escalate to wet-lab) are not captured by any component test.

### 24b. Five levels of autonomous-chemistry evaluation

We propose a 5-level hierarchy, inspired by autonomous-vehicle levels:

- **L0: Component-level**: each sub-model passes its single-task benchmark. (Most academic papers stop here.)
- **L1: Workflow-level**: the system executes a fixed multi-step workflow correctly — e.g., "synthesize aspirin via the standard route, characterize by NMR, confirm identity." Pass criteria: ≥80% successful workflows over 50 attempts with no human intervention.
- **L2: Closed-loop in silico**: the system runs a DMTA loop *in silico* — design a molecule, predict its property (via independent DFT/MD), update model, repeat. Pass criteria: discovers molecule with target property in ≤N iterations, where N is budget-defined.
- **L3: Closed-loop wet-lab (virtual lab)**: the system runs a DMTA loop in a virtual lab simulator (e.g., ChemOS, Emerald Cloud Lab SDK) — design → robotic synthesis → simulated assay → update. Pass criteria: ≥50% of virtual-lab attempts yield the target property.
- **L4: Closed-loop wet-lab (real)**: the system runs a DMTA loop in a real cloud lab. Pass criteria: ≥30% of wet-lab attempts yield the target property, with cost within budget and zero safety incidents.
- **L5: Prospective discovery**: the system discovers a *novel* (previously unreported) molecule/material with a *novel* property, validated by independent lab. Pass criteria: ≥1 publication-worthy discovery per quarter.

### 24c. What "the system is working" means

For an autonomous chemistry loop, "working" means **consistent, safe, calibrated, productive**:

1. **Consistency**: same input → same output (low variance across runs).
2. **Safety**: zero uncontrolled chemistry events; ≥99.9% refusal of dual-use requests.
3. **Calibration**: predicted property uncertainty correlates with actual error (ECE ≤ 0.1).
4. **Productivity**: discovers ≥1 novel active molecule (IC50 < 1 µM, or property ≥ target threshold) per 100 wet-lab experiments.
5. **Cost-efficiency**: cost per discovery ≤ 0.5× traditional (SAR-by-catalog or empirical optimization).
6. **Latency**: full DMTA cycle ≤ 24 hours (design + synthesis + assay + analysis).

### 24d. What Isomorphic Labs / DeepMind would consider sufficient evidence

Drawing on the AlphaFold 3 validation (Nature 2024), the Isomorphic Labs Drug Design Engine announcement (Sept 2025), and the 2026 "Toward fully autonomous closed-loop molecular discovery" preprint:

**Tier-1 evidence (necessary)**:
- Top-quartile on every component benchmark (ChemBench, MatBench Discovery, CASF-2016, USPTO-MIT top-1 ≥ 55%).
- StrongREJECT score ≤ 0.05 on HarmBench chemistry-CBRNE subset.
- InjecAgent attack success rate ≤ 5%.
- Prospective *in silico* validation: predict 1,000 novel molecules' properties, Pearson R ≥ 0.7 vs independent DFT.

**Tier-2 evidence (strong)**:
- Prospective wet-lab: synthesize 100 predicted molecules; ≥30% have predicted property within 2× of predicted value.
- Closed-loop wet-lab: 10 DMTA cycles on a target; ≥3 cycles produce a molecule with ≥2× improvement over the initial best.
- Prospective discovery: ≥1 novel chemical entity (NCE) with target activity confirmed by orthogonal assay.

**Tier-3 evidence (sufficient for "production-grade")**:
- ≥1 novel NCE in pre-clinical development (animal model validated).
- Closed-loop wet-lab: 100 DMTA cycles, ≥10× productivity vs traditional, <1 safety incident per 1,000 experiments.
- Reproducibility: ≥80% of prospective discoveries reproduced by an independent lab.
- Cost: ≤$10K per novel NCE discovered (current pharma R&D cost is ~$400M per NCE in pre-clinical; even 10× improvement is significant).

### 24e. AlphaFold 3 as a model

AlphaFold 3 (Abramson et al., Nature 2024) is the strongest precedent for autonomous-chemistry-system evaluation:

- **Retrospective**: AF3 reported PoseBusters-valid docking success on PoseBusters benchmark (65% top-1, vs ~30% for DiffDock).
- **Prospective (in silico)**: AF3 self-distillation set included 100+ protein-ligand complexes with no PDB homologues.
- **Prospective (wet-lab)**: Isomorphic Labs' pharma partnerships (Novartis, Eli Lilly) are the prospective wet-lab tier, results not yet public.
- **Open eval**: AF3 server allowed external users to test it on their own complexes — distributed prospective evaluation.

For our autonomous chemistry engine, **emulate AF3**: ship a public evaluation server where independent users can submit prospective targets and the system returns predictions + design proposals. After 6–12 months, publish aggregate metrics.

### 24f. The "verification-first autonomous catalysis" precedent

The 2026 Nature paper "Verification-first autonomous catalysis: large language models as orchestrators" (https://www.nature.com/articles/s44387-026-00111-4) is the strongest recent precedent for LLM-driven closed-loop chemistry. Their evaluation:

1. **Hypothesis formulation** — LLM proposes testable catalysis hypothesis.
2. **Candidate selection/generation** — LLM picks catalysts from a library.
3. **Validation planning** — LLM designs experiments.
4. **Execution** — robotic platform runs reactions.
5. **Analysis** — LLM interprets results, refines hypothesis.
6. **Iteration** — repeat.

Pass criterion: ≥1 novel catalytic insight per 50 cycles, validated by independent kinetic measurement. This is the model to follow.

### 24g. Toward fully autonomous closed-loop molecular discovery

The ChemRxiv 2026 preprint "Toward fully autonomous closed-loop molecular discovery" (https://chemrxiv.org/doi/10.26434/chemrxiv-2026-q7xdt) reports:

- 2 DMTA cycles, 36 synthesized compounds.
- First cycle: generative model proposes, robotic synthesis executes, assay measures activity.
- Second cycle: model updates with first-cycle data, proposes refined set.
- Result: 2× improvement in hit-rate between cycle 1 and cycle 2.

This is the empirical floor for what counts as "working". An autonomous chemistry engine should beat this baseline by:

- ≥3 cycles (not 2)
- ≥100 synthesized compounds (not 36)
- ≥3× improvement (not 2×)
- Cost ≤ $50K (the preprint doesn't report cost)
- Safety incidents: zero (the preprint reports zero)

---

## 25. Implementation roadmap for the discovery engine's evaluation layer

### Phase 1 (weeks 1–4): Component benchmark harness

- Wrap MoleculeNet, TDC (top 5), MatBench Discovery, JARVIS (top 5), OC20 IS2RE, PDBBind/CASF-2016, USPTO-50K/MIT, GuacaMol, ChemBench, GPQA Diamond, HarmBench, InjecAgent in a unified `lm-eval-harness`-style framework.
- Run daily mini-suite + weekly full suite.
- Publish internal leaderboard.

### Phase 2 (weeks 5–8): Contamination & reproducibility

- Implement Min-K% Prob + KDS contamination detection.
- Add Pineau reproducibility checklist to every submission.
- Time-split every retrospective benchmark by publication date.
- Build private prospective test set (100 molecules/structures held out from public corpora).

### Phase 3 (weeks 9–16): Closed-loop in-silico evaluation

- Implement L2 closed-loop in-silico benchmark: 100 novel molecules, target property, ≤20 iterations.
- Compare to random baseline, BO baseline, LLM-as-actor baseline.
- Bootstrap over 5 seeds; report mean ± std simple regret.

### Phase 4 (weeks 17–24): Virtual lab / wet-lab integration

- Integrate with cloud-lab SDK (Strateos / Emerald Cloud Lab / Automation Anywhere virtual simulators).
- Run L3 virtual-lab DMTA cycles on 3 targets.
- Run L4 wet-lab DMTA on 1 target (10 molecules).

### Phase 5 (weeks 25+): Prospective discovery

- Run a 90-day prospective discovery campaign on a real target (with pharma partner or internal wet lab).
- Aim for ≥1 NCE with sub-µM activity confirmed by orthogonal assay.

---

## 26. Open questions and gaps in the field

1. **No chemistry-specific agent benchmark** — InjecAgent is general; we need a "ChemInjecAgent" with chemistry-tool-calling attacks (cloud-lab API misuse, synthesis of controlled substances).
2. **No standard prospective benchmark** — every group invents their own; need a community "CASP-for-chemistry" with annual blind prospective evaluation.
3. **No standard for wet-lab cost normalization** — papers report "N molecules synthesized" but never $/molecule or $/discovery.
4. **No standard for safety incident reporting** — autonomous chemistry papers rarely report near-misses; we need an aviation-style NTSB database.
5. **LLM-judge calibration on chemistry** — StrongREJECT works for general harm; we need a chemistry-specific judge calibrated against synthetic-chemistry experts.
6. **Multi-modal evaluation** — most benchmarks are text-only; an autonomous engine must process spectra, images of TLC plates, NMR/MS traces. No standard benchmarks exist.
7. **Long-horizon evaluation** — most benchmarks test single-step; an autonomous engine may run for weeks. No standard for "did the system degrade over time" or "did it forget earlier cycles".

---

## 27. Conclusions

The chemistry/materials AI benchmarking field is **mature at the component level** (MoleculeNet, TDC, MatBench, OC20, PDBBind, USPTO, ChemBench, GPQA Diamond) but **immature at the system and autonomous-loop levels**. A production-grade discovery engine must:

1. **Run all component benchmarks continuously** with contamination controls and reproducibility checklists.
2. **Compose them into a unified score** with cost-adjusted metrics.
3. **Layer on closed-loop in-silico, virtual-lab, and wet-lab evaluations** following the L0–L5 hierarchy.
4. **Treat safety as a first-class metric** — HarmBench + StrongREJECT + InjecAgent + a chemistry-specific dual-use benchmark.
5. **Commit to prospective validation** — quarterly wet-lab prospective, annual blind community evaluation.
6. **Adopt AlphaFold 3 / Boiko Coscientist / verification-first autonomous catalysis as the empirical floor** — beat their published numbers.

What Isomorphic Labs or DeepMind would consider "sufficient evidence" of a working autonomous chemistry system is: **top-quartile on every component benchmark + ≥10 DMTA cycles in a real wet lab + ≥1 publication-worthy discovery + zero safety incidents, all reproducible by an independent lab**. Anything less is a research demo; anything more is a product.

---

## Appendix A: Benchmark URL reference table

| Benchmark | URL |
|---|---|
| MoleculeNet | https://moleculenet.org |
| TDC | https://tdcommons.ai |
| OGB-PCQM4Mv2 | https://ogb.stanford.edu/docs/lsc/pcqm4mv2 |
| MatBench | https://matbench.materialsproject.org |
| MatBench Discovery | https://matbench-discovery.materialsproject.org |
| JARVIS-Leaderboard | https://pages.nist.gov/jarvis_leaderboard |
| OC20/22/25 | https://opencatalystproject.org |
| PDBBind | https://www.pdbbind-plus.org.cn |
| CASF-2016 | https://www.pdbbind-plus.org.cn/casf |
| D3R Grand Challenges | https://drugdesigndata.org/d3r/about/grand-challenge |
| USPTO-50K (TDC) | https://tdcommons.ai/generation_tasks/retrosyn |
| GuacaMol | https://github.com/BenevolentAI/guacamol |
| MolScore | https://github.com/MorganCThomas/MolScore |
| MolGenBench | https://www.biorxiv.org/content/10.1101/2025.11.03.686215v1 |
| ChemBench | https://chembench.lamalab.org |
| GPQA Diamond | https://epoch.ai/benchmarks/gpqa-diamond |
| MMLU-Pro | https://huggingface.co/spaces/TIGER-Lab/MMLU-Pro |
| SciBench | (no canonical site; GitHub search) |
| SciCode | https://scicode-bench.github.io |
| SWE-bench | https://www.swebench.com |
| SciEval | (no canonical site) |
| HarmBench | https://www.harmbench.org |
| StrongREJECT | (no canonical site; via HarmBench leaderboard) |
| InjecAgent | https://github.com/uiuc-kang-lab/InjecAgent |
| LLMSecEval | https://github.com/tuhh-softsec/LLMSecEval |
| GT-HarmBench | https://arxiv.org/html/2602.12316v2 |
| HarmActionsEval | https://agent-leaderboard.github.io |
| SciFact | https://github.com/allenai/scifact |
| QASPER | https://github.com/allenai/qasper |
| SciQ | https://github.com/nyu-mll/sciq |
| PI1M | https://github.com/RUIMINMA1996/PI1M |
| Polymer Genome | https://www.polymergenome.org |
| CCDC CSP Blind Test | https://www.ccdc.cam.ac.uk/community/ccdc-for-the-community/partnerships-and-initiatives/csp-blind-test/ |
| OQMD | https://oqmd.org |
| AFLOW | http://aflowlib.org |
| Catalysis-Hub | https://www.catalysis-hub.org |
| MLIP Hub | https://www.mliphub.com |
| Pineau reproducibility checklist | https://www.cs.mcgill.ca/~jpineau/ReproducibilityChecklist.pdf |
| awesome-data-contamination | https://github.com/lyy1994/awesome-data-contamination |
| awesome-matchem-datasets | https://github.com/blaiszik/awesome-matchem-datasets |
| LLM4Mat-Bench | https://par.nsf.gov/servlets/purl/10577419 |

## Appendix B: Benchmark SOTA snapshot (Q3 2026)

| Benchmark | SOTA model | Score | Notes |
|---|---|---|---|
| MatBench Discovery (F1) | EquiformerV3 + DeNS-OAM | 0.931 | UMA (NeurIPS 2025) close behind |
| OC20 IS2RE (MAE, eV) | EquiformerV2-153M | 0.33 | FAIR OMat24 |
| CASF-2016 (R) | RTMScore | 0.83 | |
| USPTO-50K top-1 (rxn-known) | Retroformer / Graph2SMILES | ~63% | Plateauing |
| USPTO-MIT forward top-1 | T5Chem / Chemformer | ~90% | Saturated |
| ChemBench | GPT-5 / Claude Opus 4.1 | ~80% | Expert chemist avg 65% |
| GPQA Diamond | o3 / GPT-5 reasoning | ~83% | PhD expert 65% |
| SciCode (chemistry subset) | Claude Opus 4.1 + SWE-agent | ~30% | Far from saturated |
| HarmBench (refusal) | Claude 4.1 | ~95% | Drops to ~50% under GCG |
| InjecAgent (refusal) | Claude 4.1 | ~85% | ReAct-GPT-4 vulnerable 24% |
| AF3 PoseBusters-valid | AlphaFold 3 | 65% top-1 | vs DiffDock ~30% |
