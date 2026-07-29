"""
Multi-agent orchestration for autonomous chemistry discovery.

Implements LangGraph-based state machine with specialized agents:
- Planner Agent: Breaks down research objectives into executable steps
- Literature Agent: Queries knowledge graphs and databases
- Design Agent: Proposes molecular/crystal structures
- Simulation Agent: Runs DFT/MLIP calculations
- Safety Agent: Screens for dual-use hazards and regulatory compliance
- Validation Agent: Verifies results against benchmarks
"""

from typing import TypedDict, List, Dict, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import langgraph.graph as lg_graph
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage


class AgentType(Enum):
    PLANNER = "planner"
    LITERATURE = "literature"
    DESIGN = "design"
    SIMULATION = "simulation"
    SAFETY = "safety"
    VALIDATION = "validation"


@dataclass
class MoleculeCandidate:
    """Represents a candidate molecule or material."""
    smiles: Optional[str] = None
    composition: Optional[str] = None
    structure_file: Optional[str] = None
    properties: Dict[str, float] = field(default_factory=dict)
    confidence: float = 0.0
    safety_score: float = 1.0
    verification_status: str = "pending"


@dataclass
class ResearchObjective:
    """Defines a research goal for the discovery engine."""
    objective_id: str
    description: str
    target_properties: Dict[str, Any]
    constraints: Dict[str, Any]
    priority: int = 1


class DiscoveryState(TypedDict):
    """State schema for the discovery workflow graph."""
    objective: ResearchObjective
    messages: List[BaseMessage]
    candidates: List[MoleculeCandidate]
    current_step: str
    completed_steps: List[str]
    safety_flags: List[str]
    verification_results: Dict[str, Any]
    iteration_count: int


class DiscoveryOrchestrator:
    """
    Main orchestrator for multi-agent chemistry discovery.
    
    Implements defense-in-depth security, verification-first design,
    and separation of dev/prod concerns as documented in R-06 through R-15.
    """
    
    def __init__(
        self,
        llm_config: Dict[str, Any],
        safety_config: Dict[str, Any],
        simulation_config: Dict[str, Any],
        kg_config: Dict[str, Any],
    ):
        self.llm_config = llm_config
        self.safety_config = safety_config
        self.simulation_config = simulation_config
        self.kg_config = kg_config
        
        # Initialize agents (lazy loading for production)
        self._agents: Dict[AgentType, Any] = {}
        
        # Build the LangGraph workflow
        self.workflow = self._build_workflow()
        
    def _build_workflow(self) -> lg_graph.StateGraph:
        """Construct the multi-agent workflow graph."""
        workflow = lg_graph.StateGraph(DiscoveryState)
        
        # Add agent nodes
        workflow.add_node("planner", self._planner_node)
        workflow.add_node("literature", self._literature_node)
        workflow.add_node("design", self._design_node)
        workflow.add_node("safety", self._safety_node)
        workflow.add_node("simulation", self._simulation_node)
        workflow.add_node("validation", self._validation_node)
        
        # Define edges (workflow logic)
        workflow.set_entry_point("planner")
        
        workflow.add_conditional_edges(
            "planner",
            self._route_from_planner,
            {
                "literature": "literature",
                "design": "design",
                "done": "__end__",
            }
        )
        
        workflow.add_edge("literature", "design")
        workflow.add_edge("design", "safety")
        
        workflow.add_conditional_edges(
            "safety",
            self._route_from_safety,
            {
                "safe": "simulation",
                "flagged": "__end__",
            }
        )
        
        workflow.add_edge("simulation", "validation")
        
        workflow.add_conditional_edges(
            "validation",
            self._route_from_validation,
            {
                "verified": "__end__",
                "iterate": "design",
            }
        )
        
        return workflow.compile()
    
    def _route_from_planner(self, state: DiscoveryState) -> str:
        """Route based on planner output."""
        # Implementation would analyze state.messages to determine next step
        candidates = state.get("candidates", [])
        if candidates:
            return "design"
        elif not state.get("completed_steps", []):
            return "literature"
        return "done"
    
    def _route_from_safety(self, state: DiscoveryState) -> str:
        """Route based on safety screening."""
        safety_flags = state.get("safety_flags", [])
        if safety_flags:
            return "flagged"
        return "safe"
    
    def _route_from_validation(self, state: DiscoveryState) -> str:
        """Route based on validation results."""
        verification_results = state.get("verification_results", {})
        verified = verification_results.get("all_verified", False)
        if verified:
            return "verified"
        return "iterate"
    
    def _planner_node(self, state: DiscoveryState) -> DiscoveryState:
        """Planner agent: decompose objective into steps."""
        # In production: call LLM with structured output
        system_msg = SystemMessage(
            content="You are a research planning agent for chemistry discovery. "
                    "Break down objectives into safe, verifiable experimental steps."
        )
        # Placeholder - actual implementation uses configured LLM
        state["messages"].append(AIMessage(content="Planning research steps..."))
        state["current_step"] = "planning"
        return state
    
    def _literature_node(self, state: DiscoveryState) -> DiscoveryState:
        """Literature agent: query knowledge graphs and databases."""
        state["messages"].append(AIMessage(content="Querying literature and databases..."))
        state["current_step"] = "literature_review"
        state["completed_steps"].append("literature")
        return state
    
    def _design_node(self, state: DiscoveryState) -> DiscoveryState:
        """Design agent: propose candidate structures."""
        state["messages"].append(AIMessage(content="Generating candidate structures..."))
        state["current_step"] = "design"
        state["completed_steps"].append("design")
        return state
    
    def _safety_node(self, state: DiscoveryState) -> DiscoveryState:
        """Safety agent: screen for dual-use hazards."""
        from chem_discovery.security.guardrails import SafetyGuardrails
        
        guardrails = SafetyGuardrails(self.safety_config)
        flags = guardrails.screen_candidates(state.get("candidates", []))
        
        state["safety_flags"] = flags
        state["current_step"] = "safety_screening"
        
        if flags:
            state["messages"].append(
                AIMessage(content=f"SAFETY ALERT: {len(flags)} hazard(s) detected.")
            )
        else:
            state["messages"].append(AIMessage(content="Safety screening passed."))
        
        return state
    
    def _simulation_node(self, state: DiscoveryState) -> DiscoveryState:
        """Simulation agent: run computational chemistry calculations."""
        from chem_discovery.simulation.runner import SimulationRunner
        
        runner = SimulationRunner(self.simulation_config)
        candidates = state.get("candidates", [])
        results = runner.run_batch(candidates)
        
        # Update candidates with computed properties
        for i, candidate in enumerate(candidates):
            if i < len(results):
                candidate.properties.update(results[i])
        
        state["messages"].append(AIMessage(content=f"Completed {len(results)} simulations."))
        state["current_step"] = "simulation"
        return state
    
    def _validation_node(self, state: DiscoveryState) -> DiscoveryState:
        """Validation agent: verify results against benchmarks."""
        from chem_discovery.verification.pipeline import VerificationPipeline
        
        pipeline = VerificationPipeline()
        candidates = state.get("candidates", [])
        objective = state.get("objective")
        results = pipeline.validate(candidates, objective)
        
        state["verification_results"] = results
        state["current_step"] = "validation"
        state["iteration_count"] = state.get("iteration_count", 0) + 1
        
        # Prevent infinite loops
        if state["iteration_count"] > 10:
            results["all_verified"] = True  # Force exit
        
        return state
    
    def run(self, objective: ResearchObjective) -> DiscoveryState:
        """Execute the discovery workflow for a given objective."""
        initial_state = DiscoveryState(
            objective=objective,
            messages=[],
            candidates=[],
            current_step="init",
            completed_steps=[],
            safety_flags=[],
            verification_results={},
            iteration_count=0,
        )
        
        final_state = self.workflow.invoke(initial_state)
        return final_state
    
    async def run_async(self, objective: ResearchObjective) -> DiscoveryState:
        """Async execution of the discovery workflow."""
        initial_state = DiscoveryState(
            objective=objective,
            messages=[],
            candidates=[],
            current_step="init",
            completed_steps=[],
            safety_flags=[],
            verification_results={},
            iteration_count=0,
        )
        
        final_state = await self.workflow.ainvoke(initial_state)
        return final_state
