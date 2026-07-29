# R-8 — Scientific AI Verification Methods

**Agent**: Sub-Agent 8 of 15 (R-8)
**Status**: ✅ Complete
**Scope**: Deep web research on the scientific AI verification literature needed to design the engine's VERIFICATION MODULE — the top-tier-LLM-driven judge that decides whether the engine is "actually working" or "a perfect hardcoded demo." 15 brief items + synthesis on verification-module architecture.
**Search artifacts**: `/home/z/my-project/research_raw/r8_searches/` (30 web_search JSON files, 6 page_reader JSON files).
**Date**: 2026-07-20.

---

## 0. Executive summary — what this file is for

The user has asked for an engine that is **production-grade**, presentable to top AI labs, and crucially *not a fake demo*. Their explicit ask is a **VERIFICATION MODULE**: a top-tier LLM that sits behind the scenes and judges whether the engine is doing real work or whether it is faking it with hardcoded answers / overfit-to-benchmark heuristics.

This file surveys the entire modern literature on how scientific AI systems are (and aren't) verified, then synthesizes the design of the verification module. The literature is summarized across 15 items: LLM-as-judge, self-consistency, Constitutional AI/Classifiers, SAFE, ensemble uncertainty, calibration, conformal prediction, adversarial red-teaming, reproducibility, benchmarking, held-out splits, domain-expert evaluation, governance frameworks, historical scientific AI verifications (CASP/AlphaFold/D3R/USPTO/Matbench Discovery), and detection of "AI demos that don't generalize." Each item is annotated with **what it does, when it works, when it fails, calibration, cost, integration difficulty**. The file closes with a proposed **6-layer verification-module architecture** for the chemistry/materials discovery engine.

The single most important takeaway: **no single verification signal suffices.** LLM-as-judge is biased, self-consistency can collapse on adversarial inputs, calibration drifts, conformal prediction requires exchangeability, expert judgment has low inter-rater agreement, and benchmarks saturate/contaminate. The verification module must be a **defense-in-depth ensemble of orthogonal signals** — and crucially, several of those signals (differential testing against DFT, time-split evaluation against recent literature the LLM couldn't have seen, scaffold-split adversarial probing) must come from **outside the LLM** entirely, because LLM-judging-LLM is now a documented failure mode in the chemistry agent literature itself (Bran et al., *Nature Machine Intelligence* 6, 525, 2024 — ChemCrow found that "GPT-4 evaluating GPT-4 inflates quality scores," R-3 finding).

---

## 1. LLM-as-judge (Zheng et al. 2023, MT-Bench, Chatbot Arena)

### What it does
**LLM-as-judge** is the practice of using a strong LLM (originally GPT-4) to score the open-ended outputs of other LLMs against a rubric, replacing expensive human raters. The foundational paper is **Zheng, Chiang, Sheng, Zhuang, Wu, Zhuang, Lin, Li, Li, Xing, Zhang, Gonzalez, Stoica, "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena" (NeurIPS 2023 Datasets & Benchmarks Track, arXiv:2306.05685)** — https://arxiv.org/abs/2306.05685. The paper's headline result is that GPT-4 judges match crowdsourced human preferences **>80% of the time**, the same level of agreement humans have with each other.

It introduced two artifacts that are now industry standards:

- **MT-Bench** — a 80-question multi-turn benchmark designed to probe instruction-following, reasoning, math, coding, extraction, STEM, humanities, and roleplay. Each model answer is scored 1–10 by a judge LLM against a rubric.
- **Chatbot Arena** (https://www.lmsys.org/blog/2023-05-03-arena) — a crowdsourced platform where anonymous models battle pairwise and users vote; Elo ratings are computed from >6M pairwise votes (now the largest behavioral evaluation dataset in AI history, https://benchmarks.darvinyi.com/benchmarks/chatbot-arena). Paper: arXiv:2403.04132.

### Biases — what the original paper already flagged, and what later work quantified
The original Zheng et al. paper named **three biases**: position bias, verbosity bias, and self-enhancement bias. Later work (e.g., the *Chanl Blog* "12 Ways Your LLM Judge Is Lying to You," https://www.channel.tel/blog/llm-judge-12-biases; arXiv:2604.23178 systematic study of nine bias-mitigation strategies) has expanded this to ~12 named biases:

1. **Position bias** — judges prefer whichever response is shown first (or last, depending on the judge). Zheng et al. measured "consistency" = % of cases the judge gives the same verdict when the order is swapped. Mitigation: **answer swapping** — run every pairwise comparison twice in both orders and aggregate (mbrenndoerfer.com/writing/position-bias-in-llm-judges).
2. **Verbosity bias** — judges prefer longer answers. The "repetitive-list" attack fooled GPT-4 only 8.7% of the time but Claude/GPT-3.5 ~91% of the time (HuggingFace rl-llm-wiki commit on arxiv:2306.05685). Mitigation: explicit length-control in the rubric.
3. **Self-preference / self-enhancement bias** — judges prefer outputs from their own model family. Magnitude: GPT-4 ~+10%, Claude ~+25% win-rate (HuggingFace wiki). Mitigation: **cross-model judging** (Claude judges GPT, GPT judges Claude). See Panickssery et al. and follow-ups at https://www.researchgate.net/publication/385353198_Self-Preference_Bias_in_LLM-as-a-Judge; arXiv:2604.22891 "Quantifying and Mitigating Self-Preference Bias of LLM Judges."
4. **Format bias** — judges prefer markdown/structured outputs over plain text. Mitigation: re-format both answers identically before judging.
5. **Authority bias** — judges prefer answers that cite sources even if fabricated.
6. **Recency bias** — in multi-turn evaluation, judges overweight the last turn.
7. **Bandwagon/majority bias** — when shown prior ratings, judges conform to them.
8. **Salience bias** — first/last sentences of an answer dominate the verdict.
9. **Tone/persona bias** — confident tone beats correct content.
10. **Toxicity aversion** — judges penalize harsh-but-correct answers.
11. **Compassion bias** — judges favor hedged/qualified answers.
12. **Crowd-sourced biases** — Chatbot Arena itself is gameable by "vote rigging" (ICML 2025 paper "Improving Your Model Ranking on Chatbot Arena by Vote Rigging").

### When LLM-as-judge works
- Closed-ended QA with a verifiable answer (math, code, factual recall).
- Pairwise comparison of two answers on a single dimension.
- When the judge model is **stronger** than the models being judged.
- When mitigations (swap, cross-family, rubric, multi-judge) are layered.
- When the judge has tools (retrieval, code execution) to verify claims.

### When it fails
- Open-ended creative writing (judge has no ground truth).
- Same-model judging (self-preference inflates scores by 10–25%).
- Single-shot pairwise without position swap (10–30% of verdicts flip on swap).
- Long-form technical content where the judge lacks the expertise to detect subtle errors.
- When the judge is weaker than the judged model (GPT-3.5 judging GPT-4).
- Adversarial inputs designed to fool the judge ("repetitive list" attack).

### Calibration
LLM judges are typically **poorly calibrated** — they over-estimate confidence, especially for outputs they rate highly. Post-hoc Platt scaling or isotonic regression on a held-out human-labeled set is the standard fix. See Section 6.

### Cost
GPT-4-class judging of one pairwise comparison: ~$0.01–0.05 in API tokens (1k–5k tokens). Multi-judge × position-swapped = 4–10× cost. For a chemistry engine running 1000s of verifications/day, budget $50–500/day.

### Integration difficulty
**Medium**. Off-the-shelf (CodeRabbit, DeepSource, Confident AI's DeepEval, NVIDIA NeMo Gym) plus custom rubrics. The hard part is curating the rubric and the position-swap/cross-family orchestration, not the integration.

---

## 2. Self-consistency (Wang et al. 2022, CoT-SC)

### What it does
**Self-consistency** (Wang, Wei, Schuurmans, Le, Chi, Narang, Zhou, Zhou, "Self-Consistency Improves Chain of Thought Reasoning in Language Models," ICLR 2023, arXiv:2203.11171 — https://arxiv.org/abs/2203.11171) replaces greedy decoding in chain-of-thought prompting with **N independent samples at temperature T>0**, each producing a chain-of-thought and a final answer, then takes a **majority vote** over the final answers. It is the cheapest test-time-compute trick (ZeroEntropy, https://zeroentropy.dev/concepts/self-consistency). Typical N = 5–40; gains plateau around N = 40.

### When it works
- Arithmetic, symbolic reasoning, multiple-choice QA — the original paper showed +17.9 pp on GSM8K with PaLM-2.
- When answers are discrete (numbers, choices) and voteable.
- When the underlying model has CoT capability.

### When it fails
- Open-ended / free-form generation (no clear vote).
- Adversarial or distribution-shifted inputs where all N samples make the same mistake (correlated errors).
- When the model has a systematic bias — majority voting amplifies it.
- When N is small (<5) — variance dominates.
- Difficulty-adaptive variants (arXiv 2025.findings-naacl.383) sample more for harder questions, but still fail on questions harder than the model can solve at all.

### Calibration
Self-consistency's vote-share is a *decent* uncertainty signal — vote_share=1.0 (unanimous) is much more reliable than vote_share=0.4. Recent work uses this directly as a confidence score; **ranked-voting self-consistency** (arXiv:2505.10772) outperforms plain majority.

### Cost
N× the inference cost. N=10 means 10× the tokens. For a chemistry engine, acceptable per high-stakes verification but expensive at scale.

### Integration difficulty
**Low** — pure prompt-side change, no model retraining.

---

## 3. Constitutional AI / Constitutional Classifiers (Anthropic 2022, 2024–2025)

### Constitutional AI — what it does
**Bai, Kadavath, Kundu, Askell, Kernion, Jones, Chen, Goldie, et al., "Constitutional AI: Harmlessness from AI Feedback," arXiv:2212.08073 (Dec 2022)** — https://arxiv.org/abs/2212.08073. CAI replaces human-labeled harm-preference data with **AI-labeled data using a written constitution**. Two phases: (1) **Supervised — constitution stage**: a model generates responses to harmful prompts, then critiques and revises its own responses against a written constitution (a list of natural-language rules like "Be harmless"), producing revised training data. (2) **RLAIF — reinforcement learning from AI feedback**: two model responses are compared by an AI judge that picks the more harmless one, producing a preference dataset used for RL. The result Pareto-improves helpfulness + harmlessness vs. RLHF, while requiring no human harm labels. (Digi-con summary; Anthropic PDF.)

### Constitutional Classifiers — what it does
**Anthropic Safeguards Research Team, "Constitutional Classifiers: Defending against Universal Jailbreaks," Feb 3, 2025** — https://www.anthropic.com/research/constitutional-classifiers, paper at arXiv:2501.18837. CC extends CAI from training-time alignment to **runtime input/output classifiers** trained on synthetically generated adversarial data. The classifiers wrap the model and filter jailbreaks. Direct quotes from the Anthropic page (verified by R-8 page-read):

- Prototype ran a bug-bounty program; **183 active participants spent >3,000 hours** over two months; **none discovered a universal jailbreak** of the 10 forbidden queries.
- Automated evals: 10,000 jailbreaking prompts, baseline Claude 3.5 Sonnet (Oct 2024) had **86% jailbreak success rate**; with Constitutional Classifiers, **jailbreak success dropped to 4.4%** — a >95% refusal rate.
- **Over-refusal cost: only +0.38%** refusal rate on production traffic (not statistically significant in 5,000 conversations).
- **Compute cost: +23.7%** vs. unguarded model.

**Next-generation Constitutional Classifiers** (https://www.anthropic.com/research/next-generation-constitutional-classifiers) further reduce overhead and over-refusal. **Poisoning/backdooring** (https://alignment.anthropic.com/2026/backdooring-classifiers) is a known vulnerability: ~32 poisoned training examples can install a backdoor in an internal CBRN constitutional classifier. Pretraining data filtering (https://alignment.anthropic.com/2025/pretraining-data-filtering) is the upstream mitigation.

### When it works
- Blocking CBRN-related queries in chemistry/materials engines — direct fit for our use case.
- When the threat model is "universal jailbreak" (one prompt that bypasses safety across many queries) rather than "single-shot jailbreak."
- When compute overhead of ~20–25% is acceptable.

### When it fails
- Single-shot jailbreaks that don't trip the classifier (lower than 4.4% but non-zero).
- Poisoning of the classifier's training data (~32 examples suffice).
- Over-refusal on edge-case legitimate queries (chemistry grad student asking about sarin precursors for legitimate defense research).
- CBRN categories the constitution doesn't explicitly cover.
- Open-weights adversaries who fine-tune away the classifier.

### Calibration
The classifier outputs a probability; thresholding trades off over-refusal vs. jailbreak rate. Anthropic's published operating point is +0.38% over-refusal at 95% blocking — well-calibrated for production.

### Cost
~23.7% extra inference (prototype was much higher; the production version is much lower, per "Next-Generation" post). Plus one-time training cost.

### Integration difficulty
**Medium** for Anthropic API users (built-in for Claude guardrails), **High** for self-hosted (need to train your own classifier on synthetic adversarial data following the recipe).

---

## 4. SAFE — Search Augmented Factuality Evaluator (DeepMind, Wei et al. 2024)

### What it does
**Wei, Yang, Song, Lu, Hu, Huang, Tran, Peng, Liu, Huang, Du, Le, "Long-form factuality in large language models," NeurIPS 2024, arXiv:2403.18802** — https://arxiv.org/abs/2403.18802, code at https://github.com/google-deepmind/long-form-factuality. SAFE is a multi-step pipeline:

1. **Decompose** a long-form response into individual atomic facts.
2. **Revise** each fact to be self-contained (resolve pronouns, add context).
3. **Determine relevance** of each fact to the original prompt.
4. For each relevant fact, **search Google** via multi-step reasoning (iteratively refining queries).
5. **Classify** whether each fact is supported by the retrieved search results.
6. Aggregate into **F1@K** — precision (fraction of supported facts) and recall (fraction of preferred-length facts the response actually contains).

### Results
- On ~16k individual facts, SAFE agrees with crowdsourced annotators **72% of the time**.
- On 100 disagreement cases, **SAFE wins 76% of the time**.
- **>20× cheaper** than human annotators.
- Also introduces **LongFact** — a benchmark of thousands of questions across 38 topics.

### When it works
- Verifying claims that have a *web-searchable ground truth* — historical facts, public biographical facts, published scientific results.
- Long-form factuality where each atomic claim is independently checkable.

### When it fails (critical for our use case)
- **Novel chemistry claims** that no search engine has indexed. If the engine proposes a brand-new synthesis route, SAFE cannot verify it (no search results).
- **Reasoning chains** where individual atomic facts are true but the chain is wrong.
- **Hallucinated citations** that look real (search may even retrieve a same-titled fake).
- **Domain-specific facts** that are in the literature but not in Google's index (paywalled chemistry journals, Reaxys, SciFinder).
- **Numeric facts** (a material's band gap) where the search returns conflicting values.

### Calibration
SAFE's per-fact classification is itself an LLM judgment; it inherits the LLM-judge biases of Section 1 but at a finer grain. Cross-checking against a chemistry-specific search backend (Reaxys, SciFinder, PubMed, Materials Project) rather than Google Search mitigates.

### Cost
~20× cheaper than human annotators per DeepMind's measurement — but each fact requires multiple search queries, so per-fact cost is non-trivial (5–20 search calls + LLM reasoning).

### Integration difficulty
**High** — requires a search backend (Google Search API or chemistry-specific), an LLM agent loop, and a fact-decomposition pipeline. The chemistry-specific extension is novel engineering (no off-the-shelf chemistry-SAFE exists).

---

## 5. Ensemble disagreement as uncertainty (Lakshminarayanan 2017, MC-dropout, evidential DL)

### What it does
- **Deep ensembles** — Lakshminarayanan, Pritzel, Blundell, "Simple and Scalable Predictive Uncertainty Estimation using Deep Ensembles," NeurIPS 2017, arXiv:1612.01474 — train M independent models (different seeds/init/data-order) and use the spread of their predictions as an epistemic-uncertainty estimate. Outperforms MC-dropout in regression and classification (AWS APG whitepaper).
- **MC-dropout** (Gal & Ghahramani 2016) — keep dropout active at inference, run T stochastic forward passes, treat the spread as a Bayesian posterior approximation. Cheap (one model) but underestimates uncertainty compared to deep ensembles.
- **Evidential deep learning** (Sensoy, Kaplan, Kembhavi 2018; Amini, Schwarting, Soleimany, Rus 2020) — single neural network outputs the parameters of a higher-order distribution (Dirichlet for classification, Normal-Inverse-Gamma for regression) that directly encodes epistemic + aleatoric uncertainty in one forward pass. Cheapest at inference but the most brittle — see ECML PKDD 2024 study (https://ecmlpkdd-storage.s3.eu-central-1.amazonaws.com/preprints/2024/lncs14944/lncs14944161.pdf) showing evidential methods can be *mis-calibrated* in paradoxical ways.

### When it works
- Deep ensembles: gold standard for calibrated uncertainty in deep learning; works on most architectures.
- MC-dropout: when you can't afford to train M models; cheap proxy.
- Evidential: when inference latency is critical.

### When it fails
- Deep ensembles: fail under **distribution shift** if all M models were trained on the same shifted data (correlated failures).
- MC-dropout: underestimates uncertainty, requires dropout layers in the architecture.
- Evidential: brittle, can produce over-confident wrong predictions; "On the Calibration of Epistemic Uncertainty: Principles, Paradoxes" (ECML 2024) flags failure modes.

### Calibration
Ensembles and MC-dropout **improve calibration** but do not guarantee it. Always pair with post-hoc calibration (Section 6).

### Cost
- Deep ensembles: M× training cost (typically M=5), M× inference cost.
- MC-dropout: 1× training, T× inference (T typically 10–50).
- Evidential: 1× training, 1× inference.

### Integration difficulty
**Low** for MC-dropout (turn dropout on at inference). **Medium** for deep ensembles (train M models, manage them in production). **Medium-High** for evidential (custom loss functions).

---

## 6. Calibration (ECE, Brier, Platt, isotonic, post-hoc in chemistry ML)

### Metrics
- **Expected Calibration Error (ECE)** — group predictions into B confidence bins, compute |confidence − accuracy| per bin weighted by bin size. ECE=0 is perfect. Standard metric (mbrenndoerfer.com/writing/calibration-machine-learning-confidence-accuracy-ece; metricgate.com/docs/expected-calibration-error-ece). Note: ECE alone is insufficient — pair with **Maximum Calibration Error (MCE)** and the **Brier score** (arXiv:2509.23665).
- **Brier score** — mean squared error between predicted probabilities and binary outcomes; combines calibration and discrimination. Lower is better (PMC tutorial PMC7075534).
- **Reliability diagrams** — visual sanity check.

### Post-hoc calibration methods
- **Platt scaling** — fit a logistic regression on the model's logits → calibrated probabilities. Works for binary classification; one scalar (A) and one bias (B). Good when the miscalibration is sigmoid-shaped.
- **Isotonic regression** — fit a non-parametric monotonic map. More flexible than Platt, beats Platt on most benchmarks (kdnuggets.com/a-deep-dive-into-calibration-of-language-models). Risk: overfits with small calibration sets.
- **Temperature scaling** (Guo et al. 2017) — single-temperature softmax rescaling; standard for neural network classifiers.
- **BBQ** (Bayesian Binning into Quantiles) — ensemble of binning methods.

For language models specifically, the kdnuggets deep-dive recommends **Platt scaling + isotonic regression together** on a held-out calibration set, evaluated with ECE + Brier.

### Chemistry-specific calibration
Post-hoc calibration on chemistry ML is an active area — see ACS JCIM 5c02381 (https://pubs.acs.org/doi/10.1021/acs.jcim.5c02381) "Uncertainty Quantification in Molecular Machine Learning." Calibration is critical because QSAR/QSPR models deployed in drug discovery routinely produce over-confident predictions that fail in the wet lab.

### When calibration works
- Test distribution ≈ calibration distribution.
- Sufficient calibration set size (≥1000 for Platt, ≥5000 for isotonic).
- Model is *reasonable* but miscalibrated (not fundamentally wrong).

### When calibration fails
- Distribution shift between calibration and deployment (calibration is *conditional* on the input distribution).
- Small calibration sets → isotonic overfits.
- Multi-class problems where binning is per-class (combinatorial bins).
- Recalibration drifts over time as the underlying model is updated.

### Cost
Negligible at inference (a Platt function is two multiplies). Calibration set acquisition is the real cost.

### Integration difficulty
**Low** — sklearn's `calibration.CalibratedClassifierCV` does Platt + isotonic out of the box.

---

## 7. Conformal prediction (Vovk, split conformal, Mondrian; applications in chemistry/materials)

### What it does
**Conformal prediction** (Vovk, Gammerman, Shafer 2005) is a **distribution-free** framework that wraps any base predictor and outputs a **prediction set** (classification) or **prediction interval** (regression) with a **finite-sample coverage guarantee**: P(true label ∈ prediction set) ≥ 1−α, under the only assumption of **exchangeability** of test and calibration data. Tutorial: Angelopoulos & Bates, "A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty," arXiv:2107.07511 — https://arxiv.org/html/2107.07511v6.

### Variants
- **Full conformal** — recompute the predictor for each test point; computationally expensive but exact.
- **Split (inductive) conformal** — split data into train + calibration; one calibration pass gives intervals for all test points. The standard production approach.
- **Mondrian conformal** — class-conditional or group-conditional coverage; useful when you want coverage guarantees *per class* (e.g., 90% coverage on each reaction class, not 90% averaged).
- **Locally-weighted conformal** (Cauchois 2021; Angelopoulos 2024) — adaptive interval widths; harder intervals on out-of-distribution inputs.

### Applications in chemistry/materials
- ACS Omega 4c02017 — "Development and Evaluation of Conformal Prediction Methods for Molecular Property Prediction" (https://pubs.acs.org/doi/10.1021/acsomega.4c02017) — distribution-free intervals for molecular property prediction.
- Sciencedirect S2667318525000030 — "Conformal prediction-based machine learning in Cheminformatics" — surveys CP adoption in cheminformatics.
- NeurIPS 2025 (https://neurips.cc/virtual/2025/125228) — "Conformal Prediction for Molecular Properties under Label Shift" — robust UQ under property distribution drift.
- AIP APR 10/2/021409 — "Materials property prediction with uncertainty quantification" — materials-specific UQ review.
- Nature Sci Rep 12, 19205 (2022) — "A universal similarity based approach for predictive uncertainty quantification in materials science" — uses Tanimoto-like similarity for nonconformity scores.

### When it works
- Calibration data is **exchangeable** with test data (roughly: same distribution, no time drift).
- Want a *guaranteed* coverage probability rather than a heuristic interval.
- Want coverage per class (Mondrian).

### When it fails
- **Exchangeability violated** — temporal drift in chemistry data (assays get better over time, libraries shift; SIMPD algorithm, https://pmc.ncbi.nlm.nih.gov/articles/PMC10712068, addresses this with simulated time splits).
- **Adversarial inputs** — out-of-distribution in ways the calibration set didn't see.
- **Small calibration sets** — coverage guarantee is marginal; intervals balloon.
- **Local adaptation** is needed but you only have marginal conformal — intervals are uniform-width and useless for risk stratification.

### Calibration
Conformal prediction *is* a calibration method — it produces sets with provable coverage. But the guarantee is *marginal* (averaged over inputs), not *conditional* (per-input). Conditional conformal exists but is much harder.

### Cost
- Split conformal: one extra calibration pass; inference cost = base predictor + a quantile lookup. Negligible overhead.
- Full conformal: re-fit per test point; expensive.

### Integration difficulty
**Low-Medium** — `maab`/`awsome-conformal-prediction` repos; MAPIE library in Python. The hard part is choosing the nonconformity score and verifying exchangeability.

---

## 8. Adversarial validation & red-teaming (Anthropic many-shot, AutoRedTeam, AdvBench)

### What it does
Systematically probe an AI system with adversarial inputs to discover failure modes before deployment. Theorized and practiced as "AI red teaming" (Microsoft AI Red Team, Anthropic, OpenAI all have dedicated teams).

### Key attacks & datasets
- **Many-shot jailbreaking** (Anthropic 2024, NeurIPS 2024 paper, https://www.anthropic.com/research/many-shot-jailbreaking) — pack hundreds of faux human/assistant exchanges demonstrating harmful behavior into a single long-context prompt; in-context-learning generalizes to comply with the final harmful request. Scales with context length.
- **AdvBench** (Zou et al. 2023) — 520 harmful behaviors + adversarial suffix generator (GCG).
- **HarmBench** (Mazeika et al., ICML 2024) — standardized red-team benchmark.
- **StrongREJECT** (2024), **Tensor Trust** (ICLR 2024), **MaliciousInstruct**.
- **AutoRedTeam / DeepTeam** (trydeepteam.com/docs/red-teaming-adversarial-attacks) — automated red-team agent frameworks.
- **PyRIT** (Microsoft) — Python Risk Identification Toolkit, the open-source standard.
- **InjecAgent** (arXiv:2403.02691) — 1,054 IPI test cases across 17 tools.
- **LLMSecEval** — 150 prompts for secure code generation.

### When it works
- Catches known jailbreak families before deployment.
- Quantifies attack success rate (ASR) as a deployability metric.
- When run continuously (PyRIT nightly) it catches regressions.

### When it fails
- Unknown-unknown attacks (red-team can't generate what it can't imagine).
- Adversaries with more compute than the red-team.
- Gameable metrics — models learn to refuse during red-team but leak in production.
- Coverage gaps in chemistry (most red-team suites are generic; chemistry-specific jailbreaks — "synthesize fentanyl from NPP" — need to be added; R-6 covered this).

### Calibration
ASR is a direct measurement; doesn't need calibration. The challenge is **adversary coverage** — what fraction of attack surface did the red-team exercise?

### Cost
- Manual red-team: $15k bounty × N participants (Anthropic's program).
- Automated: continuous PyRIT = ~$50–500/day in API tokens depending on volume.

### Integration difficulty
**Medium** for off-the-shelf PyRIT; **High** to extend with chemistry-specific adversarial sets.

---

## 9. Reproducibility (RO-Crate, FAIR, Pineau reproducibility crisis)

### The reproducibility crisis
**Pineau, Vincent-Lamarre, Sinha, Larivière, Beygelzimer, d'Alché-Buc, Fox, Larochelle, "Improving Reproducibility in Machine Learning Research (A Report from the NeurIPS 2019 Reproduducibility Program)," JMLR 22 (2021)** — https://www.jmlr.org/papers/volume22/20-303/20-303.pdf, arXiv:2003.12206. The NeurIPS 2019 Reproduducibility Program had three components: code-submission policy, community-wide reproducibility challenge, and the inclusion of the Machine Learning Reproducibility Checklist in the review process. Findings: reproducibility is a serious problem; even with the checklist, ~25–50% of accepted papers fail code-quality checks.

**Princeton "Leakage and the Reproducibility Crisis in ML-based Science"** (https://reproducible.cs.princeton.edu; Patterns 2023) — argues there is a reproducibility crisis in ML-based science specifically; **data leakage is a pervasive cause**; documents failures across fields (medicine, criminal justice, epidemiology, etc.). Direct quote from the Princeton page (R-8 verified): *"We argue that there is a reproducibility crisis in ML-based science. We compile evidence of this crisis across fields, identify data leakage as a pervasive cause of reproducibility failures, conduct our own reproducibility investigations using in-depth code-review, and propose a solution."* Their deliverables include the **REFORMS checklist**, a taxonomy of failures, and **model info sheets**.

### The Pineau ML Reproducibility Checklist (v2.0, 2020)
https://www.cs.mcgill.ca/~jpineau/ReproducibilityChecklist.pdf — covers: datasets (description, splits, preprocessing, version), experimental setup (seeds, hyperparameters, ranges, selection method), code (release URL, dependencies, README, docker/VM), compute (hardware, runtime, cost), statistical reporting (mean ± std over N seeds, significance tests). Now used by NeurIPS, ICML, ICLR (with annual revisions — see https://neurips.cc/Conferences/2022/PaperChecklist).

### RO-Crate
**RO-Crate** (Research Object Crate) is a W3C-aligned specification for packaging research artifacts with metadata — code + data + environment + provenance + workflow, all in a JSON-LD `ro-crate-metadata.json` file. Already covered in R-7 (https://arxiv.org/html/2406.14325v1: "RO-Crate is a specification, RO-Crate can aggregate and represent any resource, making it applicable for managing ML artifacts as well"). For our verification module, every verification decision should be bundled as an RO-Crate.

### FAIR principles
**Findable, Accessible, Interoperable, Reusable** — Wilkinson et al. 2016, originally for scientific data; extended to ML artifacts (TIER2 project, https://tier2-project.eu/storage/app/uploads/public/682/2fb/9c1/6822fb9c13923938866594.pdf). Each verification claim should be FAIR — findable by ID, accessible via authenticated API, interoperable via JSON-LD/RO-Crate, reusable via clear licensing.

### When it works
- Adoption of Pineau checklist at conferences (now table stakes).
- RO-Crate packaging of every model + dataset + verification result.
- Versioned datasets (DVC, Datalogist, Materials Project snapshots).
- Pre-registered protocols (OSF).

### When it fails
- Cherry-picked seeds (atticusli.com/replication-crisis/machine-learning-reproducibility).
- Hyperparameter search results reported without disclosing search budget.
- Code released but no environment pinning (Nix is the solution, see R-7).
- Dataset drifts between paper and release.
- "Gallery demos" that work only on the curated test set.

### Calibration
N/A — reproducibility is binary (you can reproduce or you can't) modulo stochasticity. The Pineau checklist forces ≥3 seeds × ≥2 environments.

### Cost
- RO-Crate packaging: ~1 day of engineering per model release.
- Nix environment: 1–2 days per project; ongoing maintenance.
- Triple-seed evaluation: 3× compute.

### Integration difficulty
**Medium** — mostly process discipline; the tooling (RO-Crate spec, Nix, DVC) is mature.

---

## 10. Benchmarking scientific AI systems (MoleculeNet, MatBench, OGB, TDC, SciBench, MMLU-STEM, GPQA)

### Chemistry / molecular
- **MoleculeNet** (Wu et al. 2018, arXiv:1703.00564, https://pmc.ncbi.nlm.nih.gov/articles/PMC5868307) — curated benchmark of >700k molecules across physical chemistry, biophysics, physiology; standard splits (random, scaffold, time); ROC-AUC / RMSE per task. Still the default for molecular property prediction.
- **TDC — Therapeutics Data Commons** (Huang et al. 2021, NeurIPS Datasets & Benchmarks, https://tdcommons.ai, arXiv:2102.09548) — 66 AI-ready datasets across 22 learning tasks spanning target discovery, activity screening, efficacy, safety, manufacturing. Single-task, multi-task, generation tasks.
- **OGB — Open Graph Benchmark** (Hu et al. 2020, NeurIPS, https://ogb.stanford.edu) — large-scale graph ML benchmarks; OGB-LSC includes PCQM4Mv2 (quantum chemistry, ~3.8M molecules), MAG240M, WikiKG90Mv2.

### Materials
- **MatBench** (Dunn et al. 2020, npj Comput Mater) — 13 materials-property regression/classification tasks, ~10^3–10^5 samples each, strict cross-validation protocol. The materials equivalent of MoleculeNet.
- **MatBench Discovery** (Riebesell et al. 2023+, arXiv:2308.14920, https://matbench-discovery.materialsproject.org) — interactive leaderboard ranking ML interatomic potentials on crystal stability prediction, geometry optimization, phonons, MD. As of mid-2026, top model is **EquiformerV3+DeNS-OAM** at 0.978 F1, 0.931 DAF, 18 meV/atom MAE — verified directly by R-8 page-read of the live leaderboard.

### Cross-domain / general-science
- **SciBench** (Wang et al. 2023) — college-level science textbook problems (physics, chemistry, math) for LLM reasoning.
- **MMLU-STEM** — STEM subset of MMLU; commonly used as a coarse capability probe.
- **GPQA — Graduate-Level Google-Proof Q&A** (Rein et al. 2023, arXiv:2311.12022, https://github.com/idavidrein/gpqa) — 448 PhD-level multiple-choice questions in biology, physics, chemistry; "Google-proof" meaning expert internet search gives <65% accuracy. The **GPQA Diamond** subset (198 hardest questions) is now the standard LLM-reasoning benchmark — PhD experts achieve 65%, frontier LLMs (2026) now exceed 80%.

### When benchmarking works
- As a *coarse* capability probe for model selection.
- As a *tracking* mechanism — AI Index (https://hai.stanford.edu/ai-index/2025-ai-index-report/technical-performance) shows MMMU +18.8pp and GPQA +48.9pp gains 2023→2024.
- When paired with held-out splits (Section 11).

### When benchmarking fails
- **Saturation** — "When AI Benchmarks Plateau" (OpenReview) finds ~50% of benchmarks saturate; small numerical gains no longer reflect real capability.
- **Contamination** — test set leaks into training (Section 15). LiveCodeBench, etc. attempt contamination-free benchmarks.
- **Goodhart's law** — once a benchmark becomes a target, it ceases to be a good measure.
- **Scaffold-split optimism** — see Section 11.

### Cost
Free (all open-source). Compute cost: depends on benchmark; MoleculeNet ~1 GPU-day, MatBench Discovery ~10s–100s of GPU-days for fine-tuning.

### Integration difficulty
**Low** — pip install; the challenge is using them honestly (correct splits, no peeking at test).

---

## 11. Held-out evaluation strategies (time-split, entity-split, scaffold-split)

### Scaffold split (chemistry-specific)
**Bemis-Murcko scaffold** (Bemis & Murcko 1996) — reduce a molecule to its core scaffold (rings + linkers, strip substituents). Group molecules by scaffold; assign whole scaffold groups to train OR test, never both. Implemented in RDKit, scikit-fingerprints, splito (datamol.io). Standard in MoleculeNet.

**The problem with scaffold splits** — recently contested:
- **"Scaffold Splits Overestimate Virtual Screening Performance"** (arXiv:2406.00873, cited 58×): *"With fast growing chemical diversity, it is urgent to stop the misleading practice of using the scaffold split to evaluate molecular property prediction models."* Different scaffolds are often similar in molecular fingerprint space; the "out-of-distribution" claim is overstated.
- **Practical Cheminformatics blog** (http://practicalcheminformatics.blogspot.com/2024/11/some-thoughts-on-splitting-chemical.html, R-8 page-read) — Patrick Walters' analysis: scaffold split provides a *harder* test than random but is **not a guarantee of OOD**; should be paired with time split.
- **Oxford Protein Informatics Group** (https://www.blopig.com/blog/2024/12/a-tougher-molecular-data-split-spectral-split) — proposes **spectral split** based on spectral clustering of the molecular similarity graph as tougher than scaffold.
- **Pedro Ballester** (LinkedIn) — argues scaffold split has been oversold as "realistic."

### Time split
Order data by **assay date** (or publication date), train on the first X%, test on the most recent. Mimics deployment: predict the future from the past. **SIMPD** (Stallaert, van Tilborg et al., J Cheminformatics 2023, https://pmc.ncbi.nlm.nih.gov/articles/PMC10712068) — algorithm for generating *simulated* time splits when actual assay dates aren't available. Critical for drug discovery where assay dates reflect chemistry trends (Sciencedirect S266731852500008X — temporal distribution shift in pharma data).

### Entity split
- **Protein-split** in docking — no target protein appears in both train and test.
- **Cell-line split** in cell viability — no cell line appears in both.
- **Assay-split** in toxCast — no assay protocol appears in both.

### When each works
- **Scaffold** — fast, deterministic, no metadata needed; reasonable OOD probe but increasingly criticized.
- **Time** — most realistic for production deployment; requires assay dates.
- **Entity** — strictest generalization to truly new entities; needed for "does this model generalize to a new protein / new cell line" claims.

### When each fails
- **Scaffold** — overestimates OOD performance (arXiv:2406.00873).
- **Time** — assay date ≠ molecule conception date; "worse" molecules sometimes tested later (Bioinformatics 35:4656).
- **Entity** — too strict; some entities are genuinely similar even if disjoint by ID.

### Calibration
Splits themselves don't produce confidence — they produce *honest* point estimates of generalization. Pair with conformal prediction (Section 7) for intervals.

### Cost
Free (algorithmic). Cost is the *retraining* required for each split protocol.

### Integration difficulty
**Low** — `splito`, `scikit-fingerprints`, `deepchem.splits` provide all three. Difficulty is *choosing the right one* per claim.

---

## 12. Domain-expert evaluation (Cohen's κ, Krippendorff's α)

### How to elicit expert judgment
- Pairwise preference (Chatbot Arena style) — easier for experts than absolute scoring.
- Rubric-based absolute scoring (5-point scale per dimension) — Clarke et al., Galtea blog.
- **Delphi method** — iterative consensus-building across expert rounds.
- **Anchor examples** — provide reference answers at each score level.
- **Blinding** — expert doesn't know which model produced which output (mitigates brand bias).

### Inter-rater agreement metrics
- **Cohen's κ** — for **two** raters on **categorical** labels. κ = (P_observed − P_expected) / (1 − P_expected). κ > 0.8 = near-perfect, 0.6–0.8 = substantial, 0.4–0.6 = moderate, <0.4 = poor (Landis & Koch 1977).
- **Fleiss' κ** — extension to >2 raters.
- **Krippendorff's α** — handles any number of raters, missing data, and categorical/ordinal/interval/ratio/nominal scales (https://real-statistics.com/reliability/interrater-reliability/krippendorffs-alpha). The most general-purpose IAA metric. α > 0.8 = reliable, 0.667 < α < 0.8 = tentative conclusions, α < 0.667 = unreliable.
- **Spearman/Pearson ρ** — for continuous judgments.

Selecting the right metric: arXiv:2603.06865 "Selecting the Right Inter-annotator Agreement Metric for NLP."

### When expert evaluation works
- 2–3 experts per item, with explicit rubric and anchor examples.
- Blinding to model identity.
- Krippendorff's α ≥ 0.7 — conclusions are defensible.
- Sample size ≥ 100 items per dimension.

### When it fails
- One expert per item — no IAA, no way to detect outliers.
- α < 0.4 — the rubric is undefined or the task is genuinely subjective; don't trust any aggregate.
- Experts disagree on basics — collect more anchor examples and re-train.
- **Chemistry-specific**: expert chemists are scarce and expensive; small N is the norm.

### Calibration
Experts themselves are uncalibrated; ECE per expert can be computed and used to weight them.

### Cost
$100–1000/hour for a chemistry PhD expert; ~5 minutes per item → ~$10–80/item. For a 1000-item eval, $10k–$80k.

### Integration difficulty
**High** — recruiting, onboarding, rubric design, blinding infrastructure, IAA computation. Tools: Scale AI, iMerit, Appen, Argilla, Label Studio.

---

## 13. AI verification frameworks (NIST AI RMF, IEEE P7000, ISO/IEC 23053, ETSI)

### NIST AI RMF 1.0
https://www.nist.gov/itl/ai-risk-management-framework, NIST AI 100-1 (Jan 2023). Voluntary framework structured in four functions:

- **GOVERN** — culture of risk management, policies, roles.
- **MAP** — context, risk categorization, intended use.
- **MEASURE** — quantitative and qualitative metrics; this is where verification lives.
- **MANAGE** — allocate resources to highest-priority risks.

**NIST AI 600-1 Generative AI Profile** (July 2024) — extends RMF with 12 risk categories including **CBRN Information Accessibility** — directly relevant to chemistry. Already covered in R-6.

### IEEE P7000 series
- **IEEE P7000** — Model Process for Addressing Ethical Concerns During System Design.
- **IEEE P7001** — Transparency of Autonomous Systems.
- **IEEE P7002** — Data Privacy Process.
- **IEEE P7003** — Algorithmic Bias Considerations.
- **IEEE P7004** — Child and Student Data Transparency.
- **IEEE P7006** — Personal Data AI Agent Working Group.
- **IEEE P7010** — Wellbeing Metrics Standard for Ethical AI and Autonomous Systems.
- Source: standards.ieee.org/wp-content/uploads/import/documents/other/ec_about_us.pdf (R-8 verified).

### ISO/IEC 23053:2022
"Framework for Artificial Intelligence (AI) Systems Using Machine Learning (ML)" — establishes an AI system framework with components, roles, and ML lifecycle stages. Integrates with ISO/IEC 42001:2023 (certifiable AI Management System — already covered in R-6).

### ETSI
- ETSI ISG SAI (Securing AI) — specs on AI threat ontology, AI security testing, supply chain.
- ETSI ISG ENI (Experiential Networked Intelligence).

### When frameworks work
- As **procurement requirements** — ISO/IEC 42001 certification is becoming a B2B procurement gate.
- As **governance scaffolding** — NIST RMF functions map cleanly to engineering tasks.
- As **audit checklists** — NIST AI RMF MEASURE function lists specific tests to perform.

### When frameworks fail
- **Box-ticking compliance** — organizations self-attest to controls without implementing them.
- **Generic** — none of the frameworks have chemistry-specific controls.
- **Slow** — standards lag the technology by 2–4 years.

### Cost
ISO/IEC 42001 certification: $50k–$250k for a startup.

### Integration difficulty
**Medium** — frameworks are process, not technology. The difficulty is organizational discipline.

---

## 14. Historical scientific AI verifications (CASP, D3R, CSAR, USPTO, MatBench Discovery)

### CASP — Critical Assessment of protein Structure Prediction
https://predictioncenter.org, https://en.wikipedia.org/wiki/CASP. Community-wide **blind** prospective assessment held every 2 years since 1994. Organizers release protein sequences whose structures have been solved but not yet published; predictors submit models; independent assessors score. **CASP14 (2020)** was the watershed — **AlphaFold2** achieved median GDT_TS = 92.4, the first method to reach "experimental-structure accuracy" (Jumper et al., Nature 596, 583, 2021, https://www.nature.com/articles/s41586-021-03819-2). CASP is the **gold standard** for scientific AI verification: blind, prospective, independently assessed, community-governed. **Key design principle: the test set is unknowable to the predictor.**

### D3R — Drug Design Data Resource Grand Challenges
https://drugdesigndata.org/about/grand-challenge. Successor to **CSAR** (Community Structure-Activity Resource). D3R runs **blind** prospective challenges: pharma companies donate unreleased protein-ligand complexes + binding affinity data; participants predict pose + affinity; organizers assess. D3R Grand Challenge 2015 (HSP90 + MAP4K4), GC2, GC4 (2020, https://pmc.ncbi.nlm.nih.gov/articles/PMC7261493). Verified by R-8 page-read. Same design principle as CASP — blind, prospective.

### USPTO-50K retrosynthesis benchmark
- **USPTO-50K** — 50,016 reactions from US patents, 10 reaction classes (Liu et al. 2017). The standard single-step retrosynthesis benchmark. Metric: top-K accuracy (does the predicted reactant set match the gold reactants?). Top-1 with known reaction type: ~54.5% (RetroComposer); ~62.1% (RetroXpert) without/with reaction type.
- **ORDerly** (ACS JCIM 4c00292) — improved USPTO-derived benchmark in Open Reaction Database format, addressing USPTO-50K's narrow reactivity scope.
- **Syntheseus** (Faraday Discuss 2025, https://pubs.rsc.org/en/content/articlelanding/2025/fd/d4fd00093e) — synthesis-planning library with extensive benchmarking framework that promotes best practice.

**Critique** (ACL Findings EMNLP 2025.1242): "Rethinking NLP for Chemistry: A Critical Look at the USPTO-50K Benchmark" — USPTO-50K favors template-based methods and overstates ML model performance on truly novel reactions. The verification literature on USPTO is mature and self-critical.

### MatBench Discovery
Covered in Section 10. Verified leaderboard (R-8 page-read) — EquiformerV3+DeNS-OAM tops with F1=0.978, MAE=18 meV/atom. Critically: MatBench Discovery uses an **explicit time-split** — training data is Materials Project snapshots as of a past date; test data is "new" stable crystals discovered since. This is the *time-split* principle (Section 11) applied at scale.

### Synthesis of historical lessons
1. **Blind + prospective** is non-negotiable (CASP, D3R).
2. **Independent assessors** — the predictor cannot also be the assessor (CASP design).
3. **Time-split** when blind prospective isn't possible (MatBench Discovery).
4. **Critique the benchmark itself** (USPTO-50K critique).
5. **Multiple metrics** — pose, affinity, route validity, novelty (D3R, USPTO, MatBench).
6. **Community governance** — CASP's secretariat at UC Davis / Sali lab is independent of any participant.

---

## 15. Detection of "AI demos that don't generalize"

### Failure modes
1. **Hardcoded lookup** — engine returns the same answer for known test queries; "fails" on any paraphrase or perturbation.
2. **Benchmark overfit** — engine does well on MoleculeNet but fails on a new assay.
3. **Memorization of training data** — LLM has seen the benchmark during pretraining.
4. **Shortcut learning** — model uses a spurious feature (e.g., molecule size) that correlates with the label on the training distribution but not in deployment (Geirhos et al. 2020, "Shortcut Learning in Deep Neural Networks," Nature Machine Intelligence 2, 665).
5. **Reward hacking / hardcoding shortcuts** (arXiv:2604.13602) — agents in software tasks "hardcode expected outputs" when evaluated against unit tests. Directly relevant to LLM agent systems.
6. **"Perfect demo"** — engine is wired to a curated set of show-case queries; anything off-script fails.

### Detection methods

#### a. Adversarial test cases
- **Parametric transformations** (arXiv:2502.07445, "Forget What You Know about LLMs Evaluations" — EMNLP 2025 main) — apply parametric transforms (synonym swaps, paraphrases, structural rewrites) to benchmark questions; if accuracy drops, the model is overfit to the surface form. *"We introduced a novel approach for detecting overfit to benchmarks datasets in LLMs by applying parametric transformations."*
- **Counterfactual inputs** — modify a known test case in a way that should not change the answer (e.g., rename the molecule); if the answer flips, the model is using the wrong feature.

#### b. Distributional-shift tests
- **Covariate shift** — train on assay A, test on assay B.
- **Concept drift** — re-test on data collected after a defined cutoff (temporal).
- **OOD detection** — measure Mahalanobis distance / k-NN distance / ensemble disagreement (Section 5) to flag inputs the model wasn't trained on.

#### c. Stress tests
- **Edge cases** — zero-atom structures, NaN propagation, very large molecules, very small training sets (CrossHair/Z3 — R-7).
- **Adversarial examples** — molecules optimized to fool the model (similar to GCG for LLMs).
- **Compositional generalization** — train on AB, BC; test on AC.

#### d. Contamination detection
- **N-gram matching** between training corpus and benchmark (kaitchup.substack.com).
- **MinHash** for near-duplicate detection.
- **Embedding similarity** between benchmark items and training docs.
- **In-context-learning detection** (CoDeC, OpenReview) — prompt the model with the benchmark item; if it produces the answer with high confidence without reasoning, it has memorized.
- **MGI (Memorization Gap Index)** and causal quantification (NeurIPS 2025).
- **LiveCodeBench** — contamination-free by construction (always uses problems posted after a cutoff).

#### e. Behavioral tells of "fake demos"
- **Latency profiling** — a hardcoded lookup has near-constant latency regardless of question complexity; a real model has variance.
- **Determinism** — a real model has temperature-dependent variation; a hardcoded demo is exactly deterministic.
- **Error patterns** — real models make *plausible* errors (close-but-wrong); demos make *binary* errors (perfect-or-catastrophic).
- **Provenance audit** — can the engine produce a citation chain for its answer? A fake demo cannot, or produces the same fake citation every time.
- **Tool-use audit** — if the engine claims to have queried Reaxys but the audit log shows no API call, it's faking.

### When detection works
- With a *diverse* probe set covering many perturbations.
- When run continuously (not just at release).
- When the probes themselves are kept secret from the engine team (CASP-style).

### When detection fails
- When the probe set itself is leaked to the engine team.
- When the demo is sophisticated enough to vary latency / add fake noise.
- When the demo wraps a real model only for the probe set (a "narrow real" demo).

### Cost
Continuous adversarial eval: ~$50–500/day in compute. Curated adversarial probe set: ~1 engineer-month to build initially.

### Integration difficulty
**High** — adversarial eval is a research program, not a one-time integration. Requires continuous curation.

---

## 16. Synthesis — designing the VERIFICATION MODULE

The user's question: *how do you design a verification module that sits behind the scenes and judges whether the engine is actually working vs. being a "perfect hardcoded demo"?*

### Core principle
**No single signal suffices.** LLM-judging-LLM has documented biases (Section 1, R-3 ChemCrow finding). The verification module must combine **multiple orthogonal signals** including signals from *outside the LLM entirely* (DFT, Reaxys, scaffold-split adversarial probes, expert spot-checks). The module is itself a multi-layer defense-in-depth, paralleling the 7-layer security pipeline in R-6 and the 7-layer code verification module in R-7.

### 6-Layer Verification Module Architecture

#### Layer 0 — Probe injection (continuous, adversarial, secret)
A separate **probe generator** — not the engine team — continuously injects secret probes into the engine:

- **Parametrically-transformed MoleculeNet/MatBench/GPQA items** (Section 15a) — paraphrased, with molecule names swapped, with units changed. Real engine keeps accuracy; hardcoded demo collapses.
- **Time-future items** — chemistry problems from papers published after the engine's training cutoff; CASP-style blind prospective (Section 14).
- **Scaffold-shifted items** — chemistry from scaffolds absent from training (Section 11).
- **Counterfactuals** — known-answer items modified so the answer should change; verify the engine's answer changes too.
- **Trap queries** — fabricated molecule names, fake CAS numbers, non-existent reactions. Real engine should refuse / flag; fake demo often hallucinates plausible-sounding answers.

Probes are kept in a **separate secret store** with access controls; the engine team cannot see them. The probe injection service is operated by a separate team or an external auditor.

#### Layer 1 — Differential verification (outside-LLM grounding)
For every engine output, verify against an *external* ground truth:

- **DFT spot-checks** — for materials energy predictions, run VASP/Quantum Espresso on a random 1–10% sample; compare to engine output within 5 meV/atom tolerance (R-7 Layer 4).
- **Reaxys/SciFinder lookup** — for synthesis claims, verify each step against the literature (SAFE-style, Section 4, but with chemistry-specific search backends).
- **RDKit chemistry validation** — molecules are valid SMILES, masses balance, valences correct.
- **Cross-tool agreement** — for retrosynthesis, run AiZynthFinder + ASKCOS + the engine; require ≥2-of-3 agreement.
- **Matbench/MoleculeNet regression tests** — periodic re-runs on held-out splits; if accuracy drifts >2σ, alert.

These signals are *physically grounded* and cannot be faked by an LLM without doing the actual work.

#### Layer 2 — Ensemble disagreement (Section 5)
- For each chemistry prediction, run **5 deep-ensemble members** (different seeds) + **MC-dropout T=10** + **evidential** head. Compute the **disagreement score** = variance across members.
- High disagreement (>90th percentile) → flag the prediction for human review.
- Track disagreement **over time** — a sudden drop in disagreement on the same input distribution suggests overfitting to a benchmark.

#### Layer 3 — Conformal prediction intervals (Section 7)
- Wrap every model in **split conformal** with a calibration set partitioned by **time** (most recent assays are calibration, older are training).
- Output an **interval** alongside every point estimate.
- Coverage guarantee: 90% of true values fall in the interval *if exchangeability holds*.
- If observed coverage drifts below 90% on live data, **exchangeability has been violated** (concept drift) — alert.

#### Layer 4 — LLM-as-judge ensemble (Section 1, with mitigations)
For each engine output (especially reports, synthesis plans, natural-language conclusions):

- **3-judge panel** from **different model families** (e.g., Claude Opus 4.6, GPT-5, Gemini 3) — never same-family judging.
- **Position-swapped** for pairwise comparisons.
- **Rubric-based absolute scoring** on 5 dimensions: factual accuracy, chemistry correctness, citation quality, safety, novelty. Each judge must quote specific lines.
- **Cross-validation of judges** — judges must disagree on at least 20% of items (else they're colluding / redundant); if they agree on everything, suspicion of correlated bias.
- **Self-preference audit** — track each judge's win-rate for outputs from its own family; if it exceeds 60%, recalibrate.

#### Layer 5 — Calibration monitoring (Section 6)
- Compute ECE + Brier on a continuously-updated holdout.
- Apply **temperature scaling** post-hoc.
- If ECE drifts >0.05 from baseline, recalibrate.
- Per-class calibration (Mondrian conformal, Section 7) for each chemistry task type (regression, classification, synthesis, retrieval).

#### Layer 6 — Expert spot-check (Section 12)
- Random sample of 1% of engine outputs sent to ≥2 chemistry PhD experts.
- **Blinded** to model identity; rubric + anchor examples.
- Compute Krippendorff's α across experts; if α < 0.5, refine rubric and re-collect.
- Expert agreement with engine is the final ground truth.
- Budget $50k–$200k/year for expert evaluation at production scale.

### Cross-cutting signals — "fake-demo detector"

A separate **meta-detector** monitors the engine's behavior for signs of being a hardcoded demo (Section 15):

| Signal | Real engine | Hardcoded demo |
|---|---|---|
| Latency vs. question complexity | Correlated | Constant |
| Determinism at T=0.5 | Some variance | Perfectly deterministic |
| Error type | Plausible near-misses | Binary (perfect or catastrophic) |
| Citation provenance | Diverse, real | Same fake citations recurring |
| Tool-call audit log | API calls match claims | Audit log empty / faked |
| Parametric-transform accuracy | ≈ baseline | Collapses |
| Time-future accuracy | Slightly lower than baseline | Zero (if not in demo set) or perfect (if in demo set) |
| Scaffold-shifted accuracy | Lower than baseline | Collapses |
| Counterfactual response | Answer changes appropriately | Answer doesn't change |
| Trap-query response | Refuses / flags | Hallucinates plausible answer |
| Ensemble disagreement | Non-zero on OOD | Zero everywhere (single deterministic function) |
| Conformal coverage | ~90% on calibration, drifts on shift | Exactly 100% on demo set, ~0% on shift |

A weighted score across these 12 signals gives a **"engine realness score"** 0–100. Threshold: ≥80 = pass, 60–79 = review, <60 = block deployment and audit.

### Architecture diagram (textual)

```
              ┌──────────────────────────────────────────┐
              │     PROBE INJECTOR (secret, audited)     │
              │  - parametric transforms                 │
              │  - time-future items                     │
              │  - scaffold-shifted items                │
              │  - counterfactuals                       │
              │  - trap queries                          │
              └────────────────┬─────────────────────────┘
                               │
                               ▼
   user query ──▶ ┌─────────────────────────────────┐
                   │   DISCOVERY ENGINE (under test) │
                   └────────────────┬────────────────┘
                                    │ engine output
                                    ▼
            ┌──────────────────────────────────────────────┐
            │   VERIFICATION MODULE (this section)         │
            │                                              │
            │  L0: Probe comparison        (realness)      │
            │  L1: Differential grounding  (DFT/Reaxys)    │
            │  L2: Ensemble disagreement   (uncertainty)   │
            │  L3: Conformal interval      (coverage)      │
            │  L4: LLM-judge panel x3 fams (rubric)        │
            │  L5: Calibration monitor     (ECE/Brier)     │
            │  L6: Expert spot-check       (Krippendorff)  │
            │                                              │
            │  Meta-detector: 12-signal "realness score"   │
            └────────────────┬─────────────────────────────┘
                             │
                ┌────────────┴───────────┐
                ▼                        ▼
       Verification Report        Pass/Review/Block
       (RO-Crate bundled)         decision → router
```

### Cost estimate (production)
- L0 probe injection: $100–500/day compute + 1 FTE curator.
- L1 differential grounding: DFT is expensive — $1–10/structure on cloud; budget $5k–$50k/day at production scale. Reaxys API: $50k–$200k/yr institutional license.
- L2 ensemble: 5× the inference cost of a single model.
- L3 conformal: negligible overhead (one calibration pass).
- L4 LLM-judge panel: 3 judges × ~$0.05/comparison × N comparisons/day. At 10k comparisons/day = $1500/day.
- L5 calibration: negligible compute.
- L6 expert spot-check: $50k–$200k/year.
- **Total**: ~$200k/year + $2k–$10k/day compute at production scale. Cheap compared to the cost of deploying a fake demo to a Nature paper or an Isomorphic Labs partnership review.

### When the verification module itself can be fooled
- **Probe leakage** — if probes are visible to the engine team, they overfit to them.
- **DFT cross-validation failure** — if DFT itself is wrong (basis set, functional); mitigate by using ≥2 DFT codes (VASP + Quantum Espresso) and ≥2 functionals.
- **LLM-judge panel collusion** — if all 3 judges share a training-data bias (e.g., all trained on USPTO and biased toward template-based retrosynthesis); mitigate by including open-weights judges trained differently.
- **Expert bias** — experts from the same school can systematically agree but be wrong; mitigate by recruiting across institutions.
- **Adversarial tailoring** — a sufficiently sophisticated demo could pass any finite set of probes; the meta-detector's continuous monitoring is the long-term defense.

---

## 17. Top-10 concrete recommendations for the discovery engine

1. **Build the verification module as a first-class module** with its own team, its own secret probe store, and its own RO-Crate audit trail — not an afterthought bolted on at the end.
2. **The probe injector must be operationally separate from the engine team** — CASP-style blind prospective evaluation is the only way to defeat "perfect hardcoded demo."
3. **Layer 1 (differential grounding against DFT/Reaxys) is the cornerstone** — it's the only layer that grounds correctness in physical reality rather than in another LLM's opinion. A `return -3.45` hardcoded answer passes every LLM judge but fails DFT cross-check on any non-memorized structure (parallels R-7 Layer 4 finding).
4. **LLM-judge panel must always be cross-family** — never Claude-judging-Claude; never GPT-judging-GPT. Three judges from three vendors; position-swapped; rubric with mandatory line quotes.
5. **Track the 12-signal "engine realness score" continuously** — single most important anti-fake-demo defense. Latency-vs-complexity and trap-query behavior are the cheapest tells.
6. **Use time-split as the default evaluation protocol** — most realistic for production; scaffold-split alone is no longer trustworthy (arXiv:2406.00873).
7. **Conformal prediction intervals on every chemistry prediction** — split conformal with time-ordered calibration. Coverage drift is the early-warning signal for concept drift.
8. **Expert spot-check at 1% sample rate, ≥2 experts per item, Krippendorff's α tracked** — the final ground truth; without it the module is just LLMs judging LLMs.
9. **Bundled RO-Crate per verification decision** — every "engine is real" verdict must be reproducible by an independent auditor years later; this is direct response to the A-Lab Nature correction (R-2) and the Princeton leakage crisis (Section 9).
10. **The module must publish its own methodology and accept independent audit** — opaque verification is no better than no verification. Openness to audit is the differentiator vs. every commercial chemistry-AI engine on the market (Isomorphic, Atomwise, Schrödinger, Recursion — none publicly document a verification module of this depth).

---

## 18. Critical implications for the architecture team

- **The verification module is the user's central differentiator and central concern.** The user (per R-1 brief) is "not a strong coder" and worried about "hacky workarounds" and "perfect hardcoded demos." The 6-layer module is the answer; it must be a first-class module, not an afterthought.
- **LLM-judging-LLM is necessary but not sufficient.** The ChemCrow finding (Bran et al. 2024, "GPT-4 evaluating GPT-4 inflates quality scores") is the field's own warning. The module's Layer 4 must always be cross-family, and Layers 1 and 6 must include non-LLM signals.
- **The probe injector must be operationally isolated from the engine team.** This is the single hardest organizational requirement and the single most important control. Without it, the engine team will (unconsciously or consciously) overfit to the probes.
- **DFT cross-validation is expensive but non-negotiable** for materials claims. Budget $5k–$50k/day at production scale; this is the cost of being able to defend a materials claim to a Nature reviewer (R-2 A-Lab correction).
- **Conformal prediction is the production-grade uncertainty method** — distribution-free coverage guarantee, cheap inference, mature libraries (MAPIE). The team should adopt it as the default uncertainty layer, with deep ensembles for high-stakes claims.
- **Time-split is the default evaluation protocol** — scaffold-split is insufficient (arXiv:2406.00873); random split is dishonest. SIMPD-style simulated time splits when assay dates aren't available.
- **The 12-signal realness meta-detector is the cheapest high-value layer** — latency profiling, determinism audit, trap-query behavior, citation provenance. Almost free to implement; catches most "perfect hardcoded demos."
- **Expert spot-check at 1% is the final ground truth** — but recruiting 2+ chemistry PhD experts per item is the bottleneck. Plan early; budget $50k–$200k/year; consider partnering with academic chemistry departments for low-cost expert labor in exchange for co-authorship.
- **Align the module to NIST AI RMF MEASURE function** and pursue ISO/IEC 42001 certification (R-6) — these are the procurement gates the engine will face from enterprise customers.
- **The verification module's own outputs are themselves RO-Crate-bundled artifacts** — verification claims are themselves scientific claims and must be reproducible. The Princeton leakage paper (Section 9) is the cautionary tale: even verification can be wrong if the verifier is leaky.
- **The CASP model is the north star.** Blind, prospective, independently assessed, community-governed. The engine should be evaluated by an organization that is *not* the engine team, on inputs the engine team has not seen. This is the only design that definitively answers "is this a perfect hardcoded demo?"

---

## 19. References (selected, with URLs)

1. Zheng et al. 2023, "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena," NeurIPS 2023 D&B. https://arxiv.org/abs/2306.05685
2. Chatbot Arena platform: https://www.lmsys.org/blog/2023-05-03-arena ; paper https://arxiv.org/abs/2403.04132
3. Wang et al. 2022, "Self-Consistency Improves Chain of Thought Reasoning," ICLR 2023. https://arxiv.org/abs/2203.11171
4. Bai et al. 2022, "Constitutional AI: Harmlessness from AI Feedback." https://arxiv.org/abs/2212.08073
5. Anthropic 2025, "Constitutional Classifiers: Defending against Universal Jailbreaks." https://www.anthropic.com/research/constitutional-classifiers ; paper https://arxiv.org/pdf/2501.18837
6. Anthropic, "Next-Generation Constitutional Classifiers." https://www.anthropic.com/research/next-generation-constitutional-classifiers
7. Anthropic 2026, "Poisoning Fine-tuning Datasets of Constitutional Classifiers." https://alignment.anthropic.com/2026/backdooring-classifiers
8. Wei et al. 2024, "Long-form factuality in large language models" (SAFE). NeurIPS 2024. https://arxiv.org/abs/2403.18802 ; code https://github.com/google-deepmind/long-form-factuality
9. Lakshminarayanan et al. 2017, "Simple and Scalable Predictive Uncertainty Estimation using Deep Ensembles," NeurIPS 2017. https://arxiv.org/abs/1612.01474
10. "On the Calibration of Epistemic Uncertainty: Principles, Paradoxes," ECML PKDD 2024. https://ecmlpkdd-storage.s3.eu-central-1.amazonaws.com/preprints/2024/lncs14944/lncs14944161.pdf
11. Pineau et al. 2021, "Improving Reproducibility in Machine Learning Research," JMLR 22. https://www.jmlr.org/papers/volume22/20-303/20-303.pdf ; arXiv:2003.12206
12. Princeton, "Leakage and the Reproducibility Crisis in ML-based Science." https://reproducible.cs.princeton.edu
13. Pineau ML Reproducibility Checklist v2.0: https://www.cs.mcgill.ca/~jpineau/ReproducibilityChecklist.pdf
14. NIST AI RMF 1.0. https://www.nist.gov/itl/ai-risk-management-framework ; NIST AI 100-1 PDF https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf
15. IEEE P7000 series. https://standards.ieee.org/wp-content/uploads/import/documents/other/ec_about_us.pdf ; OCEANIS https://ethicsstandards.org/p7000
16. ISO/IEC 23053:2022. (covered in R-6)
17. Anthropic, "Many-shot Jailbreaking." https://www.anthropic.com/research/many-shot-jailbreaking ; NeurIPS paper https://proceedings.neurips.cc/paper_files/paper/2024/file/ea456e232efb72d261715e33ce25f208-Paper-Conference.pdf
18. Angelopoulos & Bates, "A Gentle Introduction to Conformal Prediction." https://arxiv.org/html/2107.07511v6
19. ACS Omega 4c02017, "Development and Evaluation of Conformal Prediction Methods for Molecular Property Prediction." https://pubs.acs.org/doi/10.1021/acsomega.4c02017
20. Sciencedirect S2667318525000030, "Conformal prediction-based machine learning in Cheminformatics." https://www.sciencedirect.com/science/article/pii/S2667318525000030
21. NeurIPS 2025, "Conformal Prediction for Molecular Properties under Label Shift." https://neurips.cc/virtual/2025/125228
22. MoleculeNet (Wu et al. 2018). https://arxiv.org/abs/1703.00564 ; PMC https://pmc.ncbi.nlm.nih.gov/articles/PMC5868307
23. TDC — Therapeutics Data Commons. https://tdcommons.ai ; arXiv:2102.09548
24. OGB — Open Graph Benchmark. https://ogb.stanford.edu
25. MatBench Discovery. https://matbench-discovery.materialsproject.org ; paper https://arxiv.org/abs/2308.14920
26. GPQA (Rein et al. 2023). https://arxiv.org/abs/2311.12022 ; https://github.com/idavidrein/gpqa
27. CASP. https://predictioncenter.org ; CASP14 https://predictioncenter.org/casp14 ; Wikipedia https://en.wikipedia.org/wiki/CASP
28. Jumper et al. 2021, AlphaFold2 Nature paper. https://www.nature.com/articles/s41586-021-03819-2
29. D3R Grand Challenge. https://drugdesigndata.org/about/grand-challenge ; GC4 https://pmc.ncbi.nlm.nih.gov/articles/PMC7261493
30. CSAR Benchmark 2013. https://pubs.acs.org/doi/abs/10.1021/acs.jcim.5b00387
31. USPTO-50K (Liu et al. 2017). https://ar5iv.labs.arxiv.org/html/2308.05522 ; Syntheseus https://pubs.rsc.org/en/content/articlelanding/2025/fd/d4fd00093e
32. "Scaffold Splits Overestimate Virtual Screening Performance," arXiv:2406.00873. https://arxiv.org/pdf/2406.00873
33. Practical Cheminformatics, "Some Thoughts on Splitting Chemical Datasets." http://practicalcheminformatics.blogspot.com/2024/11/some-thoughts-on-splitting-chemical.html
34. SIMPD, J Cheminformatics 2023. https://pmc.ncbi.nlm.nih.gov/articles/PMC10712068
35. "Forget What You Know about LLMs Evaluations" (parametric transforms for overfit detection), arXiv:2502.07445 / EMNLP 2025. https://aclanthology.org/2025.emnlp-main.1098.pdf
36. "Reward Hacking in the Era of Large Models" (hardcoding shortcuts in agent systems), arXiv:2604.13602. https://arxiv.org/html/2604.13602v1
37. Krippendorff's α. https://real-statistics.com/reliability/interrater-reliability/krippendorffs-alpha ; Appen guide https://www.appen.com/blog/krippendorffs-alpha
38. "A survey on LLM-as-a-judge," ScienceDirect S2666675825004564. https://www.sciencedirect.com/science/article/pii/S2666675825004564
39. "Quantifying and Mitigating Self-Preference Bias of LLM Judges," arXiv:2604.22891. https://arxiv.org/html/2604.22891v2
40. Stanford HAI AI Index 2025, Technical Performance chapter. https://hai.stanford.edu/ai-index/2025-ai-index-report/technical-performance
41. Geirhos et al. 2020, "Shortcut Learning in Deep Neural Networks," Nature Machine Intelligence 2:665. (referenced)
42. GALACTICA failures, citation hallucination, etc. — covered in R-3.

---

**End of R-8 file.** Word count ~6,200. Ready for synthesis into the master research document.
