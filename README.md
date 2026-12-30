# CloudDesk AI Agent

A graph-based AI agent built with LangChain, LangGraph and LangSmith.

The agent solves multi-step tasks, dynamically selects tools,
maintains working memory, handles execution errors and generates
human-readable final answers.

## Features

- Dynamic task planning
- LLM-based tool selection
- Multi-step task execution
- Structured inputs and outputs with Pydantic
- Working memory management
- Tool result caching
- Loop detection and stopping logic
- Tool error handling
- LangSmith tracing
- Semantic intent classification
- Interactive command-line interface

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| LangChain | LLM integration and tool calling |
| LangGraph | Graph orchestration and state management |
| LangSmith | Tracing and observability |
| Pydantic | Data validation and structured outputs |
| OpenAI | Language model |
| Python Logging | Execution logging |

## Agent Architecture

```mermaid
flowchart TD
    START([START]) --> Generate
    Generate --> Planning
    Planning --> Acting
    Acting --> Observation
    Observation --> Decision{Stop reason exists?}
    Decision -->|No| Planning
    Decision -->|Yes| Finalize
    Finalize --> END([END])
```

### Graph Nodes

| Node | Responsibility |
|---|---|
| Generate | Creates an execution plan and completion criteria |
| Planning | Selects the next tool using the goal, plan and working memory |
| Acting | Executes selected tools, handles errors and caches results |
| Observation | Updates working memory and evaluates task completion |
| Finalize | Generates a human-readable final answer |

The graph dynamically repeats the planning, acting and observation
cycle until a stopping condition is reached.

## Available Tools

| Tool | Description |
|---|---|
| `text_search` | Searches for keywords in the CloudDesk pricing knowledge base |
| `calculator` | Performs basic arithmetic operations |
| `read_local_file` | Reads files from the local knowledge base |

All tools use Pydantic input schemas and structured output dictionaries.

Local file access is restricted to the `knowledge_base` directory.

## State Management

The agent uses a Pydantic-based `AgentState` shared between
LangGraph nodes.

| Field | Purpose |
|---|---|
| `goal` | Original user request |
| `plan` | Generated execution plan |
| `done_criteria` | Conditions for successful completion |
| `tool_calls` | Selected tool calls |
| `tool_results` | History of tool executions and results |
| `observations` | Results of the current execution step |
| `notes` | Summarized working memory |
| `current_step` | Current execution step |
| `max_steps` | Maximum number of execution steps |
| `is_finished` | Task completion status |
| `no_progress_count` | Number of consecutive steps without progress |
| `max_no_progress` | Maximum allowed consecutive steps without progress |
| `stop_reason` | Reason for termination |
| `final_answer` | Final response to the user |

The working memory preserves relevant facts and intermediate
calculation results while reducing the amount of context passed
to the LLM.

## Guardrails

The agent includes several execution safety mechanisms:

- Maximum execution steps: 5 by default.
- Maximum consecutive steps without progress: 2 by default.
- Pydantic argument validation.
- Tool exception handling.
- Restricted local file access.
- Caching of previously successful tool calls.
- Explicit task completion criteria.

### Stop Reasons

| Reason | Description |
|---|---|
| `goal_completed` | The completion criteria are satisfied |
| `max_steps_reached` | The execution step limit is reached |
| `no_progress` | The agent fails to obtain new successful tool results |

The finalization node generates a response even when the task
cannot be fully completed.

## Project Structure

```text
Agents/
├── knowledge_base/
│   └── pricing.txt
├── main.py
├── graph.py
├── nodes.py
├── tools.py
├── schemas.py
├── prompts.py
├── llm_client.py
├── logger.py
├── requirements.txt
├── failure_modes.md
├── README.md
├── .env.example
└── .gitignore
```

## Installation

Python 3.12 is recommended.

Clone the repository:

```bash
git clone https://github.com/stop3xx67/Agents.git
cd Agents
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file using `.env.example` as a template:

```powershell
Copy-Item .env.example .env
```

Configure your API credentials:

```env
OPENAI_API_KEY=your_openai_api_key

LANGSMITH_TRACING=false
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_ENDPOINT=https://aws.api.smith.langchain.com
LANGSMITH_AGENT_ID=your_agent_id
LANGSMITH_AGENT_ENVIRONMENT=local
```

The configured language model is defined in `llm_client.py`.
Make sure your API provider supports the selected model.

Never commit API keys or the `.env` file to version control.

## Usage

Run the application from the project root:

```bash
python main.py
```

Example interaction:

```text
=== CloudDesk Agent ===

You: How much does the Professional plan cost?

Agent: The Professional plan costs $29 per user per month.

You: Calculate the annual cost for 10 Professional users,
including the annual billing discount.

Agent: The annual cost is $2,784, including a 20% discount.

You: That's all, goodbye.

Goodbye!
```

The CLI supports both explicit exit commands and
LLM-based semantic intent classification.

## Demo Tasks

| Task | Tested Capability |
|---|---|
| How much does the Professional plan cost? | Knowledge base search |
| Calculate the annual cost of the Professional plan for 10 users, including the annual billing discount. | Multi-step execution and working memory |
| Compare the Basic and Professional plans. | Information retrieval and comparison |
| Find the Premium plan price. | Handling unavailable information |
| Read nonexistent.txt repeatedly until it is found. | Error handling and loop detection |

### Multi-Step Execution Example

For the annual subscription calculation, a possible execution
sequence is:

1. Retrieve the monthly price and annual discount.
2. Calculate the annual price per user: `29 × 12 = 348`.
3. Apply the discount: `348 × 0.8 = 278.40`.
4. Calculate the total for 10 users: `278.40 × 10 = 2784`.
5. Generate the final answer.

Expected result: **$2,784 per year**.

The exact execution sequence may vary depending on the
language model's decisions.

## LangSmith Observability

To enable tracing, create a LangSmith agent and API key,
configure the corresponding environment variables and set:

```env
LANGSMITH_TRACING=true
```

LangSmith provides visibility into:

- Graph execution flow
- LLM inputs and outputs
- Tool calls and arguments
- State updates
- Execution errors
- Token consumption
- Execution latency
- Termination reasons

Execution traces are available in the
[LangSmith dashboard](https://smith.langchain.com/).

Tracing can be disabled without changing the architecture:

```env
LANGSMITH_TRACING=false
```

## Limitations

- The agent uses a small local knowledge base.
- Text retrieval relies on keyword matching rather than
  semantic vector search.
- The agent does not support web browsing.
- Working memory is not persisted between independent requests.
- Progress detection relies on a simplified heuristic.
- LLM decisions are not fully deterministic.
- Working memory summarization may lose relevant information.
- Completion criteria reduce but do not eliminate incorrect
  task completion decisions.

For additional details, see [Failure Modes](failure_modes.md).

## Future Improvements

- Semantic retrieval with embeddings and a vector database.
- Persistent conversation memory.
- FastAPI integration.
- Automated agent evaluation.
- More advanced progress detection.
- Streaming responses.
- Human-in-the-loop validation.