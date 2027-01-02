import glob
import json
import os
import subprocess
import sys
import urllib.request

import streamlit as st

import agent

st.set_page_config(page_title="Aegis AI", page_icon="🛡️", layout="wide")
st.title("🛡️ Aegis AI")
st.caption("Incident response agent: detect, diagnose, approve, fix")

state = st.session_state
state.setdefault("incident", None)
state.setdefault("armed", True)  # ready to open a new incident


def healthy():
    try:
        urllib.request.urlopen("http://localhost:8000/health", timeout=10).close()
        return True
    except Exception:
        return False


def running_services():
    result = subprocess.run(["docker", "compose", "ps", "--services", "--status", "running"],
                            capture_output=True, text=True)
    return (result.stdout or "").split()


@st.fragment(run_every=5)
def monitor():
    ok = healthy()
    running = running_services()
    health_card, api_card, db_card = st.columns(3)
    health_card.metric("Service health", "🟢 Healthy" if ok else "🔴 Down", border=True)
    api_card.metric("API container", "🟢 Running" if "api" in running else "🔴 Stopped", border=True)
    db_card.metric("Database container", "🟢 Running" if "db" in running else "🔴 Stopped", border=True)

    if ok:
        state.armed = True
        return

    if state.armed:
        state.armed = False
        with st.spinner("Collecting evidence and diagnosing..."):
            subprocess.run([sys.executable, "investigator.py"], capture_output=True, check=True)
            with open("evidence.json", encoding="utf-8") as file:
                incident = {"evidence": json.load(file)}
            incident.update(agent.diagnose(incident))
        state.incident = incident
        st.rerun()


def close(incident):
    agent.report(incident)
    incident["done"] = True
    st.rerun()


monitor()
incident = state.incident

if incident:
    action = incident["action"]
    steps = ["Detected", "Investigated", "Diagnosed", "Approved", "Fixed"]
    reached = 3
    if incident.get("approved"):
        reached = 5 if incident.get("outcome") == "Fixed and verified" else 4
    for number, (column, name) in enumerate(zip(st.columns(5), steps), start=1):
        column.markdown(f"{'✅' if number <= reached else '⬜'} **{name}**")

    if incident.get("history"):
        st.subheader("Fix attempts")
        for number, attempt in enumerate(incident["history"], start=1):
            st.warning(f"{number}. {attempt}")

    st.subheader("Diagnosis")
    st.write("**Root cause:**", incident["root_cause"])
    st.write("**Evidence:**")
    st.code(incident["proof"], language=None, wrap_lines=True)

    if incident.get("done"):
        st.info(f"Outcome: {incident.get('outcome', 'Nothing was changed')}")
    elif action not in agent.ACTIONS:
        st.warning("No safe action. An engineer is needed.")
        agent.report(incident)
        incident["done"] = True
        incident["outcome"] = "Escalated to an engineer"
    else:
        st.write("**Proposed command:**")
        st.code(" ".join(agent.ACTIONS[action]))
        approve, reject = st.columns(2)
        if approve.button("Approve", type="primary", use_container_width=True):
            incident["approved"] = True
            with st.spinner("Fixing and verifying..."):
                incident.update(agent.execute(incident))
                incident.update(agent.verify(incident))
            fixed = incident["outcome"] == "Fixed and verified"
            if fixed or len(incident["history"]) >= agent.MAX_ATTEMPTS:
                close(incident)
            with st.spinner("Still down, investigating again..."):
                incident.update(agent.investigate_again(incident))
                incident.update(agent.diagnose(incident))
            st.rerun()
        if reject.button("Reject", use_container_width=True):
            incident["approved"] = False
            incident["outcome"] = "Fix rejected, nothing was changed"
            close(incident)

    with st.expander("Raw evidence"):
        st.json(incident["evidence"])

with st.sidebar:
    st.header("Evaluation")
    if os.path.exists("evaluation_results.md"):
        with open("evaluation_results.md", encoding="utf-8") as file:
            st.markdown(file.read())
    else:
        st.write("Run `python evaluate.py 5` first.")

    st.header("Recent incidents")
    for path in sorted(glob.glob("reports/*.md"), reverse=True)[:5]:
        with st.expander(os.path.basename(path)[9:-3]):
            with open(path, encoding="utf-8") as file:
                st.markdown(file.read())
