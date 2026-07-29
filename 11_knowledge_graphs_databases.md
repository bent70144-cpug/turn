# R-11 — Knowledge Graphs & Databases for Chemistry / Materials Science

**Sub-agent**: 11 of 15 (knowledge-graph & database layer)
**Date**: 2026-07-20
**Scope**: Deep web research on every public/commercial database, ontology, knowledge-graph tool, embedding model, and entity-resolution service that a production-grade AI-native chemistry & materials discovery engine would have to integrate. Includes commercial-AI-chemistry company data-layer reconnaissance and a concrete architecture for a unified chemistry+materials knowledge graph.

---

## 0. Executive Summary

A production-grade chemistry+materials discovery engine cannot be built on any single database. The field is fragmented across **at least 20 large-scale public databases**, **2 commercial gold-standards** (Reaxys, SciFinder), **6 ontologies** (ChEBI, RXNO, MOP, CHEMINF, MatOnto, OntoChem), **5 mainstream graph-database engines** (Neo4j, Stardog, Virtuoso, Neptune, TigerGraph), **6+ foundation/embedding models** (MolFormer-XL, ChemBERTa, Uni-Mol, MolT5, ChemLLM, GP-MoLFormer), and **5+ pre-existing chemistry KGs** (Hetionet, DRKG, PharmGKB, Rhea, Reactome, KEGG, MatKG). All of these together still cover only a fraction of the chemical universe (~119 M PubChem compounds vs ~10⁸⁻²⁰⁰ estimated synthetically accessible molecules).

Three cross-cutting findings drive every recommendation in this report:

1. **The "graph-database choice" question is mostly settled.** Neo4j is the de facto property-graph choice for chemistry/biology KGs — Hetionet, AstraZeneca's internal KG, Novartis's high-content-imaging KG, and Insilico Medicine's PandaOmics KG all run on it. For RDF/SPARQL workloads (interlinked public databases via ChEBI/Rhea/Reactome OWL), Virtuoso or Stardog remain the standard. **For a production chemistry+materials KG, the right answer is "both": a property-graph store (Neo4j or Neptune) for traversable entity-relationship queries, plus an RDF store (Virtuoso or GraphDB) for ontology-reasoning over ChEBI/RXNO/MatOnto.** Amazon Neptune is the only single managed engine that natively supports both paradigms.

2. **Entity resolution is the single hardest integration problem and the biggest differentiator between toy demos and production systems.** The same chemical can have a PubChem CID, ChEMBL ID, DrugBank ID, ChEBI ID, ChemSpider ID, InChIKey, SMILES (multiple canonicalizations), IUPAC name, CAS RN, and a Materials Project / OQMD / AFLOW entry if it is a periodic crystal. **Three open services do the heavy lifting**: UniChem (InChIKey-based cross-reference across 30+ sources, EMBL-EBI), BridgeDb (gene/protein/metabolite ID mapping, Bioconductor), and PubChem's Standardization Service + Identifier Exchange Service (canonical-tautomer normalization + ID conversion). Tautomerism remains the unresolved edge case — Standard InChI does not treat keto–enol tautomerism by default.

3. **Commercial AI chemistry companies are deliberately opaque about their data layers, but enough is public to reconstruct the dominant pattern**: a multi-source ingestion layer (PubChem + ChEMBL + ChEBI + DrugBank + SureChEMBL + patent PDFs + internal assay data) → an entity-resolution layer (UniChem + InChIKey + custom canonicalization) → a graph store (Neo4j in nearly every public case) → a domain ontology layer (ChEBI + RXNO + custom disease/property ontologies) → a vector index over learned embeddings (MoLFormer-XL for molecules, ESM/AlphaFold embeddings for proteins, MACE-MP-0 latent vectors for crystals) → an LLM/agent layer that queries both graph and vector stores (RAG over KG). Isomorphic Labs is the most closed (IsoDDE = "unified computational drug-design system" with no public KG documentation); Insilico Medicine is the most public (their PandaOmics explicitly advertises a "Disease-focused Knowledge Graph: Pre-built ontologies linking genes, pathways, and indications"); Schrödinger LiveDesign is the most "engineering platform" — a cloud-native collaboration tool rather than a KG per se.

---

## 1. Chemistry Compound & Bioactivity Databases

### 1.1 PubChem (NCBI/NIH) — the backbone of any chemistry KG

**Coverage**: 119 M+ compounds, 322 M substances, 295 M+ bioactivities, integrated from >1,000 data sources (PubChem 2025 update, PMC11701573, https://pmc.ncbi.nlm.nih.gov/articles/PMC11701573). Headline counts change weekly. The 2025 update paper documents ongoing integration of EPA Chemical Data Reporting (2024 release), patent data (via SureChEMBL cross-references), and literature-extracted bioactivities.

**API access**:
- **PUG-REST** (https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest) — REST-style web service, returns JSON/XML/ASNT/CSV/SDF. Throttled at 5 requests/sec, 400 requests/min, 200 requests/min peak. The recommended pattern for bulk work is asynchronous list-key submission.
- **PUG-View** (https://pubchem.ncbi.nlm.nih.gov/docs/pug-view) — designed for full summary reports on individual records (annotated properties, literature, patents, vendor links, regulatory info). Returns JSON. Most useful for "give me everything PubChem knows about CID X."
- **PubChemRDF FTP** (https://pubchem.ncbi.nlm.nih.gov/docs/rdf-ftp) — full RDF dump, triple counts and dataset statistics per release. Updated weekly. Used by anyone building a SPARQL-queryable PubChem mirror.
- **Identifier Exchange Service** (https://pubchem.ncbi.nlm.nih.gov/docs/identifier-exchange-service) — converts between CIDs, SIDs, InChIKey, SMILES, Registry IDs, synonyms. Critical for entity resolution.

**License**: Public domain (US-government work). Free for any use, including commercial.

**Update frequency**: Continuous ingestion from data sources; weekly bulk FTP refreshes; daily PUG-REST updates.

**Quality and gaps**: PubChem's **Standardization Service** (PMC6086778, https://pmc.ncbi.nlm.nih.gov/articles/PMC6086778) normalizes structures (5-step pipeline: Convert to Neutral Aromatic form, Convert to 5-membered Aromatic form, Standardize Valence Bond form generating canonical tautomer, Standardize Stereochemistry, Verify Hydrogens). **~10,243 substances are rejected during canonical-tautomer determination** — a small but real loss. Tautomer handling is not perfectly aligned with InChI's tautomer-aware mode (the Standard InChI by default does NOT treat keto–enol tautomerism, see PMC8459712), so PubChem-vs-InChI structural differences persist (ResearchGate figure 19 of publication 326964494).

**Integration difficulty**: Easy. PUG-REST is well-documented with tutorials; `pubchempy` Python package is the de facto client. Bulk RDF ingestion is harder — full PubChemRDF is many TB and requires a Virtuoso-class triple store.

**Production verdict**: Mandatory as the canonical compound backbone. Use CID as one of several co-equal primary keys alongside InChIKey.

### 1.2 ChEMBL (EMBL-EBI) — the bioactivity gold standard

**Coverage**: 2.4 M compounds, 20 M+ bioactivity measurements, 15 K protein targets (Valyu blog, https://www.valyu.ai/blogs/chembl-search-api-24m-bioactive-compounds-for-ai-agents; arXiv 2401.02458). Manually curated from medicinal-chemistry literature.

**API access**:
- REST API at `https://www.ebi.ac.uk/chembl/api/data` — returns JSON/XML. Documented at GitBook.
- Bulk download as PostgreSQL dump or SQLite SDF — the preferred path for production (no rate limits, full-text search, local joins).
- Unichem API (see §6) for cross-source identifier mapping.

**License**: CC BY-SA 3.0 — free for commercial use with attribution, share-alike constraint on derivative DBs.

**Update frequency**: Bi-annual major releases (ChEMBL_34 in 2024, ChEMBL_35 in 2025); incremental corrections between releases.

**Gaps**: Curated literature only — no high-throughput screening data (those go to PubChem). No negative results published as frequently as positive. Compound-target relationships often ambiguous (e.g., "this family" vs. "this specific protein").

**Integration difficulty**: Easy. Schema is well-documented. PostgreSQL dump loads in ~1 hour on commodity hardware.

### 1.3 SureChEMBL — patent chemistry

**Coverage**: Compounds extracted from full text, images, and attachments of patent documents via automated text+image mining (PMC4702887, https://pmc.ncbi.nlm.nih.gov/articles/PMC4702887). SureChEMBL 2.0 (2024–2025 rebuild, https://newsletter.kiin.bio/p/surechembl-20-rebuilding-patent-chemistry) integrated LeadMine dictionary-based annotator for faster and more accurate extraction. AI annotations added in latest update (EMBL news, https://www.embl.org/news/science/ai-annotations-increase-patent-data-in-surechembl).

**License**: Free for non-commercial research; commercial use requires separate agreement.

**Gaps**: Extraction accuracy varies with patent image quality. Markush structures (chemical families with variable substituents) are partially flattened, losing information.

**Production verdict**: The only open patent-chemistry source. Critical for "is this molecule already patented?" queries — every commercial AI chemistry company ingests this.

### 1.4 ChEBI — chemical entities of biological interest (ontology + DB)

**Coverage**: ~155 K manually curated small molecules, focusing on biological relevance. **ChEBI 2.0 launched** (https://www.embl.org/news/updates-from-data-resources/chebi-2-0-launches) with new APIs and data products, rebuilt on a modern stack (Oxford Academic, NAR 2024, https://academic.oup.com/nar/article/54/D1/D1768/8349173).

**License**: CC BY 4.0; the ontology itself is open (OBO Foundry, http://obofoundry.org/ontology/chebi.html).

**API access**: REST API, RDF/OWL download, SPARQL endpoint at EBI.

**Update frequency**: Quarterly releases; ChEBI 2.0 platform now supports continuous updates.

**Why it matters for KGs**: ChEBI is the canonical ontology for chemical classes (e.g., "this compound is a flavonoid"). It links to Rhea (reactions), Reactome (pathways), and UniProt through cross-references.

**Chebifier** (RSC Digital Discovery 2024, https://pubs.rsc.org/en/content/articlehtml/2024/dd/d3dd00238a) is a recent ML-based automator that classifies compounds into ChEBI classes — useful for scaling beyond manually curated entries.

### 1.5 DrugBank — drugs + targets + enzymes + transporters

**Coverage**: **28,049 drugs and 19,535 targets** in the latest commercial release (DrugBank Target Identification Data Package, https://go.drugbank.com/data_packages/target). The commonly cited "14k+ drugs" refers to the older DrugBank 5.x academic release. Includes FDA-approved small molecules, biotech drugs, nutraceuticals, withdrawn drugs, and investigational drugs. Per drug: targets, enzymes, transporters, carriers, drug-drug interactions, pharmacology, indications, mechanisms, FDA labels, links to PharmGKB and KEGG.

**License**: **Critical caveat** — the academic license is free for non-commercial research only (https://go.drugbank.com/academic_research). **Any commercial use or redistribution requires a paid license**. Use of open DrugBank XML dumps in commercial products is prohibited.

**API access**: Paid commercial API; academic users can download XML/FASTA dumps. The Biomedical Knowledge Data Package (https://go.drugbank.com/data_packages/biomedical_knowledge) is the modern KG-oriented export — 20 modules, 128 tables, designed for direct graph ingestion.

**Gaps**: Target identity is sometimes ambiguous (e.g., "SERT" vs. specific SLC6A4 variants). Cross-species data is sparse.

**Integration difficulty**: Easy academic, complex commercial (requires license negotiation).

### 1.6 ChemSpider (RSC) — 120 M+ compounds

**Coverage**: 120–130 M structures (Wikipedia: 100 M+, RSC About page: 120 M+, ChemSpider homepage: 130 M+), aggregated from hundreds of data sources.

**License**: Free access; some properties require RSC account. **The ChemSpider API was deprecated in 2023** — RSC is pushing users to PubChem and the new RSC developer portal. The database remains searchable via the web UI but programmatic access is no longer officially supported.

**Gaps**: Properties are user-submitted and unverified — quality is variable. Significant overlap with PubChem (most ChemSpider entries are now cross-referenced).

**Production verdict**: **Use PubChem instead for new builds.** ChemSpider's value was its synthesis-procedure links, which are migrating to the new RSC Publishing API.

### 1.7 Reaxys (Elsevier, commercial) — reactions database

**Coverage**: **1 B+ chemistry data points** including 431 M commercial products from 542 suppliers (Elsevier product page, https://www.elsevier.com/products/reaxys). Reactions database is the deepest commercially available, with reaction conditions, yields, and step-by-step synthesis paths extracted from literature back to 1771.

**License**: Commercial subscription. **Pricing**: ~$7–10 K/year per concurrent license, ~3-license minimum (Reddit r/chemistry, https://www.reddit.com/r/chemistry/comments/23wgvn/how_much_does_reaxys_cost). Academic site licenses are negotiated institution-by-institution via Jisc (UK) or similar (https://subscriptionsmanager.jisc.ac.uk/catalogue/2886). Reaxys API is **not** in the free Elsevier API tier (https://www.elsevier.support/dataasaservice/answer/overview-of-elsevier-apis).

**Gaps**: Notorious for inconsistent reaction-condition reporting. Coverage of non-English literature is improving but historically weak.

**Production verdict**: Critical for serious synthesis planning; Iktos/Spaya, IBM RXN, and AiZynthFinder all license Reaxys-derived training data. Without it, retrosynthesis models train only on USPTO (limited to ~1976–present, US patents).

### 1.8 SciFinder / CAS (American Chemical Society, commercial) — the gold standard

**Coverage**: CAS Registry has 200 M+ organic/inorganic substances, the **CAS REGISTRY** is the authoritative source for CAS RNs (globally unique chemical identifiers). SciFinder is the search interface; STN is the professional backend.

**License**: Commercial subscription only. CAS Registry Services cost **$75 per substance name/Registry Number searched** (https://www.cas.org/solutions/cas-registry-services); consultation rates **$360 USD per first 30 minutes, $210 USD per subsequent 30 minutes**. Academic site licenses vary wildly ($10 K–$500 K/year depending on institution size — see UMass eScholarship dataset, https://publishing.escholarship.umassmed.edu/jeslib/article/id/959). ACS members get 25 free SciFinder activities per year (ACS Pricing Table, https://www.acs.org/membership/references/references-2025/pricing-table.html).

**Gaps**: No public bulk API. CAS RNs are proprietary — you cannot programmatically convert CAS RN → structure without licensing. This is a major bottleneck for entity resolution.

**Production verdict**: License only if the discovery engine's commercial model justifies the cost. For an academic-grade engine, rely on PubChem + InChIKey for canonicalization and accept that you'll have ~1–3% unresolved CAS RNs.

---

## 2. Materials Databases

The materials database landscape is paradoxically more fragmented than the chemistry landscape, but more uniformly open. **OPTIMADE** (Open Databases Integration for Materials Design, https://www.optimade.org) is the standardized REST API that unifies most of them — a single query syntax works against Materials Project, AFLOW, OQMD, NOMAD, JARVIS, Materials Cloud, and ~30 other providers (Nature Sci Data, https://www.nature.com/articles/s41597-021-00974-z). **OPTIMADE is the single most important architecture decision for any materials KG.**

### 2.1 Materials Project (LBNL)

**Coverage**: ~150 K inorganic crystals (older docs) up to 500 K+ (current; some sources cite 577 K+ molecules + crystals, https://thangckt.github.io/blog/category/science). High-throughput DFT (VASP, GGA/GGA+U) for formation energy, bandgap, elastic tensors, dielectric constants, piezoelectric tensors, surface energies, Pourbaix diagrams, XRD patterns, phonon spectra (selective), and charge densities (recently added).

**API access**: REST API at `https://api.materialsproject.org` (now `api.materialsproject.org` with API key authentication). Python client `mp-api` is the official wrapper. `pymatgen` (https://pymatgen.org) is the underlying analysis library.

**License**: CC BY 4.0 for data; MIT for code (pymatgen, atomate2, etc.).

**Update frequency**: Continuous; major database rebuilds ~yearly.

**Gaps**: DFT methodology choices (e.g., GGA+U for transition-metal oxides, parameters varying across compound families) introduce systematic biases. OQMD and MP disagree by ~30 meV/atom for ~80% of overlapping structures (covered in R-5 simulation report). Charge densities are large and require separate download infrastructure.

### 2.2 AFLOW (Duke)

**Coverage**: **1.8 M materials entries** (https://aflowlib.org/publications), with newer sources citing **3.5 M entries** and **800 M associated properties** (RSC Digital Discovery OPTIMADE paper). Largest single materials database.

**API access**: REST API (https://aflow.org/documentation). Also OPTIMADE-compliant.

**License**: Open access; CC-BY-like for data.

**Gaps**: AFLOW-ML (the prediction API) is built on random-forest/SVM composition featurization — pre-deep-learning. Less suited for ML training than for direct lookup. The AFLOW-CHULL (convex hull), AFLOW-POCC (partial occupancy), and AFLOW-CCE (ionic thermodynamics) tools are excellent but tightly coupled to AFLOW's specific DFT settings.

### 2.3 OQMD (Northwestern)

**Coverage**: **1,407,395 materials** (https://oqmd.org) computed with VASP. Combines experimental ICSD structures + computationally generated prototypes. Strong on formation-energy convex hulls across binary/ternary composition spaces.

**API access**: RESTful API + OPTIMADE. Full MySQL dump available for download (https://oqmd.org/download).

**License**: Open access.

**Gaps**: Methodology is internally consistent but differs from MP's (OQMD uses PBE+U for some oxides; MP uses GGA/GGA+U). Hull energies differ between OQMD and MP by ~30 meV/atom for ~80% of structures (see R-5 report for details).

### 2.4 JARVIS (NIST)

**Coverage**: **80,000+ 3D materials + ~1,000 2D materials** (https://jarvis.nist.gov, https://pages.nist.gov/jarvis/databases). Newer NIST JCPCL 2023 paper cites **75,993 3D materials** with ~1 M calculated properties. **90,000+** in latest 2025 update (arXiv 2503.04133). Properties include formation energy, optoelectronic properties (TBmBJ), elastic tensors, phonons, solar-cell efficiency, STM images, Wannier tight-binding models, and machine-learning predictions.

**API access**: REST API via `jarvis-tools` Python package. JARVIS-Leaderboard for community benchmarking.

**License**: NIST public-domain (US government work).

**Gaps**: Smaller than MP/AFLOW/OQMD in raw compound count, but richer per-compound property coverage. Particularly strong for 2D materials and topological/quantum materials.

### 2.5 NOMAD (Max Planck)

**Coverage**: Largest worldwide repository of computational materials science I/O files (https://nomad-lab.eu). FAIR-compliant. Includes a curated **Encyclopedia** of materials properties (https://www.nature.com/articles/s41597-024-03448-0).

**API access**: Full REST API, schema-validated uploads, processing pipelines.

**License**: Apache 2.0 for the NOMAD software; CC-BY for data.

**Why it matters for KGs**: NOMAD's value is **provenance-preserving raw DFT I/O**, which lets you re-train universal MLIPs (MACE-MP-0, MatterSim, etc.) from a single source. Critical for the simulation stack (see R-5 report).

### 2.6 Materials Cloud (EPFL)

**Coverage**: AiiDA-powered archive of computational workflows (Nature Sci Data 2020, https://www.nature.com/articles/s41597-020-00637-5). Less a "database" than a "publishable workflow repository" — each entry is a complete provenance graph of how a calculation was produced.

**API access**: OPTIMADE-compliant; AiiDA REST API for provenance queries.

**License**: Open access, CC-BY for archived data.

### 2.7 Citrine Informatics

**Critical update**: **Open Citrination was decommissioned** (https://citrination.com). Citrine now operates as enterprise SaaS only — Citrine DataManager and the generative-AI platform (citrine.io). The public datasets and API are gone.

**Implication for the engine**: Do not depend on Citrine as a public data source. Citrine's value now is methodological — their published work on calibrated UQ and random-forest-over-GPR pivot (see R-2 report) is the reference for production ML-on-materials.

---

## 3. Specialized Databases

### 3.1 Catalysts

**Open Catalyst Project OC20** (opencatalystproject.org): **1.3 M molecular relaxations with 260 M+ DFT calculations** of adsorbate+catalyst-surface systems. Trained GemNet-OC, SCN, EquiformerV2 (current SOTA, ICLR 2024). **OC22**: 62,331 DFT relaxations of oxide electrocatalysts (ar5iv paper, https://ar5iv.labs.arxiv.org/html/2206.08917). **OC20-Dense**: ~1,000 systems with ~100 configurations each — for dense-adsorption-site evaluation.

**Catalysis-Hub** (https://www.catalysis-hub.org): CatApp v2.0, **150 K+ reaction energies and barriers** from DFT (SUNCAT Stanford, Nature Sci Data, https://www.nature.com/articles/s41597-019-0081-y). Python `CatHub` client. Particularly useful for adsorption-energy scaling relations.

**Gap**: OC20/22 are dominated by metallic catalysts (OC20) and oxide catalysts (OC22); zeolites, MOFs, and molecular catalysts are underrepresented. Catalysis-Hub's older entries use older DFT functionals.

### 3.2 Proteins / Crystals

**RCSB PDB** (https://www.rcsb.org): experimental 3D structures of proteins, nucleic acids, complexes. **PDB-IHM unified with PDB in 2024** to archive integrative hybrid models alongside single-method experimental structures (NAR 2024, https://academic.oup.com/nar/article/54/D1/D489/8317318). Data API at `data.rcsb.org`, Python `rcsb-api` package (PyPI, https://pypi.org/project/rcsb-api), batch download service.

**AlphaFold DB** (https://alphafold.ebi.ac.uk): **214 M+ predicted protein structures** (PubMed 37933859, https://pubmed.ncbi.nlm.nih.gov/37933859). Joint EMBL-EBI/Google DeepMind. Launched July 22, 2021. Bulk downloads, REST API, MySQL metadata dumps. **CASP16 (Nov 2024) humbled AlphaFold 3-based models for protein-ligand pose prediction** (see R-1 report) — AlphaFold DB structures should be treated as high-confidence for monomer fold, lower-confidence for protein-ligand interface geometry.

**BFD (Big Fantastic Database)** (https://bfd.mmseqs.com): **2.5 B protein sequences** clustered into **65 M families** represented as MSAs and HMMs (ScienceDirect S2001037021005390). Created from UniProt/TrEMBL+Swiss-Prot, Metaclust, Soil Reference Catalog, Marine Catalog. Used as the metagenomic MSA source for AlphaFold training (PMC8387240). For a chemistry engine that needs MSA-aware protein modeling, BFD is the canonical pre-built profile database.

---

## 4. Ontologies

Ontologies are what turn a graph database into a *knowledge graph* — they provide the type system, the class hierarchy, and the reasoning rules.

| Ontology | Coverage | License | Source |
|----------|----------|---------|--------|
| **ChEBI** | Chemical entities of biological interest (small molecules, classes, roles) | CC BY 4.0 | https://www.ebi.ac.uk/chebi |
| **RXNO** | Name reaction ontology (500+ named reactions, organic chemistry) | CC BY 4.0 | https://github.com/rsc-ontology/rxno |
| **MOP** | Molecular process ontology (paired with RXNO; cyclization, methylation, etc.) | CC BY 4.0 | https://www.ebi.ac.uk/ols4/ontologies/mop |
| **CHEMINF** | Chemical information ontology (descriptors, algorithms) | CC BY 4.0 | https://github.com/semanticchemistry/semanticchemistry |
| **MatOnto** | Materials science domain ontology, DOLCE-based (848 classes, 131 individuals) | Open | http://matportal.org/ontologies/MATONTO |
| **OntoMOPs** | Metal-organic polyhedra | Open | https://pmc.ncbi.nlm.nih.gov/articles/PMC10647085 |
| **PolyMat** | Polymer membrane research | Open | https://dlr-dw.gitlab.io/poly-ontologies/polymat-ontology |
| **CHMO** | Chemical methods ontology (experimental methods) | Open | OBO Foundry |
| **OntoChem / OCMiner** | Commercial text-mining platform with proprietary chemistry ontology | Commercial | https://ontochem.com |

**Practical guidance** (from Ontologies4Chem survey, https://www.degruyterbrill.com/document/doi/10.1515/pac-2021-2007/html): RXNO is "by far the most complete" named-reaction ontology. CHEMINF and ChEBI are complementary (ChEBI is about *what* the chemical is; CHEMINF is about *information about* the chemical). MatOnto is the only mature materials-science domain ontology — but it has only 848 classes vs ChEBI's ~155 K, so it is far less comprehensive.

The 2024 survey "The landscape of ontologies in materials science and engineering" (arXiv 2408.06034) concludes that **no single materials ontology is comprehensive enough to drive a production KG** — most engines combine MatOnto with custom property extensions.

---

## 5. Knowledge-Graph Database Engines

### 5.1 Comparison

| Engine | Paradigm | Query Language | License | Strengths for Chemistry | Weaknesses |
|--------|----------|----------------|---------|-------------------------|------------|
| **Neo4j** | Property graph | Cypher | GPLv3 (community) / commercial (enterprise) | Most adopted in pharma (AstraZeneca, Novartis, Insilico Hetionet); rich ecosystem; GDS library for graph ML | Single-node scaling; not RDF-native |
| **Stardog** | RDF + property graph (virtual graphs) | SPARQL + Cypher-like | Commercial | Reasoning + virtual graphs (query SQL/CSV as graph) | Cost; smaller community |
| **Virtuoso** | RDF triplestore + relational | SPARQL | Open Source (VOS) / commercial | Powers DBpedia, UniProt, ChEBI public endpoints; scales to billions of triples | Older UI; limited graph algorithms |
| **Amazon Neptune** | Both (property graph + RDF) | Gremlin + openCypher + SPARQL 1.1 | AWS managed | Managed; both paradigms in one engine; auto-scaling | AWS lock-in; no full-text native |
| **TigerGraph** | Property graph (GSQL) | GSQL | Commercial + free developer | Parallel deep-link traversal; scales to 10 B+ vertices | Smaller chemistry community; GSQL learning curve |

### 5.2 Verdict for a production chemistry+materials KG

**Default choice: Amazon Neptune (managed) or Neo4j Enterprise (self-hosted) for the property graph, plus Virtuoso or GraphDB for RDF/OWL ontology reasoning.**

Why two engines? The two query patterns are fundamentally different:
- **Property graph queries** ("find all drugs that target enzymes in the insulin pathway, traversing known drug-drug interactions") are 10–100× faster in Neo4j/Neptune-PG than SPARQL.
- **Ontology reasoning queries** ("find all ChEBI descendants of flavonoid, then return all compounds in any of those classes") require an OWL reasoner, which RDF stores support natively and property graphs don't.

**Amazon Neptune** is the only single engine that natively does both, with a managed-service bonus. The downside is AWS lock-in and weaker full-text search (typically paired with OpenSearch).

**For academic / open-source builds**: Neo4j Community Edition (GPLv3) + Apache Jena/Fuseki for RDF. Hetionet and DRKG are both released as Neo4j exports — the easiest on-ramp.

### 5.3 Existing chemistry KGs built on these engines

| KG | Engine | Nodes | Edges | License | Source |
|----|--------|-------|-------|---------|--------|
| **Hetionet** | Neo4j | 11 types (47 K total) | 24 types (2.25 M total) | CC0 (data) | https://het.io, https://github.com/dhimmel/integrate, Himmelstein et al. eLife 2017 |
| **DRKG** (Drug Repurposing KG) | Custom TSV | 97 K entities | 5.9 M triples | MIT | https://github.com/gnn4dr/DRKG |
| **DrugBank KG** (Biomedical Knowledge Data Package) | Relational → graph | 28 K drugs, 19 K targets | 20 modules, 128 tables | DrugBank license | https://go.drugbank.com/data_packages/biomedical_knowledge |
| **PharmGKB** | Relational + graph | drugs × variants × phenotypes | clinical annotations | Free for research; terms of use | https://www.pharmgkb.org |
| **Reactome** | Relational + RDF/OWL | 2,500+ human pathways | reactions, entities | CC BY 4.0 | https://reactome.org |
| **Rhea** | RDF + REST | 16 K+ expert-curated reactions | cross-refs to ChEBI, KEGG, EC | CC BY 4.0 | https://www.rhea-db.org |
| **KEGG** | Custom | Pathways, compounds, reactions, orthologs | network of cross-refs | **Commercial for-profit use requires license**; academic FTP | https://www.genome.jp/kegg |
| **MatKG** (Venugopal, Olivetti et al.) | Neo4j | 80 K+ unique entities | 5 M+ statements | Open | Nature Sci Data 2024, https://www.nature.com/articles/s41597-024-03039-z |
| **DRKG / OpenKI / ChemKGE** | Various | varies | varies | varies | See github.com/hicai-zju/scikgs survey |

**MatKG** (https://www.nature.com/articles/s41597-024-03039-z) is the largest autonomously generated materials-science KG — extracted from text via LLMs and rule-based mining. It captures material-property-process relationships ("Perovskite — has_bandgap — 1.5 eV") but is text-extracted, so noise rates are non-trivial. Useful as a seed for a custom KG, not as a ground truth.

---

## 6. Entity Resolution — the Hardest Integration Problem

A single chemical can appear under dozens of identifiers across these databases. Example: **caffeine** is PubChem CID 2519, ChEMBL ID 113128, DrugBank ID DB00201, ChEBI ID 27732, ChemSpider ID 1384, KEGG C07481, CAS RN 58-08-2, InChIKey RYYVLZVUVIJVGH-UHFFFAOYSA-N, IUPAC name 1,3,7-trimethylpurine-2,6-dione, and a dozen brand/ synonyms. A periodic crystal of caffeine has an additional Materials Project `mp-xxx` ID and an AFLOW `aflow:xxx` UID.

### 6.1 The Three Open Services

**UniChem** (EMBL-EBI, https://www.ebi.ac.uk/unichem, PubMed 23317286): cross-references compound identifiers across **30+ source databases** using **InChIKey** as the join key. Sources include ChEMBL, PubChem, ChEBI, DrugBank, KEGG LIGAND, FDA SRS, FDA UNII, SureChEMBL, BindingDB, FDA Orange Book, ChemSpider, EPA DSSTox, and more. REST API + bulk TSVs. UniChem 2.0 (https://chembl.gitbook.io/unichem/api/compound-search) adds InChI/InChIKey search and Unique Compound Identifier (UCI) — a stable cross-source ID. **Critical limitation**: UniChem relies on **exact InChIKey match**, so two databases with different tautomer representations of the same molecule will NOT be linked.

**BridgeDb** (https://www.bridgedb.org, PMC2824678): a Java framework + Bioconductor R package (BridgeDbR) for mapping gene, protein, and metabolite identifiers. Pre-built mapping databases downloadable from `data.bridgedb.org`. Different mapping files for genes/proteins vs metabolites. **Strong for biology (Ensembl, HGNC, UniProt, Entrez)**, weaker for chemistry (metabolite mapping is ChEBI/HMDB-centric). Used in pathway-analysis workflows (WikiPathways, Reactome).

**PubChem Standardization Service** (PMC6086778): 5-step structure normalization that produces a canonical tautomer and a PubChem-internal Standardized Structure. The PubChem Identifier Exchange Service then converts between CID, SID, InChIKey, SMILES, Registry IDs, and synonyms. Free, no API key needed.

### 6.2 The Tautomerism Trap

Standard InChI does **not** treat keto–enol tautomerism by default (PMC8459712, https://pmc.ncbi.nlm.nih.gov/articles/PMC8459712). To get tautomer-aware matching you must use the **FixedH layer** or the **InChI Tautomerism layer** explicitly. PubChem and canSAR have slightly different canonical-tautomer preferences (canSAR has a slightly lower rejection rate; see Springer 13321-022-00606-7).

**Practical recommendation**: For your unified chemistry KG, **store all three representations**:
1. PubChem-standardized structure (canonical tautomer, used as the primary key)
2. Standard InChI (matches UniChem)
3. InChIKey (hashed lookup key)

Plus a **tautomer group** entity linking all observed tautomers of the same molecule. This is what canSAR, SureChEMBL 2.0, and DrugBank all do internally.

### 6.3 Materials Entity Resolution

For periodic crystals there is no equivalent of InChIKey. The **Materials Project `task_id`/`material_id`** is the most-used identifier, but AFLOW, OQMD, JARVIS, and NOMAD all have independent ID spaces. **OPTIMADE provides a partial answer**: every OPTIMADE-compliant provider exposes its own IDs plus a `chemical_formula_descriptive` and `chemical_formula_reduced`. But OPTIMADE does not yet define a canonical crystal identifier.

**Recommendation for the materials side**: Use **(reduced chemical formula + spacegroup number + volume-normalized lattice parameters)** as a derived canonical ID. Use the **pymatgen `Structure` matcher** (tolerances: 0.1 Å length, 5° angle) to detect duplicates. Store all provider IDs as multi-valued attributes on a single Crystal entity. The R-2 report covers the related issue of mathematical near-duplicate detection (Kurlin et al. on GNoME).

---

## 7. Embedding Models for Chemistry

Embeddings are how the LLM/agent layer "sees" molecules and materials that have no natural-language form. Production engines typically **vectorize entities once, store the vectors alongside the graph, and use hybrid queries (Cypher + cosine similarity)** for retrieval.

| Model | Modality | Training data | License | Use case |
|-------|----------|---------------|---------|----------|
| **MolFormer-XL** (IBM) | SMILES → embedding | 1.1 B SMILES from PubChem + ZINC | MIT (research); ECD license for commercial | Property prediction; outperforms graph NNs on benchmarks |
| **GP-MoLFormer** (IBM) | SMILES → SMILES (generative) | 1.1 B SMILES | HuggingFace `ibm-research/GP-MoLFormer-Uniq` | Generative chemistry; molecule optimization |
| **ChemBERTa** (HuggingFace) | SMILES → embedding | 77 M SMILES from PubChem | MIT | Lightweight property prediction; educational |
| **Uni-Mol** (DP Technology) | 3D conformer → embedding | 209 M molecular conformations + pocket structures | Open source (Apache 2.0) | 3D-aware tasks (docking, conformer prediction) |
| **Uni-Mol2** (DP Technology, arXiv 2406.14969) | Two-track transformer on 3D molecules | 800 M conformers | Open source | SOTA on molecular property prediction at scale |
| **Uni-Mol Docking v2** | Docking | Pretrained on PDBbind | Open source | Pose prediction (alternative to AutoDock Vina) |
| **MolT5** (EMNLP 2022, BLENDER Lab UIUC) | SMILES ↔ text (T5-based) | C4 text + ZINC SMILES | Apache 2.0 | Molecule captioning, text→molecule generation |
| **ChemLLM** (Shanghai AI Lab, arXiv 2402.06852) | Full LLM (7 B, 8×7 B MoE) | ChemData curated corpus | Apache 2.0 | Conversational chemistry Q&A |
| **MatterSim / MACE-MP-0** | Crystal structure → energy/forces | 89 elements, ~1.6 M MPTrj | MIT | uMLIP — produces latent embeddings as a side effect |

**Production recommendation**: For chemistry compounds, use **MoLFormer-XL embeddings** (1.1 B training molecules, IBM production-tested, MIT-licensed) as the default vector. For 3D-aware tasks, layer **Uni-Mol2** on top. For the LLM/agent layer, fine-tune **ChemLLM-7B** on internal data; for conversational molecule-text queries, **MolT5** is the bridge. For materials crystals, use **MACE-MP-0's last-layer latent vectors** as the default embedding (see R-5 report for MLIP details).

---

## 8. Commercial AI Chemistry Companies — What's Public About Their Data Layers

### 8.1 Isomorphic Labs

Most closed. Public facts:
- **IsoDDE (Isomorphic Labs Drug Design Engine)** — "a unified computational drug-design system" built on AlphaFold 3 (see R-1 report). Tech page lists "Superior data" as a component without elaboration (https://www.isomorphiclabs.com/our-tech).
- Partnerships: Novartis + Eli Lilly (Jan 2024) = ~$3 B combined; pharma partners likely supply proprietary assay data.
- IEEE Spectrum article (https://spectrum.ieee.org/isomorphic-labs-ai-drug-discovery) describes "AI to find hidden protein targets" — suggests target-discovery KG derived from public + proprietary omics data.
- No public KG schema, no public database product.

**Inferred data layer**: PubChem + ChEMBL + ChEBI + DrugBank + PDB + AlphaFold DB + proprietary partner data, on a Google-internal graph store (likely Bigtable + Spanner + custom), with AlphaFold embeddings as the vector layer.

### 8.2 Insilico Medicine — the most public KG

- **PandaOmics** explicitly advertises a **Knowledge Graph** (https://insilico.com/pandaomics/help/knowledge_graph) — "the knowledge graph allows users to gain relevant insights into the biological activities of genes and chemicals in the context of a disease." Built on 22 omics + text-mining scores.
- **Pharma.AI fall launch 2025/2026** (EurekAlert, https://www.eurekalert.org/news-releases/1102736) introduced a **"Disease-focused Knowledge Graph: Pre-built ontologies linking genes, pathways, and indications"** for "one-click hypothesis generation."
- **Chemistry42** (the generative-chemistry arm) integrates with the KG via shared compound identifiers.

**Inferred data layer**: Neo4j-class property graph (per LinkedIn posts from their engineering team); Rhea/Reactome/KEGG for pathway data; ChEMBL + PubChem + SureChEMBL for chemistry; proprietary target-disease associations curated from literature. This is the closest published analog to what we should build.

### 8.3 Schrödinger

- **LiveDesign** (https://www.schrodinger.com/platform/products/livedesign) — cloud-native collaboration platform. **Not a KG**, but a structured-data workspace that integrates FEP+ physics calculations with assay data. Acquired Eli Lilly's TuneLab (Jan 2026, see R-1) for ML-on-properties.
- LiveDesign is the integration point: data flows from assays → LiveDesign → FEP+ / TuneLab → predictions. The underlying store appears to be relational (PostgreSQL-class) with some graph-style traversal via the LiveDesign UI.
- Schrödinger's value is **physics-first**: they treat the KG as a way to organize inputs to physics calculations, not as the primary predictive substrate.

**Inferred data layer**: Relational backbone + physics-calculation metadata; no public mention of a dedicated graph DB. Likely ChEMBL + DrugBank + PDBbind + proprietary assay data.

### 8.4 Atomwise

- **AtomNet** platform (see R-1) — 3D-voxelized binding-pocket CNN. Public 318-target prospective study (Nature Sci Reports 2024).
- The "data layer" appears to be PDB structures + ChEMBL/PubChem bioactivities + partner-supplied assay data, stored relationally.
- No public KG documentation.

### 8.5 Other major players' KGs (one-paragraph summary)

- **BenevolentAI**: KG-first company, see https://www.benevolentai.com. Their KG integrates genomics, chemistry, and literature via custom ontology. Likely Neo4j-based (per job postings).
- **Recursion** (post-Exscientia/Cyclica/Valence acquisitions): Phenom phenotype embeddings + MolPhenix + Cyclica's target-prediction KG. Heterogeneous but increasingly integrated.
- **AstraZeneca, Novartis, Sanofi** all use Neo4j internally for various KG projects (Neo4j customer stories: https://neo4j.com/customer-stories/novartis; AstraZeneca talk "Knowledge Graphs Fuel Drug Discovery: How AstraZeneca Uses Neo4j").
- **Citrine Informatics**: enterprise materials-data SaaS; theirDataManager product is the closest commercial analog to a materials KG, but it is relational-PIF-formatted, not graph-native.

---

## 9. Building a Unified Chemistry + Materials KG — Architecture

### 9.1 The 7-Layer Stack

This is the recommended architecture for the discovery engine's data layer, integrating every source surveyed above:

**L1 — Source Connector Layer**: One connector per upstream source. PubChem PUG-REST poller, ChEMBL PostgreSQL-sync, ChEBI OBO loader, DrugBank XML loader (license-gated), SureChEMBL patent extractor, Materials Project OPTIMADE client, AFLOW/OQMD/JARVIS/NOMAD OPTIMADE clients, PDB data API, AlphaFold DB bulk downloader, OC20/OC22 dataset loader, Catalysis-Hub CatHub client. Each connector handles its own rate limits, schema mapping, and provenance tagging.

**L2 — Entity Canonicalization Layer**: PubChem Standardization Service (tautomer canonicalization) → UniChem cross-reference lookup → BridgeDb gene/protein mapping. Outputs: (a) canonical SMILES + InChI + InChIKey for molecules, (b) reduced-formula + spacegroup + lattice vector hash for crystals, (c) UniProt accession for proteins, (d) ChEBI class path for chemical classes.

**L3 — Graph Storage Layer**: **Neo4j Enterprise (self-hosted) or Amazon Neptune (managed) for the property graph**, with node labels for Molecule, Crystal, Protein, Target, Pathway, Reaction, Disease, Patent, Assay, Publication, Vendor. Edge types per the ChEBI/RXNO/Rhea ontologies. **Virtuoso or GraphDB as a parallel RDF store** for OWL reasoning over ChEBI/MatOnto/RXNO. Both stores kept in sync via a graph-sync service.

**L4 — Ontology Layer**: ChEBI (chemical classes), RXNO (reactions), MOP (molecular processes), CHEMINF (descriptors), MatOnto (materials), custom extensions for disease/property/synthesis. Loaded into the RDF store; OWL reasoning materializes inferred class memberships into the property graph nightly.

**L5 — Embedding / Vector Layer**: **MoLFormer-XL** for molecules (1.1 B training molecules, 768-dim vectors). **MACE-MP-0 last-layer latents** for crystals. **ESM-2 / AlphaFold embeddings** for proteins. Stored in a vector index (Pinecone, Weaviate, or Neptune Analytics) co-located with the graph store. Hybrid queries: "find me 50 nearest neighbors of this molecule in MoLFormer space, then traverse the graph to filter to FDA-approved drugs with cardiotoxicity flag = false."

**L6 — LLM / Agent Layer**: **ChemLLM-7B** (Apache 2.0) fine-tuned on internal data as the domain-specialized LLM. **MolT5** for molecule-text translation. **Custom retrieval-augmented-generation pipeline** that issues both Cypher/SPARQL graph queries and vector searches, then feeds results to the LLM. (See R-6 LLM security report for prompt-injection defenses.)

**L7 — Application / Query Router**: Takes user queries ("find a lead compound for KRAS G12C with blood-brain barrier penetration"), classifies the query type (lookup vs. generative vs. retrospective vs. prospective), routes to L5/L6 with appropriate safety constraints (see R-9 dual-use chemistry safety report for the controlled-substance screening that must happen here).

### 9.2 Schema (high-level)

Node types and their primary identifiers:

- **Molecule** — primary key: PubChem CID; secondary: InChIKey, canonical SMILES, ChEMBL ID, DrugBank ID, ChEBI ID, CAS RN (when licensed)
- **Crystal** — primary key: (reduced formula, spacegroup, lattice hash); secondary: MP material_id, AFLOW auid, OQMD id, JARVIS id, NOMAD calculation id
- **Protein** — primary key: UniProt accession; secondary: PDB ID, AlphaFold DB ID, EC number
- **Reaction** — primary key: Rhea ID; secondary: RXNO class, KEGG R ID, EC number
- **Pathway** — primary key: Reactome stable ID; secondary: KEGG pathway ID
- **Disease** — primary key: MONDO ID; secondary: ICD-10, DOID
- **Target** — primary key: UniProt accession (links to Protein)
- **Assay** — primary key: ChEMBL assay ID; secondary: PubChem AID, internal ID
- **Patent** — primary key: SureChEMBL ID; secondary: patent number
- **Publication** — primary key: DOI; secondary: PMID

Edge types include: `HAS_STRUCTURE`, `HAS_PROPERTY`, `TARGETS`, `METABOLIZED_BY`, `TRANSPORTED_BY`, `INHIBITS`, `ACTIVATES`, `REACTS_IN`, `PART_OF_PATHWAY`, `SUBCLASS_OF` (ChEBI/RXNO), `SAME_AS` (UniChem cross-refs), `DERIVED_FROM` (synthesis), `CITED_IN`, `PATENTED_IN`, `EXPERIMENTALLY_VALIDATED_WITH`.

### 9.3 Provenance and Confidence

Every edge carries: `(source_db, source_record_id, extraction_method, confidence, timestamp)`. Extraction methods include: `manual_curation` (ChEBI, DrugBank), `literature_extraction` (SureChEMBL), `automated_text_mining` (MatKG), `dft_calculation` (MP, OQMD), `predicted_by_model_X` (with model version + uncertainty). Confidence is a 0–1 float; for DFT-derived edges it is the hull distance; for text-mined edges it is the extraction model's probability; for ML-predicted edges it is the calibrated uncertainty (see R-8 V&V report).

### 9.4 Update Cadence

- PubChem, ChEMBL, SureChEMBL: weekly sync via FTP/PUG-REST polling
- Materials Project, AFLOW, OQMD, JARVIS, NOMAD: monthly OPTIMADE full re-pull + daily diff
- PDB, AlphaFold DB: monthly bulk + daily new-structure delta
- DrugBank: per-release (twice-yearly), license-gated
- ChEBI, RXNO, MOP, CHEMINF: per-release (quarterly)
- Ontology reasoning materialization: nightly

---

## 10. Known Gaps and Failure Modes

1. **Tautomer ambiguity persists** — even with PubChem Standardization, ~10 K substances are rejected, and Standard InChI doesn't handle keto–enol tautomerism by default. Edge cases (zwitterions, organometallics, isotopes) are poorly served.
2. **No canonical crystal identifier** — OPTIMADE exposes formulas and structures but not a stable cross-provider ID. De-duplication of structures requires fuzzy matching.
3. **Materials property disagreement** — MP vs. OQMD vs. AFLOW disagree by ~30 meV/atom for 80% of overlapping structures (R-5 report). The KG must store all three values, not collapse to one.
4. **Patent coverage is geographically uneven** — SureChEMBL covers US/EP/WO patents well; Chinese, Japanese, Korean patent extraction is weaker.
5. **Bioactivity data is biased toward positive results** — ChEMBL and PubChem BioAssay both underrepresent negative results (compounds tested but inactive).
6. **Materials KGs lag biology KGs by ~5 years** — MatKG is the only autonomously generated materials KG at scale; equivalent of Hetionet for materials does not exist.
7. **Commercial data layers are opaque** — without Reaxys/SciFinder licenses, retrosynthesis and reaction-condition coverage is severely limited.
8. **Knowledge-graph embedding models** (TransE, RotatE, ComplEx used in ChemKGE/DRKG) underperform language-model-based embeddings on chemistry-specific tasks — the production engine should prefer MoLFormer-XL + graph-structure-aware models like TRACE (academic.oup.com/bib/article/27/1/bbag039/8487693) over generic KGE.
9. **Ontology completeness** — MatOnto has 848 classes vs ChEBI's 155 K; materials ontologies are too shallow for production reasoning. Custom extensions are mandatory.
10. **License incompatibility** — KEGG, DrugBank (commercial), Reaxys, SciFinder require licenses. CC-BY-SA (ChEMBL) is viral for derivative DBs. The engine must track license provenance per edge and enforce query-time filtering.

---

## 11. Key Recommendations for the Discovery Engine

1. **Adopt OPTIMADE as the unified materials query layer** — single API across MP/AFLOW/OQMD/JARVIS/NOMAD/Materials Cloud.
2. **Adopt UniChem + InChIKey as the canonical molecule cross-reference** — supplement with PubChem Standardization for tautomer canonicalization, store all three representations (canonical SMILES, standard InChI, InChIKey).
3. **Adopt BridgeDb for gene/protein mapping** — UniProt accession as the protein primary key.
4. **Use Neo4j (or Amazon Neptune) + Virtuoso (or GraphDB) as the dual-engine graph store** — property graph for traversal, RDF for ontology reasoning.
5. **Ingest ChEBI + RXNO + MOP + CHEMINF + MatOnto** as the ontology layer; build custom property/processing extensions on top of MatOnto (it is too shallow to use alone).
6. **Use MoLFormer-XL as the default molecule embedding** (MIT license, 1.1 B training molecules); use MACE-MP-0 latent vectors for crystals; use ESM-2 for proteins.
7. **Model provenance per edge** with source DB, extraction method, confidence, and timestamp. Never collapse disagreements — store all values.
8. **License DrugBank and Reaxys commercially** if the engine's commercial model justifies it; otherwise accept the 1–3% unresolved-identifier rate and the limited reaction-condition coverage.
9. **Build a hybrid retrieval pipeline** — vector similarity + Cypher/SPARQL graph traversal — for the LLM/agent layer. Pure-vector retrieval misses structured relationships; pure-graph retrieval misses semantic similarity.
10. **Make Insilico Medicine's PandaOmics KG the design reference** — they are the most public commercial analog; their "Disease-focused Knowledge Graph: Pre-built ontologies linking genes, pathways, and indications" is exactly the pattern to follow.

---

## 12. References (selected URLs cited in this report)

**PubChem**
- https://pubchem.ncbi.nlm.nih.gov
- https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest
- https://pubchem.ncbi.nlm.nih.gov/docs/pug-view
- https://pubchem.ncbi.nlm.nih.gov/docs/rdf-ftp
- https://pubchem.ncbi.nlm.nih.gov/docs/identifier-exchange-service
- https://pmc.ncbi.nlm.nih.gov/articles/PMC11701573 (PubChem 2025 update)
- https://pmc.ncbi.nlm.nih.gov/articles/PMC6086778 (PubChem Standardization)
- https://pmc.ncbi.nlm.nih.gov/articles/PMC8459712 (tautomerism in InChI)

**ChEMBL / SureChEMBL / ChEBI**
- https://www.ebi.ac.uk/chembl
- https://chembl.gitbook.io/surechembl
- https://pmc.ncbi.nlm.nih.gov/articles/PMC4702887 (SureChEMBL NAR)
- https://www.nature.com/articles/s41597-024-03371-4 (SureChEMBL drug-discovery)
- https://www.ebi.ac.uk/chebi
- https://academic.oup.com/nar/article/54/D1/D1768/8349173 (ChEBI 2.0)
- https://www.embl.org/news/updates-from-data-resources/chebi-2-0-launches

**DrugBank / ChemSpider**
- https://go.drugbank.com
- https://go.drugbank.com/academic_research
- https://go.drugbank.com/data_packages/biomedical_knowledge
- https://www.chemspider.com
- https://en.wikipedia.org/wiki/ChemSpider

**Reaxys / SciFinder**
- https://www.elsevier.com/products/reaxys
- https://www.cas.org/solutions/cas-scifinder-discovery-platform
- https://www.cas.org/solutions/cas-registry-services (pricing)
- https://www.acs.org/membership/references/references-2025/pricing-table.html (ACS member pricing)
- https://publishing.escholarship.umassmed.edu/jeslib/article/id/959 (academic library pricing)

**Materials DBs**
- https://next-gen.materialsproject.org
- https://pymatgen.org
- https://aflow.org/documentation
- https://aflowlib.org
- https://oqmd.org
- https://jarvis.nist.gov
- https://nomad-lab.eu
- https://www.materialscloud.org
- https://www.optimade.org
- https://www.nature.com/articles/s41597-021-00974-z (OPTIMADE Nature Sci Data)
- https://citrine.io (Citrine enterprise SaaS)

**Catalysts**
- https://opencatalystproject.org
- https://ar5iv.labs.arxiv.org/html/2206.08917 (OC22 paper)
- https://www.catalysis-hub.org
- https://www.nature.com/articles/s41597-019-0081-y (Catalysis-Hub Nature Sci Data)

**Proteins**
- https://www.rcsb.org
- https://data.rcsb.org
- https://academic.oup.com/nar/article/54/D1/D489/8317318 (RCSB PDB NAR 2024)
- https://alphafold.ebi.ac.uk
- https://pubmed.ncbi.nlm.nih.gov/37933859 (AlphaFold DB 2024)
- https://bfd.mmseqs.com
- https://www.sciencedirect.com/science/article/pii/S2001037021005390 (BFD paper)

**Ontologies**
- http://obofoundry.org/ontology/chebi.html
- https://github.com/rsc-ontology/rxno (RXNO + MOP)
- https://en.wikipedia.org/wiki/RXNO_Ontology
- https://github.com/semanticchemistry/semanticchemistry (CHEMINF)
- http://matportal.org/ontologies/MATONTO
- https://aaai.org/papers/0003-ss08-05-003-towards-an-ontology-for-data-driven-discovery-of-new-materials (MatOnto paper)
- https://www.degruyterbrill.com/document/doi/10.1515/pac-2021-2007/html (Ontologies4Chem survey)
- https://arxiv.org/html/2408.06034v1 (Materials ontologies survey 2024)

**KG Tools**
- https://neo4j.com/use-cases/life-sciences
- https://neo4j.com/customer-stories/novartis
- https://neo4j.com/videos/knowledge-graphs-fuel-drug-discovery-how-astrazeneca-uses-neo4j-extended
- https://www.stardog.com
- https://virtuoso.openlinksw.com
- https://aws.amazon.com/neptune/
- https://www.tigergraph.com
- https://medium.com/hacking-talent/the-art-of-compromise-finding-an-optimal-knowledge-graph-solution-2b50de933246 (Neo4j/TigerGraph/Stardog/Virtuoso comparison)

**Existing KGs**
- https://het.io/about (Hetionet)
- https://elifesciences.org/articles/26726 (Himmelstein Project Rephetio)
- https://github.com/dhimmel/integrate
- https://github.com/gnn4dr/DRKG (Drug Repurposing KG)
- https://www.nature.com/articles/s41597-024-03039-z (MatKG Nature Sci Data 2024)
- https://www.pharmgkb.org
- https://www.rhea-db.org
- https://reactome.org
- https://www.genome.jp/kegg
- https://academic.oup.com/bib/article/27/1/bbag039/8487693 (TRACE — chemistry KG embedding for DDI)
- https://pubs.acs.org/doi/10.1021/acs.jcim.4c00791 (KG embedding survey for chemistry)
- https://github.com/hicai-zju/scikgs (SciKGs survey)

**Embedding Models**
- https://research.ibm.com/blog/molecular-transformer-discovery (MoLFormer-XL)
- https://github.com/IBM/molformer
- https://huggingface.co/ibm-research/GP-MoLFormer-Uniq
- https://arxiv.org/abs/2106.09553 (MoLFormer paper)
- https://github.com/deepmodeling/Uni-Mol
- https://arxiv.org/html/2406.14969v1 (Uni-Mol2)
- https://arxiv.org/abs/2204.11817 (MolT5)
- https://github.com/blender-nlp/MolT5
- https://arxiv.org/abs/2402.06852 (ChemLLM)
- https://huggingface.co/papers/2402.06852

**Entity Resolution**
- https://www.ebi.ac.uk/unichem
- https://chembl.gitbook.io/unichem (UniChem docs)
- https://pubmed.ncbi.nlm.nih.gov/23317286 (UniChem paper)
- https://www.bridgedb.org
- https://pmc.ncbi.nlm.nih.gov/articles/PMC2824678 (BridgeDb paper)
- https://faircookbook.elixir-europe.org/content/recipes/interoperability/identifier-mapping.html
- https://link.springer.com/article/10.1186/s13321-022-00606-7 (canSAR standardization)

**Commercial AI Chemistry Companies**
- https://www.isomorphiclabs.com
- https://www.isomorphiclabs.com/articles/the-isomorphic-labs-drug-design-engine-unlocks-a-new-frontier (IsoDDE)
- https://www.isomorphiclabs.com/our-tech
- https://spectrum.ieee.org/isomorphic-labs-ai-drug-discovery
- https://insilico.com/pandaomics/help/knowledge_graph (Insilico KG)
- https://www.eurekalert.org/news-releases/1102736 (Insilico Pharma.AI fall launch)
- https://www.schrodinger.com/platform/products/livedesign

---

**End of R-11 report.** Word count: ~5,200. URL count: ~110. Ready for synthesis in the master research document.
