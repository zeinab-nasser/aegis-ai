"""python chaos.py break db    -> stop the database
   python chaos.py break api   -> stop the API
   python chaos.py fix db      -> start the database again
   python chaos.py fix api     -> start the API again"""
import json
import subprocess
import sys
from datetime import datetime, timezone

ACTIONS = {"break": "stop", "fix": "start"}
SERVICES = ["db", "api"]

if len(sys.argv) != 3 or sys.argv[1] not in ACTIONS or sys.argv[2] not in SERVICES:
    sys.exit(__doc__)

action, service = sys.argv[1], sys.argv[2]
subprocess.run(["docker", "compose", ACTIONS[action], service], check=True)

# Ground truth for each injected fault, used later to evaluate the agent
with open("ground_truth.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({
        "time": datetime.now(timezone.utc).isoformat(),
        "action": action,
        "fault": f"{service}_stopped",
    }) + "\n")
