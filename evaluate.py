"""python evaluate.py 1   -> run every fault once
   python evaluate.py 5   -> run every fault five times

The fix is approved automatically here, only because this is a local test project."""
import glob
import os
import subprocess
import sys
import time
import urllib.request

# fault name in chaos.py -> the action the agent should choose
EXPECTED = {"db": "start_db", "api": "start_api",
            "password": "restore_api_config", "table": "escalate"}
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def run(command, answer=None):
    return subprocess.run(command, input=answer, capture_output=True,
                          encoding="utf-8", errors="replace", env=ENV, check=True)


def healthy():
    try:
        urllib.request.urlopen("http://localhost:8000/health", timeout=10).close()
        return True
    except Exception:
        return False


def reset():
    # Fresh containers, so logs from the previous test do not leak into this one
    run(["docker", "compose", "up", "-d", "--force-recreate"])
    for _ in range(30):
        if healthy():
            return
        time.sleep(2)
    sys.exit("The service did not become healthy. Check Docker Desktop.")


def trial(fault):
    reset()
    run([sys.executable, "chaos.py", "break", fault])
    time.sleep(3)
    if healthy():
        sys.exit(f"The fault '{fault}' did not break the service.")
    run([sys.executable, "investigator.py"])
    before = set(glob.glob("reports/*.md"))
    start = time.time()
    run([sys.executable, "agent.py"], answer="y\n")  # approve the proposed fix
    seconds = time.time() - start
    recovered = healthy()  # checked here, independently of the agent
    new_report = (set(glob.glob("reports/*.md")) - before).pop()
    action = "none"
    with open(new_report, encoding="utf-8") as file:
        for line in file:
            if line.startswith("- Proposed action:"):
                action = line.split(":", 1)[1].strip()
    return action, recovered, seconds


repeats = int(sys.argv[1]) if len(sys.argv) > 1 else 1
rows = []
try:
    for fault, expected in EXPECTED.items():
        correct, fixed, times = 0, 0, []
        for number in range(1, repeats + 1):
            time.sleep(1)  # keeps report file names unique
            try:
                action, recovered, seconds = trial(fault)
            except subprocess.CalledProcessError as error:
                print(f"{fault} #{number}: ERROR\n{error.stderr}")
                sys.exit("Evaluation stopped.")
            finally:
                if fault == "table":  # recreating containers does not restore the table
                    run([sys.executable, "chaos.py", "fix", "table"])
            correct += action == expected
            fixed += recovered
            times.append(seconds)
            print(f"{fault} #{number}: {action} {'OK' if action == expected else 'WRONG'}, "
                  f"{'recovered' if recovered else 'still down'} ({seconds:.1f}s)")
        result = "not applicable" if expected == "escalate" else f"{fixed}/{repeats}"
        rows.append(f"| {fault} | {correct}/{repeats} | {result} | {sum(times) / len(times):.1f} |")
finally:
    reset()

table = "\n".join(["| Fault | Correct action | Service recovered | Avg agent run (s) |",
                   "|---|---|---|---|"] + rows)
with open("evaluation_results.md", "w", encoding="utf-8") as file:
    file.write(table + "\n")
print("\n" + table)
