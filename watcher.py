import json
import subprocess
import time
import urllib.request
from datetime import datetime, timezone

URL = "http://localhost:8000/health"
EVERY_SECONDS = 5


def check():
    # Returns None if the service is healthy, otherwise a description of the problem
    try:
        with urllib.request.urlopen(URL, timeout=10):
            return None
    except Exception as error:
        return str(error)


def save_alert(status, details):
    alert = {
        "time": datetime.now(timezone.utc).isoformat(),
        "service": "orders-api",
        "status": status,
        "details": details,
    }
    with open("alerts.jsonl", "a", encoding="utf-8") as file:
        file.write(json.dumps(alert) + "\n")
    print(alert)


print("Watcher started. Press Ctrl+C to stop.")
was_down = False

while True:
    problem = check()
    if problem and not was_down:
        save_alert("firing", problem)
        subprocess.run(["python", "investigator.py"])
        subprocess.run(["python", "agent.py"])
    elif not problem and was_down:        
        save_alert("resolved", "service is healthy again")
    was_down = problem is not None
    time.sleep(EVERY_SECONDS)
