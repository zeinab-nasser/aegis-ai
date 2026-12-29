"""python chaos.py break   -> stop the database
   python chaos.py fix     -> start it again"""
import json
import subprocess
import sys
from datetime import datetime, timezone

ACTIONS = {"break": "stop", "fix": "start"}

if len(sys.argv) != 2 or sys.argv[1] not in ACTIONS:
    sys.exit(__doc__)

action = sys.argv[1]
subprocess.run(["docker", "compose", ACTIONS[action], "db"], check=True)

# Ground truth for each injected fault, used later to evaluate the agent
with open("ground_truth.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({
        "time": datetime.now(timezone.utc).isoformat(),
        "action": action,
        "fault": "database_stopped",
    }) + "\n")
