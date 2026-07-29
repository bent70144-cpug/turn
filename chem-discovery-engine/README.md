# Chemistry Discovery Engine

Production-grade AI-native discovery engine for chemistry and materials science.

## Overview

This system implements a **verification-first** autonomous discovery platform based on comprehensive research documented in the companion markdown files (R-01 through R-15). It integrates:

- **Multi-agent orchestration** using LangGraph for coordinated research workflows
- **Safety guardrails** with hard-coded dual-use prevention (CWC, DEA, REACH compliance)
- **Scientific verification** through property-based testing, cross-validation, and uncertainty quantification
- **Simulation stack** supporting RDKit, MACE, CHGNet, PySCF, and more
- **Knowledge graph integration** with PubChem, ChEMBL, Materials Project, and Neo4j

## Key Design Principles

1. **Verification-First**: "The loop ran" ≠ "The loop was right" — all results must be verified through multiple independent methods
2. **Defense-in-Depth Security**: Multiple layers of safety screening; no single point of failure
3. **Dev/Prod Separation**: Strict isolation between development experimentation and production deployment
4. **No Silver Bullets**: Acknowledges limitations of current AI/ML methods; uses ensemble approaches

## Installation

```bash
# Clone and install
cd chem-discovery-engine
pip install -e ".[dev]"

# Install optional chemistry dependencies
pip install rdkit pymatgen ase matminer
pip install mace-torch chgnet alignn pyscf
```

## Quick Start

```python
from chem_discovery import DiscoveryOrchestrator, ResearchObjective

# Configure with safety-first defaults
orchestrator = DiscoveryOrchestrator(
    llm_config={"provider": "openai", "model": "gpt-4-turbo-preview"},
    safety_config={"strict_mode": True, "region": "global"},
    simulation_config={"default_method": "mace"},
    kg_config={"pubchem_enabled": True},
)

# Define research objective
objective = ResearchObjective(
    objective_id="obj-001",
    description="Discover novel organic photovoltaic materials",
    target_properties={"band_gap": {"min": 1.0, "max": 2.0, "unit": "eV"}},
    constraints={"exclude_elements": ["Pb", "Cd", "Hg"]},
)

# Run discovery workflow
result = orchestrator.run(objective)

# Review verified candidates
for candidate in result.candidates:
    if candidate.verification_status == "verified":
        print(f"Verified: {candidate.smiles} - {candidate.properties}")
```

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Discovery Orchestrator                    │
│                     (LangGraph Workflow)                     │
├─────────────────────────────────────────────────────────────┤
│  Planner → Literature → Design → Safety → Simulation → Valid │
└─────────────────────────────────────────────────────────────┘
         │              │            │           │
         ▼              ▼            ▼           ▼
   ┌──────────┐  ┌──────────┐ ┌──────────┐ ┌──────────┐
   │ Knowledge│  │  Safety  │ │Simulation│ │ Verify   │
   │  Graphs  │  │Guardrails│ │  Stack   │ │ Pipeline │
   │          │  │          │ │          │ │          │
   │ • PubChem│  │ • CWC    │ │ • RDKit  │ │ • Prop-  │
   │ • ChEMBL │  │ • DEA    │ │ • MACE   │ │   based  │
   │ • MP     │  │ • REACH  │ │ • CHGNet │ │ • Cross- │
   │ • Neo4j  │  │ • Prompt │ │ • PySCF  │ │   val    │
   └──────────┘  │   Inject │ └──────────┘ │ • UQ     │
                 └──────────┘              └──────────┘
```

## Safety & Security

The system enforces multiple regulatory frameworks automatically:

| Framework | Authority | Enforced |
|-----------|-----------|----------|
| Chemical Weapons Convention | OPCW | ✅ Always |
| Controlled Substances Act | US DEA | ✅ Always |
| EU AI Act | European Commission | ✅ In EU |
| REACH | ECHA | ✅ In EU |

**Hard-coded safety screens cannot be bypassed** — this is intentional per R-06 and R-09.

## Verification Methods

All candidates are validated through:

1. **Property-based testing**: Physical invariants (charge neutrality, energy bounds)
2. **Cross-validation**: Comparison against benchmark datasets (MoleculeNet, MatBench)
3. **Uncertainty quantification**: Ensemble variance, conformal prediction
4. **LLM-as-judge**: Calibrated qualitative assessment with bias mitigation

## Configuration

Edit `config/config.yaml` for customization:

```yaml
safety:
  strict_mode: true  # DO NOT disable in production
  region: "global"
  
simulation:
  default_method: "mace"  # or chgnet, alignn, pyscf_dft
  
verification:
  strict_mode: true
  methods:
    - property_based
    - cross_validation
    - uncertainty_quantification
```

## Running Examples

```bash
# Basic discovery workflow
python examples/basic_discovery.py

# Safety screening demo
python examples/safety_screening.py

# Batch processing with Ray
python examples/batch_discovery.py
```

## Testing

```bash
# Run unit tests
pytest tests/unit -v

# Run integration tests (requires API keys)
pytest tests/integration -v

# Mutation testing for robustness
mutmut run
```

## Production Deployment

See `docs/DEPLOYMENT.md` for:
- Docker containerization
- Kubernetes manifests
- Terraform infrastructure
- Monitoring setup (Prometheus, Grafana)
- CI/CD pipelines

## License

MIT License — see LICENSE file

## Citation

If you use this software in your research, please cite the accompanying research documentation.

## Disclaimer

This software is for **legitimate scientific research only**. The safety guardrails are designed to prevent misuse, but users are responsible for compliance with all applicable laws and regulations. Do not attempt to modify or bypass safety controls.
