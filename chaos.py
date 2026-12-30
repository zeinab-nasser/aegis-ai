"""python chaos.py break db|api|password
   python chaos.py fix   db|api|password"""
import json
import subprocess
import sys
from datetime import datetime, timezone

# Temporary override that gives the API a wrong database password
WRONG_PASSWORD = """
services:
  api:
    environment:
      DATABASE_URL: postgresql://aegis:wrong@db:5432/shop
"""

ACTIONS = ["break", "fix"]
FAULTS = {"db": "db_stopped", "api": "api_stopped", "password": "wrong_password"}

if len(sys.argv) != 3 or sys.argv[1] not in ACTIONS or sys.argv[2] not in FAULTS:
    sys.exit(__doc__)

action, target = sys.argv[1], sys.argv[2]
override = None

if target == "password":
    command = ["docker", "compose"]
    if action == "break":
        command += ["-f", "docker-compose.yml", "-f", "-"]
        override = WRONG_PASSWORD
    command += ["up", "-d", "--no-deps", "api"]
else:
    command = ["docker", "compose", "stop" if action == "break" else "start", target]

subprocess.run(command, input=override, text=True, check=True)

# Ground truth for each injected fault, used later to evaluate the agent
with open("ground_truth.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({
        "time": datetime.now(timezone.utc).isoformat(),
        "action": action,
        "fault": FAULTS[target],
    }) + "\n")
