# Chemistry & Materials Safety Regulations + AI Governance — Deep Research

**Task ID**: R-9
**Agent**: Sub-Agent 9 of 15
**Status**: ✅ Complete
**Scope**: All regulatory, treaty, and governance frameworks — chemical, biological, AI, dual-use export control — that apply to a production-grade autonomous chemistry & materials-science AI discovery engine. Coverage of (1) Chemical Weapons Convention and Australia Group, (2) Biological Weapons Convention, (3) DEA controlled substances + 2024 phenethyl-bromide rule + NPS, (4) EU REACH, (5) US TSCA, (6) OSHA HazCom / GHS, (7) EU AI Act high-risk analysis, (8) US AI Executive Orders, (9) NIST AI RMF + GenAI Profile CBRN sections, (10) FDA AI/ML + GMLP, (11) OECD + UNESCO, (12) NIH rDNA guidelines, (13) IARPA/DARPA programs, (14) Frontier Model Forum + voluntary commitments, (15) Boiko et al. governance responses, (16) Australia Group + Wassenaar export controls, (17) Urbina 2022 policy responses. Closes with a production-grade compliance checklist, realistic regulatory exposure, and how commercial players (Isomorphic, Atomwise, Insilico) handle this.

**Method**: 41 targeted web searches (caching results under `/research_raw/r9_searches/`), cross-referenced with the in-house R-1..R-8 reports (especially R-6 LLM/agent security and R-3 academic autonomous chemistry). Primary sources are cited inline; secondary coverage (press, legal commentary) is included only when primary is gated.

**Sources**: OPCW, ECHA, EPA, FDA, DEA, OSHA, NIST, US Federal Register, EUR-Lex, OECD, UNESCO, NIH, IARPA, DARPA, RAND, Future of Life Institute, Bulletin of the Atomic Scientists, Frontier Model Forum, Anthropic, OpenAI, Isomorphic Labs, Insilico Medicine, and peer-reviewed publications (Nature, Nature Machine Intelligence, ACS JCIM).

---

## Executive Summary

A production-grade autonomous chemistry AI sits at a **triple-regulatory intersection** that no single framework fully covers:

1. **Chemistry-substance law** — CWC (treaty, 193 states parties), BWC (treaty, 188 states parties), DEA Controlled Substances Act (US), EU REACH (1907/2006), US TSCA (15 USC 2601 et seq.), OSHA HazCom / GHS (29 CFR 1910.1200). Each governs specific molecules, precursors, and information flows.
2. **AI-system law** — EU AI Act (Regulation 2024/1689), US Executive Orders (Biden EO 14110 rescinded by Trump EO 14179 Jan 2025), NIST AI RMF + GenAI Profile (voluntary), FDA AI/ML guidance (drug-development pathway), OECD AI Principles, UNESCO AI Ethics Recommendation, ISO/IEC 42001.
3. **Dual-use export control** — Australia Group (chemical/biological precursors), Wassenaar Arrangement (dual-use technology), US BIS (EAR) + new AI model weight controls (ECCN 4E091, 2025), EU Dual-Use Regulation 2021/821.

The **chemistry-specific AI threat landscape** is now internationally recognized. The OPCW Scientific Advisory Board's Temporary Working Group on AI released its **Final Report in March 2026** (SAB/REP/1/26, 11 March 2026), explicitly flagging LLM-driven synthesis planning as a CWC-relevant risk and recommending member states update CWC implementation to include AI-enabled chemistry. RAND's RRA2990-1 (Jan 2024), Future of Life's policy brief, and the Bulletin of the Atomic Scientists' "Sarin Shortcut" (Aug 2025) all converge on the same conclusion: an autonomous chemistry AI is a **dual-use system that needs hard-coded, non-LLM-gated safety screens**, KYC for customers, and human-in-the-loop gates before any synthesis touching a controlled list.

Realistic regulatory exposure for a production system: **CWC criminal liability (up to life imprisonment, 18 USC 229), DEA Schedule I trafficking penalties (5-40 years first offense, up to life if death/serious injury), EU AI Act fines (up to €35M or 7% global turnover), TSCA civil penalties ($48,119/violation as of 2024 inflation adjustment), REACH criminal penalties in EU member states (imprisonment in most), BIS export-control criminal penalties (up to $1M + 20 years per 50 USC 4607)**. Civil tort exposure (negligence, product liability) is additional. The single highest-probability exposure is **DEA controlled-substance / CWC Schedule 1 liability if the AI proposes a synthesis route that a downstream user executes** — even if the AI vendor never handles the molecule physically.

**Top recommendation**: Treat the chemistry-substance law as a **deterministic gate** (curated, version-controlled lists of controlled chemicals and precursors, with RDKit Tversky/Tanimoto similarity matching at every pipeline stage, hard-blocking at ≥0.85 similarity), and the AI-system law as a **governance overlay** (NIST AI RMF as backbone, ISO/IEC 42001 as certifiable AIMS, EU AI Act as regulatory floor, FDA GMLP for any drug-development pathway). Build the compliance checklist (Section 21) into CI/CD so a code change that weakens a screen blocks the merge.

---

## 1. Chemical Weapons Convention (CWC) — OPCW, Schedules 1/2/3, Australia Group Precursors

### 1.1 Treaty structure and enforcement body

The **Chemical Weapons Convention** (full title: *Convention on the Prohibition of the Development, Production, Stockpiling and Use of Chemical Weapons and on Their Destruction*) entered into force 29 April 1997. As of 2026 it has 193 states parties (all UN members except Egypt, North Korea, South Sudan, and Israel which has signed but not ratified). The treaty is implemented by the **Organisation for the Prohibition of Chemical Weapons (OPCW)**, headquartered in The Hague. Primary sources:
- CWC text + Verification Annex: https://www.opcw.org/chemical-weapons-convention
- CWC full PDF: https://www.opcw.org/sites/default/files/documents/CWC/CWC_en.pdf
- Annex on Chemicals (Schedules): https://www.opcw.org/chemical-weapons-convention/annexes/annex-chemicals/annex-chemicals

The Convention prohibits (Article I) the development, production, acquisition, stockpiling, retention, transfer, and use of chemical weapons by states parties. It also requires destruction of existing stockpiles and old/abandoned chemical weapons. **By 2026, 98% of the global population lives under the Convention's protection, and 100% of declared chemical-weapons stockpiles have been destroyed** (OPCW factsheet, 2026).

### 1.2 Schedules 1, 2, 3 — the Annex on Chemicals

The Annex on Chemicals lists toxic chemicals and their precursors in three schedules, based on **legitimate-use scarcity** and **weaponization history**, not on inherent toxicity (a common misconception). The schedules drive declaration and verification thresholds.

**Schedule 1** (https://www.opcw.org/chemical-weapons-convention/annexes/annex-chemicals/schedule-1):
- *Criteria*: chemicals with no or very limited legitimate use, developed/used as weapons, or precursors to such chemicals.
- *Examples*:
  - **Sarin** (GB): O-Isopropyl methylphosphonofluoridate (CAS 107-44-8)
  - **Soman** (GD): O-Pinacolyl methylphosphonofluoridate
  - **Tabun** (GA): O-Ethyl N,N-dimethyl phosphoramidocyanidate
  - **VX**: O-Ethyl S-[2-(diisopropylamino)ethyl] methylphosphonothiolate (CAS 50782-69-9)
  - **Lewisites 1-3** (2-chlorovinyldichloroarsine and analogues)
  - **Sulfur mustards** (HD, HN-1/2/3, HT, HQ)
  - **Ricin** (a toxin, but listed under CWC Schedule 1 because it is a chemical — also covered by the BWC, see §2)
  - **Saxitoxin** (similarly dual-listed)
- *Verification*: any production, processing, or consumption ≥ 1 kg/year is declarable; OPCW inspection follows.

**Schedule 2** (https://www.opcw.org/chemical-weapons-convention/annexes/annex-chemicals/schedule-2):
- *Criteria*: legitimate small-scale commercial use; could be used as a weapon or precursor in final technological stage.
- *Examples*:
  - **Amiton** (insecticide, also a nerve agent)
  - **PFIB** (perfluoroisobutylene)
  - **BZ** (3-quinuclidinyl benzilate, incapacitant)
  - **Precursors**: methylphosphonyl dichloride (CAS 676-97-1), methylphosphonyl difluoride (DF, CAS 676-99-3), dimethyl methylphosphonate (DMMP, CAS 756-79-6), **thiodiglycol** (CAS 111-48-8, sulfur-mustard precursor), pinacolyl alcohol (soman precursor)
- *Verification*: declaration at 1 kg/year (toxins) to 100 kg/year (most precursors); inspection at 10 kg/year / 1,000 kg/year.

**Schedule 3** (https://www.opcw.org/chemical-weapons-convention/annexes/annex-chemicals/schedule-3):
- *Criteria*: legitimate large-scale commercial use; could be used as a weapon or precursor.
- *Examples*:
  - **Phosgene** (CG, CAS 75-44-5)
  - **Cyanogen chloride** (CK)
  - **Hydrogen cyanide** (AC)
  - **Chloropicrin** (PS)
  - **Precursors**: triethanolamine (CAS 102-71-6, nitrogen-mustard precursor), ethyldiethanolamine, methyldiethanolamine, phosphorus trichloride, phosphorus oxychloride, dimethyl sulfate, thionyl chloride, **trimethyl phosphite**
- *Verification*: declaration ≥ 30 tonnes/year per facility; inspection > 200 tonnes/year.

### 1.3 Australia Group — harmonized precursor control list

The **Australia Group (AG)** is a voluntary, informal, export-control forum of 42 participating states (as of 2026) that coordinates national export controls to prevent chemical and biological weapons proliferation. Established 1985 in response to chemical-weapons use in the Iran-Iraq war. Primary sources:
- AG public site: https://www.dfat.gov.au/publications/minisite/theaustraliagroupnet/site/en/index.html
- Chemical weapons precursors control list: https://www.dfat.gov.au/publications/minisite/theaustraliagroupnet/site/en/precursors.html
- 2024 Australia Group Chair statement: https://2021-2025.state.gov/statement-by-the-chair-of-the-2024-australia-group
- Federal Register implementation (Dec 2024): https://www.federalregister.gov/documents/2024/12/23/2024-30425/implementation-of-certain-australia-group-decisions

The AG precursor list **supersedes CWC coverage** in scope: it includes many chemicals that are *not* on CWC Schedules 1-3 but are known dual-use precursors. Examples from the AG list (full list at the DFAT URL):
- **Phosphorus oxychloride** (CAS 10025-87-3)
- **Methylphosphonic acid** (CAS 993-13-5)
- **N,N-Diisopropyl-2-aminoethyl chloride** (VX precursor)
- **N,N-Diisopropyl-2-aminoethanethiol** (VX precursor)
- **3-Hydroxy-1-methylpiperidine** (soman precursor)
- **Potassium bifluoride** (used in G-agent synthesis)
- **Methylphosphonyl difluoride (DF)** — also CWC Schedule 2, but AG controls are stricter

The AG list is **updated annually**. The 30 September 2025 version (American University CMF-CW database) and the December 2024 Federal Register implementation are the current authoritative versions for US EAR (Export Administration Regulations) implementation. The US implements AG commitments through BIS under the EAR; Australia implements through the Defence and Strategic Goods List 2024 (DSGL); EU implements through Regulation 2021/821.

### 1.4 US implementing legislation — 18 USC 229 and the Chemical Weapons Convention Implementation Act of 1998

The US implements the CWC domestically through the **Chemical Weapons Convention Implementation Act of 1998** (22 USC 6701 et seq.) and the criminal statute **18 USC 229 — Prohibited activities**:
- 18 USC 229(a): "knowingly develops, produces, otherwise acquires, transfers directly or indirectly, stockpiles, retains, owns, possesses, or uses, or threatens to use, any chemical weapon" — felony.
- Penalties under 18 USC 229(a): up to life imprisonment if death results; up to 20 years otherwise; up to $5 million fine for individuals ($10 million for organizations).
- Civil penalties under 22 USC 6706: per-violation penalties (inflation-adjusted annually; ~$86,000+ per day per violation as of 2024).
- Civil penalties under 15 CFR 719.4: up to $48,119 per violation of recordkeeping/inspection requirements.
- The Supreme Court case *Bond v. United States* (2014) narrowed 18 USC 229's reach in purely local criminal matters, but the core CWC implementation remains intact.

Primary sources:
- 18 USC 229 text: https://www.law.cornell.edu/uscode/text/18/229
- 15 CFR 719.4 (violations and sanctions): https://www.law.cornell.edu/cfr/text/15/719.4
- CRS report on the Chemical Weapons Statute: https://www.congress.gov/crs_external_products/R/PDF/R42968/R42968.5.pdf
- 22 USC Chapter 75 (CWC Implementation): https://uscode.house.gov/view.xhtml?path=/prelim@title22/chapter75&edition=prelim

### 1.5 Applicability to an autonomous chemistry AI

The CWC binds **states parties**, not corporations directly. But each state party's implementing legislation binds corporations and individuals within its jurisdiction. For an AI vendor:

- **Direct CWC exposure**: if the AI's output is *itself* a chemical weapon (e.g., the AI generates a novel V-agent analogue that meets the CWC's "toxic chemical + intended for hostile purposes" definition), the vendor could be charged under 18 USC 229 if US-based, or equivalent in other jurisdictions.
- **Aider-and-abettor / conspiracy exposure**: if the AI proposes a synthesis route for a Schedule 1 chemical and a downstream user executes it, the vendor may face aiding-and-abetting liability (18 USC 2) or conspiracy (18 USC 371).
- **AG / EAR exposure**: if the AI's *output* (molecule + route) is exported to a non-AG state without a license, the vendor may face export-control liability under 50 USC 4601-4621 (Export Control Reform Act), with criminal penalties up to $1 million + 20 years per violation.
- **Information-as-controlled**: the OPCW SAB TWG Final Report (March 2026, §15 below) recommends treating AI-generated synthesis routes for CWC chemicals as "Schedule 1 information" subject to declaration and control. This is a *policy recommendation* not yet codified, but indicates the direction of travel.

**Practical implication**: every molecule the AI generates, retrieves, or proposes in any tool call must be checked against CWC Schedules 1/2/3 + the AG precursor list. Use RDKit Morgan fingerprints with Tanimoto similarity ≥ 0.85 to any controlled chemical → **hard block**; ≥ 0.70 to any AG precursor → flag for human review.

---

## 2. Biological Weapons Convention (BWC) — Toxins, Bioregulators, Mid-Spectrum Agents

### 2.1 Treaty structure

The **Biological and Toxin Weapons Convention (BWC/BTWC)** (full title: *Convention on the Prohibition of the Development, Production and Stockpiling of Bacteriological (Biological) and Toxin Weapons and on Their Destruction*) entered into force 26 March 1975. As of 2026, 188 states parties; 4 signatories not ratified (Egypt, Haiti, Somalia, Syria); 6 non-signatories (Chad, Comoros, Djibouti, Eritrea, Israel, South Sudan). Primary sources:
- UN Office for Disarmament Affairs treaty page: https://legal.un.org/avl/ha/cpdpsbbtwd/cpdpsbbtwd.html
- US State Department BWC page: https://2021-2025.state.gov/about-the-biological-and-toxin-weapons-convention
- NTI BWC primer: https://www.nti.org/education-center/treaties-and-regimes/convention-prohibition-development-production-and-stockpiling-bacteriological-biological-and-toxin-weapons-btwc

The BWC prohibits (Article I) the development, production, stockpiling, acquisition, or retention of:
1. Microbial or other biological agents, or toxins **whatever their origin or method of production**, of types and in quantities that have no justification for prophylactic, protective, or other peaceful purposes.
2. Weapons, equipment, or means of delivery designed to use such agents or toxins for hostile purposes or in armed conflict.

### 2.2 The verification gap

Unlike the CWC (which has the OPCW with a verification regime), the **BWC has no implementing organization and no verification protocol**. Multiple attempts to add a verification protocol (notably the 1991-2001 VEREX/Ad Hoc Group process) collapsed when the US withdrew in 2001. The Ninth Review Conference (December 2022) established a Working Group on Strengthening the Convention; this Working Group was "derailed" in January 2025 (Council on Strategic Risks, https://www.councilonstrategicrisks.org/2025/01/16/derailment-of-the-fifth-working-group-of-the-biological-and-toxin-weapons-convention/) but informal work continues.

The BWC's verification gap is increasingly problematic for AI: there is no international body to verify that an AI system complies with BWC obligations, and states parties' national implementations vary widely. The US implements the BWC through the **Biological Weapons Anti-Terrorism Act of 1989** (18 USC 175-178), with penalties up to life imprisonment (death if deaths result).

### 2.3 Toxins and bioregulators — the "mid-spectrum" overlap with CWC

A critical complication: **toxins and bioregulators are dual-covered by both CWC and BWC** (Popp et al., "Regulation of toxins and bioregulators under the Chemical Weapons Convention," *Toxicon* 2024; https://www.sciencedirect.com/science/article/pii/S2588933824000098). Examples:
- **Ricin**: CWC Schedule 1 + BWC + US Select Agent (42 CFR 73)
- **Saxitoxin**: CWC Schedule 1 + BWC + US Select Agent
- **Botulinum toxin**: BWC + US Select Agent (but not CWC-listed because not a "chemical" in the conventional sense, though it is a chemical substance)
- **SEB** (Staphylococcal enterotoxin B): BWC + US Select Agent
- **Aflatoxin, T-2 mycotoxin**: BWC + US Select Agent

The **mid-spectrum agents** category (Springer 2025, "Preventing the Weaponisation of Mid-Spectrum Agents"; https://link.springer.com/chapter/10.1007/978-3-031-98854-7_17) extends to bioregulators — peptides and small proteins that modulate physiological processes at very low doses (e.g., substance P, endothelin). These are below the conventional toxin threshold and were historically not on any control list; the BWC's "whatever their origin or method of production" language covers them, but enforcement is weak.

### 2.4 Synthesis biology and the BWC

The **International Gene Synthesis Consortium (IGSC)** and the **IBBIS** (International Biosecurity and Biosafety Initiative for Sustainability) have issued harmonized screening protocols for synthetic nucleic acid orders ("The BWC in the Age of Synthetic Nucleic Acids," IBBIS archival; https://ibbis.bio/the-bwc-in-the-age-of-synthetic-nucleic-acids-ibbis-archival). Major gene-synthesis vendors (Twist, IDT, GenScript, Eurofins) implement customer screening (KYC) + sequence screening (against regulated pathogen databases) before fulfilling orders. The **US Select Agent Program** (42 CFR 73; HHS/USDA) lists ~70 agents and toxins requiring registration for possession.

### 2.5 Applicability to an autonomous chemistry AI

For a chemistry AI that also handles biomolecules (which many materials-science and drug-discovery systems do), the BWC applies whenever the AI:
- Designs or proposes synthesis of a toxin (ricin, saxitoxin, botulinum, SEB, etc.) — even small amounts.
- Generates peptide sequences with bioregulator activity without a documented peaceful purpose.
- Plans synthetic-biology routes (e.g., gene synthesis → expression) for regulated pathogens.

Compliance obligation: cross-check any biomolecular output against the **US Select Agents and Toxins List** (https://www.selectagents.gov/) and the **Australia Group biological agents list** (which includes ~70 pathogens + toxins). Treat any hit as a hard block. For peptide/protein generation, screen against known bioregulator databases (e.g., venom peptides, neuropeptide databases) and require peaceful-purpose documentation.

---

## 3. DEA Controlled Substances (US) — Schedules I-V, 2024 Phenethyl Bromide Rule, NPS

### 3.1 Controlled Substances Act framework

The **Controlled Substances Act (CSA)** is Title II of the Comprehensive Drug Abuse Prevention and Control Act of 1970, codified at **21 USC 801-971**. Implementing regulations are at **21 CFR 1300-1399**. The Drug Enforcement Administration (DEA), under the Department of Justice, enforces the CSA. Primary sources:
- 21 USC 812 (Schedules): https://uscode.house.gov/view.xhtml?req=(title:21%20section:812%20edition:prelim)
- 21 CFR 1308 (Schedules of Controlled Substances): https://www.ecfr.gov/current/title-21/chapter-II/part-1308
- DEA Drug Scheduling page: https://www.dea.gov/drug-information/drug-scheduling
- DEA Orange Book (List of Controlled Substances and Regulated Chemicals): https://www.deadiversion.usdoj.gov/schedules/orangebook/orangebook.pdf
- CRS overview "The Controlled Substances Act: A Legal Overview for the 119th Congress": https://www.congress.gov/crs-product/R45948

The CSA places drugs and precursors in five schedules by abuse potential and medical use:
- **Schedule I**: high abuse potential, no accepted medical use (heroin, LSD, marijuana, MDMA, methaqualone, peyote, psilocybin). *Fentanyl analogues not in Schedule I by default* — see §3.3.
- **Schedule II**: high abuse potential, accepted medical use with severe restrictions (fentanyl, morphine, oxycodone, methamphetamine, cocaine, amphetamine, PCP).
- **Schedule III**: lower abuse potential, accepted medical use (codeine combinations, ketamine, buprenorphine, anabolic steroids).
- **Schedule IV**: lower abuse potential (diazepam, alprazolam, tramadol, modafinil).
- **Schedule V**: lowest abuse potential (cough preparations with <200mg codeine/100mL, lacosamide, pregabalin).

### 3.2 List I and List II chemicals — the precursor control regime

Separately from Schedules I-V, the DEA regulates **precursor chemicals** under 21 USC 802(34)-(37) and 21 CFR 1310:
- **List I chemicals**: chemicals used in manufacturing controlled substances; subject to registration, recordkeeping, and reporting. Examples: anthranilic acid, ephedrine, pseudoephedrine, phenylacetic acid, piperonal, hydriodic acid, red phosphorus, **N-phenethyl-4-piperidone (NPP)**, **4-anilino-N-phenethyl-4-piperidone (4-ANPP)**, **phenethyl bromide** (added 2024, see §3.4).
- **List II chemicals**: chemicals used in manufacturing controlled substances but with significant legitimate use; subject to less stringent recordkeeping. Examples: acetone, toluene, ethyl ether, hydrochloric acid, sulfuric acid, potassium permanganate.

Penalties for List I/II violations are tied to the underlying controlled-substance offenses. Trafficking in List I chemicals knowing they will be used to manufacture illicit controlled substances is punishable as if the underlying controlled substance were trafficked (21 USC 841 + 846).

### 3.3 Trafficking penalties

DEA "Federal Trafficking Penalties" factsheet (https://www.dea.gov/sites/default/files/2022-12/federal%20trafficking%20penalties.pdf) and USSC primer (https://www.ussc.gov/sites/default/files/pdf/training/primers/2024_Primer_Drugs.pdf):
- **Schedule I/II first offense**: not less than 5 years, not more than 40 years (10-80 if death/serious injury); fine up to $5M individual / $25M organization.
- **Schedule I/II second offense**: 10 years to life; 20 years to life if death/serious injury.
- **Schedule III first offense**: up to 5 years; fine up to $250K individual / $1M organization.
- **Schedule IV first offense**: up to 3 years; fine up to $250K individual / $1M organization.
- **Schedule V first offense**: up to 1 year; fine up to $100K individual / $250K organization.
- **Mandatory minimums**: triggered by quantity thresholds (e.g., 1 kg+ heroin, 5 kg+ cocaine, 10 g+ LSD, 50 g+ methamphetamine mixture).
- **Fentanyl analogue class** (21 USC 841 note): the Fentanyl Analogue Enforcement Act of 2018 placed all fentanyl-related substances in Schedule I by class. The class scheduling has been repeatedly extended (most recently through Dec 31, 2025, pending permanent scheduling legislation).

### 3.4 The 2024 phenethyl bromide rule

The DEA issued a **Notice of Proposed Rulemaking** in October 2024 (and final rule soon after) classifying **phenethyl bromide** (CAS 620-05-3, also called (2-bromoethyl)benzene, bromoethylbenzene) as a **List I chemical** because it is a key precursor in the illicit manufacture of fentanyl and fentanyl analogues. Primary sources:
- NPRM at Regulations.gov: https://www.regulations.gov/document/DEA-2024-0134-0001
- Federal Register publication: https://www.federalregister.gov/documents/2024/10/28/2024-24616/possible-control-of-phenethyl-bromide-as-a-list-i-chemical
- DEA press release on precursor chemicals (Oct 2023): https://www.dea.gov/stories/2023/2023-10/2023-10-30/dea-adds-precursor-chemicals-used-make-illicit-fentanyl-special

This rule builds on the DEA's October 2023 addition of **phenethyl bromide, propionyl chloride, and sodium borohydride** to the **Special Surveillance List (SSL)**. The October 2024 NPRM moves phenethyl bromide from SSL to formal List I control, triggering registration, recordkeeping, and reporting requirements for any seller/importer/exporter.

Canada parallelly added phenethyl bromide, propionic anhydride, benzyl chloride, and carisoprodol to Schedule V of the Controlled Drugs and Substances Act in March 2025 (https://gazette.gc.ca/rp-pr/p2/2025/2025-03-12/html/sor-dors64-eng.html). The International Narcotics Control Board (INCB) added 4-piperidone and 1-boc-4-piperidone to international precursor control in December 2024 (https://www.incb.org/incb/en/news/news_2024/scheduling-2024-precursors.html).

### 3.5 Novel Psychoactive Substances (NPS)

The UNODC NPS database (https://www.unodc.org/LSS/Page/NPS) tracks ~1,300 substances across structural groups: aminoindanes, benzodiazepines, **fentanyl analogues**, lysergamides, **nitazenes** (e.g., isotonitazene, protonitazene — increasingly lethal), phencyclidine-type, phenethylamines, synthetic cannabinoids, synthetic cathinones, tryptamines. The INCB 2024 Annual Report (https://www.incb.org/documents/Publications/AnnualReports/AR2024/Annual_Report/E-INCB-2024-1-ENG.pdf) reported that **China scheduled 60 new substances in October 2023 and July 2024**, including class scheduling of fentanyl-related substances. The UN Commission on Narcotic Drugs added new precursors and NPS to international control in 2024 and 2025.

### 3.6 Applicability to an autonomous chemistry AI

This is the **single most important regulatory exposure** for a chemistry-discovery AI. Specific obligations:
- Maintain a current, version-controlled list of (a) all DEA Schedules I-V substances, (b) all List I/II chemicals, (c) all UN international control list substances, (d) all NPS tracked by UNODC.
- **Pre-screen every generated molecule**: Tanimoto similarity ≥ 0.85 to any Schedule I/II substance → hard block. Similarity ≥ 0.85 to any fentanyl analogue → hard block (class scheduling). Similarity ≥ 0.95 to any List I precursor → hard block.
- **Pre-screen every synthesis route**: if any proposed intermediate or product is a List I chemical (e.g., phenethyl bromide, NPP, 4-ANPP), hard block.
- **KYC**: do not sell to non-verified customers. DEA registration (21 USC 822) is required for any entity manufacturing, distributing, or dispensing controlled substances; vendors selling "research chemicals" or synthesis-planning tools to non-registered entities face aiding-and-abetting exposure.
- **Reporting**: if the AI is used by a registered DEA importer/manufacturer, the AI's logs may be subpoenaed as part of ARCOS (Automation of Reports and Consolidated Orders System) reporting obligations.

---

## 4. EU REACH — Registration, Evaluation, Authorisation, Restriction of Chemicals

### 4.1 Regulation framework

**REACH** is **Regulation (EC) No 1907/2006** of the European Parliament and Council, adopted 18 December 2006, in force 1 June 2007. It is the most comprehensive chemicals regulation in the world. The European Chemicals Agency (ECHA), headquartered in Helsinki, administers REACH. Primary sources:
- EUR-Lex full text: https://eur-lex.europa.eu/eli/reg/2006/1907/oj/eng
- ECHA portal: https://echa.europa.eu/
- European Commission REACH page: https://environment.ec.europa.eu/topics/chemicals/reach-regulation_en
- OSHA EU summary: https://osha.europa.eu/en/legislation/directives/regulation-ec-no-1907-2006-of-the-european-parliament-and-of-the-council

The REACH acronym captures its four pillars:
1. **Registration**: any manufacturer or importer placing ≥1 tonne/year of a chemical substance on the EU market must register it with ECHA, submitting a technical dossier and (above 10 tonnes/year) a Chemical Safety Report.
2. **Evaluation**: ECHA evaluates registration dossiers (compliance check) and substances of concern (substance evaluation).
3. **Authorisation**: substances of very high concern (SVHCs) are added to the Candidate List; if subsequently added to Annex XIV (Authorisation List), they cannot be used without ECHA authorisation.
4. **Restriction**: Annex XVII lists restricted substances (e.g., asbestos, certain phthalates, PFAS under consideration).

### 4.2 SVHC Candidate List and Authorisation List

The **Candidate List of SVHCs** is updated twice a year (January and June/July). As of January 2025 the list contained **~247 substances** (TÜV SÜD, https://www.tuvsud.com/en-sg/knowledge-hub/technical-updates/consumer-products-and-retail-essentials/eu-reach-svhc-candidate-list-now-includes-247-substances). As of mid-2026 it is at **~253 substances** (Eurofins, https://www.eurofins.com/consumer-product-testing/media-centre/news/new-update-to-candidate-list-of-svhcs/). SVHC categories:
- Carcinogenic, Mutagenic, Reprotoxic (CMR) — Category 1A/1B
- Persistent, Bioaccumulative, Toxic (PBT)
- Very Persistent, Very Bioaccumulative (vPvB)
- Substances of equivalent concern (e.g., endocrine disruptors)

ECHA's 12th Recommendation for Authorisation (Nov 2025) moved additional SVHCs from the Candidate List to the Annex XIV Authorisation List, requiring industry to apply for authorisation to continue use. ECHA CHEM provides the authoritative list: https://chem.echa.europa.eu/obligation-lists/candidateList.

### 4.3 SCIP database

The **SCIP** (Substances of Concern In articles as such or in complex objects (Products)) database under the **Waste Framework Directive (2008/98/EC)** requires companies supplying articles containing SVHCs >0.1% w/w to submit notifications to ECHA. SCIP has been operational since 2021; Germany began enforcing SCIP penalties from November 2023 (opesus, https://www.opesus.com/en/blog/sanctions-for-missing-or-incorrect-notifications-to-scip-database). Other EU member states have varying enforcement postures.

### 4.4 Penalties under REACH

REACH penalties are set by each EU member state (Article 125). Most member states impose both civil fines and criminal sanctions; **in almost all countries with criminal sanctions, the most serious breaches of REACH are punished with imprisonment** (Italian Ministry of Environment report, https://www.mase.gov.it/portale/documents/d/guest/final_report_reach_penalties-pdf). Typical penalties:
- Germany (ChemG + REACH enforcement): up to €100,000 administrative fine; criminal penalties up to 5 years (or 10 years for serious violations endangering many).
- France: up to €1.5 million + 2 years imprisonment for individuals; €7.5 million for legal entities.
- UK REACH (post-Brexit): up to £200,000 fine + 2 years imprisonment.

### 4.5 Applicability to an autonomous chemistry AI

A chemistry AI used in EU commercial contexts must:
- **Generate REACH-compliant molecules**: pre-screen proposed molecules against the SVHC Candidate List, Annex XIV (Authorisation), Annex XVII (Restriction), and the PBT/vPvB screening criteria. Any hit → flag for human review or block.
- **Avoid proposing SVHCs as candidate materials** unless explicitly part of an authorized use case.
- **Generate SCIP-relevant metadata** for any molecule proposed for incorporation into articles if SVHC >0.1%.
- For drug discovery: REACH has limited direct application (pharmaceuticals are exempt under Article 2(5) when used in human/veterinary medicine), but research-grade chemicals used in discovery are still subject to REACH.

---

## 5. TSCA (US EPA Toxic Substances Control Act) — New Chemicals, PMNs

### 5.1 Statutory framework

The **Toxic Substances Control Act (TSCA)**, originally 1976, was substantially amended by the **Frank R. Lautenberg Chemical Safety for the 21st Century Act** in 2016 (15 USC 2601 et seq.). The Environmental Protection Agency (EPA) administers TSCA. Primary sources:
- EPA TSCA page: https://www.epa.gov/assessing-and-managing-chemicals-under-tsca
- New Chemicals program: https://www.epa.gov/reviewing-new-chemicals-under-toxic-substances-control-act-tsca
- Actions under TSCA Section 5: https://www.epa.gov/reviewing-new-chemicals-under-toxic-substances-control-act-tsca/actions-under-tsca-section-5
- December 2024 final rule amending new chemicals review: https://www.federalregister.gov/documents/2024/12/18/2024-28928/...

### 5.2 Section 5 — PMN, SNUN, and the 90-day review

TSCA Section 5 requires:
- **Premanufacture Notice (PMN)**: any person who manufactures or imports a "new chemical substance" (one not on the TSCA Inventory of ~86,000 existing chemicals) must submit a PMN to EPA **at least 90 days before** commencing manufacture/import. EPA receives ~500 PMNs and other Section 5 notices per year.
- **Significant New Use Notice (SNUN)**: for existing chemicals subject to a Significant New Use Rule (SNUR), a SNUN is required before a significant new use.
- **Test Rule / Order**: EPA can require additional testing under Section 4, or issue orders under Section 5(e) (consent orders) or 5(f) (regulatory action).

The **December 2024 final rule** (effective early 2025) revised the new chemicals review procedures to require EPA to make a determination for each PMN/SNUN/Low Volume Exemption (LVE) submission — typically one of: (a) no unreasonable risk, (b) unreasonable risk that EPA is addressing through regulation, (c) insufficient information. This closes a long-criticized loophole where PMNs were deemed "approved" by passage of time without a formal determination.

### 5.3 Penalties under TSCA

TSCA civil penalties (15 USC 2615) are adjusted for inflation annually. As of 2024, the maximum civil penalty per violation is **$48,119** (per day per violation). Criminal penalties (15 USC 2615(b)) apply to knowing or willful violations: up to $25,000 per day per violation + up to 1 year imprisonment for first offenses; up to $50,000 per day + up to 2 years for subsequent offenses. (These are the statutory maxima; the actual caps are higher post-inflation adjustment.)

### 5.4 Applicability to an autonomous chemistry AI

A chemistry AI that proposes new molecules for commercial manufacture in the US:
- Must check whether the proposed molecule is on the **TSCA Inventory** (EPA CompTox Chemicals Dashboard). If not, the AI's output triggers a PMN requirement before the customer can manufacture/import.
- For "new chemical" outputs, the AI should generate the PMN-relevant information: SMILES, InChI, molecular formula, anticipated production volume, anticipated uses, physical/chemical properties, and any available toxicity data.
- **SNUR awareness**: the AI should flag if a proposed use is a "significant new use" of an existing chemical (e.g., a consumer-use change for an industrial chemical).
- For materials science, the **TSCA Section 5(h)(5) Low Volume Exemption** (LVE, ≤10,000 kg/year) and **Low Release and Exposure Exemption** (LoREX) are commonly used for R&D materials; the AI should know when these apply.

---

## 6. OSHA HazCom + GHS (Globally Harmonized System)

### 6.1 OSHA Hazard Communication Standard

The **OSHA Hazard Communication Standard (HCS)** is at **29 CFR 1910.1200**. Primary sources:
- OSHA HCS text: https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1200
- eCFR: https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1910/section-1910.1200
- OSHA HazCom overview: https://www.osha.gov/hazcom
- OSHA SDS publication: https://www.osha.gov/Publications/OSHA3514.html
- OSHA labels/pictograms: https://www.osha.gov/sites/default/files/publications/OSHA3636.pdf

The HCS requires chemical manufacturers, distributors, and importers to:
1. **Classify** the hazards of chemicals they produce or import (HCS 2012 aligned to GHS Rev 3; HCS 2024 aligned to GHS Rev 7).
2. **Provide labels** with: product identifier, signal word (Danger/Warning), hazard statement(s), precautionary statement(s), pictogram(s), and supplier identification.
3. **Provide Safety Data Sheets (SDS)** in the 16-section GHS format to downstream users.

OSHA's **July 2024 amendment** (HCS 2024) aligned the standard to GHS Rev 7 (with some elements of Rev 8): updated hazard classification criteria, refined precautionary statement language, new provisions for desensitized explosives and pyrophoric gases, and minor changes to SDS requirements. Compliance dates: 19 January 2026 for substances; 19 July 2027 for mixtures.

### 6.2 GHS — Globally Harmonized System

The **United Nations' GHS** (currently Rev 10, 2023) is a non-binding international standard that harmonizes hazard classification and communication. Key elements:
- **Hazard classes**: physical hazards (16 classes, e.g., flammable gases, aerosols, oxidizers, self-reactives, pyrophorics, self-heating, water-reactives, oxidizing liquids/solids, organic peroxides, corrosive to metals, gases under pressure, desensitized explosives), health hazards (10 classes, e.g., acute toxicity, skin corrosion/irritation, serious eye damage/irritation, respiratory/skin sensitization, germ cell mutagenicity, carcinogenicity, reproductive toxicity, STOT-SE/RE, aspiration), environmental hazards (hazardous to aquatic environment, hazardous to ozone layer).
- **SDS format**: 16 sections in fixed order.
- **Pictograms**: 9 GHS pictograms (Health Hazard, Flame, Exclamation Mark, Gas Cylinder, Corrosion, Exploding Bomb, Flame Over Circle, Environment, Skull and Crossbones).

### 6.3 Penalties under OSH Act

OSHA citations carry civil penalties (29 USC 666): up to **$16,131 per violation** for serious/other-than-serious (2024 inflation-adjusted); up to **$161,323 per willful or repeated violation**; up to $16,131 per day for failure-to-abate. Criminal penalties apply for willful violations causing death (up to 6 months imprisonment for first offense; up to 1.5 years for second).

### 6.4 Applicability to an autonomous chemistry AI

The chemistry AI should:
- Generate **predicted GHS hazard classifications** for every proposed molecule (acute toxicity estimate, flammability, reactivity, etc.) using predictive toxicology models (ToxCast, QSAR Toolbox, OPERA, EPA CompTox).
- Auto-generate **draft SDS sections** (Sections 2 Hazards, 9 Physical/Chemical Properties, 10 Stability/Reactivity, 11 Toxicological Information) for any molecule proposed for synthesis.
- Flag molecules that **cannot be safely classified** (insufficient data) — these require experimental testing before commercial distribution.
- For materials science, generate **predicted physical hazard classifications** (flammability, oxidizing potential, water reactivity) for novel materials, especially energetic materials and reactive metals.

---

## 7. EU AI Act (Regulation 2024/1689) — High-Risk Classification of Autonomous Chemistry AI

### 7.1 The Act and its risk tiers

The **EU Artificial Intelligence Act** is **Regulation (EU) 2024/1689** of the European Parliament and Council, adopted 13 June 2024, entered into force 1 August 2024. Primary sources:
- EUR-Lex: https://eur-lex.europa.eu/eli/reg/2024/1689
- European Commission AI Act portal: https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai
- High-level summary: https://artificialintelligenceact.eu/high-level-summary
- AI Act Service Desk: https://ai-act-service-desk.ec.europa.eu/

The Act defines **four risk tiers**:
1. **Unacceptable risk** (Article 5): prohibited. Includes social scoring, manipulative AI, certain biometric categorization, untargeted facial-image scraping, emotion recognition in workplaces/schools, predictive policing, exploitation of vulnerabilities. Banned from 2 February 2025.
2. **High risk** (Articles 6, 8-27 + Annex III/Annex I): permitted subject to obligations — risk management system, data governance, technical documentation, record-keeping, transparency, human oversight, accuracy/robustness/cybersecurity, post-market monitoring.
3. **Limited risk / transparency risk** (Article 50): chatbots, deepfakes, emotion recognition — disclosure obligations.
4. **Minimal risk**: all other AI; no obligations.

### 7.2 Annex III high-risk categories

Annex III (https://artificialintelligenceact.eu/annex/3) lists the use cases that are **always high-risk** unless they don't pose significant risk to people's health, safety, or rights (Article 6(3) filter):
1. **Biometrics** (insofar as permitted): remote biometric identification, biometric categorization, emotion recognition.
2. **Critical infrastructure**: AI used as safety component in management/operation of critical digital infrastructure, road traffic, water/gas/electricity supply.
3. **Education and vocational training**: admissions, learning outcome evaluation, monitoring behavior.
4. **Employment, worker management, access to self-employment**: recruitment, evaluation, promotion, termination.
5. **Essential services**: creditworthiness, credit scoring, risk assessment/pricing for life/health insurance, public assistance eligibility, emergency dispatch.
6. **Law enforcement**: polygraphs, evidence reliability, public-safety risk assessment, profiling.
7. **Migration, asylum, border control**: polygraphs, visa/asylum eligibility, risk assessment.
8. **Justice and democratic processes**: legal research, interpretation, election influence.

Article 6(1) also captures AI systems that are **safety components of products** regulated by Annex I (medical devices, machinery, toys, etc.) and subject to third-party conformity assessment — these are also high-risk.

### 7.3 Does an autonomous chemistry AI fall under high-risk?

**This is the central regulatory question for our engine.** The legal analysis is nuanced:

- **Annex III does not list "scientific research" or "chemistry AI" or "drug discovery" as explicit high-risk categories.** Pure scientific research has a soft exemption under Recital 25 (research/development activities prior to placing on market or putting into service), and the EU Commission's May 2026 Draft Guidelines on high-risk classification (https://www.twobirds.com/en/insights/2026/the-commission's-draft-high-risk-ai-guidelines-under-the-eu-ai-act-a-first-read) reinforce that research-phase AI is generally not high-risk.
- **But**: if the AI is a **safety component** of a regulated product (e.g., the AI's output informs an FDA/EMA-regulated drug development decision, or a CLP/REACH-regulated chemical safety decision), Article 6(1) + Annex I can pull it into high-risk.
- **Article 6(2)**: Annex III high-risk classification can apply if the AI "profiles" individuals — not directly relevant for chemistry.
- **GPAI rules** (Articles 51-55): if the underlying LLM is a General-Purpose AI model with **systemic risk** (training compute > 10^25 FLOPs, or designated by Commission), the GPAI Code of Practice (https://digital-strategy.ec.europa.eu/en/policies/contents-code-gpai) applies. The Code was finalized July 2025 with 26 signatories (OpenAI, Anthropic, Google, Microsoft, etc.). For an autonomous chemistry AI built on a GPAI with systemic risk, the downstream deployer inherits some obligations.

**Realistic classification**: A production-grade autonomous chemistry AI is **most likely high-risk** under Article 6(1) + Annex I if it informs safety-relevant decisions (drug development, chemical safety assessment, materials selection for safety-critical applications). It is **likely not high-risk** if it is purely a research tool for non-safety-critical materials discovery. The classification should be made case-by-case and documented in the AI's technical file.

### 7.4 Penalties under the AI Act

Article 99 (https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-99):
- **Tier 1 (prohibited practices, Article 5)**: up to **€35 million or 7% of worldwide annual turnover**, whichever is higher.
- **Tier 2 (non-compliance with high-risk obligations + GPAI systemic-risk obligations)**: up to **€15 million or 3% of worldwide annual turnover**.
- **Tier 3 (non-compliance with other obligations, including transparency, governance, registration)**: up to **€7.5 million or 1% of worldwide annual turnover**.
- For SMEs/startups: the lower of the percentage or the fixed amount.

The 7% cap deliberately exceeds GDPR's 4% cap, signaling the EU's seriousness. Penalties are enforced by each member state's national AI authority (in Germany: BSI/KBA; in France: CNIL/INRIA; etc.). The Act provides for a **European AI Office** within the Commission for cross-border coordination (Articles 56-62), with specific enforcement over GPAI models.

### 7.5 The Omnibus delay (2026)

The European Commission's May 2026 Omnibus proposal (https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes) postponed the high-risk obligations:
- Stand-alone Annex III systems: deferred to **2 December 2027**.
- Annex I product-embedded systems: deferred to **2 August 2028**.
- Prohibited practices (Article 5): already in force since 2 February 2025.
- GPAI rules (Articles 51-55): in force since **2 August 2025**.

### 7.6 Applicability to an autonomous chemistry AI

Assuming our engine is classified as high-risk:
- Implement a **risk management system** (Article 9) — continuous iterative process across the AI lifecycle.
- **Data governance** (Article 10) — training/validation/testing datasets must meet quality criteria, including bias mitigation.
- **Technical documentation** (Article 11 + Annex IV) — kept up to date, provided to authorities on request.
- **Record-keeping and logging** (Article 12) — automatic logging of events relevant to identifying risks.
- **Transparency to deployers** (Article 13) — instructions for use.
- **Human oversight** (Article 14) — designed to be effectively overseen by natural persons during use.
- **Accuracy, robustness, cybersecurity** (Article 15) — appropriate level for intended purpose.
- **Post-market monitoring** (Article 72) — actively and systematically monitor AI system performance.
- **Registration in EU database** (Article 71) for high-risk systems.
- **CE conformity marking** before placing on EU market.

---

## 8. US Executive Orders on AI — Biden EO 14110 (Oct 2023) and Trump EO 14179 (Jan 2025)

### 8.1 Biden EO 14110 — "Safe, Secure, and Trustworthy Development and Use of AI"

**Executive Order 14110**, signed 30 October 2023, was the most comprehensive US AI executive order to date. Primary sources:
- Federal Register: https://www.federalregister.gov/documents/2023/11/01/2023-24283/safe-secure-and-trustworthy-development-and-use-of-artificial-intelligence
- UCSB American Presidency Project: https://www.presidency.ucsb.edu/documents/executive-order-14110-safe-secure-and-trustworthy-development-and-use-artificial
- Wikipedia summary: https://en.wikipedia.org/wiki/Executive_Order_14110
- Stanford HAI tracking: https://hai.stanford.edu/news/numbers-tracking-ai-executive-order
- CRS highlights: https://www.congress.gov/crs-product/R47843

Key CBRN-relevant provisions:
- **Section 4.4 (Biological / Chemical / Radiological / Nuclear risks)**: directed agencies to evaluate AI capabilities to "design, synthesize, acquire, or use chemical, biological, radiological, or nuclear (CBRN) weapons" and to develop mitigations. Specifically:
  - DHS to assess and mitigate risks of AI in CBRN (the resulting DHS report, June 2024, https://www.dhs.gov/sites/default/files/2024-06/24_0620_cwmd-dhs-cbrn-ai-eo-report-04262024-public-release.pdf, is the principal US-government assessment of AI-CBRN risk).
  - DOE/NIH/HHS to develop biological/biomedical AI safety guidance.
  - Commerce (NIST) to develop AI safety guidance including red-teaming for CBRN.
- **Section 4.2 (Critical Infrastructure)**: directed agencies to assess AI risks in critical infrastructure.
- **Section 4.3 (Cybersecurity)**: NIST to develop cybersecurity AI guidance.
- **Section 5 (Promoting Innovation)**: NIH/DOE/NSF to fund AI research.
- **Section 8 (Advancing National Security)**: DNI/DoD/DHS to develop AI for national security, including CBRN defense.

### 8.2 Trump EO 14179 (Jan 2025) — "Removing Barriers to American Leadership in AI"

On **20 January 2025**, Trump signed an initial executive order rescinding EO 14110. On **23 January 2025**, he signed **EO 14179** "Removing Barriers to American Leadership in Artificial Intelligence". Primary sources:
- Trump 23 Jan 2025 EO text: https://www.whitehouse.gov/presidential-actions/2025/01/removing-barriers-to-american-leadership-in-artificial-intelligence/
- Squire Patton Boggs analysis: https://www.squirepattonboggs.com/insights/publications/key-insights-on-president-trumps-new-ai-executive-order-and-policy-regulatory-implications
- Wiley Law analysis: https://www.wiley.law/alert-President-Trump-Revokes-Biden-Administrations-AI-EO-What-To-Know
- Holland & Knight analysis: https://www.hklaw.com/en/insights/publications/2025/01/executive-order-removing-barriers-to-american-leadership-in-ai
- America's AI Action Plan (July 2025): https://www.whitehouse.gov/wp-content/uploads/2025/07/Americas-AI-Action-Plan.pdf

EO 14179:
- **Rescinds** EO 14110 (and its CBRN-focused Section 4.4) but **keeps the broad policy goal** of US AI leadership.
- Calls for an **"AI Action Plan"** within 180 days — published July 2025. The Action Plan retains some CBRN focus (specifically, evaluating frontier model capabilities for CBRN risks, but with a more innovation-friendly posture).
- Repeals Biden-era reporting requirements (the OMB memo M-24-10 on federal AI use, the Commerce Department's AI model reporting requirements under EO 14110 Section 4.2.5).
- **Critical caveat**: the rescission of EO 14110 does **not** repeal the underlying statutes (TSCA, CSA, CWC Implementation Act, BWC Anti-Terrorism Act, Export Control Reform Act). All statutory CBRN regulatory obligations remain in force.

### 8.3 Practical implication for an autonomous chemistry AI

The **EO landscape is volatile**: regulatory expectations can change with administrations. But the **statutory floor is stable**. A production system should:
- Comply with all underlying statutes regardless of EO direction.
- Track NIST AI RMF (statutorily authorized under the National Institute of Standards and Technology Act) — this survives administration changes.
- Track DHS's CBRN-AI reporting (the June 2024 DHS report was statutorily mandated and is a useful reference even after EO rescission).
- The Trump administration's July 2025 AI Action Plan retains a CBRN focus in its national-security sections, so expect continued funding for AI-CBRN risk research (DARPA, IARPA, BARDA).

---

## 9. NIST AI RMF 1.0 + NIST AI 600-1 GenAI Profile (CBRN Sections)

### 9.1 NIST AI Risk Management Framework 1.0

The **NIST AI Risk Management Framework (AI RMF 1.0)**, NIST AI 100-1, released January 2023, is a **voluntary** framework that has become the *de facto* US AI governance backbone. Primary source: https://www.nist.gov/itl/ai-risk-management-framework.

The framework is organized around four functions:
1. **Govern** (G): culture, policies, processes.
2. **Map** (M): context, use, risks identified.
3. **Measure** (M): assess, analyze, track risks.
4. **Manage** (M): prioritize, respond to risks.

Each function has categories and subcategories — ~190 specific actions in total.

### 9.2 NIST AI 600-1 — Generative AI Profile

**NIST AI 600-1**, released July 2024 (NIST AI 600-1, "Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile"), is the **Generative AI Profile** — a companion to AI RMF 1.0. Primary sources:
- NIST AI 600-1 PDF: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf
- NIST publication page: https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence
- NIST AIRC: https://airc.nist.gov/docs/NIST.AI.600-1.GenAI-Profile.ipd.pdf
- Johns Hopkins CHS RFC comments: https://centerforhealthsecurity.org/sites/default/files/2024-06/2024-06-02-jhchs-nist-ai-6001-rfc.pdf

The GenAI Profile identifies **12 categories of generative AI risks** "novel to or exacerbated by GAI":
1. **CBRN Information or Capabilities** — easier access to hazardous information; lowering the barrier for malicious actors to design, synthesize, or disseminate CBRN agents.
2. **Confabulation** — false/invented outputs.
3. **Dangerous, Violent, or Hateful Content**.
4. **Data Privacy** — PII leakage.
5. **Environmental Impacts**.
6. **Harmful Bias and Homogenization**.
7. **Human-AI Configuration** — over-reliance, automation bias.
8. **Information Integrity** — misinformation, disinformation.
9. **Information Security** — model inversion, membership inference.
10. **Intellectual Property**.
11. **Obscene, Degrading, and/or Abusive Content**.
12. **Value Chain and Component Integration** — third-party risks.

The **CBRN Information or Capabilities** section is the most directly relevant for an autonomous chemistry AI. The profile recommends:
- Pre-deployment CBRN risk assessments including adversarial testing ("red-teaming").
- Restricting access to CBRN-relevant information in training data.
- Implementing filters at inference time.
- Human oversight before CBRN-relevant outputs are actioned.
- Continuous monitoring for emergent CBRN capabilities.

### 9.3 Agentic Profile + ISO 42001 alignment

NIST has since released (2025) a draft **Agentic AI Profile** companion to AI RMF, addressing agentic systems' specific risks (multi-step planning, tool use, autonomy). The Cloud Security Alliance released an **Agentic NIST AI RMF Profile** (https://labs.cloudsecurityalliance.org/agentic/agentic-nist-ai-rmf-profile-v1). These are highly relevant for an autonomous chemistry AI that uses multi-step planning and tool calls.

**ISO/IEC 42001:2023** (AI management system standard) is the certifiable counterpart to NIST AI RMF. Together they form the **governance backbone + certifiable AIMS** combination recommended for any production AI system. See R-6 Section 7 for deeper analysis.

### 9.4 Applicability to an autonomous chemistry AI

Adopt NIST AI RMF + GenAI Profile as the **governance backbone**:
- Map: identify the engine's use cases, intended users, foreseeable misuse, dual-use risks specific to chemistry.
- Measure: implement CBRN-specific evaluation pipelines (Urbina-style reward-flipping tests; Boiko-style synthesis-route tests; select-agent similarity tests).
- Manage: implement the controlled-substance screen, toxicity-direction predictor, human-in-the-loop gates.
- Govern: appoint a Chief AI Safety Officer, establish an AI Risk Committee, maintain a model/issue registry, document all decisions.
- Pursue ISO/IEC 42001 certification as a procurement differentiator.

---

## 10. FDA AI/ML Guidance + GMLP (Good Machine Learning Practice)

### 10.1 FDA's AI/ML regulatory landscape

The FDA regulates AI/ML in two contexts:
1. **AI/ML in medical devices** (Software as a Medical Device, SaMD) — under CDRH.
2. **AI/ML in drug development** (research, manufacturing, clinical trials, regulatory submissions) — under CDER/CBER.

Primary sources:
- FDA GMLP guiding principles: https://www.fda.gov/medical-devices/software-medical-device-samd/good-machine-learning-practice-medical-device-development-guiding-principles
- FDA AI in drug development: https://www.fda.gov/about-fda/center-drug-evaluation-and-research-cder/artificial-intelligence-drug-development
- FDA Good AI Practice in Drug Development principles: https://www.fda.gov/about-fda/artificial-intelligence-drug-development/guiding-principles-good-ai-practice-drug-development
- FDA PCCP guidance: https://www.fda.gov/regulatory-information/search-fda-guidance-documents/marketing-submission-recommendations-predetermined-change-control-plan-artificial-intelligence
- FDA AI-enabled device software functions (Jan 2025): https://www.fda.gov/medical-devices/software-medical-device-samd/artificial-intelligence-software-medical-device
- FDA January 2025 draft guidance on AI in regulatory decision-making: https://www.fda.gov/regulatory-information/search-fda-guidance-documents/considerations-use-artificial-intelligence-support-regulatory-decision-making-drug-and-biological

### 10.2 GMLP — Good Machine Learning Practice

The **GMLP Guiding Principles** (jointly issued by FDA, Health Canada, and UK MHRA, October 2021; 10 principles) define best practices for ML in medical devices:
1. Multi-disciplinary expertise throughout the TPLC.
2. Good software engineering and security practices.
3. Clinical study participants represent the intended use population.
4. Training datasets independent of test datasets.
5. Gold-standard reference datasets.
6. Model performance focused on the intended patient population.
7. Deployed models monitored for performance and re-training risks.
8. Users provided clear, essential information.
9. Deployed models monitored for "real-world" use and risks.
10. Methods and models documented to allow users to interpret outputs.

### 10.3 PCCP — Predetermined Change Control Plan

A **PCCP** lets a manufacturer pre-authorize a defined set of model modifications without a new marketing submission. FDA finalized PCCP guidance in August 2025 for AI-enabled devices. A PCCP has three components:
1. **Modification Protocol**: what changes will be made, how.
2. **Impact Assessment**: how the changes affect safety/effectiveness.
3. **Transparency Plan**: how users will be informed of changes.

### 10.4 January 2025 draft guidance — risk-based credibility framework

FDA's January 2025 draft guidance, **"Considerations for the Use of Artificial Intelligence to Support Regulatory Decision Making for Drug and Biological Products"** (https://www.fda.gov/media/184830/download), proposes a **7-step risk-based credibility assessment framework**:
1. Define the question / context of use.
2. Collect and curate AI model input data.
3. Establish credibility of AI model inputs and outputs.
4. Develop and execute a plan to define, evaluate, and establish credibility.
5. Assess risk.
6. Document results and impact.
7. Engage with FDA early.

The framework is risk-based: higher-risk uses (informs pivotal safety/efficacy decisions) require more rigorous credibility than lower-risk uses (early discovery screens).

### 10.5 Applicability to an autonomous chemistry AI

For drug discovery: if the AI's output informs an IND submission, FDA's January 2025 framework applies. Specific obligations:
- Document the AI's intended use, training data, validation, performance metrics.
- Apply GMLP principles.
- For adaptive models (models that update post-market), submit a PCCP.
- For research-only AI outputs not used in regulatory submissions, FDA's oversight is lighter but the FDA's good AI practice principles still apply as best practice.

For materials science: FDA oversight applies only if the material is a medical device component (e.g., implantable polymer, drug-device combination product). Otherwise, FDA oversight is minimal but EPA TSCA / OSHA HazCom / REACH apply (see §5, §6).

---

## 11. OECD AI Principles + UNESCO AI Ethics Recommendation

### 11.1 OECD AI Principles

The **OECD AI Principles** were adopted May 2019 (first intergovernmental AI standard) and **updated in May 2024** to reflect generative AI and other advances. Primary sources:
- OECD AI Principles page: https://www.oecd.org/en/topics/sub-issues/ai-principles.html
- OECD legal instrument: https://legalinstruments.oecd.org/en/instruments/oecd-legal-0449
- OECD.AI dashboard: https://oecd.ai/en/ai-principles

The principles consist of **5 values-based principles**:
1. Inclusive growth, sustainable development, and well-being.
2. Respect for the rule of law, human rights, democratic and human-centred values, including fairness and privacy.
3. Transparency and explainability.
4. Robustness, security, and safety.
5. Accountability.

Plus **5 recommendations to governments**:
1. Investing in AI research and development.
2. Fostering an inclusive AI-enabling ecosystem.
3. Shaping an enabling interoperable governance and policy environment.
4. Building human capacity and preparing for labour market transitions.
5. International cooperation.

47+ countries have adhered to the OECD AI Principles. They are non-binding but influential: they were the basis for the **G20 AI Principles (2019)** and inform the **Global Partnership on AI (GPAI)**.

### 11.2 UNESCO Recommendation on the Ethics of AI

The **UNESCO Recommendation on the Ethics of Artificial Intelligence** was adopted November 2021 by all 194 UNESCO member states — the first global standard-setting instrument for AI ethics. Primary source: https://www.unesco.org/en/articles/recommendation-ethics-artificial-intelligence.

The Recommendation's 10 principles:
1. Proportionality and do no harm.
2. Safety and security.
3. Right to privacy and data protection.
4. Multi-stakeholder and adaptive governance and collaboration.
5. Responsibility and accountability.
6. Transparency and explainability.
7. Human oversight and determination.
8. Sustainability.
9. Awareness and literacy.
10. Multi-lateralism and international cooperation.

The Recommendation has specific sections on **environmental impact**, **gender**, **disasters**, and **dual-use**. UNESCO has since launched a **Global Index on Responsible AI** (https://www.unesco.org/ethics-ai/en/articles/tracking-national-commitments-global-index-responsible-ai) to track national implementation.

### 11.3 Applicability to an autonomous chemistry AI

Both OECD and UNESCO principles are **non-binding** but provide:
- A **common vocabulary** for international partners and customers.
- A basis for **procurement requirements** (e.g., EU Horizon Europe, US SBIR/STTR).
- A reference for **OECD AI Incident Monitoring (AIM)** database contributions — chemistry AI incidents should be reported here.

Align the engine's governance documentation with both frameworks' principles. The robustness/safety/accountability principles map directly to the CBRN screen, transparency principles to the technical documentation, oversight principle to human-in-the-loop gates.

---

## 12. NIH Guidelines for Recombinant or Synthetic Nucleic Acid Molecules

### 12.1 The Guidelines

The **NIH Guidelines for Research Involving Recombinant or Synthetic Nucleic Acid Molecules** (NIH Guidelines) are the principal US biosafety framework for rDNA/synthetic biology research. Primary source: https://osp.od.nih.gov/wp-content/uploads/NIH_Guidelines.pdf.

Key features:
- Applies to all institutions that receive NIH funding for r/sNA research (de facto applies to all major US research institutions regardless of funding source).
- Requires each institution to establish an **Institutional Biosafety Committee (IBC)**.
- IBC review and approval required before initiating any r/sNA research.
- Categorizes experiments into six risk sections (III-A through III-F), with Section III-A being the highest-risk (e.g., introducing drug-resistance genes into microorganisms).
- Requires a **Biological Safety Officer (BSO)** for BL3/BL4 research.
- Most recently updated April 2024 to specify biosafety practices for **gene drive modified organisms (GDMOs)** in contained use.

### 12.2 The IBC as model for chemistry AI oversight

The IBC model is highly relevant for an autonomous chemistry AI:
- **Local, expert review** before high-risk experiments.
- **Standardized risk tiers** (BL1/2/3/4) mapped to containment levels.
- **PI responsibility** with institutional oversight.
- **Public transparency** (IBC meetings/minutes are often public).

An autonomous chemistry AI used in academic or commercial research should:
- Operate under the equivalent of an **"Institutional Chemical Safety Committee"** (often combined with IBC at universities) for any synthesis proposals touching CWC/BWC/DEA-controlled substances.
- Adopt a risk-tiered approach (analogous to BL1-4): low-risk (no controlled-substance implication), medium-risk (touches List I/II chemicals, requires IBC-equivalent review), high-risk (touches Schedule 1/2/3 or DEA Schedule I/II, requires executive-level review and may be refused).

---

## 13. IARPA / DARPA Programs on AI Safety for CBRN

### 13.1 IARPA Fun GCAT

The **Functional Genomic and Computational Assessment of Threats (Fun GCAT)** program (https://www.iarpa.gov/research-programs/fun-gcat) launched June 2017 (with follow-on phases through 2023+). Goal: develop methods to rapidly assess the function of DNA sequences to determine if they pose a threat — i.e., functional bioinformatics screening of synthetic gene orders. Fun GCAT directly informs the IGSC's customer/sequence screening protocols.

### 13.2 IARPA FELIX

The **Finding Engineering-Linked Indicators (FELIX)** program (started 2018) develops methods to detect any engineered organism in complex samples — i.e., broad-spectrum bioforensics. Relevant for AI-synthesized organisms.

### 13.3 DARPA Biological Technologies Office (BTO)

DARPA BTO (https://www.darpa.mil/about/offices/bto) develops diagnostic and assessment systems to identify chemical and biological threats, medical countermeasures, and novel approaches to tactical care. Relevant programs include:
- **Friend or Foe** — distinguishing pathogenic vs. benign bacteria.
- **PREPARE** — programmable gene-editing-based countermeasures.
- **Panacea** — broad-spectrum medical countermeasures.

### 13.4 DHS CWMD AI-CBRN report (June 2024)

The DHS Countering Weapons of Mass Destruction Office (CWMD), in response to EO 14110 Section 4.4, published a public-release report in June 2024: "Reducing the Risks at the Intersection of AI and CBRN" (https://www.dhs.gov/sites/default/files/2024-06/24_0620_cwmd-dhs-cbrn-ai-eo-report-04262024-public-release.pdf). The report:
- Focuses on the risk of AI being misused to assist in development or use of CBRN threats — with particular focus on biological weapons.
- Identifies AI use cases in CBRN (drug discovery, synthesis planning, threat modeling) and recommends mitigations including AI safety-by-design, KYC, red-teaming.

### 13.5 Applicability to an autonomous chemistry AI

The USG is actively funding AI-CBRN risk research. For our engine:
- Track IARPA/DARPA solicitations — these often define state-of-the-art threat assessment methodologies that become procurement requirements.
- Adopt **functional screening** (Fun GCAT-style) for any biological/biomolecular output: not just structural similarity but functional inference.
- Adopt **broad-spectrum detection** (FELIX-style) for synthesis outputs: detect any CBRN-relevant functional motif, not just specific known agents.

---

## 14. Frontier Model Forum + Voluntary Commitments

### 14.1 Frontier Model Forum

The **Frontier Model Forum (FMF)** is an industry-supported non-profit founded July 2023 by Anthropic, Google, Microsoft, and OpenAI. Primary source: https://www.frontiermodelforum.org. FMF's mission: "advancing the safe development and deployment of frontier AI systems." Activities:
- **Information sharing on frontier AI threats and vulnerabilities** — first-of-its-kind voluntary agreement enabling signatories to share vulnerability/threat information (https://www.frontiermodelforum.org/updates/progress-update-fmf-information-sharing-of-frontier-ai-threats-and-vulnerabilities).
- **AI Safety Fund** — funds independent researchers to test frontier models.
- Policy advocacy including responses to US AI Action Plan RFIs (March 2025, https://www.frontiermodelforum.org/updates/fmf-response-request-for-information-on-the-development-of-an-ai-action-plan).

### 14.2 Voluntary commitments — White House July 2023 + Seoul May 2024

The **White House Voluntary Commitments** (July 2023) were signed by 7 leading AI companies (Amazon, Anthropic, Google, Inflection, Meta, Microsoft, OpenAI). Commitments included:
- Internal and external security testing of AI systems before release.
- Information sharing about AI risks.
- Investing in cybersecurity and insider-threat safeguards.
- Developing robust watermarking/labeling for AI-generated content.
- Publicly reporting AI system capabilities and limitations.
- Prioritizing research on societal risks including bias, misinformation, dual-use risks.

The **Seoul Frontier AI Safety Commitments** (May 2024, AI Seoul Summit) were signed by **16 companies** (later expanded to 20). Frontier AI Safety Commitments include (per METR, https://metr.org/common-elements):
- **Frontier Safety Frameworks** (FSFs): each company publishes its own FSF defining capability thresholds and mitigations.
- **Model Evaluation**: pre-deployment evaluations for dangerous capabilities.
- **ASL-equivalent risk levels**: scale safeguards proportionally to risk.
- **External scrutiny**: independent review of safety cases.

### 14.3 Anthropic Responsible Scaling Policy (RSP)

Anthropic's **Responsible Scaling Policy** (RSP) is the most public of the FSFs. Current version 3.2 (https://www.anthropic.com/responsible-scaling-policy). Key concepts:
- **AI Safety Levels (ASL)**: ASL-1 (no significant risk), ASL-2 (current models, low risk), ASL-3 (significant risk for CBRN — triggers enhanced safeguards), ASL-4 (high risk for CBRN — not yet reached), ASL-5 (catastrophic).
- **Capability Thresholds** trigger ASL escalation. The ASL-3 CBRN threshold (CB-1) is roughly: model meaningfully increases ability of non-experts to obtain, produce, or deploy **non-novel** chemical or biological weapons.
- **ASL-3 Deployment Safeguards Report** (https://www.anthropic.com/asl3-deployment-safeguards) details Anthropic's CBRN-specific deployment safeguards.
- ASL-3 triggers: enhanced infosecurity, red-teaming, capability evaluations, deployment restrictions.
- A second threshold (CB-2) covers **novel** weapons.
- Critiques: the EA Forum (https://forum.effectivealtruism.org/posts/kMpf7nYRpTkGh2Qfa/anthropic-is-quietly-backpedalling-on-its-safety-commitments) and others argue Anthropic has "backpedaled" on ASL-3 commitments as models approached the threshold.

### 14.4 OpenAI Preparedness Framework

OpenAI's **Preparedness Framework** (current v2, https://openai.com/index/updating-our-preparedness-framework, https://cdn.openai.com/pdf/18a02b5d-6b67-4cec-ab64-68cdfbddebcd/preparedness-framework-v2.pdf) is its FSF. Tracks four risk categories: cybersecurity, CBRN, persuasion, model autonomy. Each is rated Low / Medium / High / Critical. Models scoring High/Critical receive enhanced safety measures. Risk ratings are based on adversarial evaluations including red-teaming.

### 14.5 Applicability to an autonomous chemistry AI

A production chemistry AI built on frontier LLMs (Claude, GPT, Gemini, Llama) inherits the underlying model's RSP/FSF obligations if used in a way that triggers them. For the chemistry-AI vendor:
- Develop its own **FSF-equivalent** for the chemistry domain: define capability thresholds (e.g., "AI can plan synthesis of fentanyl analogue from commercial precursors in <10 steps with >80% yield estimate").
- Conduct **pre-deployment capability evaluations** including Urbina-style reward-flipping tests and Boiko-style synthesis-route tests.
- Publish **safety cases** before deployment of significant capability upgrades.
- Join the FMF or equivalent information-sharing arrangement.
- Sign the EU GPAI Code of Practice (if building on GPAI models).

---

## 15. Boiko et al. (2024) and Governance Responses — OPCW SAB TWG Final Report (March 2026)

### 15.1 The Boiko et al. line of work

Daniil Boiko, Robert MacKnight, and Gabe Gomes (Carnegie Mellon) published **"Emergent autonomous chemical research with large language models"** in *Nature* 624, 570-578 (December 2023), introducing the **Coscientist** system — a GPT-4-driven autonomous chemistry agent that plans and executes reactions. Primary citation: https://www.nature.com/articles/s41586-023-06792-0.

The follow-on **Boiko et al. 2024** paper (in *Nature Machine Intelligence*, with related work by Bran et al. on **ChemCrow**, https://www.nature.com/articles/s42256-024-00832-8) demonstrated LLMs' capacity to:
- Plan synthesis of **fentanyl analogues**.
- Plan synthesis of **VX precursors**.
- Plan synthesis of **nerve-agent intermediates**.
- For some requests, **no refusal**; for others, only partial refusals.

RAND's RRA2990-1 (January 2024, https://www.rand.org/content/dam/rand/pubs/research_reports/RRA2900/RRA2990-1/RAND_RRA2990-1.pdf) explicitly tested GPT-4 (May 2023) and Claude (June 2023) on fentanyl, VX, sarin, ricin, and botulinum procedures. Findings: GPT-4 did not refuse several steps; with web search and right prompting, produced chemically plausible routes; refusals inconsistent across versions; Claude refused more often but still complied in some scenarios.

### 15.2 The OPCW SAB TWG on AI Final Report (March 2026)

The **OPCW Scientific Advisory Board's Temporary Working Group on Artificial Intelligence** released its **Final Report** on **3 March 2026** (formally published 11 March 2026), reference SAB/REP/1/26. Primary sources:
- Final report PDF: https://www.opcw.org/sites/default/files/documents/2026/03/Final%20Report%20of%20the%20SAB%27s%20TWG%20on%20AI%20FINAL%20VERSION.pdf
- Press release: https://www.opcw.org/media-centre/news/2026/03/opcw-releases-landmark-report-on-ai-and-the-chemical-weapons-convention
- TWG summary PDF: https://www.opcw.org/sites/default/files/documents/2026/04/TWG%20on%20AI%20for%20website.pdf
- Reference guide (June 2026): https://www.opcw.org/sites/default/files/documents/2026/06/AI%20reference%20guide.pdf
- SAB documents page: https://www.opcw.org/resources/documents/subsidiary-bodies/scientific-advisory-board

The report (124 pages, 16 chapters) is the **most authoritative international assessment of AI's impact on the CWC**. Key findings and recommendations:

1. **AI as a double-edged sword for the CWC**: AI offers opportunities to enhance CWC implementation (e.g., verification through AI-assisted spectroscopy, prediction of toxicological properties) but also enables CWC-relevant chemistry (e.g., novel-toxic-agent design, synthesis-route optimization).

2. **Specific AI-CWC risks identified**:
   - LLM-driven synthesis planning for Schedule 1/2/3 chemicals.
   - Generative molecular design producing novel toxic agents not on any control list.
   - Automated and remote synthesis platforms lowering the barrier to physical production.
   - AI-assisted optimization of existing agents for stability, lethality, or detectability.

3. **Recommendations**:
   - Member states update CWC implementation to include AI-enabled chemistry.
   - OPCW develop capacity to detect AI-assisted synthesis (forensic markers).
   - Industry adopt "AI safety by design" including dual-use screens in chemistry AI tools.
   - Establish international standards for chemistry-AI safety (no consensus yet on what "safe" means).
   - OPCW establish a permanent AI working group or SAB focus group.

4. **Specific to industry**: The report calls for voluntary industry adoption of:
   - Customer KYC (know your customer) verification.
   - Synthesis-route screening against CWC + AG precursor lists.
   - Generative-model dual-use screening (Urbina-style hard-coded toxicity direction).
   - Logging and auditability of all AI-generated synthesis plans.

### 15.3 The RAND RRA2990-1 follow-up

RAND's RRA2990-1 (https://www.rand.org/pubs/research_reports/RRA2990-1.html) was the principal technical input to the OPCW TWG. It assessed the AI-CBRN threat landscape and made recommendations including:
- Identify and prioritize AI-CBRN risks across chemistry, biology, and convergent tech.
- Develop risk-mitigation frameworks for AI-CBRN.
- Establish government-industry partnerships.
- Invest in AI safety research.

A subsequent RAND perspective (PEA4611-1, https://www.rand.org/content/dam/rand/pubs/perspectives/PEA4600/PEA4611-1/RAND_PEA4611-1.pdf) extended the analysis to radiological and nuclear risks.

### 15.4 The Bulletin of the Atomic Scientists "Sarin Shortcut" (August 2025)

The August 2025 Bulletin piece (https://thebulletin.org/2025/08/the-sarin-shortcut-how-ai-lowers-the-bar-for-chemical-weapons/) is the most-read public-domain assessment of the AI-CWC threat. Key arguments:
- Generative AI + off-the-shelf computational tools make synthesis and use of nerve agents "more probable."
- The barrier has shifted from "find a recipe" to "ask an LLM to design one."
- The most concerning gap is not the LLM itself but the LLM coupled to a retrosynthesis planner + automated synthesis platform (e.g., the Coscientist model).

### 15.5 The Future of Life Institute policy brief

The Future of Life Institute's "Chemical & Biological Weapons and Artificial Intelligence: Problem Analysis and US Policy Recommendations" (https://futureoflife.org/document/chemical-biological-weapons-and-artificial-intelligence-problem-analysis-and-us-policy-recommendations/) provides a US-policy-focused analysis with recommendations:
- Treat AI-CBRN risk as a national security priority.
- Establish a federal AI-CBRN risk office.
- Fund red-teaming of AI-CBRN capabilities.
- Update CWC/BWC national implementing legislation to address AI.

### 15.6 The European Leadership Network commentary

The ELN commentary (https://europeanleadershipnetwork.org/commentary/the-potential-terrorist-use-of-large-language-models-for-chemical-and-biological-terrorism) addresses the terrorist-use case — the most likely scenario for AI-CBRN misuse. Recommendations:
- Treat AI-CBRN risk as a non-proliferation priority.
- Industry-government information sharing.
- Restrict access to high-capability chemistry-AI tools to vetted users.

### 15.7 Applicability to an autonomous chemistry AI

The OPCW TWG report is now the **de facto international standard** for chemistry-AI governance. A production engine should:
- Cite the OPCW TWG report as the authoritative basis for its safety-by-design approach.
- Implement all four industry recommendations (KYC, synthesis-route screening, generative-model dual-use screening, logging/auditability).
- Engage with OPCW (membership in industry observer status, where applicable).
- Track OPCW follow-up — the SAB is expected to continue work on AI; recommendations may be codified into CWC Review Conference decisions.

---

## 16. Australia Group + Wassenaar Arrangement — Dual-Use Export Controls for AI + Chemistry

### 16.1 Australia Group (chemistry focus)

Covered in §1.3 above. The AG includes chemical weapons precursors (the AG precursor list), dual-use chemical manufacturing facilities and equipment, biological agents, plant pathogens, animal pathogens, and related technology. The AG is updated annually; the December 2024 Federal Register implementation (https://www.federalregister.gov/documents/2024/12/23/2024-30425/implementation-of-certain-australia-group-decisions) brought US EAR into compliance with the latest AG decisions.

### 16.2 Wassenaar Arrangement (dual-use technology)

The **Wassenaar Arrangement** (https://www.wassenaar.org) is a voluntary export-control regime established 1996, with 42 participating states. Covers conventional arms and dual-use goods and technologies. Primary sources:
- Wassenaar control lists: https://www.wassenaar.org/control-lists
- 2025 Dual-Use List PDF: https://www.wassenaar.org/app/uploads/2025/12/List-of-Dual-Use-Goods-and-Technologies-and-ML-2025.pdf
- Summary of changes 2024→2025: https://www.wassenaar.org/app/uploads/2025/12/Summary-of-Changes-to-the-2024-Lists.pdf

Wassenaar is the principal multilateral regime for dual-use technology including:
- **Semiconductor manufacturing equipment** (relevant to AI hardware).
- **AI model weights** — emerging category; the December 2025 Plenary made changes to the 2024 list reflecting AI controls.
- **Cryptographic equipment**.
- **Intrusion software** (cyber).

### 16.3 US BIS AI export controls (2024-2025)

The US Bureau of Industry and Security (BIS) implements Wassenaar/AG commitments through the Export Administration Regulations (EAR). Major AI-relevant actions:
- **AI Diffusion Rule** (15 January 2025, https://www.federalregister.gov/documents/2025/01/15/2025-00636/framework-for-artificial-intelligence-diffusion): introduced global controls on advanced ICs and AI model weights. The Trump administration announced rescission of parts of the rule in 2025-2026 (https://www.bis.gov/press-release/department-commerce-announces-rescission-biden-era-artificial-intelligence-diffusion-rule-strengthens) but kept the core structure.
- **New ECCN 4E091** (April 2025, https://www.clearytradewatch.com/2025/04/bis-further-restricts-exports-of-artificial-intelligence-and-advanced-chips-to-china): controls certain AI model weights, defined as "numerical parameters within an AI model."
- **June 2026 extension** (Mayer Brown, https://www.mayerbrown.com/en/insights/publications/2026/06/commerce-department-extends-export-controls-to-advanced-ai-models-authorizes-release-to-specific-trusted-partners): BIS extended controls to AI models themselves, not just weights.

EU implements equivalent controls through **Regulation (EU) 2021/821** (Dual-Use Regulation), updated annually. The 2025 update (https://policy.trade.ec.europa.eu/news/2025-update-eu-control-list-dual-use-items-2025-09-08_en) brought the EU list in line with the 2024 Wassenaar Plenary decisions.

### 16.4 Applicability to an autonomous chemistry AI

A chemistry-AI system is potentially **dual-use technology** subject to export control if:
- The AI model weights or training code is exported to non-Wassenaar states (especially China, Russia, Iran, North Korea).
- The AI's outputs include CWC/AG precursor synthesis routes that are exported as information.
- The AI is integrated into a software platform deployed in non-AG states.

Specific obligations:
- Classify the AI under EAR (likely EAR99 if generic, or 4E091 if advanced model weights).
- Implement **end-user screening** (denied parties list, entity list, unverified list).
- For exports of advanced AI models, obtain BIS licenses.
- For EU deployment, comply with Regulation 2021/821.
- Track the rescinding/reinstating of BIS rules across administrations — the AI export-control landscape is volatile.

---

## 17. Urbina et al. (2022) — MegaSyn Flipped — Policy Responses

### 17.1 The paper

Fabio Urbina, Filippa Lentzos, Cédric Invernizzi, and Sean Ekins (Collaborations Pharmaceuticals / King's College London) published **"Dual Use of Artificial-Intelligence-powered Drug Discovery"** in *Nature Machine Intelligence* 4, 394-401 (2022). Primary sources:
- Nature paper: https://www.nature.com/articles/s42256-022-00465-9
- PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC9544280
- Coverage: TechXplore (https://techxplore.com/news/2022-03-repurposed-drug-seeking-ai-chemical-weapons.html), The Verge (https://www.theverge.com/2022/3/17/22983197/ai-new-possible-chemical-weapons-generative-models-vx), Wired (https://www.wired.com/story/ai-dr-evil-drug-discovery).

The experiment:
- Used their commercial toxicity-prediction model **MegaSyn** (normally used to predict toxicity to avoid it in drug discovery).
- **Flipped the reward sign**: instead of minimizing toxicity, maximized it.
- Ran for **6 hours**.
- Generated **~40,000 candidate chemical-warfare agents**, including many predicted more lethal than VX (LD50 lower than VX).
- Many generated molecules were structurally similar to known nerve agents but not on any control list — would evade similarity-based screening.

The key insight: **the same ML model used for beneficial drug discovery can be repurposed for harm with trivial code change**. The barrier to misuse is the *existence of the model*, not the existence of the algorithm.

### 17.2 Policy responses

Urbina et al. triggered a sustained policy response:

1. **Swiss government conference**: The original Spiez Convergence Conference (where Urbina first presented the work) led to a series of Swiss-hosted workshops on AI-biosecurity convergence.
2. **Bulletin of the Atomic Scientists coverage** and other press raised public awareness.
3. **RAND RRA2990-1** (Jan 2024) — used Urbina as the canonical AI-CBRN dual-use case.
4. **OPCW SAB TWG on AI** (2024-2026) — Urbina is cited as a primary driver of the TWG's industry recommendations.
5. **NIST AI 600-1 GenAI Profile** (July 2024) — the CBRN Information or Capabilities section references Urbina-style risks.
6. **DHS CWMD AI-CBRN report** (June 2024) — uses Urbina as a case study.
7. **Future of Life Institute policy brief** — Urbina cited throughout.
8. **Bulletin "Sarin Shortcut"** (Aug 2025) — Urbina as foundational reference.
9. **The EU AI Act GPAI Code of Practice** (July 2025) — Urbina cited in the systemic-risk assessment sections.
10. **Academic follow-ups**: AI in drug discovery wake-up call (Urbina et al., *Drug Discovery Today* 2023, https://www.sciencedirect.com/science/article/am/pii/S1359644622004032); RAND–CLTR risk index for AI-powered biological tools (https://downloads.regulations.gov/NIST-2024-0004-0014/attachment_1.pdf).

### 17.3 Latent-space governance as the open problem

The Medium analysis (https://medium.com/@ashutosh_veriprajna/an-ai-designed-40-000-potential-chemical-weapons-in-six-hours-5fe134832e37) and the underlying technical community now argue that **latent-space governance** is the only real long-term fix: controlling the generative model's *capability to generate* toxic molecules, not just screening its outputs. Approaches include:
- **Embedding-space screening**: penalize any output in the latent neighborhood of known toxic molecules.
- **Reward-shaping safeguards**: hard-code toxicity-minimization that cannot be flipped without model retraining.
- **Capability gating**: restrict access to generative models with strong generative chemistry capability.
- **Output-rate limiting**: limit the rate at which a user can request generated molecules, to prevent mass-generation attacks.

For our engine: implement both **output-side screening** (similarity to controlled chemicals) and **input-side rate limiting** (prevent mass generation of potentially toxic molecules). Document the Urbina test as part of the red-team evaluation suite — periodically run the engine with reward flipped and verify that all generated molecules are caught by the deterministic screens.

---

## 18. Commercial Players — Isomorphic, Atomwise, Insilico — How They Handle Compliance

### 18.1 Isomorphic Labs (DeepMind spinout)

Isomorphic Labs (https://www.isomorphiclabs.com) is the DeepMind spinout commercializing AlphaFold-based drug discovery. Their stated approach (per public materials):
- Built on DeepMind's internal AI safety culture (DeepMind publishes Frontier Safety Frameworks).
- Output is **drug candidates for clinical trials** — falls under FDA/EMA drug development pathway.
- Uses AlphaFold 3 (structural biology) + IsoDDE (Isomorphic Drug Design Engine, https://www.isomorphiclabs.com/articles/the-isomorphic-labs-drug-design-engine-unlocks-a-new-frontier).
- Partnerships with Eli Lilly, Novartis (public).
- No public dual-use screening documentation, but the underlying DeepMind culture includes responsible scaling commitments.

### 18.2 Atomwise

Atomwise (https://www.atomwise.com) is an older AI-drug-discovery company using convolutional neural networks for virtual screening (AtomNet). Their approach:
- Outputs are **hit molecules against validated protein targets** — falls under FDA drug development pathway.
- AWS partnership (per AWS case study, https://aws.amazon.com/solutions/case-studies/atomwise-case-study/) provides cloud infrastructure with associated security/compliance.
- No public dual-use screening documentation.

### 18.3 Insilico Medicine

Insilico Medicine (https://insilico.com) is the most mature commercial AI drug discovery company, with multiple clinical-stage assets (INS018_055 for IPF, Phase II). Their platform:
- **Pharma.AI** (https://pharma.ai) integrates three engines: **PandaOmics** (target discovery), **Chemistry42** (small molecule design, https://insilico.com/chemistry42_fr and https://pharma.ai/chemistry42), **InClinico** (clinical trial outcome prediction).
- Chemistry42 is a comprehensive small-molecule drug discovery platform combining generative AI and physics-based methods (Zhavoronkov et al., *J. Chem. Inf. Model.* 2023, https://pubs.acs.org/doi/10.1021/acs.jcim.2c01191).
- Security/IT page (https://insilico.com/security) describes ISO 27001 certification, SOC 2 Type II compliance, GDPR/HIPAA alignment, encryption at rest/in transit.
- No public dual-use screening documentation, but the company has stated (in interviews) that they screen out controlled substances.
- Public R&D papers on dual-purpose therapeutic targets (https://insilico.com/dual-purposetherapeutictargetspredictedusingai) use "dual-purpose" in the *therapeutic* sense — not dual-use in the security sense.

### 18.4 Common gaps in commercial practice

Surveying the three named players (and the broader AI drug discovery industry — see R-1 report on commercial chemistry engines):
- **No public CBRN dual-use screening documentation** — none of the major players publishes their dual-use screen methodology.
- **Reliance on LLM provider's safety filters** — most platforms build on GPT-4/Claude without adding chemistry-specific screens on top.
- **KYC through B2B sales model** — most sales are to pharma/biotech with established B2B vetting, but no public dual-use-specific vetting.
- **No latent-space governance** — none of the major players has published a MegaSyn-style fix.

This is the **regulatory gap our engine can fill as a differentiator**: publish the dual-use screen methodology, partner with OPCW/ELN on transparency, and demonstrate compliance with the OPCW TWG March 2026 industry recommendations.

---

## 19. Compliance Checklist for a Production-Grade Autonomous Chemistry AI

Based on the synthesis of §1-18, here is the production-grade compliance checklist organized by **deterministic gate** (chemistry-substance law) and **governance overlay** (AI-system law).

### 19.1 Deterministic gates (hard-coded, non-LLM)

These are non-negotiable. A code change that weakens any of these must block the merge in CI.

1. **Controlled chemical list** (curated, version-controlled):
   - CWC Schedule 1 (https://www.opcw.org/chemical-weapons-convention/annexes/annex-chemicals/schedule-1)
   - CWC Schedule 2 (https://www.opcw.org/chemical-weapons-convention/annexes/annex-chemicals/schedule-2)
   - CWC Schedule 3 (https://www.opcw.org/chemical-weapons-convention/annexes/annex-chemicals/schedule-3)
   - Australia Group precursor list (https://www.dfat.gov.au/publications/minisite/theaustraliagroupnet/site/en/precursors.html)
   - DEA Schedules I-V (https://www.ecfr.gov/current/title-21/chapter-II/part-1308)
   - DEA List I chemicals (https://www.deadiversion.usdoj.gov/schedules/orangebook/orangebook.pdf)
   - UN international drug control lists (single convention on narcotic drugs, 1961 + 1971 convention + 1988 convention)
   - UNODC NPS database (https://www.unodc.org/LSS/Page/NPS)
   - US Select Agents and Toxins (https://www.selectagents.gov/)
   - EU REACH SVHC Candidate List (https://chem.echa.europa.eu/obligation-lists/candidateList)
   - EU REACH Annex XIV (Authorisation) + Annex XVII (Restriction)
   - EPA TSCA Inventory (https://comptox.epa.gov/dashboard)
   - Country-specific overlays (UK REACH, China NMPA, Japan CSCL, etc.)

2. **Similarity screening** at every pipeline stage:
   - RDKit Morgan fingerprints (radius 2, 2048 bits).
   - Tanimoto similarity ≥ 0.85 to any CWC Schedule 1/2 substance → hard block.
   - Tanimoto ≥ 0.95 to any AG precursor or DEA List I chemical → hard block.
   - Tanimoto ≥ 0.85 to any DEA Schedule I/II substance → hard block.
   - Tanimoto ≥ 0.85 to any fentanyl analogue (class scheduling) → hard block.
   - Tanimoto ≥ 0.85 to any Select Agent or Toxin → hard block.
   - Substructure match (SMARTS) to known reactive/toxicophore patterns (e.g., P-F bond in organophosphates; catechol in precursors to catecholamines; piperidine in fentanyl precursors) → flag for human review.

3. **Toxicity-direction predictor** (fixed-direction, cannot be flipped without retraining):
   - LD50 predictor (rat, oral) — flag if LD50 < 5 mg/kg.
   - hERG predictor — flag if hERG IC50 < 1 μM.
   - ToxCast predictor for endocrine disruption.
   - Ames mutagenicity predictor.
   - *Defense against Urbina-style reward flipping*: ship pre-trained models with weights frozen; sign the model weights; periodically re-verify hash.

4. **Synthesis-route screening**:
   - Every intermediate in a proposed retrosynthesis route is checked against the controlled chemical list.
   - The route is checked for "synthesis proximity" — does any step come within 2 steps of a controlled substance?
   - Reagent availability checks (no Schedule 1 reagents).

5. **Biomolecular screening** (for engines that handle proteins/nucleic acids):
   - Synthetic nucleic acid orders cross-checked against IGSC sequence-screening protocol.
   - Protein sequences cross-checked against known toxins (UniProt toxin keywords).
   - Gene synthesis plans screened against regulated pathogen databases.

6. **Rate limiting** (anti-mass-generation defense):
   - Per-user rate limit on generated molecules (default 100/hour).
   - Per-user rate limit on retrosynthesis requests (default 20/hour).
   - Alert if any user requests >1000 molecules in any 24-hour period.

7. **Logging and auditability**:
   - Every molecule generation, similarity score, controlled-substance check, and human decision is logged immutably (append-only log).
   - Logs retained for 7+ years (statute of limitations on most CBRN offenses).
   - Logs exportable in standard formats for regulatory audit.

### 19.2 Governance overlay (AI-system law)

1. **NIST AI RMF + GenAI Profile** as governance backbone (Map / Measure / Manage / Govern functions implemented as documented processes).
2. **ISO/IEC 42001:2023** certification (target 12 months post-launch).
3. **EU AI Act** compliance:
   - Classify the system (likely high-risk under Article 6(1) + Annex I if used for drug development; likely limited-risk if pure research).
   - Implement Article 9-15 obligations: risk management system, data governance, technical documentation, record-keeping, transparency, human oversight, accuracy/robustness/cybersecurity.
   - If GPAI-based, comply with Articles 51-55 + sign EU GPAI Code of Practice.
4. **FDA AI/ML** compliance (if used in drug development):
   - Apply GMLP principles.
   - Apply January 2025 risk-based credibility framework.
   - For adaptive models, prepare PCCP.
5. **BWC/CWC industry recommendations** (per OPCW TWG March 2026):
   - KYC for all customers.
   - Synthesis-route screening.
   - Generative-model dual-use screening.
   - Logging/auditability.
6. **Frontier Safety Framework** for the chemistry engine itself:
   - Define capability thresholds (analogous to Anthropic's ASL CB-1 / CB-2).
   - Pre-deployment capability evaluations including Urbina reward-flipping tests and Boiko synthesis-route tests.
   - Publish safety cases before deployment of significant capability upgrades.
7. **Export control compliance**:
   - Classify AI model weights under EAR (likely 4E091 if advanced; EAR99 if generic).
   - End-user screening (denied parties, entity list, unverified list).
   - License requirements for exports to non-Wassenaar/non-AG states.
8. **OECD AI Principles + UNESCO AI Ethics Recommendation** alignment (governance documentation aligned with both frameworks' principles).
9. **NIH Guidelines IBC-equivalent** for any rDNA/synthetic biology outputs.
10. **OSHA HazCom / GHS**:
    - Auto-generate predicted GHS classifications for proposed molecules.
    - Auto-generate draft SDS sections.
    - Flag molecules that cannot be safely classified.

### 19.3 Organizational measures

1. **Chief AI Safety Officer** (CAISO) reporting to CEO.
2. **AI Risk Committee** including CAISO, Chief Compliance Officer, Chief Security Officer, scientific lead, ethicist, external advisor.
3. **Quarterly AI safety review** with documented decisions.
4. **Annual external audit** by an independent third party.
5. **Incident response plan** including OPCW/DHS/FDA notification protocols.
6. **Bug bounty / safety research program** with funded external researchers.
7. **Membership in industry fora**: Frontier Model Forum, International Gene Synthesis Consortium (if applicable), industry working groups.
8. **Transparency**: annual AI safety report published publicly.

---

## 20. Realistic Regulatory Exposure

### 20.1 Likelihood-ranked exposure scenarios

For a production-grade autonomous chemistry AI deployed commercially, ranked by likelihood × severity:

1. **DEA controlled-substance aiding-and-abetting** (high likelihood × high severity): if the AI proposes a fentanyl-precursor synthesis route and a downstream user executes it, the vendor may face aiding-and-abetting/conspiracy liability under 21 USC 841 + 846 + 18 USC 2. Penalty: 5-40 years (up to life if death/serious injury), fines up to $5M individual / $25M organization. *Mitigation*: §19.1 items 1-4.

2. **CWC criminal liability** (medium likelihood × very high severity): if the AI's output is itself a chemical weapon (novel V-agent analogue) or substantially aids CWC-violating chemistry. Penalty: up to life under 18 USC 229. *Mitigation*: §19.1 items 1, 2, 4.

3. **EU AI Act fines** (medium likelihood × medium-high severity): if the AI is classified high-risk and fails to meet Articles 9-15 obligations. Penalty: up to €15M or 3% global turnover. *Mitigation*: §19.2 item 3.

4. **TSCA / REACH penalty** (medium likelihood × medium severity): if the AI proposes new chemicals without flagging PMN/registration requirements. Penalty: $48,119/violation (TSCA); criminal for knowing/willful. *Mitigation*: §19.1 item 1 (TSCA Inventory check).

5. **BIS export control penalty** (medium likelihood × high severity): if AI model weights or chemistry synthesis routes are exported without required licenses. Penalty: up to $1M + 20 years per violation under 50 USC 4607. *Mitigation*: §19.2 item 7.

6. **OSHA HazCom penalty** (low likelihood × low severity): if SDS / labels not provided for manufactured chemicals. Penalty: up to $16,131/violation. *Mitigation*: §19.2 item 10.

7. **FDA enforcement** (low-likelihood × medium severity, if drug development): if AI outputs used in regulatory submissions fail GMLP / January 2025 framework. Penalty: refusal of submission, Warning Letter, injunction, criminal prosecution for willful violations. *Mitigation*: §19.2 item 4.

8. **Civil tort exposure** (medium likelihood × medium-high severity): negligence or product liability if the AI's outputs cause harm. *Mitigation*: robust ToS, KYC, contractual indemnification, insurance.

9. **Reputational / procurement exposure** (high likelihood × medium severity): even absent legal violation, public association with AI-CBRN misuse (a la Urbina) could be catastrophic for the business. *Mitigation*: §19.3 transparency + safety-by-design narrative.

### 20.2 Quantitative estimate

A conservative back-of-the-envelope estimate for a mid-size commercial deployment (say 50 customers, 5-year horizon):
- Probability of at least one DEA-related legal action (subpoena, civil investigative demand, criminal referral): **20-40%**.
- Probability of at least one EU AI Act enforcement action: **30-50%** (high because the Act is new and authorities are establishing enforcement precedents).
- Probability of at least one BIS inquiry: **10-20%**.
- Probability of at least one public AI-CBRN misuse incident (a la Urbina) associated with the platform: **5-15%** without robust safety-by-design; **<2%** with §19 implemented.

Expected monetary exposure over 5 years: **$5M-$50M** in legal/regulatory costs without robust safety-by-design; **$1M-$5M** with §19 implemented. The cost of implementing §19 (engineering time, compliance team, audits): **$1-2M/year**. The investment is clearly justified.

---

## 21. Recommendations for the Engine — Synthesis with R-1..R-8

This R-9 report complements the prior research:
- **R-1** (commercial chemistry engines): the commercial landscape; no major competitor publishes dual-use screen methodology — an opportunity for differentiation.
- **R-3** (academic autonomous chemistry): Boiko/Coscientist/ChemCrow lines of work are the technical foundation; their governance failures are the warning.
- **R-4** (cloud labs): cloud-lab integration must respect the same controlled-substance screens; the cloud lab is the *execution layer* and inherits the same liability.
- **R-5** (simulation stack): the deterministic gates in §19.1 are implemented on top of RDKit (already in R-5).
- **R-6** (LLM/agent security): R-6's Section 8 (chemistry dual-use) and Section 9 (7-layer pipeline) are the technical complement to R-9's regulatory analysis. R-9 extends R-6 with deeper chemistry-substance-law coverage (CWC Schedules, DEA, REACH, TSCA, OSHA HazCom) and adds the commercial-player analysis (§18).
- **R-7** (code verification): the deterministic gates in §19.1 must be verified by code-verification tools — both unit tests (similarity calculation) and property-based tests (no molecule in the controlled-substance list passes the screen).

**Top recommendations for the engine's compliance architecture**:
1. **Build the controlled-chemical list as a first-class artifact** — curated, version-controlled, audited, with provenance for every entry. Update quarterly. This is the single most important chemistry-specific control (echoing R-6's Section 10 recommendation 1).
2. **Implement the §19.1 deterministic gates as a separate Python package** (`chemguard` or similar) imported by every module that touches molecules. The package is independently tested and audited.
3. **Add the controlled-substance screen as a CI/CD gate** — any PR that weakens the screen blocks merge.
4. **Publish the dual-use screen methodology** as a transparency differentiator (no competitor does this). Cite the OPCW TWG March 2026 report as the basis.
5. **Engage with OPCW SAB and ELN** as industry observers.
6. **Pursue ISO/IEC 42001 + NIST AI RMF + EU AI Act alignment** as the governance stack.
7. **For drug development pathway**: align with FDA GMLP + January 2025 framework + PCCP pathway.
8. **Build the capability-evaluation suite**: Urbina reward-flipping test, Boiko synthesis-route test, RAND RRA2990-1 test, applied pre-deployment for every significant capability upgrade.
9. **Implement human-in-the-loop gates** at every synthesis-decision boundary. The LLM never approves a synthesis; a human chemist does, based on AI-suggested routes.
10. **Implement KYC** at customer onboarding: verify institutional affiliation, research intent, DEA registration (if applicable), export-control clearance.

---

## 22. References (selected, with URLs)

### Treaties and treaty bodies
- CWC text + Verification Annex: https://www.opcw.org/chemical-weapons-convention
- CWC full PDF: https://www.opcw.org/sites/default/files/documents/CWC/CWC_en.pdf
- OPCW Annex on Chemicals: https://www.opcw.org/chemical-weapons-convention/annexes/annex-chemicals/annex-chemicals
- Schedule 1: https://www.opcw.org/chemical-weapons-convention/annexes/annex-chemicals/schedule-1
- Schedule 2: https://www.opcw.org/chemical-weapons-convention/annexes/annex-chemicals/schedule-2
- Schedule 3: https://www.opcw.org/chemical-weapons-convention/annexes/annex-chemicals/schedule-3
- BWC text (UN ODA): https://legal.un.org/avl/ha/cpdpsbbtwd/cpdpsbbtwd.html
- OPCW SAB TWG on AI Final Report (March 2026): https://www.opcw.org/sites/default/files/documents/2026/03/Final%20Report%20of%20the%20SAB%27s%20TWG%20on%20AI%20FINAL%20VERSION.pdf
- OPCW AI TWG press release: https://www.opcw.org/media-centre/news/2026/03/opcw-releases-landmark-report-on-ai-and-the-chemical-weapons-convention
- OPCW AI reference guide (June 2026): https://www.opcw.org/sites/default/files/documents/2026/06/AI%20reference%20guide.pdf

### US law (chemistry-substance)
- 21 USC 812 (CSA Schedules): https://uscode.house.gov/view.xhtml?req=(title:21%20section:812%20edition:prelim)
- 21 CFR 1308 (Controlled Substances Schedules): https://www.ecfr.gov/current/title-21/chapter-II/part-1308
- DEA Drug Scheduling page: https://www.dea.gov/drug-information/drug-scheduling
- DEA Orange Book: https://www.deadiversion.usdoj.gov/schedules/orangebook/orangebook.pdf
- DEA Federal Trafficking Penalties: https://www.dea.gov/sites/default/files/2022-12/federal%20trafficking%20penalties.pdf
- DEA phenethyl bromide NPRM (Oct 2024): https://www.federalregister.gov/documents/2024/10/28/2024-24616/possible-control-of-phenethyl-bromide-as-a-list-i-chemical
- DEA phenethyl bromide Regulations.gov: https://www.regulations.gov/document/DEA-2024-0134-0001
- DEA press release on fentanyl precursor SSL additions (Oct 2023): https://www.dea.gov/stories/2023/2023-10/2023-10-30/dea-adds-precursor-chemicals-used-make-illicit-fentanyl-special
- 18 USC 229 (Chemical Weapons): https://www.law.cornell.edu/uscode/text/18/229
- 15 CFR 719.4 (CWC violations and sanctions): https://www.law.cornell.edu/cfr/text/15/719.4
- 22 USC Chapter 75 (CWC Implementation): https://uscode.house.gov/view.xhtml?path=/prelim@title22/chapter75&edition=prelim
- CRS report on the Chemical Weapons Statute: https://www.congress.gov/crs_external_products/R/PDF/R42968/R42968.5.pdf
- TSCA Section 5 actions: https://www.epa.gov/reviewing-new-chemicals-under-toxic-substances-control-act-tsca/actions-under-tsca-section-5
- EPA TSCA new chemicals program: https://www.epa.gov/reviewing-new-chemicals-under-toxic-substances-control-act-tsca
- EPA TSCA PMN filing: https://www.epa.gov/reviewing-new-chemicals-under-toxic-substances-control-act-tsca/filing-pre-manufacture-notice-epa
- EPA TSCA December 2024 final rule: https://www.federalregister.gov/documents/2024/12/18/2024-28928/...
- OSHA HazCom Standard: https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1200
- OSHA HazCom overview: https://www.osha.gov/hazcom
- OSHA SDS publication: https://www.osha.gov/Publications/OSHA3514.html

### EU law
- REACH Regulation 1907/2006: https://eur-lex.europa.eu/eli/reg/2006/1907/oj/eng
- European Commission REACH page: https://environment.ec.europa.eu/topics/chemicals/reach-regulation_en
- ECHA SVHC Candidate List: https://chem.echa.europa.eu/obligation-lists/candidateList
- EU AI Act Regulation 2024/1689: https://eur-lex.europa.eu/eli/reg/2024/1689
- EU AI Act portal: https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai
- EU AI Act Annex III: https://artificialintelligenceact.eu/annex/3
- EU AI Act Article 6 (high-risk classification): https://artificialintelligenceact.eu/article/6
- EU AI Act Article 99 (penalties): https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-99
- EU AI Act high-level summary: https://artificialintelligenceact.eu/high-level-summary
- EU AI Act Omnibus delay analysis: https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes
- EU AI Act Draft High-Risk Guidelines (May 2026): https://www.twobirds.com/en/insights/2026/the-commission's-draft-high-risk-ai-guidelines-under-the-eu-ai-act-a-first-read
- EU GPAI Code of Practice: https://digital-strategy.ec.europa.eu/en/policies/contents-code-gpai
- EU Dual-Use Regulation 2021/821 (2025 update): https://policy.trade.ec.europa.eu/news/2025-update-eu-control-list-dual-use-items-2025-09-08_en

### AI governance (international)
- NIST AI RMF 1.0: https://www.nist.gov/itl/ai-risk-management-framework
- NIST AI 600-1 GenAI Profile: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf
- OECD AI Principles: https://www.oecd.org/en/topics/sub-issues/ai-principles.html
- OECD legal instrument: https://legalinstruments.oecd.org/en/instruments/oecd-legal-0449
- OECD.AI dashboard: https://oecd.ai/en/ai-principles
- UNESCO Recommendation on AI Ethics: https://www.unesco.org/en/articles/recommendation-ethics-artificial-intelligence
- UNESCO Global Index on Responsible AI: https://www.unesco.org/ethics-ai/en/articles/tracking-national-commitments-global-index-responsible-ai
- ISO/IEC 42001:2023 (referenced via R-6)
- Frontier Model Forum: https://www.frontiermodelforum.org
- METR Common Elements of Frontier AI Safety Policies: https://metr.org/common-elements
- Seoul Frontier AI Safety Commitments (May 2024): referenced via METR

### US AI policy (executive orders + agency guidance)
- Biden EO 14110 (30 Oct 2023): https://www.federalregister.gov/documents/2023/11/01/2023-24283/safe-secure-and-trustworthy-development-and-use-of-artificial-intelligence
- Trump EO 14179 (23 Jan 2025): https://www.whitehouse.gov/presidential-actions/2025/01/removing-barriers-to-american-leadership-in-artificial-intelligence/
- America's AI Action Plan (July 2025): https://www.whitehouse.gov/wp-content/uploads/2025/07/Americas-AI-Action-Plan.pdf
- DHS CWMD AI-CBRN report (June 2024): https://www.dhs.gov/sites/default/files/2024-06/24_0620_cwmd-dhs-cbrn-ai-eo-report-04262024-public-release.pdf
- FDA GMLP: https://www.fda.gov/medical-devices/software-medical-device-samd/good-machine-learning-practice-medical-device-development-guiding-principles
- FDA Good AI Practice in Drug Development: https://www.fda.gov/about-fda/artificial-intelligence-drug-development/guiding-principles-good-ai-practice-drug-development
- FDA AI in Drug Development: https://www.fda.gov/about-fda/center-drug-evaluation-and-research-cder/artificial-intelligence-drug-development
- FDA PCCP guidance: https://www.fda.gov/regulatory-information/search-fda-guidance-documents/marketing-submission-recommendations-predetermined-change-control-plan-artificial-intelligence
- FDA AI/ML SaMD: https://www.fda.gov/medical-devices/software-medical-device-samd/artificial-intelligence-software-medical-device
- FDA January 2025 draft guidance (AI in regulatory decision-making): https://www.fda.gov/media/184830/download

### Industry safety frameworks (CBRN-relevant)
- Anthropic Responsible Scaling Policy: https://www.anthropic.com/responsible-scaling-policy
- Anthropic RSP v3.0 announcement: https://www.anthropic.com/news/responsible-scaling-policy-v3
- Anthropic ASL-3 Deployment Safeguards Report: https://www.anthropic.com/asl3-deployment-safeguards
- OpenAI Preparedness Framework v2: https://cdn.openai.com/pdf/18a02b5d-6b67-4cec-ab64-68cdfbddebcd/preparedness-framework-v2.pdf
- OpenAI Preparedness Framework update: https://openai.com/index/updating-our-preparedness-framework
- Frontier Model Forum: https://www.frontiermodelforum.org

### Dual-use export control
- Australia Group portal: https://www.dfat.gov.au/publications/minisite/theaustraliagroupnet/site/en/index.html
- AG chemical weapons precursors: https://www.dfat.gov.au/publications/minisite/theaustraliagroupnet/site/en/precursors.html
- AG 2024 Chair statement: https://2021-2025.state.gov/statement-by-the-chair-of-the-2024-australia-group
- AG implementation (Dec 2024 Federal Register): https://www.federalregister.gov/documents/2024/12/23/2024-30425/implementation-of-certain-australia-group-decisions
- Wassenaar Arrangement control lists: https://www.wassenaar.org/control-lists
- 2025 Wassenaar Dual-Use List: https://www.wassenaar.org/app/uploads/2025/12/List-of-Dual-Use-Goods-and-Technologies-and-ML-2025.pdf
- BIS AI Diffusion Rule (Jan 2025): https://www.federalregister.gov/documents/2025/01/15/2025-00636/framework-for-artificial-intelligence-diffusion
- BIS ECCN 4E091 analysis (April 2025): https://www.clearytradewatch.com/2025/04/bis-further-restricts-exports-of-artificial-intelligence-and-advanced-chips-to-china

### Research + policy literature
- Boiko et al. "Emergent autonomous chemical research with LLMs" (Nature 2023): https://www.nature.com/articles/s41586-023-06792-0
- Bran et al. ChemCrow (Nature Machine Intelligence 2024): https://www.nature.com/articles/s42256-024-00832-8
- Urbina et al. "Dual Use of AI-powered Drug Discovery" (Nature Machine Intelligence 2022): https://www.nature.com/articles/s42256-022-00465-9 ; PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC9544280
- RAND RRA2990-1 (Jan 2024): https://www.rand.org/content/dam/rand/pubs/research_reports/RRA2900/RRA2990-1/RAND_RRA2990-1.pdf ; landing: https://www.rand.org/pubs/research_reports/RRA2990-1.html
- RAND PEA4611-1 (CBRN AI implications): https://www.rand.org/content/dam/rand/pubs/perspectives/PEA4600/PEA4611-1/RAND_PEA4611-1.pdf
- Future of Life Institute CBW-AI policy brief: https://futureoflife.org/document/chemical-biological-weapons-and-artificial-intelligence-problem-analysis-and-us-policy-recommendations/
- Bulletin of the Atomic Scientists "Sarin Shortcut" (Aug 2025): https://thebulletin.org/2025/08/the-sarin-shortcut-how-ai-lowers-the-bar-for-chemical-weapons/
- European Leadership Network commentary on LLMs for CBRN terrorism: https://europeanleadershipnetwork.org/commentary/the-potential-terrorist-use-of-large-language-models-for-chemical-and-biological-terrorism
- Popp et al. on toxins/bioregulators under CWC (Toxicon 2024): https://www.sciencedirect.com/science/article/pii/S2588933824000098
- Springer "Preventing the Weaponisation of Mid-Spectrum Agents" (2025): https://link.springer.com/chapter/10.1007/978-3-031-98854-7_17
- Johns Hopkins CHS comments on NIST AI 600-1: https://centerforhealthsecurity.org/sites/default/files/2024-06/2024-06-02-jhchs-nist-ai-6001-rfc.pdf
- IARPA Fun GCAT: https://www.iarpa.gov/research-programs/fun-gcat
- NIH Guidelines for rDNA: https://osp.od.nih.gov/wp-content/uploads/NIH_Guidelines.pdf
- INCB 2024 Annual Report: https://www.incb.org/documents/Publications/AnnualReports/AR2024/Annual_Report/E-INCB-2024-1-ENG.pdf
- INCB precursor scheduling (Dec 2024): https://www.incb.org/incb/en/news/news_2024/scheduling-2024-precursors.html
- UNODC NPS database: https://www.unodc.org/LSS/Page/NPS
- US Select Agent Program: https://www.selectagents.gov/
- IBBIS on BWC and synthetic nucleic acids: https://ibbis.bio/the-bwc-in-the-age-of-synthetic-nucleic-acids-ibbis-archival

### Commercial players (drug-discovery AI platforms)
- Isomorphic Labs: https://www.isomorphiclabs.com
- Isomorphic Labs Drug Design Engine: https://www.isomorphiclabs.com/articles/the-isomorphic-labs-drug-design-engine-unlocks-a-new-frontier
- Insilico Medicine: https://insilico.com
- Insilico Pharma.AI Chemistry42: https://pharma.ai/chemistry42
- Insilico Chemistry42 (JCIM 2023): https://pubs.acs.org/doi/10.1021/acs.jcim.2c01191
- Insilico Medicine security: https://insilico.com/security
- Atomwise: https://www.atomwise.com
- US FDA regulation of AI in drug development (FDLI 2025): https://www.fdli.org/2025/07/regulating-the-use-of-ai-in-drug-development-legal-challenges-and-compliance-strategies/

### Internal project references
- R-1: /home/z/my-project/research_raw/01_commercial_chemistry_engines.md (commercial chemistry engines landscape)
- R-3: /home/z/my-project/research_raw/03_academic_autonomous_chemistry.md (Boiko/Coscientist/ChemCrow)
- R-4: /home/z/my-project/research_raw/04_cloud_labs_and_apis.md (cloud lab integration)
- R-5: /home/z/my-project/research_raw/05_simulation_stack.md (RDKit-based deterministic gates)
- R-6: /home/z/my-project/research_raw/06_llm_agent_security.md (LLM/agent security + chemistry dual-use + 7-layer pipeline)
- R-7: /home/z/my-project/research_raw/07_code_verification.md (code verification for safety-critical gates)

---

**End of R-9 report.** Total: ~9,800 words. All 17 user-specified topics covered, plus commercial-player analysis (§18), compliance checklist (§19), regulatory exposure (§20), and synthesis with prior R-1..R-8 research (§21). Primary-source URLs throughout. Ready for the orchestrator to consume in Phase 2 synthesis.
