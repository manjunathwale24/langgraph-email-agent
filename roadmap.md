# FDE Learning Roadmap: Build One Enterprise AI Project

## Goal

Learn the practical skills required for a Forward Deployed Engineer
(FDE) by building one evolving, production-minded enterprise AI
application.

The project will grow in small, validated increments. Add one technology
or capability at a time, understand why it is needed, implement it, test
it, and only then move forward. Use an AI coding assistant throughout
the process, but make sure you can explain and debug every part of the
system.

------------------------------------------------------------------------

## 1. The continuous project

### Project: Enterprise AI Customer Support Workflow Platform

Build an AI-powered support platform that can:

-   Accept a customer question through an API.
-   Understand the request and decide what needs to happen.
-   Retrieve relevant knowledge when required.
-   Delegate work to specialized agents.
-   Call approved tools and enterprise systems.
-   Request human approval for sensitive actions.
-   Apply security and safety controls.
-   Record traces, metrics, and evaluation results.
-   Run reliably as a deployed service.

The initial version will be deliberately small. Production capabilities
will be added as the project evolves.

### Example request

A customer asks:

> "My invoice looks incorrect. Can you check the charges and create a
> support case if needed?"

The workflow may eventually:

1.  Receive the request.
2.  Classify the intent.
3.  Retrieve relevant billing policy.
4.  Ask a billing agent to inspect the issue.
5.  Use an approved billing or ticketing tool.
6.  Ask for human approval before a consequential action, if required.
7.  Return a clear response.
8.  Record the execution trace and evaluation data.

Use mock data and mock integrations initially. Connect real enterprise
systems only after the workflow and security model are understood.

------------------------------------------------------------------------

## 2. The build sequence

Follow this order. Each milestone should extend the same repository
rather than starting a new demo project.

  -------------------------------------------------------------------------
  Stage             Milestone          What you will      Validation before
                                       build              moving on
  ----------------- ------------------ ------------------ -----------------
  0                 Project foundation Python             App starts; tests
                                       environment, Git   run; repository
                                       repository,        is understandable
                                       dependencies,      
                                       README, project    
                                       structure          

  1                 LangGraph state    Typed state shared State can be
                                       across graph nodes created, updated,
                                                          and inspected

  2                 First node         A simple node that Unit test proves
                                       reads and updates  the state
                                       state              transition

  3                 Graph trigger and  START, node, END;  A request travels
                    flow               invoke the graph   through the graph

  4                 Conditional        Route requests     Tests cover each
                    routing            based on intent or route and
                                       state              fallback

  5                 Orchestrator agent An agent that      Decisions are
                                       decides which      observable and
                                       specialist or      tested
                                       action is needed   

  6                 Multi-agent        Specialist agents, Agents exchange
                    workflow           such as billing    structured
                                       and knowledge      results correctly
                                       agents             

  7                 Initial tool       Safe, local/mock   Tool input,
                    calling            tools called from  output, and
                                       the graph          errors are
                                                          validated

  8                 MCP client         Connect the graph  The agent can
                    integration        to an MCP server   discover and call
                                                          an allowed MCP
                                                          tool

  9                 Custom MCP server  Build and expose   A separate MCP
                                       your own MCP tools client can call
                                                          the server

  10                Langfuse           Trace graph runs,  A complete
                    observability      model calls,       request can be
                                       tools, latency,    inspected
                                       and errors         end-to-end

  11                FastAPI service    Expose the graph   API tests cover
                                       through HTTP       success,
                                       endpoints          validation, and
                                                          failures

  12                Production API     Pydantic schemas,  API behaves
                    behavior           async behavior,    correctly under
                                       streaming,         concurrent
                                       sessions, and      requests
                                       request IDs        

  13                Guardrails         Input/output       Unsafe or
                                       checks, tool       unauthorized
                                       permissions,       actions are
                                       approval gates,    blocked
                                       and policy         
                                       enforcement        

  14                Infrastructure as  Define application Infrastructure
                    Code               infrastructure in  can be planned
                                       Terraform or an    and reproduced
                                       equivalent IaC     
                                       tool               

  15                Step Functions     Add outer          Retries, waits,
                                       business-process   parallel work,
                                       orchestration      and approvals
                                       where needed       behave as
                                                          designed

  16                Production         Add real systems   Integration tests
                    integrations       such as ticketing, cover auth, rate
                                       CRM, knowledge, or limits, timeouts,
                                       billing APIs       and errors

  17                Containerization   Docker image,      A deployed
                    and deployment     registry, runtime, environment
                                       networking,        passes smoke
                                       secrets, logging   tests

  18                AgentCore          Evaluate AgentCore Document what
                    extension          Runtime, Gateway,  AgentCore
                                       Identity, Memory,  replaces or adds
                                       and Policy where   to the
                                       appropriate        architecture

  19                Evaluation         Dataset,           Quality is
                    framework          evaluation script, measured
                                       metrics,           consistently
                                       regression checks, across versions
                                       and reports        

  20                Production         Load, reliability, A release
                    readiness          security, cost,    checklist is
                                       monitoring,        satisfied
                                       runbooks, and      
                                       handover           
  -------------------------------------------------------------------------

Do not treat the table as a race. Some milestones may take multiple
learning sessions.

------------------------------------------------------------------------

## 3. Detailed learning plan

### Stage 0 --- Project foundation

**Learn** - Python project structure and virtual environments. -
Dependency management. - Git basics and meaningful commits. -
Configuration through environment variables. - Logging and basic
testing.

**Build** - Create the repository. - Create a virtual environment. - Add
a minimal application entry point. - Add a README explaining the project
and how to run it. - Add a basic test command.

**Deliverables** - Working repository. - Setup instructions. - Initial
architecture sketch. - Dependency list.

**Do not do yet** - Do not start with a large agent, real customer data,
or a complex cloud deployment. - Do not add FastAPI, Step Functions, or
AgentCore before there is a graph worth exposing or deploying.

### Stage 1 --- LangGraph fundamentals

Learn and implement one concept at a time:

1.  State: what information moves through the workflow?
2.  Nodes: what does each processing step do?
3.  Edges: what happens next?
4.  START and END: where does execution begin and finish?
5.  Conditional edges: how does the graph choose a path?
6.  Orchestrator: how does the system decide which capability is needed?
7.  Specialist agents: how can work be delegated?
8.  Tool calling: how can an agent use a controlled capability?
9.  MCP: how can tools be exposed through a standard protocol?
10. Custom MCP server: how do you build and operate your own tool
    server?

**Key design principle:** keep business logic, state definitions, tool
implementations, and graph wiring separate. Avoid putting the entire
application in one large file once the concepts are understood.

**Deliverables** - A working LangGraph workflow. - Unit tests for nodes
and routing. - A graph diagram. - Example inputs and outputs.

### Stage 2 --- Observability with Langfuse

Add observability after the graph has meaningful execution paths.

Track: - Request and trace IDs. - Graph and node execution. - Model
calls and token usage where available. - Tool calls and results. -
Latency and errors. - Relevant metadata, without logging secrets or
unnecessary sensitive data.

**Deliverables** - A trace for a complete request. - A way to
investigate a failed node or tool call. - A short note describing what
is and is not logged.

### Stage 3 --- FastAPI

FastAPI is the service boundary between the agent workflow and other
applications.

For example, an Angular frontend, another backend, or an integration can
send an HTTP request to FastAPI. FastAPI validates the request and
invokes the LangGraph workflow.

Add: - Request and response schemas with Pydantic. - Health endpoint. -
Request ID propagation. - Error handling. - Async execution where
appropriate. - Streaming if the product experience requires it. -
Session or conversation handling if required by the use case.

**Deliverables** - API specification. - API tests. - Example request and
response. - Clear separation between API code and graph code.

### Stage 4 --- Guardrails and security

Treat security as a layered design, not as one prompt instruction.

Add controls at the relevant boundaries:

1.  **Input checks:** validate size, format, and allowed request types.
2.  **Prompt-injection defenses:** treat retrieved documents and tool
    output as untrusted data; do not let them override system policy.
3.  **Output checks:** screen or validate responses before returning
    them.
4.  **Tool authorization:** allow only explicitly approved tools and
    operations.
5.  **Parameter validation:** validate tool arguments against strict
    schemas.
6.  **Least privilege:** give each service and tool only the permissions
    it needs.
7.  **Human approval:** require approval for sensitive or irreversible
    actions.
8.  **Audit trail:** record who or what initiated an action and its
    outcome.
9.  **Secrets management:** keep credentials out of source code,
    prompts, and logs.

For an AWS implementation, evaluate the appropriate combination of: -
Amazon Bedrock Guardrails for supported input and output safeguards. -
AgentCore Gateway and Policy capabilities for governed tool access,
where applicable. - IAM for AWS identity and permissions. -
Application-level authorization and validation. - Human approval
workflows for consequential operations.

Do not assume a guardrail product replaces application authorization,
IAM, or careful tool design. Verify the exact capabilities and
enforcement points for the services and versions you deploy.

**Deliverables** - Threat model. - Tool permission matrix. - Guardrail
test cases. - Approval flow for sensitive actions. - Security and audit
notes.

### Stage 5 --- Infrastructure as Code

Use IaC to make environments repeatable and reviewable.

Learn: - Resources, variables, outputs, and modules. - Environment
separation. - State management. - Secrets and IAM policies. -
Plan/review/apply workflow. - Safe changes and rollback considerations.

**Deliverables** - Infrastructure code. - Environment configuration. -
Deployment instructions. - A documented plan/apply process.

### Stage 6 --- Step Functions

Use Step Functions for outer business workflows that need durable,
long-running coordination.

A useful distinction:

-   **LangGraph:** coordinates the reasoning and agent steps inside the
    AI workflow.
-   **Step Functions:** coordinates the broader AWS business process,
    such as waiting for approval, retrying an external process, running
    parallel tasks, or coordinating multiple services.

Do not add Step Functions just because the project uses agents. Add it
when the business process benefits from durable workflow orchestration
beyond a single graph invocation.

**Deliverables** - State machine definition. - Retry and timeout
strategy. - Failure and recovery behavior. - Human approval or
wait-state example, if relevant.

### Stage 7 --- Production integrations

Replace mock tools gradually with real integrations.

Potential systems: - Ticketing system. - CRM. - Billing or order
service. - Enterprise knowledge source. - Notification service.

For every integration, document: - Business purpose. - API contract. -
Authentication method. - Required permissions. - Rate limits. - Timeout
and retry behavior. - Idempotency requirements. - Error mapping. -
Logging and audit requirements. - Test strategy.

Start with one integration. Validate it before adding another.

### Stage 8 --- Deployment and AgentCore

First deploy a conventional version of the application so you understand
the underlying runtime, networking, identity, logs, and operational
responsibilities.

Possible AWS building blocks, selected according to requirements: -
Docker. - Amazon ECR. - ECS/Fargate or another suitable compute
runtime. - Application Load Balancer or API Gateway, where
appropriate. - IAM. - Secrets Manager. - CloudWatch. - VPC and
networking controls.

Then evaluate Amazon Bedrock AgentCore capabilities such as Runtime,
Gateway, Identity, Memory, and Policy. Decide based on concrete needs
rather than adopting every service by default.

**Deliverables** - Deployment architecture. - Container image. -
Environment configuration. - Smoke tests. - Logs and operational
dashboard. - Rollback procedure. - AgentCore fit/gap assessment.

### Stage 9 --- Evaluation and quality engineering

Define what "good" means during discovery and requirements work. Build
the automated evaluation framework after the application has enough
behavior to measure.

Create a versioned evaluation dataset with representative cases,
including: - Normal requests. - Ambiguous requests. - Missing
information. - Irrelevant or conflicting knowledge. - Prompt-injection
attempts. - Unauthorized tool requests. - Tool failures and timeouts. -
Requests requiring human approval.

Potential evaluation dimensions: - Task completion. - Answer correctness
and groundedness. - Retrieval relevance. - Tool selection and tool
argument correctness. - Policy and authorization compliance. - Refusal
behavior. - Latency. - Cost. - Reliability.

Define a scoring rubric and acceptance thresholds for the use case. Do
not rely on one overall LLM-judge score. Combine automated checks,
deterministic assertions, human review, and model-based evaluation as
appropriate.

**Build** - Evaluation dataset. - Evaluation runner script. - Evaluators
and metrics. - Regression report. - CI check for critical regressions. -
Load and failure tests.

**Deliverables** - Evaluation standards. - Reproducible evaluation
results. - Known limitations. - Release acceptance criteria.

------------------------------------------------------------------------

## 4. FDE skills to practice throughout the project

An FDE does more than write application code. Practice the
customer-facing engineering process alongside implementation.

  -----------------------------------------------------------------------
  FDE activity            What to do              Artifact to produce
  ----------------------- ----------------------- -----------------------
  Discovery               Understand the          Discovery notes
                          customer's workflow,    
                          users, pain points, and 
                          desired outcome         

  Requirements            Separate functional,    Requirements document
                          non-functional,         
                          security, and           
                          operational             
                          requirements            

  Process mapping         Map the current         Workflow diagram
                          workflow and the        
                          proposed AI-assisted    
                          workflow                

  Data assessment         Identify sources,       Data assessment
                          formats, ownership,     
                          access, quality, and    
                          freshness               

  Architecture            Explain components,     HLD and LLD
                          boundaries, data flow,  
                          and trade-offs          

  Security                Identify threats,       Threat model
                          permissions, sensitive  
                          data, and approval      
                          needs                   

  Implementation          Build in small          Working increments
                          increments and validate 
                          with users              

  Integration             Connect customer        Integration
                          systems safely and      specifications
                          reliably                

  UAT                     Test real scenarios     UAT plan and results
                          with customer           
                          stakeholders            

  Deployment              Make the solution       Deployment guide
                          reproducible and        
                          supportable             

  Operations              Explain monitoring,     Runbook and SOP
                          failure handling, and   
                          escalation              

  Handover                Transfer knowledge and  Handover document
                          ownership               
  -----------------------------------------------------------------------

### Questions to ask a customer

**Business and workflow** - What problem are we solving? - Who performs
this task today? - What starts the workflow? - What are the expected
outcomes? - Which steps are mandatory, optional, or approval-based? -
What happens when the process fails?

**Data** - Which systems contain the required information? - Who owns
each source? - How fresh must the data be? - Are there access
restrictions or sensitive fields? - How are conflicting or missing
records handled?

**Security and governance** - Who is allowed to use the solution? -
Which actions may the agent perform? - Which actions require approval? -
What must be logged for audit? - What data must never be sent to a model
or external service?

**Quality and operations** - What does a successful result look like? -
What errors are unacceptable? - What latency is acceptable? - What
volume and peak load should be supported? - Who monitors and supports
the system after launch?

------------------------------------------------------------------------

## 5. Suggested repository structure

Start small and let the structure grow with the project. This is a
target structure, not a requirement to create every folder on day one.

``` text
enterprise-support-agent/
├── app/
│   ├── agents/
│   ├── graphs/
│   ├── nodes/
│   ├── state/
│   ├── tools/
│   ├── mcp/
│   ├── orchestration/
│   ├── api/
│   ├── security/
│   └── integrations/
├── evaluations/
│   ├── datasets/
│   ├── evaluators/
│   ├── metrics/
│   └── run_evaluation.py
├── observability/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── evaluation/
├── infrastructure/
│   ├── terraform/
│   └── step_functions/
├── deployment/
│   └── docker/
├── docs/
│   ├── discovery.md
│   ├── requirements.md
│   ├── HLD.md
│   ├── LLD.md
│   ├── API.md
│   ├── SECURITY.md
│   ├── RUNBOOK.md
│   └── UAT.md
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

Never commit `.env` files, API keys, access tokens, customer secrets, or
production data.

------------------------------------------------------------------------

## 6. How to use an AI coding assistant at every milestone

Use the assistant as a pair programmer and tutor, not as a substitute
for understanding.

### Reusable implementation prompt

Copy this prompt at the start of each milestone and replace the
milestone description:

``` text
We are building one continuous enterprise AI customer-support workflow
platform to learn practical Forward Deployed Engineering skills.

Current milestone:
[Describe exactly one milestone.]

Before changing code:
1. Inspect the existing repository and explain its current architecture.
2. Explain why this component is needed and what problem it solves.
3. Explain how it connects to the components already implemented.
4. List the files you intend to create or modify and why.
5. Identify assumptions, risks, and relevant design choices.

Implementation rules:
1. Implement only this milestone. Do not jump ahead.
2. Keep the design simple and maintainable.
3. Use type hints, input validation, clear errors, and appropriate logging.
4. Add or update tests.
5. Update the README or relevant documentation.
6. Do not introduce extra frameworks or services without explaining why.
7. Never hardcode credentials or secrets.
8. Preserve existing working behavior.

After implementation:
1. Explain the code step by step.
2. Show how to run it and how to run its tests.
3. Explain expected output and common failure modes.
4. Give me a small exercise to verify that I understand it.
5. List what is complete and what remains.
6. Stop and wait for my validation before moving to the next milestone.
```

### Rules for working with generated code

-   Ask for a plan before asking for implementation.
-   Make one meaningful change at a time.
-   Read every changed file.
-   Run the tests yourself.
-   Ask the assistant to explain unfamiliar code.
-   Ask it to diagnose failures from actual error output.
-   Commit after a milestone passes.
-   Do not accept code you cannot explain at a high level.
-   Keep a record of decisions and lessons in the repository.

------------------------------------------------------------------------

## 7. Definition of done for each milestone

A milestone is complete only when:

-   [ ] The feature works locally.
-   [ ] You can explain why it exists.
-   [ ] You can explain the main execution path.
-   [ ] Tests cover the expected behavior.
-   [ ] Failure behavior has been considered.
-   [ ] Documentation is updated.
-   [ ] No secrets or sensitive data are committed.
-   [ ] The change is committed to Git.
-   [ ] You can demonstrate it with a small example.

Do not move on simply because the code was generated.

------------------------------------------------------------------------

## 8. Learning and project tracker

Update this table in the repository as you progress.

  Milestone                              Status        Evidence / notes
  -------------------------------------- ------------- ------------------
  0\. Project foundation                 Not started   
  1\. LangGraph state                    Not started   
  2\. First node                         Not started   
  3\. Graph trigger and flow             Not started   
  4\. Conditional routing                Not started   
  5\. Orchestrator agent                 Not started   
  6\. Multi-agent workflow               Not started   
  7\. Initial tool calling               Not started   
  8\. MCP client integration             Not started   
  9\. Custom MCP server                  Not started   
  10\. Langfuse observability            Not started   
  11\. FastAPI service                   Not started   
  12\. Production API behavior           Not started   
  13\. Guardrails and security           Not started   
  14\. Infrastructure as Code            Not started   
  15\. Step Functions                    Not started   
  16\. Production integrations           Not started   
  17\. Containerization and deployment   Not started   
  18\. AgentCore extension               Not started   
  19\. Evaluation framework              Not started   
  20\. Production readiness              Not started   

Suggested status values: `Not started`, `In progress`, `Blocked`,
`Validated`, `Revisit`.

------------------------------------------------------------------------

## 9. First milestone: project foundation

Start with only the following:

1.  Create a Git repository named `enterprise-support-agent`.
2.  Create and activate a Python virtual environment.
3.  Add a minimal project structure.
4.  Add a README with the project goal and setup instructions.
5.  Add a minimal Python entry point.
6.  Add a basic test and confirm it runs.
7.  Make the first Git commit.

Do not add LangGraph, FastAPI, Langfuse, AWS services, or an LLM call
until the foundation is working.

**The next milestone is LangGraph state.** At that point, define the
information that must travel through the customer-support workflow
before writing the first node.

------------------------------------------------------------------------

## 10. Architecture principles to remember

-   Build for a real business workflow, not for a technology checklist.
-   Keep the first version small and use mock integrations.
-   Separate the graph, API, tools, integrations, security, and
    infrastructure.
-   Treat retrieved content and tool output as untrusted input.
-   Enforce authorization outside the model; a prompt is not an
    access-control system.
-   Use LangGraph for the agent's internal workflow and Step Functions
    when a broader durable business process needs it.
-   Add observability before the system becomes difficult to debug.
-   Define quality standards early; automate evaluation once there is
    behavior to measure.
-   Deploy only after local tests, security checks, and operational
    requirements are understood.
-   Choose services based on customer requirements and measurable needs,
    not because they are fashionable.

**The objective is not merely to learn LangGraph, FastAPI, MCP, or AWS.
It is to learn how to discover a customer problem, design a solution,
build it, integrate it, secure it, deploy it, evaluate it, and hand it
over as a dependable system.**
