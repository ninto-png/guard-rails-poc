# DevLift: Engineering an AI DevOps System.

Modern DevOps is no longer about provisioning infrastructure or writing Terraform.

It's about **coordinating intent** across infrastructure, observability, cost, security, and approvals—continuously, across environments, with minimal human friction.

Every meaningful DevOps action today is a workflow:

- Permissions and policies must be satisfied
- Infrastructure configuration must be generated
- Observability must be attached
- Cost impact must be understood
- Execution must be tracked and auditable

Most teams still solve this with humans acting as the glue between tools.

**DevLift exists to remove that glue.**

<aside>

**DevLift** is an **AI DevOps platform** designed to operate like a real DevOps team—understanding intent, coordinating tools, enforcing policies, and executing workflows safely across infrastructure, observability, and cost.

</aside>

That product experience—***"talk to DevLift, get DevOps done"***—is possible because of the AI system underneath.

This post explains how that system is engineered.

---

## **DevOps as an Intent-Driven Coordination Problem**

A production-grade system must:

- Understand what a user is trying to achieve, not just what they typed
- Reason across multiple domains (infra, monitoring, cost)
- Manage state across multi-step workflows
- Enforce permissions and policies
- Integrate with real tools.
- Evaluate outcomes continuously

AI agents—when engineered correctly—are a natural fit for this problem.

---

## **An AI-First Approach: Agents Reason, Tools Execute.**

DevLift is built around **AI agents** that reason about intent and coordinate actions, while **tools perform execution under strict control**.

Users interact with DevLift via:

- **Sage**—AI Cloud Architect
- **Iris**—AI Observability Specialist
- **Finly**—AI FinOps Manager

Architecturally, these are not independent systems. They are **agents of the same orchestration engine**, differentiated by:

- Domain context
- Tool access
- Evaluation criteria

The guiding principle is simple:

> **LLMs reason and plan.**
> 

> **Tools execute.**
> 

> **The platform controls and evaluates.**
> 

---

## Stateful Multi-Agent Orchestration

DevOps workflows are not request–response interactions.

They branch.

They pause for approval.

They accept corrections.

They retry and resume.

DevLift uses a stateful multi-agent orchestration framework built on **LangGraph**. Agents operate over a shared execution state using nodes, tools, and transitions to handle:

- Complex workflows
- User interactions
- Multi-agent coordination

At the centre is a conversational graph with shared execution state that persists across the entire lifecycle of a request. Intent interpretation, planning, policy checks, execution, and response handling all operate against this shared state.

This enables:

<aside>

- Resumable workflows
- Mid-workflow corrections
- Retries without losing context
- Full audit-ability
</aside>

---

## Intent to Execution: How the System Flows

A typical interaction follows this sequence:

1. A user expresses intent (via chat or API).
2. The system initialises a workflow and shared state.
3. The appropriate agent context is selected.
4. Parameters are extracted and validated.
5. RBAC and policy constraints are enforced.
6. A plan is generated.
7. Execution is delegated to tools.
8. Results are evaluated.
9. A response is returned, refined, or escalated.

Each step is explicit.

Each transition is recorded.

Nothing “just happens.”

---

## **Functional Architecture**

<aside>

**This diagram represents the functional architecture of DevLift today.**

It shows how intent flows through orchestration, policy gates, tool execution, and response handling—backed by shared state and asynchronous execution.

</aside>

![WhatsApp Image 2026-01-28 at 11.21.06 PM.jpeg](DevLift%20Engineering%20an%20AI%20DevOps%20System/WhatsApp_Image_2026-01-28_at_11.21.06_PM.jpeg)

---

## Tools, MCP, and Execution Without Losing Control

An AI-first system without a protocol boundary quickly becomes ungovernable.

DevLift does **not** allow LLMs to directly invoke infrastructure APIs. All execution happens through a **protocol-driven tool layer**, aligned with an MCP-style architecture.

In practice, this means:

- Tools are exposed via dedicated services
- Inputs and outputs are typed and validated
- Authentication and retries live outside the model
- Capabilities are explicitly granted, not implied

From the model’s perspective, tools are *capabilities*, not endpoints.

The model proposes actions.

The protocol mediates.

The tools execute.

At this point, DevLift is no longer a chatbot.

It is a **control plane**.

![WhatsApp Image 2026-01-29 at 12.15.53 AM.jpeg](DevLift%20Engineering%20an%20AI%20DevOps%20System/WhatsApp_Image_2026-01-29_at_12.15.53_AM.jpeg)

---

## Evaluation as a First-Class System Capability

Execution alone is not sufficient.

Once an AI system is allowed to coordinate real-world infrastructure operations, its decisions must be observable and measurable.

DevLift treats evaluation as a **core architectural capability**, not a safety after thought.

---

## Tracing and Feedback with Langfuse

All workflows are traced end-to-end using **Langfuse**.

Each trace captures:

- User message and interpreted intent
- LLM inputs and outputs
- Generated execution plans
- Tool invocations
- Execution outcomes
- User corrections and overrides

This creates a unified operational record connecting:

> intent → reasoning → execution → outcome
> 

Tracing enables:

- Debugging failed workflows
- Analysing low-confidence decisions
- Refining prompts and policies
- Building evaluation datasets
- Auditing system behaviour

Without tracing, evaluation is blind.

With tracing, learning becomes systematic.

### **LLM-as-a-Judge Across Development and Testing**

LLM-as-a-Judge is a technique where one model is used to systematically evaluate the outputs of another model against defined quality and alignment criteria.

Instead of relying only on human review or brittle assertions, DevLift uses LLM judges to measure the system.

---

### During Development (Design-Time Evaluation)

In development, LLM judges are applied over curated datasets of representative workflows.

They evaluate:

- Quality of intent interpretation.
- Correctness of tool selection
- Adherence to policy and RBAC constraints

This phase answers a foundational question:

> Does the system reason about DevOps workflows the way we expect it to?
> 

Design-time evaluation surfaces gaps in prompts, policies, and orchestration logic before any real execution occurs.

---

### During Testing (Regression and Scenario Evaluation)

Before changes reach production, structured evaluation suites are run against fixed scenario datasets.

These suites:

- Compare outputs across model and prompt versions
- Score responses against expected behaviour
- Detect semantic regressions that unit tests cannot capture

Testing focuses on repeatability and drift prevention rather than one-off correctness.

Behaviour becomes measurable, not anecdotal.

---

### In Production (Tracing and Observability)

In production, evaluation gives way to **tracing and monitoring**. DevLift samples execution traces at **configurable intervals** to observe how the system behaves in **real-world scenarios**, especially when new features are rolled out. Close monitoring and evaluation help us catch any abnormalities early.

This practice aid us in:

- Identify emerging failure patterns
- Refine evaluation datasets
- Tune prompts and policies
- Detect long-term drift
- Identify user sentiment.
- Rectify scenarios leading to wrong results and user abandonment.

---

## **User Feedback as a Learning Signal**

It is important for an AI system to listen to the user. DevLift provides explicit mechanisms for users to **give feedback** in real time. These signals are captured and tied back to execution traces and evaluation results to assess system performance.

Over time, this feedback improves:

- Intent interpretation
- Tool identification and execution
- Logical separation of concerns
- Clarification strategies
- Real time intervention if required.

The system learns operationally—grounded in real usage. 

---

![WhatsApp Image 2026-01-29 at 10.35.53 AM.jpeg](DevLift%20Engineering%20an%20AI%20DevOps%20System/WhatsApp_Image_2026-01-29_at_10.35.53_AM.jpeg)

---

## GitOps Pipeline

Intent without execution is only conversation.

Once a user’s infrastructure request is validated and approved, DevLift translates it into **real infrastructure changes**—configuration files, pull requests, and deployment workflows.

The pipeline operates in six stages:

1. **Queue Processing** — Fetch approved transactions with placement context (environment, region, account)
2. **File Resolution** — Determine target repositories and file paths based on infrastructure type
3. **Code Generation** — Generate infrastructure code (Terragrunt HCL, Dockerfiles, CI/CD pipelines)
4. **Commit Aggregation** — Group files by repository and branch for atomic commits
5. **Pull Request Creation** — Create PRs with automated descriptions and Atlantis integration
6. **State Recording** — Persist workflow state for audit-ability and recovery

> Each stage is recorded in the database before executing external operations.
> 
> 
> If GitHub fails mid-workflow, DevLift can recover and resume safely.
> 

### Multi-Repository Coordination

A single user request often spans multiple repositories:

- Infrastructure repository (Terragrunt HCL)
- Docker repository (Dockerfiles)
- Pipeline repository (CI/CD configurations)

DevLift aggregates changes intelligently:

> Files are grouped by (repository, base branch).
> 
> 
> One feature branch. One commit. One PR per repository.
> 

This prevents PR sprawl while preserving clear audit trails.

### Tenant-Specific Generation

Different organisations follow different infrastructure standards.

DevLift uses a **plugin-based generation architecture**:

- Each tenant can define custom generation components
- Components handle specific resource types (ECS, EKS, S3, DynamoDB, Kong, etc.)
- Default implementations provide baseline behavior
- Tenants can override naming conventions, file structures, and configuration patterns

The orchestration layer remains constant.

Execution adapts to each organisation.

---

### Atlantis Integration

Infrastructure PRs include auto-generated `atlantis.yaml` configurations:

- Each Terragrunt module becomes an Atlantis project
- Approval and merge requirements are enforced
- Workflows are routed by environment (dev, staging, prod)

> Atlantis manages the plan → approve → apply cycle.
> 
> 
> DevLift manages everything before and after.
> 

![WhatsApp Image 2026-01-29 at 2.33.59 PM.jpeg](DevLift%20Engineering%20an%20AI%20DevOps%20System/WhatsApp_Image_2026-01-29_at_2.33.59_PM.jpeg)

From natural language to running infrastructure—with full audit-ability at every step.

## Retrieval-Augmented Generation (RAG) for Advisory Intelligence

Devlift is not just a platform. It is practically your own personal cloud architect. Users can consult for guidance, recommendation and best practices.

Users can ask questions such as:

- *Which instance type should I use for this workload?*
- *What networking setup fits this service?*
- *Are there existing standards for this environment?*

While LLMs might be capable of answering generic questions, they wont be immune to knowledge cut off, or tenant specific practices. This is where RAG comes to our aid.

### Context-Aware Responses with Tenant Knowledge

If tenant-specific information is available, the agent retrieves:

- Internal best practices and architecture guidelines
- Approved infrastructure patterns
- Service catalogs and environment metadata
- Historical decisions and recommendations
- Reference tools follows MCP protocol providing uniformity across tools.

This context is provided to the LLM before generating a response.

If no relevant tenant data exists, the system falls back to **generic cloud and infrastructure knowledge**.

This ensures answers are:

- Organisation-aware when possible
- Fall back to general information for user to proceed.

![WhatsApp Image 2026-01-29 at 5.59.41 PM.jpeg](DevLift%20Engineering%20an%20AI%20DevOps%20System/WhatsApp_Image_2026-01-29_at_5.59.41_PM.jpeg)

## Guardrails: Input and Output Validation

An AI system that provisions infrastructure and provides recommendations must operate within strict boundaries.

<aside>

**Guardrails** validate both user inputs and agent outputs—ensuring safety at the boundaries of the system.

</aside>

### Input Guardrails
Validate requests before agent processing:
- **Injection Prevention** — Block prompt manipulation attempts
- **Content Moderation** — Filter inappropriate content
- **PII Protection** — Detect and redact sensitive data

### Output Guardrails
Validate responses before they reach users:
- **Hallucination Detection** — Verify recommendations against tenant knowledge base and approved patterns
- **Content Validation** — Ensure responses meet quality and safety standards
- **PII Redaction** — Remove any sensitive data that may have leaked into responses

> Every guardrail decision is logged. When uncertain, DevLift blocks and escalates—never proceeds silently.

---

**What This Architecture Enables**

Because the system is engineered this way, DevLift can:

- Turn natural language into auditable infrastructure changes
- Coordinate observability and cost alongside provisioning
- Adapt workflows mid-execution
- Surface confidence explicitly
- Improve continuously through feedback

---

DevLift is built on stateful multi-agent orchestration, protocol-driven tool execution, continuous evaluation, and real user feedback.

If your team is spending more time coordinating tools than solving problems, we should talk.