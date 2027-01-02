# 🛡️ Aegis AI – Incident Response Agent

Aegis detects a service outage, collects evidence, finds the likely root cause with an LLM and runbook retrieval, and applies a fix **only after human approval**.

![Aegis AI web interface](ui.png)

## How it works

```mermaid
flowchart TD
  A[Health check fails] --> B[Collect container status and logs]
  B --> C[Retrieve relevant runbooks - TF-IDF]
  C --> D[LLM diagnosis]
  D --> E{Allow-listed action?}
  E -->|no| R[Escalate to an engineer]
  E -->|yes| F{Human approval}
  F -->|rejected| N[Nothing is changed]
  F -->|approved| G[Run the fix] --> H[Verify health]
  R --> I[Incident report]
  N --> I
  H --> I
```

The command line agent is a LangGraph workflow. The web UI reuses the same step functions.

## Supported faults

| Fault | What the agent proposes |
|---|---|
| Stopped database | Start the database |
| Stopped API | Start the API |
| Wrong database password | Restore the API configuration |
| Missing table | Escalate to an engineer |

## Evaluation

Each fault was injected 5 times with `python evaluate.py 5`. The script approves the proposed fix automatically (local test only) and then checks the health endpoint itself.

| Fault | Correct action | Service recovered | Avg agent run (s) |
|---|---|---|---|
| Stopped database | 5/5 | 5/5 | 11.0 |
| Stopped API | 5/5 | 5/5 | 9.3 |
| Wrong database password | 5/5 | 5/5 | 10.2 |
| Missing table (must escalate) | 5/5 | not applicable | 3.8 |

Agent run time includes the fix and verification, but not detection or evidence collection.

## Safety

- The model cannot run arbitrary commands, only a fixed allow-list.
- Every fix needs human approval.
- Log text is treated as data, not as instructions (a prompt rule, not a guarantee).
- If a fix does not recover the service, the agent investigates again (up to 3 fix attempts) and records each attempt in the report.

## Tech stack

Python, LangGraph, Groq, scikit-learn, FastAPI, PostgreSQL, Docker Compose, Streamlit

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

Start the web UI:

```bash
python -m streamlit run ui.py --server.address localhost
```

Inject a fault from a second terminal:

```bash
python chaos.py break db    # or: api, password, table
python chaos.py fix table   # needed after the table fault
```

To use the command line instead of the UI, run `python watcher.py`.

## Limitations

- Only four known faults, each tested on freshly created containers.
- The runbooks were written for these faults.
- Runs locally, with no authentication on the UI.

## Roadmap

- [ ] Metrics (memory, latency) and slow-service faults
- [ ] Traces
- [ ] Demo video
