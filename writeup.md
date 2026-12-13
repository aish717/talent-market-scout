# Talent Market Scout Agent: Technical Write-up

## Architecture
The agent is built using **LangGraph** to create an explicit state machine. The `MarketScoutState` tracks the hiring request, search plans, postings, and analysis results throughout the lifecycle. The graph uses a modular structure where each step (Intake, Clarity, Planning, Fetching, Analysis, Writing) is an isolated node. This allows for clear routing and debugging.

## Human-in-the-Loop
The `check_clarity_node` acts as a crucial checkpoint. Using LangGraph's `interrupt()` mechanism, the agent pauses when it detects an ambiguous hiring request (e.g., broad roles like "Engineer" without domain context). The run state is persisted via `MemorySaver`. When the user provides input, `Command(resume=...)` is used to inject that answer into the state and proceed to the planning phase seamlessly.

## Failure Modes
1. **API Rate Limits:** To handle cases where LLM credits or Job API limits are reached, I implemented **intelligent fallback logic**. If an LLM call fails, the analysis node defaults to a templated market insight based on posting volume statistics.
2. **Niche Markets:** For locations or roles with very few results, the `route_postings` node implements a **Broaden Search & Retry** loop, ensuring the agent tries up to twice before presenting the best available data.

## What’s Next
- **Long-term memory:** Implementing a LangGraph `Store` to remember user preferences (e.g., preferred salary currency) across different runs.
- **Advanced Batching:** Utilizing LangGraph’s `Send` API to parallelize analysis when processing >200 postings to improve speed.
- **Enhanced UI:** Replacing the CLI with a web-based dashboard (using Streamlit or FastAPI) for a more professional hiring-team interface.
