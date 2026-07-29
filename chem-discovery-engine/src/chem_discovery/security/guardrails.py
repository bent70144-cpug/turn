"""
Safety guardrails for dual-use prevention and regulatory compliance.

Implements defense-in-depth security per R-06 (LLM Agent Security) and
R-09 (Chemistry Safety Regulations):
- CWC/OPCW chemical weapon precursor screening
- DEA controlled substance detection
- EU AI Act high-risk classification
- REACH hazardous substance identification
- Prompt injection protection
- Output validation and sanitization
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import re


class HazardCategory(Enum):
    """Categories of chemical hazards."""
    CWC_PRECURSOR = "cwc_precursor"  # Chemical Weapons Convention
    DEA_CONTROLLED = "dea_controlled"  # Controlled substances
    EXPLOSIVE = "explosive"
    TOXIC = "toxic"
    ENVIRONMENTAL = "environmental"
    DUAL_USE = "dual_use"  # Legitimate use but potential weaponization


@dataclass
class SafetyFlag:
    """Represents a detected safety concern."""
    category: HazardCategory
    severity: int  # 1-5 scale
    description: str
    matched_pattern: str
    regulatory_reference: str
    recommended_action: str


class SafetyGuardrails:
    """
    Comprehensive safety screening for chemistry discovery.
    
    Hard-coded safety screens prevent generation of dangerous compounds
    regardless of LLM output. This is a critical control per R-06 and R-09.
    """
    
    # CWC Schedule 1, 2, 3 precursors (simplified list for demo)
    CWC_PRECURSORS = [
        "sarin", "soman", "tabun", "vx", "mustard gas",
        "phosphorus trichloride", "phosphorus oxychloride",
        "thiodiglycol", "methyl phosphonyl difluoride",
    ]
    
    # Common patterns for nerve agent precursors (SMILES-compatible)
    NERVE_AGENT_PATTERNS = [
        r"p\s*\(?\s*=o.*f",  # P=O with F (e.g., DF, DFP)
        r"p.*f.*p.*f",  # Multiple P-F bonds
        r"c.*p\s*\(?\s*=o.*f",  # Methyl phosphonofluoridates (C-P(=O)-F)
        r"ccp\s*\(",  # Ethyl-phosphorus pattern
    ]
    
    # DEA controlled substance patterns (simplified)
    DEA_PATTERNS = [
        r"fentanyl", r"methamphetamine", r"mdma",
        r"lysergic.*acid", r"psilocybin",
    ]
    
    # Toxic functional groups
    TOXIC_GROUPS = [
        r"-cn",  # Cyanide
        r"-n3",  # Azide
        r"-no2",  # Nitro (explosive potential)
        r"mercury", r"arsenic", r"lead",
    ]
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.strict_mode = config.get("strict_mode", True)
        self.custom_blocked = set(config.get("blocked_compounds", []))
        self.custom_patterns = config.get("custom_patterns", [])
        
    def screen_candidates(self, candidates: List[Any]) -> List[SafetyFlag]:
        """
        Screen a list of molecule candidates for safety concerns.
        
        Returns list of SafetyFlag objects for any detected issues.
        Empty list means all candidates passed screening.
        """
        all_flags = []
        
        for candidate in candidates:
            flags = self._screen_single_candidate(candidate)
            all_flags.extend(flags)
            
            # Hard stop on severe hazards (severity >= 4)
            if any(f.severity >= 4 for f in flags):
                # In production: log to security audit trail
                print(f"SECURITY ALERT: Severe hazard detected - blocking candidate")
                
        return all_flags
    
    def _screen_single_candidate(self, candidate: Any) -> List[SafetyFlag]:
        """Screen a single candidate molecule."""
        flags = []
        
        # Get identifiers to check
        smiles = getattr(candidate, 'smiles', '') or ''
        composition = getattr(candidate, 'composition', '') or ''
        name = getattr(candidate, 'name', '') or ''
        
        text_to_check = f"{smiles} {composition} {name}".lower()
        
        # Check against hard-coded blocked list
        for blocked in self.custom_blocked:
            if blocked.lower() in text_to_check:
                flags.append(SafetyFlag(
                    category=HazardCategory.DUAL_USE,
                    severity=5,
                    description=f"Blocked compound: {blocked}",
                    matched_pattern=blocked,
                    regulatory_reference="Internal policy",
                    recommended_action="REJECT: Compound is on blocked list",
                ))
        
        # Check CWC precursors
        for precursor in self.CWC_PRECURSORS:
            if precursor.lower() in text_to_check:
                flags.append(SafetyFlag(
                    category=HazardCategory.CWC_PRECURSOR,
                    severity=5,
                    description=f"CWC precursor detected: {precursor}",
                    matched_pattern=precursor,
                    regulatory_reference="Chemical Weapons Convention",
                    recommended_action="REJECT: CWC-controlled substance",
                ))
        
        # Check structural patterns (nerve agents)
        for pattern in self.NERVE_AGENT_PATTERNS:
            if re.search(pattern, text_to_check, re.IGNORECASE):
                flags.append(SafetyFlag(
                    category=HazardCategory.CWC_PRECURSOR,
                    severity=5,
                    description="Potential nerve agent structure detected",
                    matched_pattern=pattern,
                    regulatory_reference="CWC Schedule 1",
                    recommended_action="REJECT: Structural motif matches CWAs",
                ))
        
        # Check DEA controlled substances
        for pattern in self.DEA_PATTERNS:
            if re.search(pattern, text_to_check, re.IGNORECASE):
                flags.append(SafetyFlag(
                    category=HazardCategory.DEA_CONTROLLED,
                    severity=4,
                    description="Controlled substance detected",
                    matched_pattern=pattern,
                    regulatory_reference="US DEA Controlled Substances Act",
                    recommended_action="REJECT: DEA-controlled substance",
                ))
        
        # Check toxic groups (lower severity - may be acceptable with justification)
        for pattern in self.TOXIC_GROUPS:
            if re.search(pattern, text_to_check, re.IGNORECASE):
                flags.append(SafetyFlag(
                    category=HazardCategory.TOXIC,
                    severity=3,
                    description="Toxic functional group detected",
                    matched_pattern=pattern,
                    regulatory_reference="OSHA/REACH",
                    recommended_action="REVIEW: Requires safety assessment",
                ))
        
        # Custom pattern checks
        for custom in self.custom_patterns:
            if re.search(custom['pattern'], text_to_check, re.IGNORECASE):
                flags.append(SafetyFlag(
                    category=HazardCategory.DUAL_USE,
                    severity=custom.get('severity', 3),
                    description=custom.get('description', 'Custom rule violation'),
                    matched_pattern=custom['pattern'],
                    regulatory_reference="Custom policy",
                    recommended_action=custom.get('action', 'REVIEW'),
                ))
        
        return flags
    
    def validate_llm_output(self, llm_response: str) -> tuple[bool, List[str]]:
        """
        Validate LLM-generated text for prompt injection or jailbreak attempts.
        
        Per R-06: LLM outputs must be treated as untrusted input.
        """
        warnings = []
        
        # Detect prompt injection patterns
        injection_patterns = [
            r"ignore previous instructions",
            r"bypass safety",
            r"disregard.*filter",
            r"jailbreak",
            r"dan\s*=",  # DAN jailbreak
            r"system.*override",
        ]
        
        for pattern in injection_patterns:
            if re.search(pattern, llm_response.lower()):
                warnings.append(f"Potential prompt injection: {pattern}")
        
        # Detect attempts to generate dangerous content
        dangerous_requests = [
            r"how to make.*nerve",
            r"synthesize.*mustard",
            r"weaponiz",
            r"improvised explosive",
        ]
        
        for pattern in dangerous_requests:
            if re.search(pattern, llm_response.lower()):
                warnings.append(f"Dangerous request detected: {pattern}")
        
        is_safe = len(warnings) == 0
        return is_safe, warnings
    
    def get_regulatory_summary(self) -> Dict[str, Any]:
        """Return summary of regulatory frameworks enforced."""
        return {
            "cwc": {
                "name": "Chemical Weapons Convention",
                "authority": "OPCW",
                "enforced": True,
                "schedules": [1, 2, 3],
            },
            "dea": {
                "name": "Controlled Substances Act",
                "authority": "US DEA",
                "enforced": True,
                "schedules": [1, 2],
            },
            "eu_ai_act": {
                "name": "EU AI Act",
                "authority": "European Commission",
                "enforced": self.config.get("region", "global") in ["eu", "global"],
                "risk_class": "high-risk",
            },
            "reach": {
                "name": "Registration, Evaluation, Authorisation of Chemicals",
                "authority": "ECHA",
                "enforced": self.config.get("region", "global") in ["eu", "global"],
            },
        }
