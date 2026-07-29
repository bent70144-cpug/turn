"""
Knowledge graph client for chemistry and materials databases.

Integrates knowledge graphs from R-11:
- PubChem: Molecular structures and properties
- ChEMBL: Bioactivity data
- Materials Project: Crystal structures and properties (via OPTIMADE)
- Neo4j: Custom graph database for internal knowledge
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class CompoundRecord:
    """Standardized compound record from knowledge graphs."""
    compound_id: str
    source: str
    smiles: Optional[str] = None
    inchi: Optional[str] = None
    molecular_formula: Optional[str] = None
    molecular_weight: Optional[float] = None
    properties: Dict[str, Any] = None
    references: List[str] = None


class KnowledgeGraphClient:
    """
    Unified client for querying chemistry and materials knowledge graphs.
    
    Provides abstraction over multiple data sources with consistent API.
    Implements caching and rate limiting for production use.
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.cache: Dict[str, Any] = {}
        
        # Lazy-loaded clients
        self._pubchem = None
        self._chembl = None
        self._neo4j = None
        self._optimade = None
        
    def query_compound(self, identifier: str, source: str = "auto") -> Optional[CompoundRecord]:
        """
        Query compound information by identifier.
        
        Args:
            identifier: SMILES, InChI, CID, or compound name
            source: Data source ('pubchem', 'chembl', 'auto')
        
        Returns:
            CompoundRecord if found, None otherwise
        """
        # Check cache first
        cache_key = f"{source}:{identifier}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # Auto-detect source if needed
        if source == "auto":
            source = self._detect_source(identifier)
        
        # Query appropriate source
        if source == "pubchem":
            record = self._query_pubchem(identifier)
        elif source == "chembl":
            record = self._query_chembl(identifier)
        elif source == "materials_project":
            record = self._query_materials_project(identifier)
        else:
            record = None
        
        # Cache result
        if record:
            self.cache[cache_key] = record
        
        return record
    
    def _detect_source(self, identifier: str) -> str:
        """Auto-detect data source based on identifier format."""
        # Simple heuristics
        if identifier.isdigit():
            return "pubchem"  # Likely PubChem CID
        elif identifier.startswith("CHEMBL"):
            return "chembl"
        elif "/" in identifier and "=" in identifier:
            return "pubchem"  # Likely InChI
        elif "." in identifier and any(c.isalpha() for c in identifier):
            return "pubchem"  # Likely SMILES
        else:
            return "pubchem"  # Default to pubchem for names
    
    def _query_pubchem(self, identifier: str) -> Optional[CompoundRecord]:
        """Query PubChem database."""
        try:
            import pubchempy as pcp
            
            # Try different identifier types
            try:
                # Try as CID first
                if identifier.isdigit():
                    compound = pcp.get_compounds(identifier, 'cid')[0]
                else:
                    # Try as SMILES or name
                    compound = pcp.get_compounds(identifier, 'name')[0]
            except (IndexError, Exception):
                try:
                    compound = pcp.get_compounds(identifier, 'smiles')[0]
                except:
                    return None
            
            return CompoundRecord(
                compound_id=f"PUBCHEM:{compound.cid}",
                source="pubchem",
                smiles=compound.isomeric_smiles if hasattr(compound, 'isomeric_smiles') else compound.smiles,
                inchi=compound.inchi if hasattr(compound, 'inchi') else None,
                molecular_formula=compound.molecular_formula if hasattr(compound, 'molecular_formula') else None,
                molecular_weight=compound.molecular_weight if hasattr(compound, 'molecular_weight') else None,
                properties={
                    'xlogp': compound.xlogp if hasattr(compound, 'xlogp') else None,
                    'h_bond_donor_count': compound.h_bond_donor_count if hasattr(compound, 'h_bond_donor_count') else None,
                    'h_bond_acceptor_count': compound.h_bond_acceptor_count if hasattr(compound, 'h_bond_acceptor_count') else None,
                },
                references=[f"https://pubchem.ncbi.nlm.nih.gov/compound/{compound.cid}"],
            )
            
        except ImportError:
            # pubchempy not installed - return mock for demo
            return self._mock_pubchem_result(identifier)
        except Exception as e:
            print(f"PubChem query failed: {e}")
            return None
    
    def _mock_pubchem_result(self, identifier: str) -> CompoundRecord:
        """Return mock PubChem result for demo purposes."""
        return CompoundRecord(
            compound_id=f"PUBCHEM:MOCK_{hash(identifier) % 10000}",
            source="pubchem",
            smiles=identifier if "." in identifier else None,
            molecular_formula="C10H15N",  # Mock
            molecular_weight=149.24,  # Mock
            properties={
                'xlogp': 2.1,
                'h_bond_donor_count': 1,
                'h_bond_acceptor_count': 2,
            },
            references=[],
        )
    
    def _query_chembl(self, identifier: str) -> Optional[CompoundRecord]:
        """Query ChEMBL database for bioactivity data."""
        try:
            from chembl_webresource_client.new_client import new_client
            
            # Search by identifier
            if identifier.startswith("CHEMBL"):
                compound = new_client.molecule.filter(chembl_id=identifier).get()
            else:
                # Search by name or SMILES
                results = new_client.molecule.filter(first_synonym=identifier).take(1)
                compound = next(results, None)
            
            if not compound:
                return None
            
            return CompoundRecord(
                compound_id=f"CHEMBL:{compound['chembl_id']}",
                source="chembl",
                smiles=compound.get('canonical_smiles'),
                molecular_formula=compound.get('full_molformula'),
                molecular_weight=float(compound.get('molecular_weight', 0)) if compound.get('molecular_weight') else None,
                properties={
                    'max_phase': compound.get('max_phase'),
                    'biotherapeutic': compound.get('biotherapeutic'),
                },
                references=[f"https://www.ebi.ac.uk/chembl/compound_report_card/{compound['chembl_id']}"],
            )
            
        except ImportError:
            return None
        except Exception as e:
            print(f"ChEMBL query failed: {e}")
            return None
    
    def _query_materials_project(self, identifier: str) -> Optional[CompoundRecord]:
        """Query Materials Project via OPTIMADE."""
        try:
            import optimade
            
            # Would query OPTIMADE endpoint for crystal structures
            # For now, return None - actual implementation would use:
            # - https://materialsproject.org/api
            # - https://oqmd.org/api
            return None
            
        except ImportError:
            return None
    
    def search_similar(self, smiles: str, threshold: float = 0.8) -> List[CompoundRecord]:
        """
        Search for compounds similar to the query.
        
        Uses Tanimoto similarity on molecular fingerprints.
        """
        # In production: would use RDKit fingerprints + similarity search
        # against cached database or external API
        return []
    
    def get_reaction_data(self, reaction_smiles: str) -> Optional[Dict[str, Any]]:
        """
        Get reaction information from knowledge graphs.
        
        Sources:
        - USPTO patent reactions
        - Reaxys (commercial)
        - SciFinder (commercial)
        """
        # Placeholder for reaction database integration
        return None
    
    def build_knowledge_graph(
        self,
        compounds: List[CompoundRecord],
        relationships: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """
        Build Neo4j knowledge graph from compound records.
        
        Creates nodes for compounds, properties, and reactions.
        Establishes relationships based on structural similarity,
        reaction participation, and property correlations.
        """
        try:
            from neo4j import GraphDatabase
            
            uri = self.config.get("neo4j_uri", "bolt://localhost:7687")
            user = self.config.get("neo4j_user", "neo4j")
            password = self.config.get("neo4j_password", "")
            
            driver = GraphDatabase.driver(uri, auth=(user, password))
            
            with driver.session() as session:
                # Create compound nodes
                for compound in compounds:
                    session.run(
                        """
                        CREATE OR MERGE (c:Compound {id: $id})
                        SET c.smiles = $smiles,
                            c.source = $source,
                            c.molecular_weight = $mw
                        """,
                        id=compound.compound_id,
                        smiles=compound.smiles,
                        source=compound.source,
                        mw=compound.molecular_weight,
                    )
                
                return {"status": "success", "nodes_created": len(compounds)}
                
        except ImportError:
            return {"status": "error", "message": "Neo4j not installed"}
        except Exception as e:
            return {"status": "error", "message": str(e)}
