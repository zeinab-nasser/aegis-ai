# Aegis AI – Autonomous Incident Response Agent

An agent that detects a service outage, collects evidence, diagnoses the root cause with an LLM,
and applies a fix **only after human approval**.

![Aegis AI web interface](ui.png)

## How it works

```mermaid
flowchart LR
  W[watcher.py<br>health check] --> I[investigator.py<br>containers and logs]
  I --> D[agent.py<br>diagnosis]
  D --> H{Human approval}
  H -->|yes| F[Start database] --> V[Verify /health]
```

The agent is built with LangGraph and uses a model hosted on Groq. It can only run actions from a fixed allow-list; anything else is escalated to an engineer.

Before deciding, the agent retrieves the most relevant runbooks from `runbooks/` using TF-IDF search.

## Tech stack
Python, FastAPI, PostgreSQL, Docker Compose, LangGraph, Groq

## Run it
Requirements: Docker Desktop, Python 3.12, a Groq API key.

```bash
docker compose up -d --build
pip install -r requirements-agent.txt
```

Create a `.env` file:

```
GROQ_API_KEY=your_key
```

Terminal 1 (approve the fix here with `y`):

```bash
python watcher.py
```

Terminal 2 (break the service):

```bash
python chaos.py break db    # or: api, password, table
```
Web UI: `python -m streamlit run ui.py`

## Status
Working end to end for four faults. A missing table is escalated to an engineer instead of being changed automatically.

## Evaluation

Each fault was injected 5 times with `python evaluate.py 5`.

| Fault | Correct action | Avg agent time (s) |
|---|---|---|
| Stopped database | 5/5 | 3.6 |
| Stopped API | 5/5 | 3.9 |
| Wrong database password | 5/5 | 4.6 |
| Missing table (must escalate) | 5/5 | 3.5 |

Limitations: only four known faults, each tested on freshly created containers, and the runbooks were written for these faults.

## Roadmap
- [x] Start the agent automatically from the watcher
- [ ] More fault types
- [ ] Incident reports
- [x] RAG over runbooks
- [ ] Metrics and traces
- [ ] Evaluation: accuracy, time and cost
