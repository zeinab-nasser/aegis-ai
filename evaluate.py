"""python evaluate.py 1   -> run every fault once
   python evaluate.py 5   -> run every fault five times"""
import glob
import os
import subprocess
import sys
import time
import urllib.request

# fault name in chaos.py -> the action the agent should choose
EXPECTED = {"db": "start_db", "api": "start_api", "password": "restore_api_config",
            "table": "escalate"}
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def run(command, answer=None):
    return subprocess.run(command, input=answer, capture_output=True,
                          encoding="utf-8", errors="replace", env=ENV, check=True)


def reset():
    # Fresh containers, so logs from the previous test do not leak into this one
    run(["docker", "compose", "up", "-d", "--force-recreate"])
    for _ in range(30):
        try:
            urllib.request.urlopen("http://localhost:8000/health", timeout=5).close()
            return
        except Exception:
            time.sleep(2)
    sys.exit("The service did not become healthy. Check Docker Desktop.")


def trial(fault):
    reset()
    run([sys.executable, "chaos.py", "break", fault])
    time.sleep(3)
    run([sys.executable, "investigator.py"])
    before = set(glob.glob("reports/*.md"))
    start = time.time()
    run([sys.executable, "agent.py"], answer="n\n")  # diagnose only, do not fix
    seconds = time.time() - start
    new_report = (set(glob.glob("reports/*.md")) - before).pop()
    with open(new_report, encoding="utf-8") as file:
        for line in file:
            if line.startswith("- Proposed action:"):
                return line.split(":", 1)[1].strip(), seconds
    return "none", seconds


repeats = int(sys.argv[1]) if len(sys.argv) > 1 else 1
rows = []
try:
    for fault, expected in EXPECTED.items():
        correct, times = 0, []
        for number in range(1, repeats + 1):
            time.sleep(1)  # keeps report file names unique
            try:
                action, seconds = trial(fault)
            except subprocess.CalledProcessError as error:
                print(f"{fault} #{number}: ERROR\n{error.stderr}")
                sys.exit("Evaluation stopped.")
            finally:
                if fault == "table":  # recreating containers does not restore the table
                    run([sys.executable, "chaos.py", "fix", "table"])
            correct += action == expected
            times.append(seconds)
            print(f"{fault} #{number}: {action} {'OK' if action == expected else 'WRONG'} ({seconds:.1f}s)")
        rows.append(f"| {fault} | {correct}/{repeats} | {sum(times) / len(times):.1f} |")
finally:
    reset()

table = "\n".join(["| Fault | Correct action | Avg agent time (s) |", "|---|---|---|"] + rows)
with open("evaluation_results.md", "w", encoding="utf-8") as file:
    file.write(table + "\n")
print("\n" + table)
