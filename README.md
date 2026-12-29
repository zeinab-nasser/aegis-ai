# Aegis AI – Autonomous Incident Response Agent

An agent that detects a service outage, collects evidence, diagnoses the root cause with an LLM,
and applies a fix **only after human approval**.

## How it works

```mermaid
flowchart LR
  W[watcher.py<br>health check] --> I[investigator.py<br>containers and logs]
  I --> D[agent.py<br>diagnosis]
  D --> H{Human approval}
  H -->|yes| F[Start database] --> V[Verify /health]
```

The agent is built with LangGraph and uses a model hosted on Groq. It can only run actions from a fixed allow-list; anything else is escalated to an engineer.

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

Terminal 1: `python watcher.py`

Terminal 2:

```bash
python chaos.py break
# wait for the watcher to collect evidence
python agent.py
```

## Status
Working for one fault: a stopped database. The agent is started manually after the evidence is collected.

## Roadmap
- [ ] Start the agent automatically from the watcher
- [ ] More fault types
- [ ] Incident reports
- [ ] RAG over runbooks
- [ ] Metrics and traces
- [ ] Evaluation: accuracy, time and cost
