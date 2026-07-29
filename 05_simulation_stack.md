# Open-Source Chemistry & Materials Simulation Stack — Deep Research for the Virtual Lab Fallback

**Sub-Agent**: R-5
**Date**: 2026-07-20
**Scope**: Exhaustive survey of the open-source simulation stack that can stand in for wet-lab / experimental work during development of the AI-native discovery engine. The goal is a "virtual lab" — a high-fidelity simulation pipeline that approximates real experimental outcomes for chemistry and materials science problems.

---

## Executive Summary

A credible virtual lab for chemistry and materials science can be assembled **entirely from open-source components** as of 2026. The stack falls into four broad layers:

1. **Cheminformatics layer** (RDKit, Open Babel, Indigo, CDK) — handles molecular representation, descriptors, fingerprints, substructure search, reaction enumeration. Fast (microseconds per molecule), mature, Python-native. This is the *entry point* for any organic chemistry query.
2. **Quantum chemistry / first-principles layer** (PySCF, PSI4, ORCA, NWChem, GPAW, CP2K, FHI-aims, Quantum ESPRESSO, ABINIT) — the "ground truth" for energies, structures, spectra. Slow (minutes to days per structure) but physically rigorous.
3. **Machine-learned interatomic potentials (MLIPs)** (MACE-MP-0, CHGNet, M3GNet, SevenNet, NequIP, Allegro, MatterSim, GNoME-aligned models) — the "fast DFT" layer. Trained on millions of DFT calculations, they predict energies and forces 10³–10⁶× faster than DFT at near-DFT accuracy. **This is the key enabler of a practical virtual lab at scale.**
4. **Workflow & domain-specific simulators** (pymatgen, ASE, atomate2, jobflow, RMG-Py, Cantera, PyBaMM, AiZynthFinder, ASKCOS, PyLabRobot, DWSIM) — orchestrate the above into end-to-end pipelines for materials discovery, reaction network generation, battery modeling, retrosynthesis, and lab automation.

Critical gaps and failure modes to be aware of:
- **DFT fails** for strongly correlated transition-metal oxides (need DFT+U or hybrid functionals), for van der Waals dispersion (need D3/D4 corrections), and for excited states (need TDDFT or higher).
- **Classical force fields fail** for reactive chemistry (bond breaking/forming) — ReaxFF partially addresses this but is slow and parameterization-heavy.
- **Universal MLIPs exhibit "potential energy surface softening"** — a systematic underestimation of vibrational frequencies and elastic constants. They are reliable for structure relaxation and phase stability but unreliable for phonons and mechanical properties without fine-tuning.
- **Retrosynthesis planners** achieve top-1 route accuracy of ~50–60% on standard benchmarks (USPTO-50K) — good for ideation, not yet reliable enough to replace expert chemists.
- **Lab simulators** (PyLabRobot visualizer) simulate *operations* but not *outcomes* — they cannot predict yield, purity, or side-product formation. Real wet-lab results still require the chemistry/physics layers above.

---

## 1. Cheminformatics Toolkits

### 1.1 RDKit

**What it does**: The de facto standard open-source cheminformatics toolkit, originally from Rational Discovery, now maintained by the community. Written in C++ with comprehensive Python bindings (boost-python). Reads/writes SMILES, SMARTS, InChI, MOL, SDF, PDB.

**What it can compute**:
- **Molecular descriptors**: 200+ built-in descriptors — MW, LogP, TPSA, HBA/HBD, rotatable bonds, ring counts, fragment counts (Lipinski/Veber rule filters). Plus descriptor calculator frameworks (`rdkit.Chem.Descriptors`) and the newer `rdFingerprintGenerator` module.
- **Fingerprints**: Morgan (ECFP equivalent), Atom-Pairs, Topological Torsion, MACCS keys (166-bit), RDKit fingerprint (proprietary path-based). Tunable radius and bit-vector length. Substructure-screening fingerprints are unique to RDKit.
- **Substructure search**: SMARTS-based matching with stereochemistry support. The PostgreSQL cartridge enables substructure search over millions of compounds in milliseconds using fingerprint pre-screening.
- **Reaction enumeration**: `rdChemReactions` module supports reaction SMARTS, reacts molecule sets, handles stereochemistry, generates product libraries.
- **3D functionality**: `AllChem.EmbedMolecule` (ETKDG, ETKDGv3), conformer generation, MMFF/UFF optimization, shape alignment (Open3DAlign), RMSD calculation.
- **SAR/QSAR tooling**: R-group decomposition, Murcko scaffolds, max-min picker for diversity selection.
- **Drawing**: 2D depiction with `MolDraw2DCairo` / `MolDraw2DSVG`, atom highlighting, reaction rendering.

**Performance**: C++ core, microsecond-scale fingerprint generation, milliseconds for descriptor calculation. Benchmarks (Zed 2020 conference results) put RDKit among the fastest toolkits for SMILES parsing and fingerprinting. Substructure search over 1M ChEMBL compounds via PostgreSQL cartridge completes in <100 ms for typical queries.

**License**: BSD-3-Clause — most permissive, suitable for commercial use.

**Python API quality**: Excellent — Pythonic, well-documented (`Getting Started in Python` tutorial, cookbook, blog). Conda and pip installable. Active community (Discord, GitHub Discussions). The API is the model other toolkits are measured against.

**Integration difficulty**: Low. `conda install -c conda-forge rdkit` and you're done. The only pain point: it is C++-based, so building from source on non-standard platforms is non-trivial.

**Known failure modes**:
- Aromaticity perception can be ambiguous for heterocycles — different toolkits disagree on Kekulé vs aromatic representation.
- Stereochemistry handling has edge cases with non-tetrahedral centers (square planar, octahedral — recently added but limited).
- 3D conformer generation for macrocycles and flexible molecules is unreliable — use ConfGen or Omega (commercial) for those cases.

### 1.2 Open Babel

**What it does**: The "swiss army knife" of chemical file format conversion — supports 110+ chemical file formats. Also a cheminformatics toolkit with descriptors, fingerprints, force fields (MMFF94, UFF, Ghemical), and 3D structure generation (`gen3d`).

**Strengths**: Format interconversion is its killer feature — no other toolkit handles as many formats. `pybel` provides a convenient Pythonic wrapper.

**Weaknesses**: Less mature descriptor/fingerprint coverage than RDKit. 3D generation (`gen3d`) is OK but not as good as ConfGen or RDKit's ETKDGv3. API is less Pythonic than RDKit.

**License**: GPL v2 — viral copyleft, can be a problem for commercial products that link against it.

**Python API**: `from openbabel import pybel` — works but feels dated.

**Performance**: Comparable to RDKit for parsing; slower for fingerprint generation.

### 1.3 Indigo (EPAM)

**What it does**: Cheminformatics toolkit from EPAM, focused on high-performance rendering and search. Includes Bingo — a PostgreSQL/Oracle cartridge for chemical database search that benchmarks competitively with RDKit's cartridge.

**Strengths**: Very fast substructure search, accurate 2D rendering (especially for complex polycyclics and stereochemistry), the Bingo DB cartridge scales well to 100M+ compound databases.

**License**: Apache 2.0 — permissive.

**Python API**: `pip install epam.indigo` — clean, modern API. Has a separate `Indigo` toolkit and `Indigo Toolkit` for renderer.

**Integration difficulty**: Low.

### 1.4 CDK (Chemistry Development Kit)

**What it does**: Java cheminformatics toolkit, the standard in the Java ecosystem. Used by Bioclipse, KNIME Chemistry, and many academic tools.

**Strengths**: Largest collection of descriptor sets (over 300 in `cdk-descriptors`), mature Java API, active community (Steinbeck, Willighagen labs).

**Weaknesses**: Java-native — Python access requires JPype or Jython bridges, which add overhead and complexity. Slower than RDKit for routine fingerprinting tasks (per Zed 2020 benchmarks).

**License**: LGPL-2.1 — weak copyleft.

**Python API**: Via JPype — `import jpype; jpype.startJVM(); ...`. Works but is awkward. The Cheminformatics Microservice (a REST wrapper) is a cleaner option for Python users.

### 1.5 Summary — which to pick for the virtual lab

For a Python-first AI engine, **RDKit is the default** — it should be the cheminformatics backbone. **Indigo** complements it for high-throughput rendering and DB cartridge scenarios. **Open Babel** is the file-format fallback. **CDK** is only needed if integrating with Java/Knime workflows or accessing specific descriptor implementations.

A useful pattern: use RDKit for canonical chemistry + Indigo for rendering + Open Babel for the rare format RDKit can't parse.

---

## 2. Quantum Chemistry / First-Principles Codes

### 2.1 PySCF

**What it is**: Python-based Simulations of Chemistry Framework — a pure-Python-fronted quantum chemistry library. Core numerics in C/Python+NumPy. Designed for *modularity and readability* — the easiest QC code to extend.

**Methods**: HF, DFT (huge functional library including all standard GGA/mGGA/hybrids, double-hybrids via XCFun/libxc), MP2, CCSD/CCSD(T), CASSCF/CASPT2, EOM-CC, TDDFT, GW, Green's function methods. Plane-wave (PBC) support for solids via `pyscf.pbc`.

**What it predicts**: Total energies, forces (analytic for HF/DFT; numeric for higher methods), excitation energies (TDDFT, EOM-CC), ionization potentials, electron affinities, spectral properties (NMR, IR via finite differences), correlation energies.

**Scaling**: ~O(N⁷) for CCSD(T), ~O(N⁵) for CCSD, ~O(N³–N⁴) for DFT with RI approximation. Practical limit: ~100 atoms for CCSD(T) on a single node; ~1000 atoms for DFT with PBC.

**Performance**: Highly competitive — modern PySCF implementations outperform SIESTA for DFT in benchmarks, and approach the speed of PSI4 and ORCA for many post-HF methods. JIT compilation (with PyTorch or JAX backends) gives additional speedups.

**Python API quality**: Outstanding — the whole point of PySCF. Easy to script, easy to extend, easy to embed in ML pipelines.

**License**: Apache 2.0 — permissive.

**Integration difficulty**: Low — `pip install pyscf`. For PBC, you need `pyscf-pbc` and possibly `pyscf-semiempirical` for xTB/PM6.

**Failure modes**: Default basis sets/DF grids can be insufficient for very accurate work — need careful convergence testing. PBC DFT lacks mature dispersion corrections for solids (must use external libraries). Heavy correlated methods are slow without GPU offloading (GPU4PySCF is a recent addition addressing this).

### 2.2 PSI4

**What it is**: Open-source quantum chemistry package with strong emphasis on **coupled-cluster and high-level wavefunction methods**. Python frontend (the entire input is Python), C++ backend.

**Methods**: HF, DFT, MP2, MPn, CCSD/CCSD(T)/CCSDT, CI, EOM-CC, TDDFT, SAPT (symmetry-adapted perturbation theory for non-covalent interactions — a PSI4 specialty).

**Strengths**: Best-in-class for SAPT (decomposition of interaction energies into electrostatics/induction/dispersion/exchange), strong CC implementation, clean Python interface.

**License**: LGPL-3.0 — weak copyleft.

**Performance**: Comparable to ORCA for many methods. Less optimized for plane-wave / solid-state work.

**Integration difficulty**: Low — `conda install psi4`. Cross-validation with PySCF is a common pattern.

### 2.3 ORCA

**What it is**: Free (but not open-source) quantum chemistry package from Frank Neese's group (Max Planck Institute for Coal Research). The most popular QC code in academic chemistry.

**Methods**: Comprehensive — DFT (with very efficient RIJCOSX, RIJONX approximations), MP2, CCSD(T), CASSCF/NEVPT2/DLPNO-NEVPT2 (domain-localized pair natural orbital — ORCA's specialty for large correlated calculations), TDDFT, EOM, spectroscopy (EPR, NMR, MCD, ROA, VCD).

**Strengths**: Excellent performance for transition-metal chemistry (multipole-accelerated RI, scalar relativistic DKH/ZORA), spectroscopy, large molecules via DLPNO. Free for academic use.

**License**: Free for academic use; commercial license required for industry. **Source code is not open.**

**Python API**: Provides a Python interface (`orca_wrapper`, ORCA 6 has improved Python integration), but it's primarily an input-file-driven code — less scriptable than PySCF/PSI4.

**Failure modes**: Closed source makes debugging hard. License terms restrict commercial deployment.

### 2.4 NWChem

**What it is**: Open-source computational chemistry package from Pacific Northwest National Laboratory, designed for **massively parallel** calculations on supercomputers.

**Methods**: HF, DFT, MP2, CCSD(T), TCE (tensor contraction engine — arbitrary coupled cluster), TDDFT, relativistic methods (X2C, DKH), plane-wave and Gaussian basis sets, QM/MM, periodic boundary conditions.

**Strengths**: Scales to thousands of cores. Excellent for very large molecules (>1000 atoms with linear-scaling DFT). Strong plane-wave / solid-state capability.

**License**: ECL (Educational Community License) — permissive, OSI-approved.

**Python API**: Limited — primarily input-file driven. NWChemEx (rewrite) has better Python integration but is still maturing.

**Integration difficulty**: High — compilation and HPC deployment are non-trivial.

### 2.5 GPAW

**What it is**: DFT code using the projector-augmented wave (PAW) method, supporting both real-space grid and plane-wave basis sets. Python-fronted, C-backend.

**Strengths**: Real-space grid enables efficient parallel scaling and linear-combination methods. Excellent for surface science, electron transport (TDDFT, NEGF). Strong Python API — can be used interactively in Jupyter.

**Methods**: DFT (LDA/GGA/mGGA/hybrids), TDDFT, GW, BSE, response functions, STM simulations.

**License**: GPL v3 — strong copyleft, may restrict commercial embedding.

**Performance**: Competitive with Quantum ESPRESSO for plane-wave DFT; faster for very large systems due to real-space multigrid.

### 2.6 CP2K

**What it is**: Atomistic simulation package specializing in **mixed Gaussian-and-plane-wave (GPW)** DFT — enables fast DFT-MD on large systems (1000s of atoms).

**Strengths**: The fastest open-source code for DFT-MD on large systems. Excellent for *ab initio* molecular dynamics, metadynamics, QM/MM. Supports DFT+U, hybrids (via auxiliary density matrix methods), RPA, MP2.

**Methods**: DFT (GPW/GAPW), DFT+U, hybrids (ADMM), RPA, MP2, tight-binding (xTB), force fields, metadynamics (via PLUMED), AIMD.

**License**: GPL v2 — copyleft.

**Performance**: 1000s of atoms achievable. ~10× faster than VASP for many DFT-MD tasks.

**Failure modes**: Setup is complex (multiple input sections). Documentation is improving but historically patchy.

### 2.7 FHI-aims

**What it is**: All-electron DFT code using numeric atom-centered orbitals (NAOs). Excellent for accurate all-electron work.

**Strengths**: All-electron (no pseudopotential approximations), excellent for total energies and spectroscopy, supports "light/intermediate/tight" tiered basis sets for convergence studies, hierarchical parallelization.

**License**: Free for academic use; commercial license required. Source available under a custom license — not strictly open-source.

**Performance**: Strong for molecules and small-to-medium solids. Slower than plane-wave codes for very large systems.

### 2.8 Quantum ESPRESSO

**What it is**: Open-source plane-wave / pseudopotential DFT suite — the standard for solid-state physics. Maintained by the Quantum ESPRESSO Foundation.

**Methods**: Plane-wave DFT (LDA/GGA/mGGA/hybrids via WC/exx), TDDFT (TDDFPT), DFPT (phonons, electron-phonon coupling), GW, Bethe-Salpeter, USPP/PAW/NC pseudopotentials, CPMD (Car-Parrinello).

**Strengths**: Most mature open-source plane-wave code. Excellent for solids, surfaces, phonons, electron-phonon. Huge user community.

**License**: GPL v2 — copyleft.

**Python API**: `qespresso` Python wrappers exist; `ASE.calculators.espresso` is the most common Python interface. `aiida-quantumespresso` provides workflow integration via AiiDA.

**Performance**: Excellent on HPC (MPI+OpenMP). Comparable to VASP for most production work.

### 2.9 ABINIT / abipy

**What it is**: Open-source plane-wave DFT code with strong pseudopotential generation (ONCV, PAW). `abipy` is the Python layer.

**Methods**: DFT, DFPT (phonons, effective charges, dielectric tensor, electron-phonon), GW, BSE, DMFT, time-dependent DFT, Berry phases (polarization).

**Strengths**: GW/BSE for excited states is a flagship feature. DFPT is mature. Pseudopotential testing framework (pseudo-dojo integration).

**License**: GPL v3 — copyleft.

**Python API**: `abipy` — good, well-documented. Provides a high-level interface for band structures, DOS, phonons, GW calculations.

### 2.10 Commercial codes (Q-Chem, Gaussian, VASP)

**Q-Chem**: Comprehensive commercial QC package. Strong on TDDFT, EOM-CC, linear-scaling methods, solvent models. Major authors are PSI4 affiliated — code similarities exist. ~$10k/seat/year for industry.

**Gaussian 16**: The original commercial QC package, dating back to John Pople. Easy to use, broad method coverage, ubiquitous in academic chemistry. **Closed source, expensive** (~$5k+/seat).

**VASP**: Plane-wave DFT, the dominant code in solid-state materials science. Mature, well-documented, highly optimized. **Closed source; ~$5k/year per group for academic; commercial pricing varies**. VASP is the *de facto standard* that Materials Project, OQMD, etc. use for their DFT databases — so any virtual lab aiming for compatibility with these datasets should consider VASP-like settings (or use VASP-compatible pseudopotentials via Quantum ESPRESSO/ABINIT).

### 2.11 Summary — which QC code for the virtual lab

For a **pure-Python, fully open** stack: **PySCF** (molecules, PBC) + **Quantum ESPRESSO** (production solids) + **CP2K** (large-scale DFT-MD) + **GPAW** (response/transport). Cross-validate with **PSI4** for high-level correlated methods.

For a **practical, accuracy-first** stack: VASP (if affordable) + PySCF + ORCA (free academic) + CP2K. This is what most academic groups do.

For a **virtual lab fallback**: the universal MLIPs (Section 4) reduce dependence on QC codes by 10³–10⁶×, so QC codes are used only to validate, fine-tune, and produce reference data on novel chemistry.

---

## 3. Molecular Dynamics Engines

### 3.1 GROMACS

**What it simulates**: Biomolecular MD — proteins, nucleic acids, lipids, small molecules, polymers. The fastest single-node MD engine, especially GPU-optimized.

**Force fields**: AMBER (ff14SB, ff19SB, ff99SB-ILDN), CHARMM (CHARMM36, CHARMM36m), GROMOS (54a7, 54a8), OPLS (OPLS-AA/M), MARTINI (coarse-grained).

**GPU support**: Excellent — single-GPU performance is the best of any MD engine. Multi-GPU scaling is strong (since 2020).

**Python API**: `gromacs` Python package (by Beckstein lab) wraps the CLI tools. Not as native as OpenMM. `MDAnalysis` and `MDTraj` are the standard Python post-processing libraries.

**License**: LGPL-2.1 — weak copyleft, linkable in commercial products.

**Performance**: ~500 ns/day for a 23K-atom protein in explicit solvent on a single A100 — best in class. CPU code is also excellent.

**Failure modes**: Setup is involved (topology generation, solvation, equilibration). Force field choice dramatically affects results — CHARMM36m vs AMBER ff19SB can give different protein conformations.

### 3.2 LAMMPS

**What it simulates**: Materials MD — solids, surfaces, nanostructures, polymers, granular materials, mesoscale. The most *general-purpose* MD engine.

**Force fields**: Enormous variety — ReaxFF (reactive), Tersoff, Stillinger-Weber, COMB, EAM/MEAM (metals), CLAYFF (clays), CHARMM/AMBER/OPLS (biomolecules via KIM), SNAP/ACE (ML potentials), many more. **ReaxFF support is the key feature** — enables bond breaking/forming for chemistry simulation.

**GPU support**: Good — multiple GPU packages (GPU, KOKKOS, OPENMP). LAMMPS is more CPU-leaning than GROMACS but GPU support has improved significantly.

**Python API**: `lammps` Python package wraps the C++ library. Reasonable, but the input-script-based API is the primary interface.

**License**: GPL-2.0 — copyleft.

**Performance**: Excellent for materials, very good for soft matter. ReaxFF is ~10–100× slower than classical force fields but enables reactive chemistry.

**Failure modes**: ReaxFF parameter sets are chemistry-specific (CHNO, SiO, MgSiO3, etc.) — finding good parameters for a new chemistry is a research project. ReaxFF simulations are very sensitive to timestep and thermostat choice.

### 3.3 OpenMM

**What it simulates**: Biomolecular MD — designed for GPU acceleration and Python scripting. The "Python-native" alternative to GROMACS/AMBER.

**Force fields**: AMBER (ff14SB, ff19SB), CHARMM (CHARMM36), AMOEBA (polarizable), OpenFF (off-the-shelf open force fields for small molecules via SMIRNOFF), OpenFF-SAGE.

**GPU support**: Outstanding — OpenMM was designed GPU-first. CUDA and OpenCL backends. Fastest single-GPU MD code on NVIDIA hardware for many cases.

**Python API**: Excellent — fully Pythonic, Jupyter-friendly. The reference for what an MD Python API should look like.

**License**: MIT + LGPL/PNG — permissive. Used as the backend for Folding@Home.

**Performance**: On par with GROMACS on a single GPU; slightly slower on CPU.

**Integration difficulty**: Low — `conda install -c conda-forge openmm`. The most accessible MD code for a virtual lab.

**Failure modes**: Limited support for materials/periodic boundary conditions beyond biomolecular force fields. Limited MLIP integration (improving with NequIP/MACE ASE wrappers).

### 3.4 NAMD

**What it simulates**: Large-scale biomolecular MD — designed for very large systems (millions of atoms) on HPC. Often paired with VMD for visualization.

**Force fields**: CHARMM, AMBER.

**GPU support**: Good — multi-GPU scaling is excellent.

**Python API**: Limited — primarily Tcl-based input. `NAMDpy` exists but is a thin wrapper.

**License**: Free for non-commercial; commercial license required.

### 3.5 AMBER

**What it simulates**: Biomolecular MD — the original biomolecular MD package, source of the AMBER force fields. Includes pmemd (production MD) and pmemd.cuda (GPU).

**Force fields**: AMBER (ff19SB, ff14SB, GAFF2 for small molecules), most recent protein/nucleic acid force fields originate here.

**GPU support**: Excellent — pmemd.cuda is the fastest single-GPU MD code for AMBER force fields.

**Python API**: `pytraj`/`cpptraj` for analysis; `parmed` for parameter manipulation. Limited scripting of MD itself.

**License**: Free for non-commercial; commercial license required (~$500/seat academic, more for commercial).

### 3.6 Reactive force fields — ReaxFF

**What it is**: Reactive force field method (van Duin, Penn State) — uses bond-order terms to enable bond breaking/forming in classical MD. Implemented in LAMMPS (`pair_style reaxff`), AMS (SCM, commercial), and ADF.

**What it simulates**: Chemistry — combustion, pyrolysis, oxidation, catalysis, polymerization, electrochemistry — at the nanometer/nanosecond scale with 100k+ atoms.

**Strengths**: 10²–10⁴× faster than DFT-MD, can handle hundreds of thousands of atoms. Suitable for simulating reactions that DFT-MD cannot reach.

**Weaknesses**: Parameterization is *very* system-specific — a CHNO ReaxFF set may not work well for CHNOS. Parameter sets are typically trained against DFT/experimental data for a narrow chemistry. Transferability is the major concern.

**Failure modes**: Highly sensitive to timestep (typically 0.1–0.25 fs — 10× smaller than classical MD). Energy conservation can be poor. Predictive accuracy outside the training chemistry is questionable.

### 3.7 Summary — MD engine choice

For **biomolecules / drug discovery**: **OpenMM** (Python-native, GPU-fast) or **GROMACS** (production-grade, fastest CPU). Use **AMBER** if you need ff19SB / GAFF2 specifically.

For **materials / reactive chemistry**: **LAMMPS + ReaxFF** (only choice for large-scale reactive MD) + **MACE/NequIP/Allegro MLIPs** (modern alternative to ReaxFF — train on DFT, get DFT-like accuracy at near-ReaxFF speed).

For **virtual lab fallback**: OpenMM (proteins) + LAMMPS (materials) + MLIPs (everything reactive).

---

## 4. Universal Machine-Learned Interatomic Potentials (MLIPs)

This is the **single most important development** for virtual labs since 2022. Universal MLIPs are trained on millions of DFT calculations across the periodic table and can predict energies/forces for novel structures at near-DFT accuracy with 10³–10⁶× speedup.

### 4.1 MACE / MACE-MP-0

**What it is**: Message-passing neural network with **higher-order equivariant message passing** (O(3) equivariance built-in). MACE-MP-0 is the foundation model trained on **1.6M bulk crystals** from the Materials Project (MPTrj dataset). Released 2023, updated 2024.

**Architecture**: Two-body equivariant message passing with the body order built into a single message-passing step (rather than recursively), giving it both accuracy and speed. Uses Atomic Cluster Expansion (ACE) features.

**Coverage**: 89 elements (entire periodic table up to atomic number 89, excluding actinides / radioactive elements).

**Accuracy**: Top performer on Matbench Discovery — best-in-class for materials discovery, true positive rate ~95% for stability prediction. Per the Ceder group practical guide, MACE-MP-0 "performed best for discovering new stable materials" among universal MLIPs.

**Speed**: ~10⁵× faster than DFT. ~1M force evaluations per second on a single A100. Sizes: MACE-MP-0 (small/medium/large) — small is ~10× faster, large is ~10× slower.

**License**: MIT (academic) — permissive. Models released under Apache 2.0.

**Python API**: `mace-torch` — clean PyTorch-based API. ASE calculator (`mace.calculators.MACECalculator`) is the standard interface. Integrates with LAMMPS via the ML-IAP interface.

**Failure modes**: Documented "potential energy surface softening" — systematically underestimates vibrational frequencies and elastic constants by ~10–20%. Less reliable for transition states and very high pressures (>100 GPa). Foundation model is trained on relaxed bulk crystals — performance degrades on surfaces, defects, and amorphous structures (though MACE-MP-0 + fine-tuning addresses this).

**Variants**:
- **MACE-MP-0**: Trained on Materials Project bulk crystals — the general-purpose model.
- **MACE-MPA-0**: Trained on Alexandria materials database (more diverse).
- **MACE-OMAT-0**: Trained on Open Materials dataset (MatterSim-style). Delivers "highly accurate" energy predictions.
- **MACE-MP-0 + fine-tuning**: The recommended workflow for new chemistry — fine-tune on 100–1000 DFT calculations of your specific system.

### 4.2 CHGNet

**What it is**: Crystal Hamiltonian Graph Neural Network — pretrained on the **MPtrj** dataset (~1.6M inorganic structures from Materials Project DFT). From the Persson group at Berkeley (2023).

**Architecture**: Graph neural network that predicts not only energy/forces/stress but also **magnetic moments** — useful for transition metal chemistry.

**Coverage**: Most of the periodic table.

**Accuracy**: Competitive with MACE-MP-0 for formation energies and bulk properties. Strong on relaxed structure prediction.

**Speed**: Comparable to M3GNet — fast on CPU, decent on GPU. Slightly slower than MACE on GPU due to non-equivariant architecture (needs more parameters to match accuracy).

**License**: MIT — permissive.

**Python API**: `chgnet` — clean, ASE-compatible. `from chgnet.model import StructOptimizer`.

### 4.3 M3GNet

**What it is**: Materials 3D Graph Network — the first widely-adopted universal MLIP, from the Materials Project (Ong group, 2022). Trained on 187k DFT-relaxed structures + 1M+ relaxation trajectories from MP.

**Coverage**: 89 elements.

**Accuracy**: Pioneering model — defined the universal MLIP benchmark. Now superseded by MACE-MP-0 and CHGNet on most benchmarks. Still widely used as a baseline.

**License**: MIT — permissive.

**Python API**: `matgl` (Materials Graph Library) — built on TensorFlow/PyTorch. ASE-compatible.

### 4.4 SevenNet

**What it is**: Equivariant graph neural network potential from KAIST (2024). SevenNet-0 is the pretrained universal model. Uses NequIP-style architecture with edge-conditioned tensor products.

**Accuracy**: Per the "Benchmarking Universal MLIPs" study, **SevenNet outperforms MACE and MatterSim** on overall accuracy on some benchmarks. Strong on formation energy and force prediction.

**Speed**: Fast — comparable to MACE on GPU.

**License**: MIT — permissive.

**Python API**: `sevenn` — ASE-compatible. Integrates with LAMMPS.

### 4.5 NequIP

**What it is**: The original E(3)-equivariant interatomic potential (from Kozinsky group, Harvard, 2022). The architecture that MACE, Allegro, SevenNet build on. Designed for **data-efficient** learning from DFT.

**Strengths**: Best-in-class data efficiency — accurate models from 100s–1000s of DFT calculations. E(3)-equivariance gives both rotational and translational invariance for free, dramatically reducing the data needed.

**Weaknesses**: Not a universal model — you train your own per-system. Slower than MACE on GPU (multiple message-passing steps).

**License**: MIT — permissive.

**Python API**: `nequip` — well-documented, ASE-compatible. Trained models can be deployed in LAMMPS via `pair_style nequip`.

### 4.6 Allegro

**What it is**: Strictly-local equivariant potential (Musaelian et al., 2023) — designed for **scalability**. Unlike NequIP (message-passing), Allegro is strictly local (no message passing) so it scales linearly with system size and parallelizes efficiently across GPUs.

**Strengths**: Scales to millions of atoms on multi-GPU systems. Equivariant. Same data efficiency as NequIP.

**License**: MIT — permissive.

**Performance**: Best scaling of any equivariant potential — demonstrated on >100M atom simulations on Frontier-class hardware.

### 4.7 SO3net

**What it is**: SE(3)-equivariant architecture from the same Harvard group. Less widely adopted than NequIP/Allegro/MACE.

### 4.8 MatterSim (Microsoft)

**What it is**: Microsoft's deep-learning atomistic simulator, released 2024. Trained on 17M DFT calculations covering **all elements** across wide temperature/pressure ranges. Released as MatterSim-v1, extended as **MatterSim-MT** (multi-task foundation model) in 2026.

**Coverage**: Full periodic table; conditions 0–1000 K, 0–1000 GPa.

**Accuracy**: Competitive with MACE-MP-0; benchmarks show MatterSim outperforms CHGNet on many tasks. MACE-MP-0 and SevenNet are the strongest competitors.

**Speed**: ~10⁵× faster than DFT.

**License**: MIT (model) + custom Microsoft license — check before commercial use.

**Python API**: `mattersim` — ASE-compatible. Strong integration with Azure AI Foundry.

### 4.9 GNoME (Graph Networks for Materials Exploration)

**What it is**: Google DeepMind's graph neural network (2023) — used to discover **2.2M new crystal structures**, of which **381,000 are predicted stable**. Not a public MLIP per se — it's a discovery pipeline that uses GNNs to filter candidate structures from DFT.

**Status**: The 381k stable materials were contributed to the **GNoME database** (accessible via the Materials Project + OPTIMADE). The GNoME model itself is documented but not fully released as a usable MLIP — it's primarily a discovery tool.

**Implication**: The GNoME dataset is a major new source of candidate materials — your virtual lab should query it via OPTIMADE and use MACE-MP-0 to validate stability.

### 4.10 Summary — universal MLIP landscape (2026)

| Model | Architecture | Coverage | License | Best For |
|-------|-------------|----------|---------|----------|
| **MACE-MP-0** | Equivariant ACE | 89 elements, bulk crystals | MIT | General materials, structure relaxation |
| **MACE-OMAT-0** | Equivariant ACE | 89 elements + surfaces/defects | MIT | Broader chemistry coverage |
| **CHGNet** | GNN | 89 elements + magnetic moments | MIT | Transition metal chemistry |
| **M3GNet** | GNN | 89 elements | MIT | Legacy baseline |
| **SevenNet-0** | Equivariant (NequIP-style) | 89 elements | MIT | Accuracy-critical work |
| **MatterSim** | Equivariant | All elements + T/P range | MIT (model) | Wide-range T/P simulations |
| **NequIP** | Equivariant MPNN | User-trained | MIT | Custom systems, data-efficient |
| **Allegro** | Local equivariant | User-trained | MIT | Large-scale parallel MD |

**Recommended default for virtual lab**: **MACE-MP-0 (medium)** for general work, with fine-tuning for specific chemistries. **CHGNet** as a cross-check for magnetic materials. **SevenNet-0** for production runs requiring top accuracy. **Allegro/NequIP** for fine-tuning when you have a focused chemistry with DFT training data.

---

## 5. Reaction Simulation

### 5.1 RDKit reaction enumeration

**What it does**: `rdChemReactions` module — define reactions in **reaction SMARTS** (`[C:1][O:2]>>[C:1][O:2]`), apply to reactant sets, enumerate products.

**Strengths**: Fast, deterministic, integrates with the rest of RDKit (descriptors, fingerprints). Used for combinatorial library generation (e.g., enumerate 10k amides from amines + acids).

**Weaknesses**: SMARTS reactions are *pattern-based*, not mechanistic — they don't know about kinetics, thermodynamics, or selectivity. Need to filter products by chemical intuition (atom mapping, charge, valence).

### 5.2 ASE (Atomic Simulation Environment)

**What it does**: Python library for setting up, running, and analyzing atomistic simulations. *The standard glue layer* for DFT codes, MD engines, and MLIPs in Python.

**Coverage**: Calculators for VASP, Quantum ESPRESSO, GPAW, ABINIT, FHI-aims, ORCA, NWChem, PySCF, CP2K, LAMMPS, GROMACS, OpenMM, MACE, NequIP, Allegro, CHGNet, M3GNet, SevenNet, and many more.

**Capabilities**: Crystal builder, surface builder, molecule builder, NEB (nudged elastic band) for transition states, geometry optimizers (BFGS, LBFGS, FIRE, GPMin, BFGSLineSearch), molecular dynamics (NVT, NPT), phonon calculations, band structure workflows.

**License**: LGPL-2.1 — weak copyleft.

**Python API**: Excellent — the cleanest, most Pythonic API in the materials simulation world.

**Integration difficulty**: Low. `pip install ase`.

**Virtual lab role**: ASE is the *orchestration layer* — your virtual lab calls ASE to set up a calculation, attach a calculator (DFT or MLIP), run, and parse the result. **Every virtual lab should be built on ASE.**

### 5.3 RMG-Py (Reaction Mechanism Generator)

**What it does**: Automatically generates **chemical reaction mechanisms** — given a set of species (reactants), RMG enumerates all plausible reactions, estimates rate constants via Benson group additivity / template rules, and assembles a kinetic mechanism suitable for combustion, pyrolysis, atmospheric chemistry.

**Output**: A Cantera-compatible mechanism file (CK or YAML format) with hundreds-to-thousands of species and reactions.

**Strengths**: The leading open-source mechanism generator. Well-validated for gas-phase chemistry (hydrocarbons, oxygenates, biofuels).

**License**: MIT-like — permissive.

**Python API**: `rmgpy` — Python-native. Outputs to Cantera.

**Failure modes**: Limited coverage for condensed-phase and organometallic chemistry. Rate estimates have ~factor-of-2 uncertainty even within the training domain; outside it, much worse.

### 5.4 Cantera

**What it does**: **Chemical kinetics simulation** — solves the ODEs/DAEs for a reaction mechanism. 0D reactors (constant V/T/P, batch), 1D flames (premixed, diffusion, burner-stabilized), plug-flow reactors. Used for combustion, electrochemistry, catalysis kinetics.

**Strengths**: Mature, fast, well-validated. Python API is excellent. Reads CHEMKIN and Cantera YAML formats. Couples with RMG-Py for automated mechanism generation + simulation.

**License**: BSD-3-Clause — permissive.

**Performance**: Highly optimized C++ core. Real-time simulation of 1000-species mechanisms on a laptop.

**Virtual lab role**: For any problem involving **rate constants, kinetics, yields as a function of T/P/residence-time** — Cantera is the workhorse. Pair with RMG-Py for automatic mechanism generation.

### 5.5 Summary — reaction simulation ladder

1. **Pattern-based** (RDKit reaction SMARTS): for *enumerating* possible products.
2. **Mechanistic / kinetic** (RMG-Py + Cantera): for *predicting* rates and yields.
3. **Electronic structure** (PySCF / ORCA / CP2K + ASE NEB): for *computing* activation barriers from first principles.
4. **AIMD / reactive MD** (CP2K-DFT-MD or LAMMPS-ReaxFF or LAMMPS-MACE): for *observing* reaction events at finite T.

A complete virtual lab reaction pipeline would: enumerate with RDKit → estimate rates with RMG-Py → cross-check barriers with DFT-NEB → refine mechanism with Cantera → observe in MD with MLIPs.

---

## 6. Materials Simulation Stack

### 6.1 pymatgen

**What it does**: Python Materials Genomics — the **standard Python library for materials science**. From the Ong group (Berkeley/MIT). Used by Materials Project.

**Capabilities**:
- `Structure` / `Molecule` / `Composition` classes — the standard representation for crystal/molecular structures.
- File I/O: CIF, VASP (POSCAR/CONTCAR), CSSR, POSCAR, ABINIT, Quantum ESPRESSO, FHI-aims, NWChem, CIF, res ( Shelx).
- `pymatgen.analysis.pourbaix_diagram`: **Pourbaix diagram** (electrochemical stability as a function of pH and potential) — fully integrated.
- `pymatgen.analysis.phase_diagram`: Phase diagram construction and convex hull analysis.
- `pymatgen.analysis.diffusion` (VASP-centric NEB workflows).
- `pymatgen.analysis.local_env`: Voronoi, CrystalNN, MinimumDistanceNN coordination analysis.
- `pymatgen.symmetry.analyzer`: Spacegroup analysis via spglib.
- `pymatgen.io.vasp`: Complete VASP input/output handling.
- Materials Project REST API client (`pymatgen.ext.matproj`).

**License**: MIT — permissive.

**Python API**: Excellent — clean, well-tested, well-documented.

### 6.2 ASE (Atomic Simulation Environment) — for materials

(See Section 5.2.) ASE and pymatgen have overlapping functionality — pymatgen is more materials-chemistry-focused (phase diagrams, Pourbaix), ASE is more simulation-focused (calculators, optimizers). They interoperate well.

### 6.3 atomate / atomate2

**What it does**: **Workflow library** for high-throughput DFT — atomate (built on FireWorks) and atomate2 (built on jobflow) provide pre-built workflows for: structure optimization, static calculations, band structures, DOS, dielectric tensor, Born effective charges, phonons (via DFPT), nudged elastic band, GGA+U, hybrid functional (HSE) calculations, charge density analysis.

**Architecture**: User inputs (structures from pymatgen/Materials Project) → jobflow workflows → VASP/CP2K/Quantum ESPRESSO calculations → parsed results via pymatgen → stored in MongoDB/Amazon S3.

**License**: BSD-style — permissive.

**Python API**: atomate2 has a clean, modern Python API. Workflows are Python objects that compose.

**Virtual lab role**: For running DFT workflows at scale (e.g., compute band structures for 1000 candidate crystals). atomate2 is the modern choice — atomate1 is in maintenance.

### 6.4 jobflow

**What it does**: Lightweight workflow library from the Materials Project — the successor to FireWorks. Defines `Job` and `Flow` objects that can be serialized, stored, and executed locally or on HPC.

**License**: BSD — permissive.

**Python API**: Clean, Pythonic, easier to use than FireWorks.

### 6.5 FireWorks

**What it does**: Workflow manager (predecessor to jobflow) — fires "fireworks" (workflows) on a "launchpad" (MongoDB queue). Mature, well-tested, but jobflow is the modern replacement.

**Status**: In maintenance mode. Use jobflow + atomate2 for new projects.

### 6.6 Custodian

**What it does**: **Job supervisor** for DFT calculations — monitors VASP/Quantum ESPRESSO runs, handles common errors (wall-time, SCF non-convergence, ZBLTRI), automatically restarts with adjusted parameters.

**License**: MIT — permissive.

**Virtual lab role**: Wrap every DFT calculation in custodian — it dramatically reduces the failure rate of high-throughput DFT workflows.

### 6.7 VASP (commercial — context for virtual lab)

The dominant plane-wave DFT code in materials science. Closed-source, paid. Materials Project, OQMD, AFLOW, JARVIS all primarily use VASP. If you want compatibility with these databases, you should either (a) use VASP, or (b) carefully replicate VASP-like settings (PBE, PAW pseudopotentials, equivalent encut, equivalent k-point grids) in Quantum ESPRESSO / ABINIT / GPAW.

### 6.8 Quantum ESPRESSO — for materials

Open-source alternative to VASP. Mature, well-tested, GPL-licensed. Slightly less user-friendly than VASP, but the modern Python ecosystem (ASE, atomate2, AiiDA) has leveled the playing field.

### 6.9 abipy

Python layer for ABINIT — provides band structure, DOS, phonon, GW workflows. ABINIT itself is feature-rich (DFPT, GW, BSE) — abipy makes it accessible.

### 6.10 Summary — materials simulation stack

**Core libraries**: pymatgen + ASE (representation + analysis) → atomate2 + jobflow + custodian (workflows) → VASP / Quantum ESPRESSO / CP2K / GPAW / PySCF (calculators) → MACE-MP-0 / CHGNet / SevenNet (MLIP acceleration).

**Virtual lab pattern**: For a given materials discovery query:
1. Generate candidate structures (PyXtal, ASE, GNoME candidates).
2. Pre-relax with **MACE-MP-0** (1 second per structure).
3. Filter by stability (convex hull via pymatgen).
4. Refine top candidates with **Quantum ESPRESSO** (10 minutes per structure).
5. Compute properties (band structure, dielectric, phonons) via **atomate2 workflows**.
6. Cross-validate with Materials Project data via **OPTIMADE**.

---

## 7. Property Prediction Models

### 7.1 MatMiner

**What it does**: Python library for **data mining materials properties** — provides:
- One-line access to **45+ datasets** (Materials Project, OQMD, Citrine, AFLOW, Materials Project elasticity, dielectric, piezoelectric, etc.).
- 50+ feature generators: composition-based (element properties, atomic radii, electronegativity vectors), structure-based (radial distribution function, angle distribution, Ewald sum, Voronoi tessellation, Sine/Coulomb matrices, SOAP), electronic (band structure features).
- Featurization pipelines compatible with scikit-learn.

**License**: BSD — permissive.

**Python API**: Excellent. `from matminer.datasets import load_dataset; from matminer.featurizers.composition import ElementProperty`.

**Virtual lab role**: For training custom property models (formation energy, band gap, elastic moduli) from DFT data. Pairs with **Matbench** (the standard benchmark for materials ML).

### 7.2 XenonPy

**What it does**: Python library for **materials informatics** — focuses on composition-based descriptor generation and model transfer between material classes (e.g., train on inorganic, transfer to organic).

**Strengths**: Strong descriptor sets, transfer learning utilities.

**License**: BSD — permissive.

### 7.3 MAST-ML

**What it does**: **MAST-ML** (Materials Science and Technology Machine Learning) — from NIST. Automates model development and evaluation: feature selection, cross-validation, hyperparameter optimization, model comparison, error analysis.

**Strengths**: Designed for non-ML-experts in materials science. Includes "leave-out-group" and "leave-out-cluster" cross-validation schemes specifically designed for materials (avoiding data leakage).

**License**: MIT-style — permissive.

**Status**: Less actively maintained than MatMiner, but the leave-out-cluster validation scheme is uniquely valuable.

### 7.4 ALIGNN / ALIGNN-FF

**What it does**: Atomistic Line Graph Neural Network — uses both the crystal graph and its line graph (bond-angle graph) for materials property prediction. ALIGNN-FF is a universal MLIP variant trained on JARVIS data.

**Accuracy**: Top of the Matbench leaderboards for several property prediction tasks. ALIGNN-FF is a competitive alternative to MACE-MP-0 / CHGNet for materials.

---

## 8. Crystal Structure Generation

### 8.1 PyXtal

**What it does**: Python library for **generating crystal structures** with specified space group symmetry. Generates random symmetric structures for 0D (molecules), 1D, 2D, and 3D crystals.

**Strengths**: Symmetry-aware generation (the result satisfies the specified space group). Used as a generator inside USPEX, CALYPSO, and modern MLIP-based structure searches.

**License**: MIT — permissive.

**Python API**: `from pyxtal import pyxtal; c = pyxtal(); c.from_random(3, 19, ['Si'], [8])`.

### 8.2 CALYPSO

**What it does**: Crystal structure prediction via **particle swarm optimization** (PSO). Predicts stable crystal structures from chemical composition alone.

**Strengths**: Mature, widely used, especially in Chinese materials community. Handles high-pressure structure prediction well.

**License**: Free for academic use; closed source code; provides binaries.

### 8.3 USPEX

**What it does**: Crystal structure prediction via **evolutionary algorithm** (GA). Predicts stable structures from composition. Has been used for >1000 published structures.

**Strengths**: Most widely cited CSP code. Handles variable-composition searches (predicts new compositions, not just structures).

**License**: Free for academic use; closed source.

### 8.4 XtalOpt

**What it does**: Evolutionary algorithm CSP — open-source (GPL). Uses RandSpg for symmetric random structure generation.

**Strengths**: Open-source. Active development.

### 8.5 AIRSS (Random Structure Searching)

**What it does**: "Ab initio random structure searching" — the simplest CSP method. Generate random structures, relax with DFT, find the lowest-energy. Surprisingly effective for many systems.

**Strengths**: Simple, robust, no algorithm tuning needed. Used for high-pressure hydrogen, simple oxides, etc.

**License**: GPL v3 — open source.

### 8.6 CrySPR

**What it does**: Python interface for **CrySPR** (Crystal Structure Prediction with Routines) — combines CSP codes (USPEX, CALYPSO, AIRSS, XtalOpt, IM2ODE) with MLIP-based relaxation.

**Strengths**: Unifies multiple CSP methods under one Python interface. MLIP integration (MACE-MP-0) makes searches 10⁴× faster than DFT-based CSP.

### 8.7 Modern CSP workflow — MLIP-accelerated

The 2024+ paradigm: Use **PyXtal** or **RandSpg** to generate random symmetric structures → pre-relax with **MACE-MP-0** (1 sec each) → filter by energy → refine top candidates with DFT → check convex hull. This enables CSP searches with 10⁵–10⁶ candidates, 10³× more than pure-DFT CSP.

---

## 9. Catalyst Simulation

### 9.1 Open Catalyst Project (OCP)

**What it is**: Meta/Facebook AI Research-led project to use AI for catalyst discovery for renewable energy storage (2020-present). Provides:
- **OC20 dataset**: 130M+ DFT calculations of adsorption on surfaces across 80+ elements and 50+ surfaces. The largest DFT dataset ever released.
- **OC22 dataset**: Oxide catalyst surfaces — 9.8M DFT calculations. More accurate adsorption energies for oxide chemistry (water splitting, CO2 reduction).
- **Model checkpoints**: GemNet-OC, SCN (SphereNet), EquiformerV2 — state-of-the-art GNNs trained on OC20/OC22.
- **OCP codebase**: PyTorch-based training and inference pipeline.

### 9.2 GemNet-OC

**What it is**: Graph Neural Network for OC20 — directional message passing with gem (geometric) features. Was the SOTA on OC20 in 2022.

**Status**: Superseded by EquiformerV2 on most benchmarks.

### 9.3 SCN (SphereNet)

**What it is**: Spherical Channel Network — uses spherical harmonics-based features. Strong baseline; less accurate than EquiformerV2.

### 9.4 EquiformerV2

**What it is**: Equivariant Transformer (v2) — current SOTA on OC20 and OC22. Released at ICLR 2024. Trained on OC22 *alone*, it outperforms GemNet-OC trained on *both* OC20 + OC22 — demonstrating strong data efficiency.

**Performance**: Best energy MAE on OC20 IS2RS (initial structure to relaxed structure) and OC22 S2EF (structure to energy/forces).

**License**: MIT — permissive. Code and pretrained weights available in the OCP repo.

**Virtual lab role**: For any **surface / catalyst / adsorption** problem — load EquiformerV2 via the OCP repo, predict adsorption energies in seconds. Cross-validate high-value predictions with VASP / Quantum ESPRESSO.

### 9.5 OC20 / OC22 Leaderboards

The OCP maintains a public leaderboard for catalyst modeling — your virtual lab's catalyst predictions can be benchmarked against the published SOTA.

---

## 10. Electrochemistry & Battery Simulation

### 10.1 PyBaMM

**What it is**: Python Battery Mathematical Modelling — open-source battery simulation framework from the Oxford/Warwick/Imperial battery modeling community.

**What it simulates**: Lithium-ion (and other chemistries — Na-ion, Li-S, solid-state) battery performance at the cell level. Models include:
- SPM (Single Particle Model)
- SPMe (Single Particle Model with electrolyte)
- DFN (Doyle-Fuller-Newman / pseudo-2D porous electrode)
- MSMR (Multi-Species Multi-Reaction)
- Sub-models for degradation (SEI growth, lithium plating, particle cracking), thermal, mechanical.

**What it predicts**: Voltage vs. capacity curves, capacity fade, internal resistance, thermal behavior, charging/discharging profiles, cycle life estimates.

**Performance**: Solves in seconds to minutes on a laptop. 100x faster than full CFD.

**License**: BSD-3-Clause — permissive.

**Python API**: Excellent — `pybamm.Simulation(model, parameter_values=params, experiment=exp)`.

**Virtual lab role**: For any **battery cell design** question — pick a chemistry (LFP, NMC, Li-S), parameterize from Materials Project data + literature, simulate cycles, predict performance.

### 10.2 Pourbaix diagrams (pymatgen + Materials Project)

**What it does**: Pourbaix diagrams map the most stable species in an aqueous environment as a function of **pH** and **electrode potential** — fundamental for electrochemistry (corrosion, water splitting, electrocatalysis).

**How pymatgen does it**: Computes aqueous ion reference energies (using a fitting scheme against experimental dissolution data), combines with solid-phase DFT energies, enumerates all (solid, ion) reactions, constructs the convex hull in (pH, V) space.

**Materials Project integration**: Pourbaix diagrams for any composition can be generated via the MP API in one line: `mp.get_pourbaix_entries(["Fe","O"])`.

**Limitations**: Reference energies for ions are fit to a small experimental dataset — accuracy is ~0.1–0.5 eV. Newer work (e.g., `PourPy` from ETH) attempts a more rigorous thermodynamic treatment. SCAN-functional Pourbaix calculations improve accuracy for transition metal oxides.

### 10.3 PourPy

**What it does**: Independent open-source Python package from ETH Zurich for generating potential-pH diagrams (Pourbaix) for solid phases and complexes in aqueous electrolytes. More rigorous thermodynamic framework than pymatgen's default.

### 10.4 BatteryDataToolkit / Battery Data Hub

Various open data sources for battery cycling data:
- **Battery Archive** (Sandia): cycle data for thousands of cells.
- **BatteryDataToolkit**: Python utilities for parsing cycling data.
- **Cambridge Battery Database**: open battery degradation data.

### 10.5 Summary — electrochemistry stack

For **electrocatalysis / corrosion / Pourbaix**: pymatgen.analysis.pourbaix_diagram + Materials Project API. PourPy for more rigorous thermodynamics. Cross-validate with DFT of the relevant surfaces.

For **battery cell design**: PyBaMM for cell-level simulation, parameterized from Materials Project (electrode materials) + cycling data (Battery Archive). Combine with DFT (PySCF/QE) for novel electrode materials.

---

## 11. Synthesis Planning & Retrosynthesis

### 11.1 AiZynthFinder

**What it is**: Open-source retrosynthesis planner from AstraZeneca (2020). Based on Monte Carlo Tree Search (MCTS) over a neural-network policy. Released under Apache 2.0.

**What it does**: Given a target molecule (SMILES), produces a retrosynthetic route — a tree of reactions leading from commercially available starting materials to the target. Updated to v4.0+ (2024) with improved policies, filter models, and a cleaner API.

**Performance**: Top-1 route accuracy ~30% on USPTO-50K benchmark; top-10 ~50%. Solves a typical drug-like molecule in 5–30 seconds on a CPU.

**License**: Apache 2.0 — permissive.

**Python API**: `from aizynthfinder.aizynthfinder import AiZynthFinder`. Clean, scriptable.

**Virtual lab role**: For "is this molecule synthesizable?" queries — fast feedback on synthetic accessibility. Pair with reaction prediction models (IBM RXN, Graph2Edits) to predict reaction outcomes.

### 11.2 ASKCOS

**What it is**: Open-source synthesis planning suite from MIT (Coley, Barzilay, Jensen labs). More comprehensive than AiZynthFinder — includes:
- Retrosynthesis (MCTS + neural policies)
- Forward reaction prediction
- Me reagent suggestion
- Impurity prediction
- Synthesis feasibility scoring

**License**: BSD-3-Clause — permissive.

**Python API**: Modular — each component is independently importable.

### 11.3 IBM RXN for Chemistry

**What it is**: IBM's free (but closed-source) web service for retrosynthesis and reaction prediction. The underlying models are published, but the production stack is IBM-hosted. Has an API.

**Status**: As of 2024, IBM RXN has been moved to the RXN4Chemistry initiative. API access remains free for academic use.

**Virtual lab role**: Use as a *cross-validation* for AiZynthFinder / ASKCOS. If three independent planners agree on a route, that's high-confidence.

### 11.4 Retro* / Retro*+ 

**What it is**: Retrosynthesis planning via neural-guided A* search (Retro*, Chen et al., 2020). Retro*+ (2021) improved the search policy. Defined the modern MCTS / search-based retrosynthesis benchmark.

**Status**: Reference implementation exists; often reimplemented. Conceptually influential — AiZynthFinder uses similar MCTS strategies.

### 11.5 Neuralsym

**What it is**: Neural-symbolic retrosynthesis — uses a Transformer or LSTM to predict the reaction template to apply, then applies the template. Underperforms Graph2SMILES on most benchmarks but is interpretable.

### 11.6 Graph2SMILES / Graph2Edits

**What it is**: End-to-end retrosynthesis models. Graph2SMILES treats retrosynthesis as a sequence-to-sequence translation (molecule graph → SMILES of precursors). Graph2Edits predicts a sequence of graph edits (bond changes) to transform product into reactants.

**Performance**: Graph2SMILES outperforms NeuralSym by 10+ top-n accuracy points on standard benchmarks.

### 11.7 RDKit's reaction rules

RDKit's `rdChemReactions` can apply user-defined reaction rules (as SMARTS) — useful for **template-based** retrosynthesis when you have a curated rule set (e.g., a custom set of named reactions from your company's chemistry).

### 11.8 Summary — retrosynthesis stack

**Default**: AiZynthFinder 4.0 (open source, mature) + ASKCOS (open source, comprehensive) + IBM RXN (closed but free, for cross-validation). For research, replicate Retro* / Graph2Edits. Use RDKit reaction rules for curated template libraries.

**Accuracy caveat**: Top-1 retrosynthesis accuracy is ~50–60% on benchmarks. The virtual lab should *never* report a synthesis plan as definitive — always flag as "suggested, requires chemist review."

---

## 12. Lab Operation Simulators

### 12.1 PyLabRobot (PLR)

**What it is**: Open-source, hardware-agnostic Python SDK for laboratory automation — controls liquid handlers (Hamilton STAR, Tecan Freedom EVO, Opentrons OT-2), plate readers, pumps, scales, heater-shakers. From the Visualist lab (Cambridge, 2023).

**Simulation mode**: **PyLabRobot includes a browser-based visualizer** that simulates liquid handling operations without hardware. You can write a full lab protocol, test it in the visualizer, then deploy to a real robot with no code changes.

**What it simulates**: The *operations* (aspirate, dispense, transfer, mix, wash) — NOT the *outcomes* (yield, purity). The visualizer shows liquid levels and plate states but does not compute chemistry.

**License**: Apache 2.0 — permissive.

**Python API**: Excellent — fully Pythonic, async-capable. The reference for what lab automation APIs should look like.

**Virtual lab role**: For **workflow design and validation** — your virtual lab can output a PyLabRobot script, the user runs it in the visualizer to check the protocol makes sense, then deploys to a real robot when available. **Does not replace the chemistry/physics simulation layers.**

### 12.2 Aquarium

**What it is**: Protocol management and execution system from Klavins lab (UW). Has a protocol simulator (Raquelet) for testing protocol logic. Less actively maintained.

### 12.3 Strateos / Transcriptic simulator

**What it is**: Strateos (formerly Transcriptic) is a cloud lab provider. They provide a protocol language (Autoprotocol) and a "Strateos simulator" that validates protocol syntax and estimates runtime/cost. Does not simulate chemistry outcomes.

### 12.4 AutoSamp

A lesser-known open-source protocol executor. Less mature than PyLabRobot.

### 12.5 LabOP (Laboratory Open Protocol language)

**What it is**: UML-based open protocol representation language — combines Autoprotocol, Aquarium, SBOL into a unified protocol format. Standardizing protocol interchange is its goal.

### 12.6 Critical caveat

**None of these lab simulators predict chemical outcomes.** They simulate *robot operations* — moving liquids, mixing, incubating. To predict yield/purity/selectivity, you need the chemistry/physics layers (DFT, MD, MLIPs, retrosynthesis). A complete virtual lab is: **chemistry engine (DFT/MLIP) → reaction network (RMG/Cantera) → protocol generator (PyLabRobot) → operations visualizer (PyLabRobot visualizer) → deploy to real robot**.

---

## 13. Process Simulation / Scale-up

### 13.1 DWSIM

**What it is**: Open-source chemical process simulator — the open-source alternative to Aspen Plus/HYSYS. CAPE-OPEN compliant, supports steady-state and dynamic simulation, runs on Windows/Linux/macOS/Android/iOS.

**What it simulates**: Whole chemical plant flowsheets — distillation columns, reactors, heat exchangers, compressors, separators, recycle streams. Property packages: Peng-Robinson, SRK, NRTL, UNIQUAC, UNIFAC, PSRK, Lee-Kesler.

**What it predicts**: Mass and energy balances, equipment sizing, utility consumption, cost estimates, dynamic response to disturbances.

**Performance**: Comparable to Aspen Plus for many steady-state problems.

**License**: GPL v3 — copyleft.

**Python API**: DWSIM has Python scripting via IronPython (limited) and a .NET API. Not as clean as the rest of the stack.

### 13.2 Aspen Plus / Aspen HYSYS (commercial)

The industry standard for chemical process simulation. ~$30k+/seat/year for industry. Best-in-class thermodynamics, electrolyte modeling, refinery workflows.

**Status**: Closed-source, expensive. Use only if your virtual lab has a real Aspen license.

### 13.3 ChemCAD (commercial)

Mid-tier commercial process simulator from Chemstations. Less expensive than Aspen, popular in education and small industry.

### 13.4 Inductor Labs / other modern tools

Several startups are building modern, cloud-native process simulators (Inductor Labs, Spell, etc.). Most are still in early stages as of 2026.

### 13.5 Summary — process simulation

For an open-source virtual lab: **DWSIM** is the only viable option. It can do most steady-state flowsheet simulations. For dynamic / advanced thermodynamics, you'd need Aspen.

For chemistry-discovery virtual labs (the user's main use case), process simulation is **scale-up** — used after the chemistry works at lab scale, to design the pilot-plant flowsheet. It is a later-phase tool, not core to the discovery engine.

---

## 14. Ground-Truth Experimental / Computational Datasets

For validating the virtual lab's predictions against reality, the following datasets are the standard reference points:

### 14.1 Materials DFT databases

| Database | Size | Method | Coverage | License | URL |
|----------|------|--------|----------|---------|-----|
| **Materials Project** | 150k+ crystals (1.6M incl. MPTrj) | VASP PBE | 89 elements, bulk inorganic | CC-BY 4.0 | materialsproject.org |
| **OQMD** | 1.4M materials | VASP PBE | Inorganic, ~30k unique prototypes | Open | oqmd.org |
| **AFLOW** | 3.4M materials | VASP PBE | Inorganic, comprehensive | Open | aflowlib.org |
| **JARVIS** | 75k materials | VASP (multiple XC: PBE/PBEsol/SCAN/hybrid) | Inorganic + 2D + molecules | Open | jarvis.nist.gov |
| **NOMAD** | 100M+ calculations | Aggregated (VASP/QE/FHI-aims/etc.) | All | Open | nomad-lab.eu |
| **Materials Cloud** | Curated datasets | Multiple | 2D, MOFs, etc. | CC-BY | materialscloud.org |
| **CitrineDB** | ~1M records | Aggregated | Inorganic + organic | Open | citrination.com |
| **GNoME (DeepMind)** | 381k stable crystals | DFT-validated | Inorganic | Open | next-gen.materialsproject.org |
| **Alexandria** | ~3-4M materials | VASP/PBE | Inorganic + organic | Open | alexandria.icams.rub.de |

**Comparing MP / OQMD / AFLOW**: All three use PBE-GGA on similar ICSD-derived starting structures, but with different pseudopotentials, U-values, and convergence settings. A 2023 APS comparison found: formation energies agree to ~30 meV/atom for 80% of structures; disagreement on stability (above/below hull) for ~10% of structures. **A virtual lab validating against these databases should report against each separately, not an "average."**

### 14.2 Bioactivity / Drug Discovery Databases

| Database | Size | Content | License | URL |
|----------|------|---------|---------|-----|
| **ChEMBL** | 20.7M bioactivity measurements, 2.4M compounds, 15.5k targets | Drug-like small molecules vs. protein targets | CC-BY-SA 3.0 | ebi.ac.uk/chembl |
| **PDBBind** | ~20k protein-ligand complexes with binding affinities | Structure-based binding affinity benchmark | Academic free | pdbbind-cn.org |
| **BindingDB** | 2.9M binding measurements | Protein-ligand binding affinities (curated from journals + ChEMBL + PDBBind) | CC-BY-SA | bindingdb.org |
| **PubChem BioAssay** | 1M+ assays | HTS dose-response | Open | pubchem.ncbi.nlm.nih.gov |
| **DrugBank** | 14k drugs | Approved + investigational drugs | Open / commercial | go.drugbank.com |
| **ZINC** | 1B+ purchasable compounds | Virtual screening catalog | Open | zinc.docking.org |

### 14.3 Materials Property Benchmarks

| Benchmark | What it tests | Source |
|-----------|---------------|--------|
| **Matbench** | 13 materials property prediction tasks (formation energy, band gap, elastic moduli, etc.) | Materials Project |
| **Matbench Discovery** | Materials discovery — predict which hypothetical structures are stable | matbench-discovery.materialsproject.org |
| **OC20 / OC22** | Catalyst adsorption energies | Open Catalyst Project |
| **MPtrj** | 1.6M DFT relaxations for MLIP training | Materials Project |
| **JARVIS-DFT** | 75k DFT calculations, multiple XC functionals | JARVIS |

### 14.4 Reaction / Synthesis Datasets

| Dataset | Content | Source |
|---------|---------|--------|
| **USPTO-50K** | 50k reactions for retrosynthesis benchmark | USPTO, processed by Lowe |
| **USPTO-MIT** | 480k reactions (mixed) | Lowe |
| **USPTO-500-MT** | 500k multi-step reactions | USPTO |
| **Reaxys** | Millions of reactions (commercial) | Elsevier |
| **ORD (Open Reaction Database)** | Open, community-curated reaction database | open-reaction-database.org |

### 14.5 Validation Strategy

For a virtual lab targeting **materials discovery**: validate against Matbench Discovery (stability), JARVIS (multi-functional predictions), and Materials Project (structure / phase diagram). The GNoME 381k stable structures are a held-out validation set (since some MLIPs were trained on MPTrj, GNoME provides an independent check).

For a virtual lab targeting **drug discovery / organic chemistry**: validate against PDBBind (binding affinity), ChEMBL (bioactivity), and USPTO (retrosynthesis).

For a virtual lab targeting **catalysis**: validate against OC20 / OC22 leaderboards.

For a virtual lab targeting **batteries / electrochemistry**: validate against Battery Archive cycling data + Materials Project electrode data + Pourbaix diagrams against experimental corrosion data.

---

## 15. Composing the Virtual Lab — Architecture Recommendation

Based on this research, a production-grade virtual lab for chemistry and materials science should be composed as follows:

### 15.1 Layered architecture

```
┌──────────────────────────────────────────────────────────────────┐
│  Layer 7: Application / User Query Router                        │
│  (decides which simulator handles which query)                   │
├──────────────────────────────────────────────────────────────────┤
│  Layer 6: Lab automation (PyLabRobot) + Process (DWSIM)         │
│  - protocol generation, visualizer, scale-up                    │
├──────────────────────────────────────────────────────────────────┤
│  Layer 5: Synthesis & retrosynthesis                            │
│  - AiZynthFinder + ASKCOS + IBM RXN (cross-validate)            │
├──────────────────────────────────────────────────────────────────┤
│  Layer 4: Domain simulators                                     │
│  - Materials: pymatgen + atomate2 + jobflow                     │
│  - Reactions: RMG-Py + Cantera + ASE-NEB                       │
│  - Battery: PyBaMM + pymatgen Pourbaix                          │
│  - Catalyst: OCP EquiformerV2                                   │
├──────────────────────────────────────────────────────────────────┤
│  Layer 3: Fast physics — Universal MLIPs                        │
│  - MACE-MP-0 (default), CHGNet (magnetic), SevenNet-0 (accuracy)│
│  - NequIP / Allegro (fine-tuned for specific chemistry)         │
│  - EquiformerV2 / GemNet-OC (surfaces/catalysts)                │
├──────────────────────────────────────────────────────────────────┤
│  Layer 2: First-principles (slow but accurate)                  │
│  - PySCF (Python-native QC) + PSI4 (correlated methods)         │
│  - Quantum ESPRESSO (solids) + CP2K (large DFT-MD)             │
│  - GPAW (response/transport) + ABINIT (GW/BSE)                 │
├──────────────────────────────────────────────────────────────────┤
│  Layer 1: Cheminformatics + representation                      │
│  - RDKit (default) + Indigo (rendering) + Open Babel (formats)  │
│  - ASE (universal orchestrator)                                 │
└──────────────────────────────────────────────────────────────────┘
```

### 15.2 Routing logic (illustrative)

- **"Is X stable?"** (X = crystal) → pymatgen phase diagram + MACE-MP-0 relaxation → DFT (QE) refinement for top candidates → validate against MP/OQMD.
- **"What's the band gap of X?"** → MACE-MP-0 (fast estimate) → PBE DFT (QE) → HSE refinement if needed → JARVIS comparison.
- **"What's the binding affinity of L to protein P?"** → RDKit featurization + docking (AutoDock Vina / Smina) → MM-GBSA (OpenMM) → cross-validate against PDBBind analogs.
- **"How do I synthesize X?"** → AiZynthFinder + ASKCOS + IBM RXN (cross-validate top-3) → RDKit reaction enumeration for side products → report with confidence flags.
- **"What are the products of A + B at T, P?"** → RDKit reaction SMARTS enumeration → RMG-Py mechanism generation → Cantera kinetics simulation → ASE-NEB for key barriers → Cantera yield prediction.
- **"Is this catalyst good for CO2 reduction?"** → OCP EquiformerV2 adsorption energies → Microkinetic model in Cantera → compare to OC20 leaderboard.
- **"Will this battery work?"** → PyBaMM cell simulation parameterized from MP electrode data + literature → cycle simulation → capacity fade prediction → compare to Battery Archive analogs.

### 15.3 Validation protocol

Every virtual lab prediction should be tagged with:
1. **Confidence**: low/medium/high based on whether the relevant MLIP/DFT calculation has known good performance on this chemistry.
2. **Validation source**: which experimental/computational dataset(s) the prediction was cross-checked against.
3. **Failure modes**: known limitations of the method (e.g., "DFT+U not used; transition metal oxidation states may be wrong").
4. **Recommended physical experiment**: which wet-lab experiment would best confirm the prediction.

This validation metadata is what distinguishes a "real" virtual lab from a black-box simulator.

### 15.4 Open-source licensing summary

The entire stack above is **open-source** with one exception (DWSIM is GPL-3, which is fine for stand-alone use but is viral for distribution; PyLabRobot is Apache-2, fine for any use). All the core MLIPs (MACE, CHGNet, M3GNet, SevenNet, NequIP, Allegro, MatterSim) are MIT-licensed. The DFT codes are mostly GPL/LGPL. The cheminformatics tools (RDKit, Indigo) are BSD/Apache.

**A commercial product can be built on this stack** without license issues, provided you don't redistribute GPL code in your binary.

---

## 16. Key Failure Modes to Engineer Around

| Failure mode | Affected layer | Mitigation |
|--------------|---------------|------------|
| DFT fails for strongly correlated transition metals (e.g., NiO, lanthanides) | Layer 2 | Use DFT+U, hybrid functionals (HSE06), or DMFT (ABINIT) |
| DFT fails for van der Waals bonded systems | Layer 2 | Apply D3/D4 dispersion corrections |
| Force fields fail for reactive chemistry | Layer 3 | Use ReaxFF or MLIPs (MACE, NequIP) trained on reactive DFT data |
| Universal MLIPs soften PES (underestimate elastic constants, vibrational frequencies) | Layer 3 | Fine-tune on system-specific DFT; cross-validate with QE phonons |
| MLIPs extrapolate poorly outside training distribution | Layer 3 | Compute uncertainty (ensemble disagreement); flag low-confidence predictions |
| Retrosynthesis top-1 accuracy ~50% | Layer 5 | Cross-validate 3 planners; route ranked "by consensus" only |
| Lab simulators do not predict chemical outcomes | Layer 6 | Pair with chemistry/physics engine; never report sim-only results as definitive |
| Process simulators require accurate thermodynamic models | Layer 6 | Use UNIFAC/PSRK for estimates; refine with experimental data |
| DFT databases disagree (MP vs OQMD vs AFLOW) by ~30 meV/atom | Validation | Report against each separately; use convex hull tolerance of 50–100 meV/atom |
| PDBBind has limited coverage of novel targets | Validation | Cross-validate against BindingDB / ChEMBL |

---

## 17. Conclusion — State of the Virtual Lab in 2026

The open-source chemistry & materials simulation stack is **mature enough to support a production-grade virtual lab**. The key enablers are:

1. **Universal MLIPs** (MACE-MP-0 et al.) — turn DFT into a "fast" layer, enabling 10³–10⁶ structure searches.
2. **The pymatgen + ASE + atomate2 + jobflow ecosystem** — provides a Pythonic, well-tested orchestration layer.
3. **OPTIMADE** — federates all the major materials databases under one API.
4. **Open Catalyst Project** — provides SOTA models for surface chemistry.
5. **PyBaMM, Cantera, RMG-Py** — domain-specific simulators for batteries, kinetics, mechanisms.
6. **AiZynthFinder + ASKCOS** — open retrosynthesis at near-commercial quality.

The **gaps** the virtual lab must honestly acknowledge:
- Lab simulators do not predict outcomes — only operations.
- Retrosynthesis is ~50% top-1 — chemist review is mandatory.
- DFT/MLIPs have known failure modes (strongly correlated metals, vdW, exotic chemistry) — uncertainty quantification is essential.
- Process simulation (DWSIM) is far behind Aspen — for serious scale-up, commercial tools are still needed.

The recommended pattern for the AI-native discovery engine is a **layered simulation stack with explicit confidence scoring, cross-validation against multiple ground-truth datasets, and clear flags for "physical experiment required" when virtual-lab confidence is low**.

---

## Appendix A: Source URLs (verified during this research)

- RDKit: https://www.rdkit.org/
- Open Babel: https://openbabel.org/
- Indigo (EPAM): https://github.com/epam/Indigo
- CDK: https://cdk.github.io/
- PySCF: https://github.com/pyscf/pyscf
- PSI4: https://psicode.org/
- ORCA: https://orcaforum.kofo.mpg.de/
- NWChem: https://nwchemgit.github.io/
- GPAW: https://wiki.fysik.dtu.dk/gpaw/
- CP2K: https://www.cp2k.org/
- FHI-aims: https://fhi-aims.org/
- Quantum ESPRESSO: https://www.quantum-espresso.org/
- ABINIT: https://www.abinit.org/
- abipy: https://abinit.github.io/abipy/
- VASP (commercial): https://www.vasp.at/
- GROMACS: https://www.gromacs.org/
- LAMMPS: https://www.lammps.org/
- OpenMM: https://openmm.org/
- NAMD: https://www.ks.uiuc.edu/Research/namd/
- AMBER: https://ambermd.org/
- MACE: https://github.com/ACEsuit/mace
- CHGNet: https://github.com/CederGroupHub/chgnet
- M3GNet / matgl: https://github.com/materialsproject/matgl
- SevenNet: https://github.com/MDIL-SNU/SevenNet
- NequIP: https://github.com/mir-group/nequip
- Allegro: https://github.com/mir-group/allegro
- MatterSim: https://github.com/microsoft/mattersim
- GNoME: https://github.com/google-deepmind/materials_discovery
- ASE: https://wiki.fysik.dtu.dk/ase/
- pymatgen: https://pymatgen.org/
- atomate2: https://materialsproject.github.io/atomate2/
- jobflow: https://materialsproject.github.io/jobflow/
- FireWorks: https://materialsproject.github.io/fireworks/
- Cantera: https://cantera.org/
- RMG-Py: https://reactionmechanismgenerator.github.io/
- MatMiner: https://hackingmaterials.github.io/matminer/
- XenonPy: https://github.com/yoshida-lab/XenonPy
- MAST-ML: https://uw-cmg.github.io/MAST-ML/
- ALIGNN: https://github.com/usnistgov/alignn
- PyXtal: https://github.com/qzhu2017/PyXtal
- CALYPSO: http://www.calypso.cn/
- USPEX: https://uspex-team.org/
- XtalOpt: https://xtalopt.github.io/
- AIRSS: https://www.mtg.msm.cam.ac.uk/Codes/AIRSS
- Open Catalyst Project: https://opencatalystproject.org/
- PyBaMM: https://pybamm.org/
- PourPy: https://github.com/ycexsx/PourPy
- AiZynthFinder: https://github.com/MolecularAI/aizynthfinder
- ASKCOS: https://github.com/askcosdevel/askcos
- IBM RXN: https://rxn.res.ibm.com/
- PyLabRobot: https://github.com/PyLabRobot/pylabrobot
- Aquarium: https://www.aquarium.bio/
- DWSIM: https://dwsim.org/
- Materials Project: https://nextgen.materialsproject.org/
- OQMD: https://oqmd.org/
- AFLOW: https://aflowlib.org/
- JARVIS: https://jarvis.nist.gov/
- NOMAD: https://nomad-lab.eu/
- Materials Cloud: https://www.materialscloud.org/
- ChEMBL: https://www.ebi.ac.uk/chembl/
- PDBBind: http://www.pdbbind-cn.org/
- BindingDB: https://www.bindingdb.org/
- Open Reaction Database: https://open-reaction-database.org/
- Matbench Discovery: https://matbench-discovery.materialsproject.org/
- OPTIMADE: https://www.optimade.org/

