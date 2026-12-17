# AURA – AI Unified Reasoning Assistant – Complete Project Documentation

**Document type:** Master technical documentation  
**Project classification:** Demo and learning project; not production-ready  
**Repository:** https://github.com/satya66123/AURA

## Contents
1. Introduction and Project Summary
2. Technology Stack and Environment
3. System Architecture
4. Application Features and User Guide
5. AI Provider Integration and Configuration
6. Model Context Protocol (MCP)
7. AI Agents, Tool Calling, and Workflows
8. RAG and Knowledge Integration
9. Data, Persistence, and Privacy
10. Testing, Validation, and Quality
11. Installation and Setup
12. Troubleshooting
13. Repository Documentation and Maintenance
14. Completed Roadmap and Project Status
15. Demonstration Script and Learning Outcomes
16. Glossary
17. References and Project Links

# 1. Introduction and Project Summary

## Purpose

- AURA is a demo and learning platform built to explore the integration of large language models (LLMs), Model Context Protocol (MCP), AI-agent reasoning, tool calling, multi-step workflows, and retrieval-augmented generation (RAG).

- It provides a unified Streamlit application and backend components through which these concepts can be studied and demonstrated together.

- AURA is explicitly a learning and demonstration project. It is not represented as production-ready software.

## Goals

- Integrate multiple AI providers behind a common provider-oriented interface.

- Learn MCP client/server concepts, capability registration, tool discovery, schema handling, and tool execution.

- Build agent foundations for reasoning, tool selection, result processing, and workflows.

- Implement a document-to-vector retrieval pipeline and use retrieved context for response generation.

- Demonstrate the capabilities through a unified application, automated tests, and project documentation.

## Scope boundaries

- This documentation describes the recorded implementation and demonstrations. It distinguishes implemented behavior from limitations and future integration work.

- Exact class signatures, REST endpoints, deployment guarantees, authentication, and production service-level objectives are not specified here because they are not established by the available project records.

# 2. Technology Stack and Environment

## Core stack

- Language/runtime: Python 3.11.4.

- Application interface: Streamlit.

- AI providers integrated in the project: Ollama, OpenAI, Anthropic, and Gemini.

- Default local chat model: qwen2.5:1.5b.

- Embedding model: nomic-embed-text:latest.

- MCP: MCP Python SDK 1.30.0 and FastMCP.

- Vector storage and retrieval: ChromaDB.

- Document extraction: pypdf.

- Testing: Pytest and unittest.mock.

- Persistence: local JSON files for applicable application and conversation data.

- Source control: Git and GitHub.

## Development environment

- Operating system context used during development: Windows.

- Shell: Windows PowerShell 5.1.

- Python environment: project-local .venv virtual environment.

- Repository: https://github.com/satya66123/AURA

- Local development directory recorded by the project owner: C:\Users\user\PycharmProjects\AURA.

## Provider notes

- Ollama is used for local model execution and embeddings in the demonstrated configuration.

- OpenAI, Anthropic, and Gemini provider integrations are present. Cloud provider execution depends on valid credentials, model availability, network access, and account-level usage or billing.

- OpenAI authentication and model discovery were previously verified, but live generation was blocked at that time by unavailable API credits.

# 3. System Architecture

## Logical architecture

- User → Streamlit UI → application services and managers → provider / agent / RAG workflows → response formatting and presentation.

- The provider layer separates provider selection and model access from higher-level application behavior.

- The MCP client connects to an MCP server using a configured transport. It initializes a session, discovers capabilities, reads tool schemas, sends tool calls, and receives results.

- The agent layer represents requests, reasoning decisions, instructions, tool-selection results, and workflow execution.

- The RAG layer accepts documents, extracts and processes text, chunks content, creates embeddings, stores vectors, retrieves relevant chunks, builds context, and requests a response through the existing LLM service.

## Major logical components

- Streamlit application: user-facing pages and controls for chat, provider/model selection, conversation handling, and MCP management.

- Provider integration: common access to supported AI providers and model selection.

- MCP client/server: capability registration and discovery, session handling, tool schemas, execution, and result formatting.

- Agent foundation: agent configuration, reasoning request/decision structures, instructions, lifecycle, tool selection, and workflow components.

- Knowledge and RAG: document ingestion, text processing, embeddings, ChromaDB storage, similarity retrieval, metadata filtering, ranking, context construction, and source attribution.

- Persistence: JSON-based storage for application data where implemented; ChromaDB for vector data.

## Architecture cautions

- The MCP management interface includes state-management controls; those controls do not independently launch real server processes or establish every live transport connection.

- Some agent components consume supplied tool definitions or injected runners rather than automatically connecting to a live MCP server themselves.

- The backend agent and RAG capabilities are not fully unified into every Streamlit chat interaction.

# 4. Application Features and User Guide

## Application startup

- Open PowerShell in the AURA repository root.

- Use the project virtual environment Python to launch Streamlit:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

- Open the local URL printed by Streamlit in the terminal. The default local address is commonly http://localhost:8501.

## Main application areas demonstrated

- Home: application identity, project description, current phase/project status, and learning information.

- Chat: start conversations, submit messages, view responses, and use the configured provider/model selection.

- Conversation management: create conversations, view history, switch between conversations, and delete conversations; persistence is handled by the implemented JSON-based UI workflow.

- Provider/model selection: choose from supported providers and available/configured models using the application’s provider/model management.

- MCP Management: inspect MCP-related client/server information, capabilities, tools, resources, prompts, and session-oriented state.

## Typical user workflow

- Start the Streamlit application.

- Choose a provider and model supported by the current environment.

- Open or create a conversation and submit a prompt.

- Review the assistant response and conversation history.

- For MCP demonstrations, run the configured MCP server/client demonstration workflow and inspect discovered tool definitions and execution results.

- For RAG demonstrations, ingest supported knowledge documents through the implemented knowledge workflow, then run retrieval and response generation using the stored collection.

## User expectations

- Cloud provider calls may fail when credentials, network access, model permissions, or account credits are unavailable.

- Local Ollama workflows require Ollama to be installed and running, with the required models pulled locally.

- Exact UI labels may evolve; this guide describes the demonstrated feature areas rather than asserting fixed pixel-level layouts.

# 5. AI Provider Integration and Configuration

## Supported providers

- Ollama: local model discovery and text generation; configured default chat model qwen2.5:1.5b.

- OpenAI: provider integration and model discovery; live generation previously blocked by no remaining API credits.

- Anthropic: provider integration, model discovery, and message generation.

- Gemini: provider integration, model discovery, and content generation.

## Configuration principles

- Keep credentials outside source code and do not commit secrets to Git.

- Use the project’s existing environment/configuration mechanism and the variable names documented in the repository configuration files.

- Verify provider credentials and model access independently when diagnosing failures.

- Confirm Ollama is running and the configured local model is available before using local inference.

- Do not assume every provider offers identical model capabilities or native tool-calling behavior.

## Provider abstraction

- ProviderFactory selects the provider implementation.

- ModelManager retrieves provider models and configured defaults.

- LLMService validates prompts/model names and coordinates provider responses.

- These component descriptions are conceptual summaries of the implemented responsibilities; consult the source code for exact method signatures and supported arguments.

# 6. Model Context Protocol (MCP)

## Concepts

- MCP provides a structured way for an AI application to communicate with external capability servers.

- An MCP host/application can use an MCP client to communicate with an MCP server.

- Servers can expose tools, resources, and prompts.

- Transport determines how client and server communicate. A live STDIO workflow was demonstrated in AURA.

## AURA MCP implementation

- Phase 1 established MCP constants, architecture concepts, participant representation, lifecycle handling, and capability representations.

- The MCP client work added SDK-based client initialization, connection configuration, and session tracking.

- The custom server uses FastMCP and supports tool, resource, and prompt registration.

- The tool integration workflow uses an MCP ClientSession over STDIO to discover tools, retrieve descriptions/schemas, execute tools, and format results.

- Demonstrated tools included add_numbers and greet_user.

## Recorded demonstration

- add_numbers(10, 20) returned 30.0.

- greet_user("AURA") returned "Hello, AURA! Welcome to AURA."

- The MCP demonstration included server initialization, client connection, session initialization, tool discovery, schema retrieval, remote execution, and result formatting.

## MCP limitations

- The MCP management UI includes state-oriented controls that do not independently start/stop all live transports.

- Agent components that process supplied tool definitions or injected tool runners should not be mistaken for automatic live server discovery in every agent workflow.

- Live MCP communication is demonstrated by the dedicated MCP client/server integration path.

# 7. AI Agents, Tool Calling, and Workflows

## Agent foundations

- AIAgent and AgentConfig represent agent identity/configuration.

- ReasoningRequest and AgentDecision represent reasoning inputs and decisions.

- AgentReasoner, AgentInstructions, SystemPromptBuilder, and lifecycle structures support the foundational agent workflow.

## Tool calling components

- ToolSchema represents tool definitions and input schemas.

- ToolCall and ToolSelectionResult represent parsed tool-selection outcomes.

- ToolSelectionParser normalizes structured tool-selection responses.

- ToolResult and ToolResultProcessor represent and process tool execution outcomes.

## Agent–MCP integration

- An agent can optionally attach an MCP client.

- MCPToolDiscovery processes supplied tool definitions into agent-usable discovered-tool representations.

- LLMToolSelector uses the LLM service and prompt-based structured output to select tools.

- MCPToolWorkflow coordinates tool selection, an injected tool runner, result processing, and follow-up LLM prompting.

## Workflow types

- Sequential workflow: execute tools in order and stop on failure according to the workflow behavior.

- Conditional workflow: evaluate conditions such as equality, inequality, greater-than, less-than, and contains before executing a step.

- Multi-step reasoning: use the LLM service to produce a structured plan and validate the plan against available schemas.

- Conversation-aware workflow structures retain user, assistant, and tool messages and provide history operations.

## Important boundaries

- The tool-selection path documented here is prompt-based structured selection, not universal native provider function calling.

- Some agent workflow tests use mocked LLM services and injected tool runners; a passing unit test does not imply every workflow has been exercised against a live cloud provider and live MCP server in one end-to-end run.

- Earlier conversation-history foundations were in-memory; the unified application also has a JSON-based conversation persistence workflow. These are distinct implementation contexts.

# 8. RAG and Knowledge Integration

## RAG pipeline

- Document ingestion and validation.

- Text extraction from supported documents.

- Text cleaning and chunking.

- Embedding generation using the configured embedding model.

- Vector storage in ChromaDB with metadata.

- Similarity retrieval and metadata filtering.

- Retrieval ranking and context construction.

- Response generation through the existing LLMService with structured source attribution.

## Technology and data flow

- pypdf is used for PDF text extraction.

- Ollama is used for local embedding generation in the documented configuration.

- ChromaDB stores vectors and associated metadata for retrieval.

- Retrieved chunks are assembled into context supplied to the language model.

## Quality considerations

- RAG response quality depends on source-document quality, extraction success, chunk boundaries, embedding quality, retrieval settings, ranking, context size, and model output.

- Source attribution identifies retrieved material; it does not independently verify every statement in the generated answer.

- Retrieval settings were adjusted during the final demonstration to improve relevance.

# 9. Data, Persistence, and Privacy

## Persistence

- JSON-based persistence is used for applicable application and conversation data.

- ChromaDB is used for vector storage in the RAG workflow.

- Do not assume that every component shares one database or one unified persistence layer.

## Privacy and secrets

- Do not commit API keys, tokens, passwords, private documents, or personal data to the repository.

- Keep local environment files out of version control using the repository’s ignore configuration.

- Review document contents before ingestion; retrieved document text may be included in prompts sent to the selected AI provider.

- Use local Ollama when local inference is preferred, while remembering that application logs and storage still need appropriate local handling.

## Security scope

- The available project record does not establish production authentication, authorization, encryption-at-rest, tenant isolation, formal threat modeling, or hardened deployment controls.

- Treat AURA as a local demonstration environment. Do not expose it publicly or use it for sensitive production workloads without a separate security review and implementation.

# 10. Testing, Validation, and Quality

## Testing approach

- Pytest is used for automated tests.

- Unit tests cover individual provider, MCP, agent, tool, workflow, and RAG components.

- Integration tests cover selected interactions between components.

- Manual demonstrations were used to validate the Streamlit UI, MCP STDIO workflow, agent workflow, and RAG flow.

## Recorded milestones

- Phase 0: provider and basic LLM interaction tests were completed; OpenAI live generation was blocked by account credits at the time of testing.

- Phase 1: MCP client/server/tool integration regression milestones included 39, 54, and 76 passing tests at successive milestones.

- Phase 2: full regression milestone recorded 376 passing tests.

- Phase 3: full suite milestone recorded 585 passing tests.

- Phase 4: a full regression run recorded 779 passed in 38.13 seconds.

- Latest overall recorded regression run on 17 December 2026: 779 passed in 30.81 seconds.

## How to run tests

- From the repository root, activate the project virtual environment if desired.

- Run the complete test suite:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

- Use a focused test path when investigating one component, then rerun the full suite after changes.

- The 779 passed in 30.81 seconds result is the latest recorded result in the project notes; it is not claimed as a new test run performed while producing this documentation.

## Interpreting test results

- Unit tests using mocks validate local behavior and contracts, not external provider availability.

- Live integration tests may require Ollama, provider credentials, model downloads, network access, and available API credits.

- Keep test counts tied to their recorded run; do not add milestone counts together to infer a suite total.

# 11. Installation and Setup

## Prerequisites

- Python 3.11.x.

- Git.

- Access to the AURA GitHub repository.

- Ollama for the local-model workflows, with required chat and embedding models available.

- Provider credentials only for the cloud providers being used.

## Setup workflow

- Clone the repository:

```powershell
git clone https://github.com/satya66123/AURA
```

- Change into the repository directory:

```powershell
cd AURA
```

- Create a virtual environment:

```powershell
py -3.11 -m venv .venv
```

- Activate it in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

- Install project dependencies using the repository dependency file. The exact dependency filename should be confirmed in the current checkout (for example, requirements.txt if present):

```powershell
python -m pip install -r requirements.txt
```

- Configure provider settings using the environment/configuration template supplied by the repository. Do not invent variable names; follow the checked-in template.

- Start the application:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Setup notes

- If PowerShell blocks script activation, use the project interpreter directly as shown in the startup and test commands.

- Do not create or commit a real .env file containing secrets.

- Confirm the required Ollama models are installed before testing local chat or embeddings.

# 12. Troubleshooting

## Application will not start

- Confirm the terminal is in the repository root.

- Confirm .venv exists and Python 3.11 is available.

- Install dependencies from the repository’s current dependency file.

- Check the full terminal traceback and resolve the first missing dependency/import error.

## Ollama request fails

- Confirm the Ollama service is running.

- Check that the configured model name matches an installed model.

- Check the local Ollama base URL in the project configuration.

- Verify the chat model and embedding model separately.

## Cloud provider request fails

- Check that the correct API key is configured and loaded.

- Confirm model access and provider account status.

- Check network connectivity and provider rate/usage limits.

- An HTTP 429 or credit-related failure may be an account usage/billing issue rather than a local code defect.

## MCP tool is not discovered

- Confirm the MCP server starts successfully.

- Check the configured transport and server command.

- Confirm the tool is registered on the server and that the client session initializes.

- Inspect tool names and input schemas returned by discovery.

- Distinguish the live MCP client/server path from UI state controls and agent components that consume supplied definitions.

## RAG results are poor

- Check that document text extraction returned meaningful content.

- Review chunk size/overlap and metadata.

- Confirm the embedding model is available and consistent between indexing and querying.

- Review retrieval count, similarity results, filters, and ranking.

- Inspect the context passed to the LLM before attributing the issue to generation.

## Tests fail

- Run the failing test in isolation and inspect its traceback.

- Check mocks, environment variables, provider configuration, and external-service assumptions.

- After fixing the focused failure, rerun the full test suite.

- Do not interpret a skipped external integration test as a successful live provider call.

# 13. Repository Documentation and Maintenance

## Documentation set

- The project documentation set drafted during this work includes: API_DOCUMENTATION.md, ARCHITECTURE.md, CHANGELOG.md, CODE_OF_CONDUCT.md, CONFIGURATION.md, CONTRIBUTING.md, DOCUMENTATION.md, EXPORT_GUIDE.md, FAQ.md, FEATURES.md, IMPLEMENTATION_STEPS.md, INSTALLATION.md, INTERVIEW_ANSWERS.md, INTERVIEW_QUESTIONS.md, PROJECT_NOTES.md, PROJECT_PLANNER.md, PROJECT_STRUCTURE.md, PROVIDER_GUIDE.md, RELEASE_NOTES.md, RESUME_BULLETS.md, SCREENSHOTS.md, SECURITY.md, SYSTEM_DESIGN.md, TESTING.md, TROUBLESHOOTING.md, USER_GUIDE.md, WORKFLOW.md, PHASE_0_PROGRESS.md, PHASE_1_PROGRESS.md, PHASE_2_PROGRESS.md, PHASE_3_PROGRESS.md, PHASE_4_PROGRESS.md, and PHASES_COMPLETED.md.

- SCREENSHOTS.md references the screenshots stored under docs/screenshots/; the documented screenshot names include home.webp, chat.webp, chatsampleoutput.webp, mcp.webp, mcpservermanagement.webp, mcpconection.webp, mcpcontrolls.webp, mcpsesion.webp, mcpregsources.webp, mcptools.webp, and mcpcontrols.webp.

- The consolidated phase record is PHASES_COMPLETED.md. If the repository uses a lowercase/hyphen naming convention, it may be renamed to phases-completed.md and all links updated.

## Maintenance recommendations

- Update documentation when implementation behavior changes.

- Keep screenshots aligned with the current UI.

- Record test counts with their date, command, and scope.

- Separate completed features, demonstrations, limitations, and proposed enhancements.

- Review all links and relative paths before publishing the repository.

- Update README.md last so its overview and links reflect the final documentation inventory.

## Contribution workflow

- Create a focused branch for a change.

- Make a small, reviewable implementation or documentation update.

- Run relevant focused tests, then the full test suite.

- Update documentation and examples to match actual behavior.

- Review diffs for secrets, generated files, and inaccurate feature claims before committing.

# 14. Completed Roadmap and Project Status

## Roadmap structure

- The project roadmap was fixed at five phases, four subphases per phase, and four components per subphase: 5 × 4 × 4 = 80 planned components.

## Phase completion

- Phase 0 – General Foundation: completed. Included project setup, configuration, provider integration, and basic LLM interaction.

- Phase 1 – MCP Fundamentals & Integration: completed. Included MCP fundamentals, client development, custom server development, and tool integration.

- Phase 2 – AI Agents & Tool Calling: completed. Included agent foundations, tool schema/selection/result processing, agent–MCP integration, and multi-step workflows.

- Phase 3 – RAG & Knowledge Integration: completed. Included ingestion, text processing/embeddings, vector storage/retrieval, and RAG pipeline integration.

- Phase 4 – AURA Integration & Demonstration: completed. Included unified assistant UI, agentic workflow integration, testing/evaluation, and final demonstrations/documentation.

## Final project position

- All five phases are recorded as completed.

- The latest overall recorded regression result is 779 passed in 30.81 seconds on 17 December 2026.

- Completion means the planned demo/learning roadmap was completed; it does not mean every known limitation has been resolved or that the software is production-ready.

# 15. Demonstration Script and Learning Outcomes

## Suggested demonstration order

- Launch the Streamlit application and introduce the Home and Chat areas.

- Switch between supported providers/models where credentials and local services permit.

- Create a conversation, exchange messages, inspect history, and demonstrate conversation management.

- Show MCP server initialization, client session connection, capability discovery, tool schema retrieval, and tool execution.

- Demonstrate add_numbers(10, 20) and greet_user("AURA").

- Explain agent reasoning, prompt-based tool selection, tool result processing, and sequential/conditional/multi-step workflows.

- Demonstrate document ingestion, chunking, embeddings, ChromaDB retrieval, context construction, response generation, and source attribution.

- Show the testing record and clearly state the project limitations.

## Learning outcomes

- Python application development and Streamlit UI integration.

- LLM provider abstraction and model management.

- MCP architecture, client/server communication, FastMCP, STDIO, tools, resources, and prompts.

- Agent reasoning structures, tool schemas, structured selection, result processing, and workflow orchestration.

- Document extraction, embeddings, vector databases, semantic retrieval, and RAG.

- Automated testing, integration validation, troubleshooting, technical documentation, and Git/GitHub workflow.

# 16. Glossary

## Terms

- LLM: Large Language Model, a model that processes and generates language.

- MCP: Model Context Protocol, a protocol for connecting AI applications with external tools and context providers.

- MCP host: The AI application that coordinates MCP connections.

- MCP client: The protocol client used by the host to communicate with an MCP server.

- MCP server: A process/service that exposes capabilities such as tools, resources, and prompts.

- Tool: An invokable capability exposed by an MCP server or represented in an agent workflow.

- Resource: Context or data exposed by an MCP server.

- Prompt: A reusable prompt template exposed by an MCP server.

- Agent: An application component that reasons about a request and coordinates actions.

- RAG: Retrieval-Augmented Generation; a workflow that retrieves relevant source material and supplies it as context to a language model.

- Embedding: A numerical vector representation of text used for semantic comparison.

- ChromaDB: The vector database used by AURA for embedding storage and retrieval.

- STDIO: Standard input/output transport used in the demonstrated local MCP communication path.

# 17. References and Project Links

## Project links

- Source repository: https://github.com/satya66123/AURA

- Application launch command: .\.venv\Scripts\python.exe -m streamlit run app.py

- Full test command: .\.venv\Scripts\python.exe -m pytest -q

## Source-of-truth guidance

- Use the current repository source code, configuration templates, and tests as the authority for exact method signatures, configuration variable names, dependency versions, and current UI labels.

- This master document summarizes recorded project implementation and progress. Where it deliberately avoids an exact implementation detail, consult the repository rather than assuming an API or behavior.
