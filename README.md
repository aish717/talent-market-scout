# Talent Market Scout Agent

An intelligent, human-in-the-loop AI agent that turns hiring requests into evidence-backed talent market briefs.

## Features
- **LangGraph-driven architecture** with clear nodes and conditional routing.
- **Human-in-the-loop (HITL):** Automatic pause for clarifying ambiguous requests.
- **Robust fetching:** Multi-step retries if initial job searches return too few results.
- **Structured Outputs:** Pydantic-validated JSON/Markdown market briefs.
- **Intelligent Fallbacks:** Graceful handling of API rate limits or credit depletion.

## Setup
1. Clone the repo:
   ```bash
   git clone <your-repo-url>
   cd talent-market-scout
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your keys:
   ```bash
   cp .env.example .env
   ```

## Running the Agent
Run a clear request:
```bash
python app.py --role "Data Analyst" --location "Bangalore"
```
Run an ambiguous request (triggers clarification pause):
```bash
python app.py --role "Engineer" --location "Texas"
```

## Deliverables included
- `src/` (Modular graph nodes, tools, and schema definitions)
- `samples/` (Required sample run outputs: [Clear Run JSON](samples/clear_run_results.json) / [Markdown](samples/clear_run_results.md), [Ambiguous Run JSON](samples/ambiguous_run_clarification.json) / [Markdown](samples/ambiguous_run_clarification.md))
- `writeup.md` (Architecture analysis: [View Write-up](writeup.md))
