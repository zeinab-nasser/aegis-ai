import json
import os
import subprocess
import time
import urllib.request
from datetime import datetime, timezone

# After a fix, SINCE limits the logs to what happened after it
SINCE = os.getenv("SINCE", "5m")

# Evidence to collect: name -> command
COMMANDS = {
    "containers": ["docker", "compose", "ps", "-a"],
    "api_logs": ["docker", "compose", "logs", "api", "--since", SINCE, "--tail", "50"],
    "db_logs": ["docker", "compose", "logs", "db", "--since", SINCE, "--tail", "50"],
}


def run(command):
    result = subprocess.run(command, capture_output=True, encoding="utf-8", errors="replace")
    return result.stdout + result.stderr


def probe():
    # Send one request first, so a current error shows up in the logs
    time.sleep(3)
    try:
        urllib.request.urlopen("http://localhost:8000/health", timeout=10).close()
    except Exception:
        pass


def collect():
    probe()
    evidence = {"time": datetime.now(timezone.utc).isoformat()}
    for name, command in COMMANDS.items():
        evidence[name] = run(command)

    with open("evidence.json", "w", encoding="utf-8") as file:
        json.dump(evidence, file, indent=2, ensure_ascii=False)
    return evidence


evidence = collect()
for name in COMMANDS:
    print(f"\n===== {name} =====")
    print(evidence[name])
print("Saved to evidence.json")
