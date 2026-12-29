import json
import subprocess
from datetime import datetime, timezone

# Evidence to collect: name -> command
COMMANDS = {
    "containers": ["docker", "compose", "ps", "-a"],
    "api_logs": ["docker", "compose", "logs", "api", "--since", "5m", "--tail", "50"],
    "db_logs": ["docker", "compose", "logs", "db", "--since", "5m", "--tail", "50"],
}


def run(command):
    result = subprocess.run(command, capture_output=True, encoding="utf-8", errors="replace")
    return result.stdout + result.stderr


def collect():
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
