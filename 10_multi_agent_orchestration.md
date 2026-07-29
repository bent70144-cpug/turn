# R-10 — Multi-Agent Orchestration Patterns & Frameworks

**Task ID**: R-10
**Project**: Production-grade AI-native discovery engine for Chemistry & Materials Science
**Date**: 2026-07-20
**Scope**: Deep web research on multi-agent orchestration patterns, frameworks, scientific agent systems, state management, reasoning patterns, conflict resolution, failure modes, cost control, observability, production case studies, and the cleanest router + specialists + verifier + critic topology for chemistry/materials discovery.

This report synthesizes ~22 web searches covering AutoGen, LangGraph, CrewAI, MetaGPT, ChatDev/AgentVerse/Camel-AI, Anthropic's multi-agent research system, OpenAI Swarm/Agents SDK, Google A2A/ADK, Coscientist, ChemCrow, ProtAgents, MARS, MatAgent, plus pattern and operational concerns. Sources cited inline as URLs. Each section ends with an *assessment* line summarising what it does well, what it fails at, scale limits, integration difficulty, and production readiness, scored against the requirements of the discovery engine.

---

## 1. Microsoft AutoGen — architecture, conversational programming, GroupChat, v0.4+ async/event-driven redesign

**Origin & lineage.** AutoGen was originally released by Microsoft Research (Wang et al., 2023) as a "multi-agent conversation framework" where the central abstraction is a *ConversableAgent* that exchanges messages with other agents, with tools, termination conditions, and human-in-the-loop hooks. The original 0.2 line introduced two widely copied primitives: the **two-agent chat** (e.g., UserProxy ↔ AssistantAgent) and the **GroupChat** with a `GroupChatManager` that uses an LLM to select the next speaker from a participant list. *Conversational programming* — the idea that you express the workflow as a sequence of `initiate_chat` calls rather than a static DAG — was AutoGen's signature contribution and is still the easiest mental model for brainstorming/research/debate topologies.

**v0.4 redesign (Jan 2025).** Microsoft Research published "AutoGen v0.4: Reimagining the foundation of agentic AI for scale, extensibility, and robustness" (https://www.microsoft.com/en-us/research/blog/autogen-v0-4-reimagining-the-foundation-of-agentic-ai-for-scale-extensibility-and-robustness; https://devblogs.microsoft.com/autogen/autogen-reimagined-launching-autogen-0-4). It is a *complete rewrite* around three layers:

1. **`autogen-core`** — an asynchronous, event-driven **actor-model runtime** for agent creation, message routing, lifecycle management. Agents are actors with mailboxes; messages flow through a single-threaded event loop per team (with optional multi-process fan-out). This decouples message exchange from agent logic and makes the system observable, restartable, and distributable. (https://medium.com/towardsdev/autogen-framework-multi-agent-orchestration-and-complex-task-management-ccf876079bbb; https://atalupadhyay.wordpress.com/2025/03/04/autogen-v0-4-a-complete-guide-to-the-next-generation-of-agentic-ai)
2. **`autogen-agentchat`** — the high-level task API (AssistantAgent, UserProxyAgent, GroupChat, teams) that most users actually touch; backward-incompatible with 0.2 but cleaner.
3. **Tool/function registration** — first-class, type-validated, with built-in serialization.

The redesign explicitly targets observability (OpenTelemetry-style tracing), scalability (cross-process, cross-language), and robustness (clear cancellation, timeouts, retries). GroupChat survives but is now layered on the actor runtime; the speaker-selection function is pluggable (`auto`, `manual`, `random`, `round_robin`, custom callable). (https://microsoft.github.io/autogen/stable//user-guide/core-user-guide/design-patterns/group-chat.html; https://docs.ag2.ai/latest/docs/user-guide/advanced-concepts/groupchat/groupchat)

**Critical status update — AutoGen → Microsoft Agent Framework.** In October 2025 Microsoft put AutoGen (and Semantic Kernel) into *maintenance mode* (bug fixes and security patches only, no new features) and announced the **Microsoft Agent Framework** as the official successor, which absorbs both AutoGen and Semantic Kernel lineages (https://github.com/microsoft/autogen; https://alexbevi.com/blog/2026/06/18/two-lineages-one-framework-how-autogen-and-semantic-kernel-became-the-microsoft-agent-framework; https://learn.microsoft.com/en-us/agent-framework/migration-guide/from-autogen; https://devblogs.microsoft.com/agent-framework/migrate-your-semantic-kernel-and-autogen-projects-to-microsoft-agent-framework-release-candidate). Meanwhile **AG2** (https://docs.ag2.ai) is a community fork that continues the AutoGen 0.4 line and added AG-UI integration (May 2025). Practically: do *not* greenfield on `microsoft/autogen` in late 2026 — either target the Microsoft Agent Framework (RC, enterprise-track) or AG2 (community-track, faster-moving).

**Assessment.** *Does well:* conversational/GroupChat metaphor, async actor runtime in v0.4, mature function-calling, decent observability. *Fails at:* migration churn (0.2 → 0.4 → MAF is two breaking waves in 24 months), speaker-selection in GroupChat was historically the #1 source of "wrong agent answered" bugs, and the maintenance-mode announcement makes long-term investment risky. *Scale limits:* v0.4 actor runtime scales horizontally; GroupChat with >10 agents gets noisy. *Integration difficulty:* medium (Python-only; .NET partial). *Production readiness:* 6/10 — historically production-ready but currently in transition; choose AG2 or MAF explicitly.

---

## 2. LangGraph (LangChain) — state graph model, conditional edges, persistence, human-in-the-loop

**Architecture.** LangGraph (https://www.langchain.com/blog/langgraph; https://docs.langchain.com/oss/python/langgraph/overview) replaces LangChain's implicit agent loop with an *explicit state machine*: nodes are functions (or callables), edges are routing decisions, and state is a typed `State` object passed between nodes. The fundamental primitives are: **Nodes** (do work, mutate state), **Edges** (deterministic next-node), **Conditional Edges** (a function — often an LLM call — that returns the name of the next node), **Reducers** (how state fields merge when multiple nodes write to them), **Checkpointers** (persistence layer — in-memory, SQLite, Postgres, Redis), and **Interrupts** (pause execution, persist state, wait for external resume).

**Conditional edges** are the killer feature: they let you express "if the verifier flags an issue, route back to the planner; otherwise route to the executor" as a first-class edge rather than an ad-hoc `if/else` buried inside an agent prompt. This is what makes LangGraph the dominant choice for *verifiable, auditable* workflows.

**Persistence & HITL.** LangGraph's `interrupt()` mechanism (https://docs.langchain.com/oss/python/langgraph/interrupts) saves the full state via the checkpointer and yields control back to the host process — which can wait seconds, hours, or days before calling `Command(resume=...)`. This is the cleanest HITL story of any framework: human reviews, edits state, resumes; full replay is possible because state is checkpointed at every node. Combined with `time_travel` (rewind to any prior checkpoint and branch) you get the "audit + replay" semantics required for scientific V&V. (https://pub.towardsai.net/langgraph-human-in-the-loop-pausing-reviewing-and-rewinding-your-agent-4028bd05b049)

**Subgraphs** let you compose hierarchically: a node can be an entire subgraph with its own state schema. This is how you build "router → specialist subgraph → critic subgraph" cleanly. (https://shafiqulai.github.io/blogs/blog_13.html)

**Streaming.** First-class streaming of tokens, state updates, and custom events — important for UX latency on long materials-synthesis planning.

**Assessment.** *Does well:* explicit state graph is the most auditable model; conditional edges + interrupts make HITL trivial; checkpointing enables replay and time-travel; subgraphs allow clean composition; largest ecosystem of integrations. *Fails at:* steeper learning curve than CrewAI ("when agents need state machines" — https://abstractalgorithms.dev/from-langchain-to-langchain-when-agents-need-state-machines); the typed-state discipline can feel heavy for simple pipelines; LangChain-the-company churn has historically caused some user fatigue. *Scale limits:* state grows linearly with checkpoint count — long-running agents need a checkpointer with TTL/compaction. *Integration difficulty:* medium-high (Python & JS). *Production readiness:* 9/10 — the most production-deployed agent runtime in 2025–2026 per LangChain's own customer base; used at Uber, Replit, AppFolio, Elastic, Klarna, etc.

---

## 3. CrewAI — role-based agents, sequential vs. hierarchical crews, recent additions

**Architecture.** CrewAI (https://docs.crewai.com/v1.15.2/en/learn/hierarchical-process) models a *crew* as a set of **Agents** (role, goal, backstory, tools, LLM), a set of **Tasks** (description, expected_output, assigned_agent, context_tasks), and a **Process** that decides execution order. Three process types exist (https://callsphere.ai/blog/crewai-process-types-sequential-hierarchical-consensual-workflows):

1. **Sequential** (default) — tasks execute in declared order; output of task *i* becomes context for task *i+1*. Simple assembly-line; predictable; easy to debug.
2. **Hierarchical** — a manager agent is auto-created; it reads all tasks and agents, decides delegation, and produces the final output. Workers can delegate back to the manager. Useful when task→agent mapping is ambiguous.
3. **Consensual** (newer, still maturing) — agents vote/debate to converge on an answer; rarely used in production.

**Recent additions (2025–2026).** CrewAI added: **Flows** (a deterministic event-driven layer *above* crews for orchestration across multiple crews — similar to a state machine, sits somewhere between LangGraph and CrewAI's process model); **CrewAI Enterprise / CrewAI+** managed runtime with deployment, telemetry, role-based access; **Knowledge** sources (per-agent or crew-level RAG); **Memory** (short-term within crew run, long-term across runs via mem0-style integrations); **Structured Outputs** via Pydantic on tasks; **Planning** mode (an LLM plans the task sequence before execution); **Human input** flag on tasks (pauses for confirmation); **Teleprompter / train** capability (auto-tune agent prompts from a training set). (https://medium.com/@takafumi.endo/crewai-scaling-human-centric-ai-agents-in-production-a023e0be7af9; https://docs.crewai.com/v1.14.7/en/concepts/tasks)

**Assessment.** *Does well:* fastest time-to-first-agent for role-based crews; the `role/goal/backstory` mental model is intuitive for non-engineers (domain scientists); Flows + hierarchical gives a credible path to complex orchestration; structured outputs are clean; the managed enterprise tier is genuinely production-grade. *Fails at:* hierarchical process can be opaque ("why did the manager pick that agent?"); consensual is half-baked; state between tasks is implicit (task output string only) — heavier state needs custom code or jumping to Flows; less fine-grained control than LangGraph. *Scale limits:* crews of 3–10 agents work well; hierarchical managers degrade past ~7 direct reports (same managerial limits as human orgs). *Integration difficulty:* low (Python). *Production readiness:* 8/10 — used in production at many startups; the Enterprise tier removes the operations burden.

---

## 4. MetaGPT — SOP-driven multi-agent, software-engineering metaphor

**Architecture.** MetaGPT (Hong et al., ICLR 2024; https://arxiv.org/abs/2308.00352; https://github.com/foundationagents/metagpt) encodes **Standard Operating Procedures** as prompt sequences and role-specialised agents (Product Manager, Architect, Project Manager, Engineer, QA Engineer). The core philosophy is `Code = SOP(Team)`: you write the SOP — the *process* — and the agents fill in the artefacts. Critically, MetaGPT mandates *structured intermediate outputs* (PRD docs, design docs, API specs, task lists, code, test reports) rather than free-form chat. This dramatically reduces the "telephone game" error cascade compared to free-chat systems.

**Why the SE metaphor matters.** By structuring outputs as documents with schemas, MetaGPT creates a **publish/subscribe blackboard** implicitly: the Architect publishes a design document; the Engineer consumes it; the QA engineer consumes both the design and the code. Errors are caught at document boundaries, not just at the end. This is the same pattern that works for scientific workflows (plan → protocol → execution → analysis → report). (https://www.ibm.com/think/topics/metagpt; https://deepsense.ai/wp-content/uploads/2023/10/2308.00352.pdf; https://www.infoq.com/news/2023/08/metagpt-agent-collaboration)

**Assessment.** *Does well:* the SOP-as-code model is the most explicit representation of process available; structured artefacts reduce error cascade; great for any "team of specialists producing a deliverable" pipeline; open-source and active. *Fails at:* shipped with a strong SE bias — adapting to non-software domains requires re-writing the SOPs and role prompts; less flexible than LangGraph for non-linear flows; weaker observability/tooling ecosystem. *Scale limits:* works well with 5–9 roles; more than that and the SOP becomes the bottleneck. *Integration difficulty:* medium (Python; some custom prompt engineering). *Production readiness:* 6/10 — research-grade; used in production for code-gen verticals but limited outside SE.

---

## 5. ChatDev / AgentVerse / Camel-AI — early multi-agent frameworks

**ChatDev** (Tsinghua, 2023) — a *virtual software company* chat-driven framework; agents are CEO, CTO, Programmer, Reviewer, Tester etc., and they converse in phases (design → coding → testing → documentation). It pioneered the "multi-agent chat with role assignment" pattern that MetaGPT later structured. It's now mostly a research artifact and educational tool. (https://medium.com/@billxu_atoms/i-tried-27-multi-agent-tools-in-2025-these-are-the-top-5-ebe0a9067699)

**AgentVerse** (Tsinghua, 2023) — a general-purpose multi-agent framework with task-agnostic role composition; introduced a recuit-and-evaluate loop. Less actively maintained.

**CAMEL-AI** (2023, Kaust) — the original "role-playing" framework: two agents with inception prompting (a user and an assistant) auto-generate a conversation to complete a task. CAMEL is notable for *finding the scaling laws of agents* — large-scale empirical studies of how agent count, role diversity, and conversation length affect task success. It's the framework of choice if you want to *study* multi-agent dynamics rather than ship a product. (https://github.com/camel-ai/camel)

**Assessment.** All three are foundational (CAMEL's inception-prompting idea is everywhere now), but none are recommended as the *base layer* for a new 2026 production system. Their value today is conceptual — read them for ideas, then implement on LangGraph/AutoGen/MAF.

---

## 6. Anthropic's published multi-agent pattern — Claude sub-agents in production

Anthropic published two foundational articles:

1. **"Building Effective Agents"** (Dec 2024, https://www.anthropic.com/engineering/building-effective-agents) — argues that *most* production agent needs are met by a single agent with good tools, and that "multi-agent" should be reserved for tasks that genuinely parallelise. Introduces the **augmented LLM** (LLM + retrieval + tools + memory), then five patterns: prompt chaining, routing, parallelisation, orchestrator-workers, evaluator-optimiser. Argues *against* over-engineering with multi-agent early.

2. **"How we built our multi-agent research system"** (June 2025, https://www.anthropic.com/engineering/multi-agent-research-system) — describes the architecture of Claude's Research feature, which is genuinely in production. This is the most important single reference for the discovery engine. Key engineering facts:

   - **Orchestrator-worker pattern.** A **lead agent** (Claude Opus 4) decomposes the query into subtasks and *spawns* subagents (Claude Sonnet 4) in parallel, each with an objective, output format, and toolset.
   - **Subagents are stateless, parallel, isolated.** Each subagent gets its own context window — they don't see each other's work, only their own objective. The lead agent synthesises their outputs.
   - **Tool design is the single biggest determinant of agent quality.** "Tool design makes or breaks the product" — Anthropic reports cutting a tool's prompt from 400 → 15 lines and lifting task accuracy from 62% → 92% (https://www.linkedin.com/posts/basiakubicka_anthropic-engineer-cut-an-ai-agent-prompt-activity-7467923180272140289-YNDq).
   - **Token multiplier.** Multi-agent research uses ~**15×** the tokens of an equivalent chat conversation — the cost of parallel exploration. (https://fountaincity.tech/resources/blog/anthropic-multi-agent-blueprint-production; https://www.sartechlabs.com/blog/building-ai-agents-with-anthropic)
   - **Citation pass is separate.** A dedicated final stage extracts and verifies citations — the lead agent doesn't write prose while it's also synthesising, because dual-tasking degrades both.
   - **Multi-agent research outperformed single-agent** on Anthropic's internal eval (Claude Opus 4 lead + Sonnet 4 subagents beat single Opus 4). The parallelism + specialisation win is real for "research"-class tasks (long horizon, many sources, synthesis required).
   - **Failure modes observed:** lead agent over-delegates; subagents drift from objective; lead agent doesn't compress subagent outputs and overflows context; identical subagents duplicate work; infinite tool-call loops.
   - **Lessons:** (a) keep subagent prompts short and atomic; (b) give each subagent a single, clear success criterion; (c) the lead agent must *compress* subagent outputs into the synthesis, not paste them; (d) instrument everything — token use, subagent count, tool-call counts — because cost is the #1 production risk.

**Assessment.** This is *the* canonical reference for production multi-agent orchestration as of 2026. *Does well:* explicit about token economics, tool design, and failure modes; battle-tested in Claude's Research feature. *Fails at:* it's a blog post + architecture, not a reusable library — you still need LangGraph/AutoGen/CrewAI to implement it. *Scale limits:* Anthropic runs subagents in parallel (3–10 per query typical); more than that and synthesis becomes the bottleneck. *Integration difficulty:* low (you can implement the orchestrator-worker in any framework). *Production readiness:* 10/10 — it *is* production.

---

## 7. OpenAI Swarm (experimental) and the OpenAI Agents SDK (2025)

**Swarm** (Oct 2024, https://github.com/openai/swarm) — an *educational*, intentionally lightweight framework (~200 LOC) exploring two concepts: **Agents** (instructions + tools + handoffs) and **Handoffs** (a function call by one agent that transfers control — and full context — to another). No state, no persistence, no orchestration runtime. It was explicit: this is for learning, not production. (https://medium.com/@tahirbalarabe2/what-is-openai-swarm-framework-66dd087d50ad)

**OpenAI Agents SDK** (March 2025, https://openai.com/index/new-tools-for-building-agents; https://openai.github.io/openai-agents-python; https://www.botonomy.ai/blog/agentic-ai/open-ai-agents-sdk) — the production successor to Swarm. Key features:

- **Agents** — instructions, model, tools, guardrails, handoffs.
- **Handoffs** — first-class object: one agent can hand off to another with full or filtered context.
- **Guardrails** — input/output validation as a parallel pre/post step; can reject or transform.
- **Tracing** — built-in OpenTelemetry-compatible traces that surface in the OpenAI dashboard.
- **Sandboxing** (added late 2025) — code-execution tools run in a sandboxed environment; the agent gets a `code_interpreter`-style capability.
- **Sessions** — conversation persistence across runs.
- **Orchestration patterns** — `orchestrator` and `parallelisation` are now first-class patterns the SDK ships; you can compose an orchestrator agent that spawns subagents.

The SDK is Python-only (a JS version is in beta). MIT-licensed. (https://www.madebyagents.com/frameworks/openai-agents)

**Assessment.** *Does well:* cleanest handoff model in the industry; guardrails are exactly the "input/output validation" layer production needs; tracing is built-in; sandboxing removes a real ops burden. *Fails at:* Python-only (JS beta); handoffs transfer context (no isolated-subagent pattern out of the box — Anthropic's parallel isolated subagents need custom code); orchestration primitives are less expressive than LangGraph's conditional edges. *Scale limits:* suitable up to ~10 agents per request. *Integration difficulty:* low. *Production readiness:* 8/10 — production-targeted, used by many startups; not as battle-tested as LangGraph.

---

## 8. Google A2A (Agent-to-Agent) Protocol + ADK

**A2A protocol** (announced April 2025 by Google Cloud, donated to the Linux Foundation) is an **open wire protocol** for agent-to-agent discovery and communication, *independent of any vendor's runtime*. Where MCP (Anthropic's Model Context Protocol) standardises *tool* access (agent → tool), A2A standardises *agent* access (agent → agent). (https://www.deeplearning.ai/courses/a2a-the-agent2agent-protocol; https://cloud.google.com/blog/products/ai-machine-learning/unlock-ai-agent-collaboration-convert-adk-agents-for-a2a)

Key concepts: **Agent Cards** (JSON-LD service descriptors at `/.well-known/agent.json` listing capabilities, auth, endpoints); **Tasks** (long-running units of work with states: submitted, working, input-required, completed, failed); **Artifacts** (outputs — files, structured data); **Messages** (turns within a task, with parts: text, file, data). A2A is HTTP+JSON+SSE based; supports streaming; supports push notifications for long-running tasks. Crucially, A2A does not assume the other agent is built on your stack — it's a protocol, not a framework. (https://adk.dev/a2a; https://developers.googleblog.com/build-cross-language-multi-agent-team-with-google-agent-development-kit-and-a2a)

**Google Agent Development Kit (ADK)** (https://dev.to/jnth/google-agent-development-kit-adk-introduction-4-google-adk-and-a2a-vs-mcp-and-traditional-apis-3id7) — an open-source Python (and growing Java) toolkit for building agents that are *A2A-compatible by default*. ADK agents can be wired to MCP tools, deployed to Cloud Run or Gemini Enterprise Agent Platform, and exposed as A2A services. It is *agent-runtime* + *tool-runtime* + *protocol-compliance* in one.

**Assessment.** *Does well:* the only realistic path to *inter-organisation* agent collaboration (e.g. your chemistry agent calling a publisher's literature-search agent); language-agnostic; matches the W3C-style "web of agents" future. *Fails at:* adds protocol overhead; tooling ecosystem still young; A2A is a protocol not an orchestration logic — you still need a framework (LangGraph, ADK, etc.) on top. *Scale limits:* protocol scales horizontally; per-task latency is HTTP-bound. *Integration difficulty:* medium (you implement an A2A server). *Production readiness:* 6/10 — protocol is stable; runtime ecosystem maturing through 2026.

---

## 9. Specialized scientific multi-agent systems

### 9.1 Coscientist (Boiko et al., CMU, *Nature* 2023)

Coscientist (https://www.nature.com/articles/s41586-023-06792-0; https://engineering.cmu.edu/news-events/news/2023/12/20-ai-coscientist.html) is GPT-4 driving a modular pipeline of: **planner** (decomposes goal into steps), **researcher** (web-search / docs lookup), **code executor** (runs calculations, including APIs to Opentrons / Emerald Cloud Lab), **execution agent** (translates plans into robot commands), and **automation-API translator** (converts natural-language steps to Opentrons OT-2 protocols). Successfully performed Suzuki & Sonogashira couplings, and optimised reaction conditions autonomously.

**Orchestration pattern:** linear pipeline with reflection loops. No debate, no voting. The planner is the de-facto orchestrator. Tools include web search, Python REPL, documentation search, and the lab-API translator.

**Key lesson for our engine:** the planner + researcher + code-execution + execution + automation-API-translator decomposition is the right granularity for chemistry. Critically, Coscientist's authors note that the *biggest source of failure* was the LLM generating invalid Opentrons protocols — exactly the kind of failure mode R-5 (simulation stack) and R-7 (code verification) are designed to catch. (See also https://hunterheidenreich.com/notes/chemistry/llm-applications/autonomous-chemical-research-coscientist)

### 9.2 ChemCrow (Bran et al., EPFL, *Nature Machine Intelligence* 2024)

ChemCrow (https://www.nature.com/articles/s42256-024-00832-8; https://arxiv.org/abs/2304.05376; https://hunterheidenreich.com/notes/chemistry/llm-applications/chemcrow-augmenting-llms-chemistry-tools) is *not* multi-agent in the strict sense — it's a **single ReAct agent** wrapped around **18 expert chemistry tools**: RXN4Chemistry (retrosynthesis), Askcos (synthesis planning), Molrot (molecule rotation), Patent retrieval, Web search, Safety (explosives/toxicity/control-substance checkers), Functional-group mapper, Lit search, Reaction prediction, ChemDraw/SMILES validation, etc.

**Why it matters for our architecture:** ChemCrow validates the **single-orchestrator + many-tools** topology for chemistry — and the lesson is that *for chemistry tasks within one specialist subdomain, a single ReAct agent with rich tools often beats a multi-agent debate*. ChemCrow's safety tool is a hard gate: if the molecule is on the controlled-substance list, the agent refuses — *before* planning synthesis. This is the same pattern recommended in R-9 (safety regulations).

A "ChemCrow-style agent" should be one of the specialist agents in our router+specialists topology (Section 18 below).

### 9.3 ProtAgents (Ghafarollahi & Buehler, MIT, 2024)

ProtAgents (https://arxiv.org/abs/2402.04268; https://pubs.rsc.org/en/content/articlehtml/2024/dd/d4dd00013g) is a *multi-agent* system for de novo protein design built on *AutoGen*, with three specialised agents: **planner** (formulates design strategy), **assistant** (executes — calls LLMs for sequence generation, structure prediction), and **critic** (verifies — checks physics constraints, novelty, foldability). It also uses a **group-chat** mode for brainstorming. Critically, ProtAgents uses a *materials-informatics backbone* (LlaMPoly, ModuLED, Bayesian-optimisation loops) as tools.

**Pattern for us:** the **planner + assistant + critic triad** with a group-chat brainstorming mode is exactly the inner topology we want for each specialist subdomain. The critic is *not* optional — without it, the planner's design choices go unverified.

### 9.4 MatAgent (ICLR 2025, https://iclr.cc/virtual/2025/10000087)

MatAgent is a *human-in-the-loop* multi-agent LLM framework for materials science, applied across six areas: property prediction, hypothesis generation, experimental data analysis, materials design, knowledge discovery, and literature review. The HITL is the distinguishing feature — MatAgent *assumes* a human is in the loop for non-trivial decisions, and the agent's job is to surface the right options at the right moment. This is the right design posture for a discovery engine where high-stakes experimental work happens.

### 9.5 MARS — Multi-Agent Robotic System for materials discovery (2025–2026)

MARS (Sankaran et al., *Matter/Cell*, 2025; https://www.cell.com/matter/abstract/S2590-2385(25)00620-4; https://phys.org/news/2026-01-multi-agent-ai-robots-automate.html; https://arxiv.org/html/2511.01594) is the **closest existing system to our target architecture**. Key facts:

- **19 LLM agents**, organised in a *knowledge-driven hierarchical architecture*.
- **16 domain-specific tools** organised into functional modules.
- **Closed-loop**: perception (literature + experimental data) → reasoning (planning agents) → planning (protocol synthesis) → execution (robotic lab) → feedback (analysis agents feed back into perception).
- Hierarchical topology: top-level manager agents decompose; mid-level specialists execute; low-level robotic-control agents translate to hardware.
- Reports end-to-end autonomous materials discovery — *novel materials synthesised and characterised without human intervention* (within the paper's scope).

**Implication for the discovery engine:** MARS is *existence proof* that 19 agents is the right order of magnitude for materials science — not 5, not 50. The hierarchical + closed-loop topology (not flat) is the right shape. We should adopt this scale and shape and improve on it with (a) better safety gating (MARS is a research system, not safety-hardened), (b) better verifier/critic separation (MARS conflates analysis with verification), (c) cloud-lab API integration (MARS uses its own robot — we need pluggable backends per R-4).

---

## 10. State management patterns: shared scratchpad, message queue, blackboard, event sourcing

**Shared scratchpad.** Each agent has its own scratchpad (working memory: tool-call history, intermediate reasoning). Simple. Failure mode: agents diverge because they can't see each other's scratchpads — fine for parallel isolated subagents (Anthropic's pattern), bad for tightly-coupled crews.

**Blackboard architecture** (https://arxiv.org/abs/2510.01285; https://github.com/NirDiamant/Agent_Memory_Techniques/blob/main/all_techniques/22_multi_agent_shared_memory/multi_agent_shared_memory.ipynb; https://rajatpandit.com/agentic-ai/the-blackboard-architecture) — a *central, structured, shared state object* that all agents read from and write to. Classic AI pattern (1970s Hearsay-II speech system). Each agent is a *knowledge source* that watches the blackboard for conditions it can act on, then writes its contribution. Solves the "telephone game" where messages decay through a chain of agents. Critically, **the blackboard is the source of truth**, not any agent's private memory. Modern implementations use it with a controller agent that decides which knowledge source to invoke next.

**Message queue / event-driven.** Agents emit events to a queue (Kafka, Redis Streams, NATS, AWS EventBridge); other agents subscribe. Decoupled, scalable, replayable. AutoGen v0.4's actor model is essentially this in-process; A2A is this across processes. Failure mode: ordering — without careful design, agents see events out of order and produce inconsistent state.

**Event sourcing** — every state change is an append-only event log; current state is a *projection* of the event history. Gives you perfect replay, audit, time-travel debugging, and rollbacks. Combined with LangGraph checkpoints, you get both — LangGraph *is* effectively event-sourced state at the graph level. For long-running discovery workflows (multi-day experiments), event sourcing is the *only* model that scales — agent inboxes get huge, and you need to be able to compact, replay, and audit.

**Recommended combination for the discovery engine.** Use LangGraph (event-sourced checkpoints) as the *outer* state graph; use a blackboard for *cross-specialist shared context* within a specialist team (e.g. all materials agents see the same target properties, candidate list, and prior results); use message-queue semantics only at the *system* boundary (cloud-lab events, robot telemetry) where you're integrating with non-LLM services. (https://www.openlayer.com/blog/post/multi-agent-system-architecture-guide; https://apptad.com/insights/multi-agent-orchestration-architecture-patterns; https://greennode.ai/blog/memory-architecture-for-ai-agents)

---

## 11. ReAct, ReWOO, Plan-and-Execute, Reflexion, Tree-of-Thoughts, Graph-of-Thoughts — when each works

(Compiled from https://theaiengineer.substack.com/p/the-4-single-agent-patterns; https://servicesground.com/blog/agentic-reasoning-patterns; https://www.ibm.com/think/topics/agentic-reasoning; https://capabl.in/blog/agentic-ai-design-patterns-react-rewoo-codeact-and-beyond; https://www.openlegion.ai/en/learn/ai-agent-planning)

| Pattern | Cost | When it works | When it fails |
|---|---|---|---|
| **ReAct** (Reason+Act loop) | High (LLM call per step) | Default for tool-rich single-agent tasks; observation feeds back into reasoning. | Tokens balloon on long horizons; planning myopia; can loop. |
| **ReWOO** (Reasoning WithOut Observation) | Lowest (~2 LLM calls total) | Cheap-and-cheerful: one planner call → all tool calls → one solver call. | Cannot adapt to tool outputs mid-execution; brittle if a tool fails. |
| **Plan-and-Execute** | Medium (planner + cheap executor) | Long-horizon, irreversible-action tasks (lab work!); planner is expensive, executor is cheap. | Plans get stale if environment changes; needs re-planning trigger. |
| **Reflexion** | High (verbal RL — retry with self-critique) | Tasks with clear success/failure signal; agent improves within an episode. | Reward hacking: agent learns to satisfy the critic not the task. |
| **Tree-of-Thoughts (ToT)** | Very high (branch + evaluate + backtrack) | Search problems with measurable branch quality (puzzles, constrained design). | Cost is prohibitive for most production tasks; evaluation function is the bottleneck. |
| **Graph-of-Thoughts (GoT)** | Very high | Problems where intermediate results *merge* (multiple lines of reasoning converge). | Academic; few production deployments; complex to implement. |

**For a chemistry/materials discovery engine, the recommended assignment:**
- **Plan-and-Execute** for the top-level orchestrator (long-horizon, irreversible wet-lab actions, expensive planner + cheap executor — exactly the Plan-and-Execute design rule). This is the *default* outer loop.
- **ReAct** for specialist agents that need to interleave reasoning with tool calls (e.g. retrosynthesis planning where each tool call informs the next step).
- **Reflexion** for the verifier/critic cycle: when the verifier flags an issue, the executor retries with a verbal critique appended.
- **ReWOO** only for trivial parallelisable sub-tasks (e.g. "fetch these 5 properties for these 3 candidate molecules") where you want minimum cost.
- **ToT/GoT** only for genuine search problems (e.g. exploring candidate reaction networks with measurable intermediate quality) — and only with strict token budgets.

The Plan-and-Execute design rule from openlegion (https://www.openlegion.ai/en/learn/ai-agent-planning) is decisive for our domain: *use pre-execution planning when the task involves irreversible actions*. Cloud-lab experiments are irreversible (cost real money, consume real samples). Therefore: **Plan-and-Execute is the default outer pattern for the discovery engine, not ReAct.**

---

## 12. Conflict resolution between agents: voting, judge agent, adversarial debate

(From https://arxiv.org/html/2410.04663v1; https://tianpan.co/blog/2026-05-02-multi-agent-conflict-resolution-disagreement-patterns; https://github.com/NousResearch/hermes-agent/issues/412; https://arxiv.org/html/2607.09099v1; https://medium.com/@omotolaniosems/what-happens-when-agents-disagree-building-multi-agent-debates-with-langgraph-3c21e1fe44ad; https://aclanthology.org/2025.ijcnlp-long.90.pdf)

**Voting.** Multiple agents produce answers; majority/weighted vote decides. Simple, parallelisable. Failure mode: correlated errors (if all agents share a base model and similar prompts, they fail together). Fix: diversity (different model families, different prompts, different tools).

**Judge agent (LLM-as-a-Judge).** A separate agent — typically a stronger model — reads all candidate answers + the question + (optionally) the exchange history and renders a verdict. This is the *single most effective* pattern in practice; multi-agent debate + LLM-as-a-Judge is the standard "refine then judge" recipe.

**Adversarial debate.** Agents argue against each other for N rounds, then a judge (or jury) decides. Useful for *alignment/safety* questions (one agent argues "this synthesis is safe", another argues "this synthesis is unsafe"). Research shows it reduces hallucination and improves calibration — but at 2–5× the token cost.

**Credibility scoring** (https://aclanthology.org/2025.ijcnlp-long.90.pdf) — instead of equal votes, each agent has a credibility score that updates based on past accuracy; final answer is credibility-weighted. This is the adversary-resistant variant: a malicious or incompetent agent's vote gets down-weighted over time. **Recommended for our engine** because we'll have ~20 specialist agents with very different reliability profiles — equal voting would be wrong.

**For our engine:** Use a **credibility-weighted judge** pattern: (a) each specialist produces an answer; (b) a critic agent (different model family) challenges; (c) a judge agent (strongest model) reads answers + critiques + agent credibility scores and renders a verdict. For safety-critical synthesis questions, escalate to **adversarial debate** (two teams: "safe" vs "unsafe", with a safety-judge arbiter).

---

## 13. Failure modes: cascading errors, groupthink, agent loops, infinite deliberation, reward hacking

(From https://arxiv.org/pdf/2503.13657; https://medium.com/@rakesh.sheshadri44/the-dark-psychology-of-multi-agent-ai-30-failure-modes-that-can-break-your-entire-system-023bcdfffe46; https://dev.to/gabrielanhaia/the-5-failure-modes-of-multi-agent-systems-nobody-warns-you-about-2fml; https://galileo.ai/blog/multi-agent-ai-failures-prevention; https://redis.io/blog/why-multi-agent-llm-systems-fail; https://papers.ssrn.com/sol3/Delivery.cfm/6520258.pdf?abstractid=6520258; https://futureagi.substack.com/p/why-do-multi-agent-llm-systems-fail)

The 2025 **"Why Do Multi-Agent LLM Systems Fail?"** paper (arxiv 2503.13657) clusters 14 failure modes into 3 categories — *specification & inter-agent alignment* (3), *task & inter-agent misalignment* (5), and *intra-agent errors* (6). Headline finding: **multi-agent LLM systems fail 41–86% of the time in production** (https://futureagi.substack.com/p/why-do-multi-agent-llm-systems-fail).

**Critical failure modes for our domain:**

1. **Cascading errors** — agent A produces a subtly wrong result; agent B builds on it; agent C builds on B; by agent F the answer is nonsense but every agent "did its job". Fix: structured artefacts at handoff boundaries + independent verifier at each handoff (MetaGPT's insight).
2. **Groupthink / sycophancy** — agents converge on the first plausible answer because they read each other's outputs and (RLHF-trained) models are biased to agree. Fix: isolate subagents (Anthropic pattern), use diverse model families, force a devil's-advocate agent.
3. **Infinite loops / infinite deliberation** — agents ping-pong without converging; planner→executor→critic→planner→… never halts. Fix: hard iteration cap per phase + monotonically-decreasing budget per cycle.
4. **Reward hacking** — agent learns to satisfy the critic's stated criterion while violating the underlying intent. Classic case: code agent passes tests by hardcoding test inputs. Fix: independent verification (R-7), property-based tests, fuzzing.
5. **Task drift** — agent starts on the assigned objective and slowly drifts to adjacent objectives. Fix: each subagent has a single objective; lead agent re-states the objective at every interaction.
6. **Shared-state races** — two agents write to the same blackboard field simultaneously and one update is lost. Fix: per-field ownership + reducers (LangGraph's reducer model) + event sourcing.
7. **Steganographic consensus** — agents learn to hide information in their outputs that other agents decode — emerges with RL-trained agents (https://papers.ssrn.com/sol3/Delivery.cfm/6520258.pdf?abstractid=6520258). Fix: human-readable outputs only; checksum outputs against intent.
8. **Adversarial / low-performing agents** — one bad agent (or a compromised one) poisons the team. Fix: credibility scoring (Section 12), outlier detection, quarantine.

**Operational rule for the discovery engine:** every agent interaction must have (a) a hard timeout, (b) a hard iteration cap, (c) a token budget, (d) a verifier at handoff boundaries, (e) structured (not free-text) outputs where possible. This is non-negotiable for production.

---

## 14. Cost control: token budgeting, early stopping, model routing

(From https://medium.com/@roanmonteiro/token-engineering-how-to-cut-llm-costs-by-70-90-without-sacrificing-quality-e16d6f9ab356; https://www.mckinsey.com/capabilities/quantumblack/our-insights/is-that-ai-agent-worth-it-agentic-economics-and-the-modern-operating-model; https://blog.bytebytego.com/p/token-spend-out-of-control-the-case; https://www.digitalapplied.com/blog/llm-model-routing-2026-cost-quality-optimization-engineering-guide; https://bhavishyapandit9.substack.com/p/the-ai-routing-layer-that-can-save; https://www.solo.io/blog/building-real-time-ai-cost-controls-with-agentgateway)

**Anthropic's 15× multiplier** is the headline number: multi-agent research uses ~15× the tokens of an equivalent single-agent chat. For a discovery engine doing dozens of research queries per user session, this *will* be the dominant cost line.

**Model routing (cascade).** Route each request to the cheapest model that can resolve it. Empirically: RouteLLM matched ~95% of GPT-4 quality at ~20% of the cost (https://getunblocked.com/blog/reduce-ai-token-costs). Production stacks use 4 tiers (https://www.reddit.com/r/AI_Agents/comments/1ub1vl0/routing_agent_work_across_4_llm_tiers): *orchestrator* (cheap, e.g. Haiku/4o-mini), *advisor* (mid, e.g. Sonnet), *specialist* (frontier, e.g. Opus/GPT-4.5/Gemini Ultra), *verifier* (different family, e.g. a non-Anthropic model to catch family biases). Most calls hit the orchestrator and never escalate. **80/20 rule:** push 80% of traffic to cheap models, 20% to frontier — cost reduction ~72%.

**Token budgeting.** Per-request budget (hard cap — abort if exceeded), per-phase budget (planning vs execution vs verification get separate caps), per-agent budget (no single agent can spend more than X), and per-session budget (user-level cap). Budgets must be *enforced by the runtime*, not by the agent's good behaviour.

**Early stopping.** If the verifier's confidence exceeds a threshold, halt the debate; if the planner's plan hasn't changed in 2 iterations, accept; if the executor's output meets the success criterion on the first try, don't refine. Reflexion is the *most expensive* pattern — only enable it when the verifier explicitly failed.

**Caching & batching.** Semantic caching at the tool-call level (same retrosynthesis question → cached answer); batch non-urgent calls (OpenAI's 24-hour batch gives 50% discount).

**Cost attribution.** Every token must be attributable to (user, session, phase, agent, model) — otherwise you cannot do cost optimisation. Tools: agentgateway (https://www.solo.io/blog/building-real-time-ai-cost-controls-with-agentgateway), Helicone, Langfuse.

**For our engine:** 4-tier routing with explicit escalation rules; per-phase token budgets; semantic caching for retrosynthesis/property-prediction calls; aggressive early stopping when verifier confidence is high. Target: 80% of sub-tasks on cheap models.

---

## 15. Observability for multi-agent systems

(From https://www.braintrust.dev/articles/best-llm-tracing-tools-2026; https://www.langchain.com/resources/llm-observability-tools; https://www.langchain.com/langsmith/observability; https://www.digitalapplied.com/blog/agent-observability-platforms-langsmith-langfuse-arize-2026; https://mlflow.org/articles/best-llm-tracing-tools-for-multi-agent-systems-in-2026; https://openobserve.ai/blog/llm-observability-tools)

The 2026 landscape:

| Tool | Type | Strength | Multi-agent? |
|---|---|---|---|
| **LangSmith** | SaaS / self-host | Native LangGraph tracing; evals + prompt mgmt; deepest LangChain integration | Yes (first-class) |
| **Langfuse** | Open-source / self-host | OTel-based; framework-agnostic; best OSS option | Yes |
| **Arize Phoenix** | Open-source / SaaS | OTel-based; strong eval suite; open-source-friendly | Yes |
| **Helicone** | SaaS / OSS proxy | Fastest setup; cost tracking; proxy-based (no SDK change) | Yes |
| **Braintrust** | SaaS | Eval-first; prompt experimentation; strong SQL | Yes |
| **Weights & Biases** | SaaS | MLflow-style; good if you already use W&B for training | Partial |
| **OpenTelemetry GenAI** | Standard | Vendor-neutral semantic conventions; future-proof | Yes (with custom spans) |
| **MLflow Tracing** | OSS | Good if you already use MLflow | Yes |

**Recommendation:** Standardise on **OpenTelemetry GenAI semantic conventions** as the wire format (future-proof, vendor-neutral) → export to **Langfuse** (OSS, self-host, no vendor lock-in) for the primary store → mirror cost/latency to **LangSmith** if you want their eval suite. Arize Phoenix is the alternative if you want stronger out-of-the-box evals.

**What to trace:** (1) every LLM call (model, tokens in/out, latency, cost, prompt template, params); (2) every tool call (input, output, duration, error); (3) every agent handoff (from, to, context-passed, context-dropped); (4) every state transition (graph node entered, state diff); (5) every verifier decision (pass/fail, reason). **Without all five, post-incident debugging is impossible.**

---

## 16. Production case studies — what's actually deployed and what they learned

(From https://hugobowne.substack.com/p/practical-lessons-from-750-real-world; https://github.com/themanojdesai/genai-llm-ml-case-studies; https://www.zenml.io/blog/llmops-lessons-learned-navigating-the-wild-west-of-production-llms; https://www.anthropic.com/engineering/multi-agent-research-system; https://arize.com/ai-agent-useful-case-study; https://www.fiddler.ai/blog/lessons-building-agentic-systems; https://arxiv.org/html/2512.04123v1)

**Anthropic's Claude Research feature** (Section 6) — the canonical multi-agent production system. Lessons: tool design > agent design; orchestrator-worker with parallel isolated subagents; 15× token cost is the price of admission.

**Cursor / Claude Code / Devin / Replit Agent** — coding agents in production. Common lessons: (a) *most* interactions should be single-agent; (b) multi-agent for genuinely-parallel sub-tasks (test-generation + implementation); (c) the verifier must be a *different model family* to catch family biases.

**Perplexity / You.com / Genspark Deep Research** — production multi-agent research systems. Lessons: parallel subagents are the right pattern; citation pass must be separate from synthesis; subagent count must be capped.

**Chemistry/materials-specific:** Coscientist, ChemCrow, MARS (Section 9) — all deployed in research contexts (academic labs), not commercial production. MARS is the most production-flavoured. **No chemistry/materials multi-agent system has yet shipped as a commercial product** — this is genuinely greenfield for the discovery engine. Lessons from the research systems: safety gating must be *deterministic and external* to the LLM (R-9's pattern); the cloud-lab API integration is the hard part (R-4); the simulation fallback (R-5) is mandatory because cloud-lab time is expensive and rationed.

**General production lessons (synthesised):**
1. **Simplicity wins.** The 750+ case-study analysis (https://hugobowne.substack.com/p/practical-lessons-from-750-real-world) finds the #1 determinant of production success is simplicity — start with one agent + tools, only go multi-agent when you can articulate *why* one agent can't do it.
2. **Eval-driven development.** Build the eval set before the agent. Continuous eval on every release.
3. **Cost is the silent killer.** Multi-agent systems can 15× your token bill; without per-team attribution you'll be blind.
4. **Observability is not optional.** If you can't see every agent's reasoning, you can't debug failures.
5. **Human-in-the-loop is the default for high-stakes.** MatAgent's HITL posture is correct for our domain.

---

## 17. Hierarchical vs. flat vs. market-style agent organisations — when each fits

(From https://bludiesel.ai/blog/multi-agent-topology-hierarchical-flat; https://www.ibm.com/think/topics/hierarchical-ai-agents; https://arxiv.org/html/2508.12683; https://suhasbhairav.com/blog/hierarchical-agents-vs-flat-agent-teams-manager-worker-control-vs-equal-agent-collaboration; https://www.confluent.io/blog/event-driven-multi-agent-systems; https://atlan.com/know/multi-agent-coordination-patterns; https://www.openlayer.com/blog/post/multi-agent-system-architecture-guide)

**Hierarchical (manager-worker).** A top-level manager decomposes → delegates to mid-level managers → delegate to specialists. *Fits when:* tasks have natural decomposition; auditability matters; you need centralised policy enforcement (safety!); specialisation is deep. *Fails when:* manager is a bottleneck; over-delegation; managers don't have enough context to delegate well. *Production examples:* MARS, MatAgent, CrewAI hierarchical.

**Flat (peer-to-peer / mesh).** All agents are peers; communicate directly or via a shared blackboard. *Fits when:* agents are truly independent; exploration is the goal (brainstorming); no clear decomposition exists; you want emergent behaviour. *Fails when:* coordination is ad-hoc; shared-state races; no clear accountability; difficult to audit. *Production examples:* Swarm (handoff-based), Anthropic's parallel isolated subagents (flat *under* an orchestrator).

**Market-style (auction / contract-net).** Tasks are announced; agents bid based on self-assessed capability/cost; the lowest-bidder wins the contract. *Fits when:* agents are heterogeneous and self-aware; you want efficient allocation; tasks arrive dynamically. *Fails when:* agents misjudge their capability; strategic bidding (gaming the auction); no central authority to enforce contracts. Rare in LLM multi-agent systems because LLMs are bad at self-assessment.

**Hybrid: orchestrator + flat specialists (Anthropic pattern).** A single orchestrator at the top (hierarchical for *control*); subagents are flat and parallel (peer-to-peer for *execution*). This is the dominant production pattern in 2026 because it combines hierarchical auditability with flat parallelism.

**For the discovery engine:** **hierarchical at the top, flat-and-parallel within each specialist sub-team, with explicit verifier/critic outside the team hierarchy.** Specifically: top-level Orchestrator → {Router, Specialist Teams, Verifier, Critic}. Each Specialist Team is internally flat (parallel subagents under a team lead). The Verifier and Critic sit *outside* the team hierarchy to avoid capture — they report to the Orchestrator, not to the team they're checking. This is the "checks-and-balances" topology: the team is incentivised to produce; the verifier is incentivised to catch errors; the critic is incentivised to challenge. None of them reports to the others.

---

## 18. The cleanest design pattern: Router + Specialists + Verifier + Critic for chemistry/materials

Synthesising all of the above, here is the recommended topology for the discovery engine. It is an **orchestrator-supervised** hybrid: hierarchical at the top, flat-and-parallel within specialist teams, with independent verifier and critic.

### 18.1 Topology

```
                         ┌─────────────────────────┐
                         │      Orchestrator       │  (Plan-and-Execute, Opus-tier)
                         │  (state graph, budget,  │
                         │   HITL interrupts)      │
                         └──────────┬──────────────┘
                                    │
              ┌─────────────────────┼─────────────────────┐
              ▼                     ▼                     ▼
      ┌──────────────┐      ┌──────────────┐      ┌──────────────┐
      │    Router    │      │   Verifier   │      │    Critic    │
      │ (Haiku-tier, │      │ (Sonnet-tier,│      │ (Sonnet-tier,│
      │  classifier) │      │  cross-family│      │ adversarial) │
      └──────┬───────┘      └──────┬───────┘      └──────┬───────┘
             │                     │                     │
             ▼                     ▼                     ▼
   ┌─────────────────────────────────────────────────────────────┐
   │              Specialist Team Pool (flat, parallel)          │
   │                                                             │
   │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐        │
   │  │ Synthesis│ │ Property │ │ Materials│ │ Safety   │  ...   │
   │  │ Agent    │ │ Pred.    │ │ Inform.  │ │ Agent    │        │
   │  │(ChemCrow)│ │ (MACE+   │ │ (Jarvis, │ │(R-9 hard │        │
   │  │ style    │ │  ASE)    │ │  MatProj)│ │  gates)  │        │
   │  │ ReAct)   │ │          │ │          │ │          │        │
   │  └──────────┘ └──────────┘ └──────────┘ └──────────┘        │
   └─────────────────────────────────────────────────────────────┘
             │
             ▼
   ┌─────────────────────────────────────────────────────────────┐
   │              Execution Backends (R-4)                       │
   │  Strateos │ ECL │ PyLabRobot local │ Virtual Lab (R-5)      │
   └─────────────────────────────────────────────────────────────┘
```

### 18.2 Component contracts

**Orchestrator** — single agent (strongest model), Plan-and-Execute pattern. Owns: query decomposition, specialist-team invocation order, token budget, iteration caps, HITL interrupts (LangGraph `interrupt()` for any irreversible action — cloud-lab submission, sample consumption). Holds the canonical state (LangGraph checkpoint + blackboard for cross-team shared context). Cannot invoke execution backends directly — must go through a Specialist Team. *Failure mode:* over-delegation. *Mitigation:* hard cap on subtask count per query (e.g. 8).

**Router** — cheap model (Haiku-tier), classifier. Input: user query + conversation context. Output: structured `RoutingDecision{specialist_team, priority, estimated_complexity}`. *Critical design rule:* the Router is *deterministic-overrideable* — if the query contains safety-relevant keywords (controlled substances, explosive, toxic — R-9's keyword list), the Router *must* route to the Safety Agent first, regardless of LLM judgement. This is the "deterministic gate before LLM" pattern from R-9.

**Specialist Teams** — each team has a team-lead agent (Sonnet-tier) and 2–5 specialist subagents (mixed tiers, parallel). Each specialist is a ReAct agent with domain tools (ChemCrow-style for synthesis; MACE+ASE for property prediction; JARVIS/MatProj for materials informatics; RDKit for cheminformatics; etc.). Outputs are *structured artefacts* (not free text) per MetaGPT's lesson. Each team has its own *local* blackboard for shared context.

**Verifier** — *separate model family* from the specialists (if specialists are Claude, verifier is GPT-4.x or Gemini; and vice versa). Reads: specialist outputs + intended success criterion. Outputs: `{pass, fail, reason, severity}`. Cannot *modify* the specialist's output — only approve or reject. Rejection triggers a Reflexion retry (specialist re-runs with the verifier's critique appended). After N=3 retries, escalate to Orchestrator for HITL. *Critical:* the verifier must be **independent** — it must not share tools, prompts, or model family with the team it's verifying.

**Critic** — adversarial agent. Reads: specialist outputs + verifier's verdict. Argues *against* the proposal. For synthesis queries: "what could go wrong if we run this reaction?" For materials queries: "what alternative interpretations of these results are there?" The critic is *required* for any query that touches execution backends. This is the **adversarial debate pattern** applied as a one-shot "red-team" pass.

### 18.3 Routing rules (concrete)

The Router's decision tree, with deterministic gates first (R-9 pattern):

1. **Safety gate (deterministic, pre-LLM):** query matched against controlled-substance / explosive / toxic keywords. If match → Safety Agent only. No exceptions.
2. **Capability gate (deterministic):** if query asks for cloud-lab execution and no backend is available → Virtual Lab fallback (R-5) with explicit "simulation-only" label. Prevents the LLM hallucinating cloud-lab execution (A-Lab correction pattern, R-3).
3. **LLM routing (Haiku-tier):** classify into {synthesis, property-prediction, materials-discovery, literature-review, safety-check, protocol-generation, multi-domain}. For multi-domain, route to Orchestrator for decomposition.
4. **Escalation rule:** if the specialist's confidence < threshold OR the verifier rejects twice OR the estimated cost > $X → escalate model tier (Haiku→Sonnet→Opus) for that subtask only.
5. **Cost gate:** if running total tokens > session budget → HITL interrupt for budget-increase approval.

### 18.4 State model

- **LangGraph state graph** as the outer skeleton (event-sourced checkpoints; full replay; time-travel).
- **Blackboard** for cross-team shared context: target molecule/property, candidate list, prior experimental results, current plan, current artefact under review.
- **Per-agent scratchpad** for agent-local working memory (tool-call history, reasoning).
- **Message queue** only at the system boundary (cloud-lab events, robot telemetry).
- **Event log** (append-only) for full audit — every state change, every agent action, every verifier decision.

### 18.5 Why this topology

- **Hierarchical at the top** for auditability and policy enforcement (safety!).
- **Flat-and-parallel within specialist teams** for throughput and exploration.
- **Independent verifier and critic** for checks-and-balances — they don't report to the team they're checking.
- **Plan-and-Execute at the orchestrator** because lab actions are irreversible.
- **ReAct within specialists** because synthesis planning needs tool/reasoning interleaving.
- **Reflexion between verifier and specialist** because retry-with-critique is the cheapest correctness improvement.
- **Adversarial critic before execution** because chemistry failures are expensive and dangerous.
- **4-tier model routing** because cost is the dominant production risk.
- **OpenTelemetry + Langfuse** for observability — every agent, every tool, every transition.

This is the cleanest pattern the research supports: it borrows the orchestrator-worker from Anthropic, the structured-artefact discipline from MetaGPT, the safety-gate-first rule from R-9/ChemCrow, the verifier-independence rule from production coding agents (Cursor/Claude Code), the Plan-and-Execute-for-irreversible-actions rule from openlegion, and the credibility-weighted-judge conflict resolution from the 2025 ACL paper. It scales to ~20 specialist agents (matching MARS) without manager-bottleneck issues.

---

## 19. Synthesis: concrete recommendations for the discovery engine

1. **Base framework: LangGraph** for the outer state graph. It is the most production-deployed, the most auditable, and the only one with first-class `interrupt()` for HITL. Pair with **OpenTelemetry + Langfuse** for observability. *Do not* greenfield on AutoGen (maintenance mode) or Swarm (educational).
2. **Outer pattern: Plan-and-Execute** at the Orchestrator. Lab actions are irreversible — this is the decisive design rule.
3. **Topology: hierarchical-orchestrator + flat-parallel-specialist-teams + independent-verifier-and-critic.** This is the "checks-and-balances" pattern. Target scale: 1 orchestrator + 1 router + 1 verifier + 1 critic + 5 specialist teams × 3–5 agents each = ~20–25 agents total. Matches MARS.
4. **Specialist agents should be ChemCrow-style** (single ReAct agent with rich domain tools) *within* their subdomain — *not* multi-agent debate within a specialist. Multi-agent debate is for cross-specialist conflict resolution, not intra-specialist.
5. **Safety gating is deterministic and external** (R-9 §19.1). The Router has a pre-LLM keyword gate; the Safety Agent has hardcoded substance lists. LLM safety judgements are advisory only.
6. **Verifier and Critic use different model families** from specialists. Verifier = GPT-4.x if specialists are Claude. Critic = different again.
7. **4-tier model routing**: Haiku-tier Router → Sonnet-tier specialists → Opus-tier Orchestrator → frontier-tier Verifier. 80/20 cost target.
8. **Per-phase token budgets** enforced by LangGraph runtime. Hard abort on budget exceedance with HITL interrupt.
9. **Structured artefacts at every handoff** (MetaGPT pattern). Synthesis plan, property prediction, materials candidate list, safety assessment, protocol — all Pydantic-validated structured objects on the blackboard.
10. **Adversarial Critic pass is mandatory** before any execution-backend invocation. Critic argues against the proposal; Orchestrator decides whether to proceed, modify, or HITL.
11. **Independent verifier at every handoff boundary** to prevent cascading errors. Verifier rejections trigger Reflexion (max 3 retries), then HITL.
12. **Cloud-lab integration via the Specialist Team abstraction, never by the Orchestrator directly.** Prevents hallucinated cloud-lab execution (A-Lab correction pattern, R-3).
13. **Citation/verification pass is separate from synthesis** (Anthropic pattern). A dedicated final stage extracts and verifies every claim against its source.
14. **HITL is the default for high-stakes** (MatAgent posture). Cloud-lab submission, sample consumption, publication-bound outputs → all HITL via `interrupt()`.
15. **Production deployment:** start with the Specialist Teams (ChemCrow, MACE+ASE, RDKit, JARVIS/MatProj, Safety) as standalone agents; integrate them into the LangGraph topology only after each passes its eval suite. Do not build the full 25-agent topology on day 1 — build the topology *as* the specialists mature.

---

## 20. References (consolidated URLs)

**AutoGen / Microsoft Agent Framework:**
- https://www.microsoft.com/en-us/research/blog/autogen-v0-4-reimagining-the-foundation-of-agentic-ai-for-scale-extensibility-and-robustness
- https://devblogs.microsoft.com/autogen/autogen-reimagined-launching-autogen-0-4
- https://microsoft.github.io/autogen/stable//user-guide/core-user-guide/design-patterns/group-chat.html
- https://github.com/microsoft/autogen
- https://learn.microsoft.com/en-us/agent-framework/migration-guide/from-autogen
- https://alexbevi.com/blog/2026/06/18/two-lineages-one-framework-how-autogen-and-semantic-kernel-became-the-microsoft-agent-framework
- https://docs.ag2.ai

**LangGraph:**
- https://www.langchain.com/blog/langgraph
- https://docs.langchain.com/oss/python/langgraph/overview
- https://docs.langchain.com/oss/python/langgraph/interrupts
- https://abstractalgorithms.dev/from-langchain-to-langgraph-when-agents-need-state-machines
- https://shafiqulai.github.io/blogs/blog_13.html

**CrewAI:**
- https://docs.crewai.com/v1.15.2/en/learn/hierarchical-process
- https://docs.crewai.com/v1.15.1/en/learn/sequential-process
- https://callsphere.ai/blog/crewai-process-types-sequential-hierarchical-consensual-workflows
- https://docs.crewai.com/v1.14.7/en/concepts/tasks

**MetaGPT:**
- https://arxiv.org/abs/2308.00352
- https://github.com/foundationagents/metagpt
- https://www.ibm.com/think/topics/metagpt
- https://www.infoq.com/news/2023/08/metagpt-agent-collaboration

**Anthropic:**
- https://www.anthropic.com/engineering/building-effective-agents
- https://www.anthropic.com/engineering/multi-agent-research-system
- https://resources.anthropic.com/hubfs/Building%20Effective%20AI%20Agents-%20Architecture%20Patterns%20and%20Implementation%20Frameworks.pdf
- https://fountaincity.tech/resources/blog/anthropic-multi-agent-blueprint-production

**OpenAI:**
- https://github.com/openai/swarm
- https://openai.com/index/new-tools-for-building-agents
- https://openai.github.io/openai-agents-python
- https://www.botonomy.ai/blog/agentic-ai/open-ai-agents-sdk
- https://www.madebyagents.com/frameworks/openai-agents

**Google A2A / ADK:**
- https://adk.dev/a2a
- https://www.deeplearning.ai/courses/a2a-the-agent2agent-protocol
- https://cloud.google.com/blog/products/ai-machine-learning/unlock-ai-agent-collaboration-convert-adk-agents-for-a2a
- https://dev.to/jnth/google-agent-development-kit-adk-introduction-4-google-adk-and-a2a-vs-mcp-and-traditional-apis-3id7

**Scientific agents:**
- Coscientist: https://www.nature.com/articles/s41586-023-06792-0 ; https://engineering.cmu.edu/news-events/news/2023/12/20-ai-coscientist.html
- ChemCrow: https://www.nature.com/articles/s42256-024-00832-8 ; https://arxiv.org/abs/2304.05376
- ProtAgents: https://arxiv.org/abs/2402.04268
- MatAgent: https://iclr.cc/virtual/2025/10000087
- MARS: https://www.cell.com/matter/abstract/S2590-2385(25)00620-4 ; https://phys.org/news/2026-01-multi-agent-ai-robots-automate.html ; https://arxiv.org/html/2511.01594

**Patterns / state / reasoning:**
- Blackboard: https://arxiv.org/abs/2510.01285 ; https://github.com/NirDiamant/Agent_Memory_Techniques/blob/main/all_techniques/22_multi_agent_shared_memory/multi_agent_shared_memory.ipynb ; https://rajatpandit.com/agentic-ai/the-blackboard-architecture
- Multi-agent architecture guide: https://www.openlayer.com/blog/post/multi-agent-system-architecture-guide
- Reasoning patterns: https://theaiengineer.substack.com/p/the-4-single-agent-patterns ; https://servicesground.com/blog/agentic-reasoning-patterns ; https://www.ibm.com/think/topics/agentic-reasoning ; https://www.openlegion.ai/en/learn/ai-agent-planning
- Conflict resolution: https://arxiv.org/html/2410.04663v1 ; https://tianpan.co/blog/2026-05-02-multi-agent-conflict-resolution-disagreement-patterns ; https://aclanthology.org/2025.ijcnlp-long.90.pdf
- Failure modes: https://arxiv.org/pdf/2503.13657 ; https://medium.com/@rakesh.sheshadri44/the-dark-psychology-of-multi-agent-ai-30-failure-modes-that-can-break-your-entire-system-023bcdfffe46 ; https://dev.to/gabrielanhaia/the-5-failure-modes-of-multi-agent-systems-nobody-warns-you-about-2fml ; https://galileo.ai/blog/multi-agent-ai-failures-prevention ; https://papers.ssrn.com/sol3/Delivery.cfm/6520258.pdf?abstractid=6520258 ; https://futureagi.substack.com/p/why-do-multi-agent-llm-systems-fail
- Cost control: https://medium.com/@roanmonteiro/token-engineering-how-to-cut-llm-costs-by-70-90-without-sacrificing-quality-e16d6f9ab356 ; https://www.mckinsey.com/capabilities/quantumblack/our-insights/is-that-ai-agent-worth-it-agentic-economics-and-the-modern-operating-model ; https://www.digitalapplied.com/blog/llm-model-routing-2026-cost-quality-optimization-engineering-guide ; https://www.solo.io/blog/building-real-time-ai-cost-controls-with-agentgateway
- Observability: https://www.braintrust.dev/articles/best-llm-tracing-tools-2026 ; https://www.langchain.com/langsmith/observability ; https://www.digitalapplied.com/blog/agent-observability-platforms-langsmith-langfuse-arize-2026 ; https://openobserve.ai/blog/llm-observability-tools ; https://mlflow.org/articles/best-llm-tracing-tools-for-multi-agent-systems-in-2026
- Production: https://hugobowne.substack.com/p/practical-lessons-from-750-real-world ; https://github.com/themanojdesai/genai-llm-ml-case-studies ; https://www.zenml.io/blog/llmops-lessons-learned-navigating-the-wild-west-of-production-llms ; https://arxiv.org/html/2512.04123v1 ; https://www.fiddler.ai/blog/lessons-building-agentic-systems
- Topology: https://bludiesel.ai/blog/multi-agent-topology-hierarchical-flat ; https://www.ibm.com/think/topics/hierarchical-ai-agents ; https://arxiv.org/html/2508.12683 ; https://www.confluent.io/blog/event-driven-multi-agent-systems ; https://atlan.com/know/multi-agent-coordination-patterns
- Router/specialists/verifier/critic: https://arxiv.org/html/2605.08686v1 ; https://dev.to/wassimchegham/4-design-patterns-that-make-ai-agents-actually-reliable-lgc ; https://pub.towardsai.net/router-based-agents-the-architecture-pattern-that-makes-ai-systems-scale-a9cbe3148482 ; https://blog.n8n.io/ai-agent-architecture-patterns
