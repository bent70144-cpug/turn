#!/usr/bin/env python3
"""
Example usage of the Chemistry Discovery Engine.

Demonstrates:
- Setting up the orchestrator with proper safety guardrails
- Running a discovery workflow for a materials objective
- Reviewing verification results
"""

import sys
sys.path.insert(0, '/workspace/chem-discovery-engine/src')

from chem_discovery.agents import (
    DiscoveryOrchestrator,
    ResearchObjective,
    MoleculeCandidate,
)
from chem_discovery.security import SafetyGuardrails
from chem_discovery.verification import VerificationPipeline


def main():
    """Run example discovery workflow."""
    
    # Configuration (in production: load from config.yaml)
    llm_config = {
        "provider": "openai",
        "model": "gpt-4-turbo-preview",
        "temperature": 0.1,
    }
    
    safety_config = {
        "strict_mode": True,
        "region": "global",
        "blocked_compounds": ["sarin", "vx", "mustard gas"],
    }
    
    simulation_config = {
        "default_method": "mace",
        "max_workers": 4,
        "timeout": 3600,
    }
    
    kg_config = {
        "pubchem_enabled": True,
        "chembl_enabled": True,
    }
    
    # Initialize orchestrator
    print("Initializing Chemistry Discovery Engine...")
    orchestrator = DiscoveryOrchestrator(
        llm_config=llm_config,
        safety_config=safety_config,
        simulation_config=simulation_config,
        kg_config=kg_config,
    )
    
    # Define research objective
    objective = ResearchObjective(
        objective_id="demo-001",
        description="Discover novel organic photovoltaic materials with high efficiency",
        target_properties={
            "band_gap": {"min": 1.0, "max": 2.0, "unit": "eV"},
            "power_conversion_efficiency": {"min": 15.0, "unit": "%"},
            "stability": {"min": 1000, "unit": "hours"},
        },
        constraints={
            "exclude_elements": ["Pb", "Cd", "Hg"],  # Toxic elements
            "synthetic_accessibility": {"max": 5},  # SA score 1-10
            "cost_per_gram": {"max": 100},  # USD
        },
        priority=1,
    )
    
    print(f"\nRunning discovery for objective: {objective.description}")
    print("=" * 60)
    
    # Run synchronous workflow
    try:
        result = orchestrator.run(objective)
        
        print("\nWorkflow completed!")
        print(f"Final step: {result['current_step']}")
        print(f"Iterations: {result['iteration_count']}")
        print(f"Safety flags: {len(result['safety_flags'])}")
        print(f"Candidates generated: {len(result['candidates'])}")
        
        if result.get('verification_results'):
            summary = result['verification_results'].get('summary', {})
            print(f"Verified candidates: {summary.get('verified_count', 0)}/{summary.get('total_candidates', 0)}")
            print(f"Average confidence: {summary.get('average_confidence', 0):.2%}")
        
        # Print any safety alerts
        if result['safety_flags']:
            print("\n⚠️  SAFETY ALERTS:")
            for flag in result['safety_flags']:
                print(f"  - {flag.category.value}: {flag.description}")
                print(f"    Action: {flag.recommended_action}")
        
        # Print candidate summary
        if result['candidates']:
            print("\n📊 CANDIDATE SUMMARY:")
            for i, candidate in enumerate(result['candidates'][:5]):  # Show first 5
                print(f"  {i+1}. {candidate.smiles or candidate.composition}")
                print(f"     Properties: {candidate.properties}")
                print(f"     Safety score: {candidate.safety_score}")
                print(f"     Verification: {candidate.verification_status}")
        
    except Exception as e:
        print(f"\n❌ Error during workflow: {e}")
        raise
    
    print("\n" + "=" * 60)
    print("Demo complete. Check logs for detailed output.")


if __name__ == "__main__":
    main()
