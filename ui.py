import json
import subprocess
import sys
import urllib.request

import streamlit as st

import agent

st.set_page_config(page_title="Aegis AI", page_icon="🛡️")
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


@st.fragment(run_every=5)
def monitor():
    if healthy():
        st.success("Service is healthy")
        state.armed = True
        return

    st.error("Service is DOWN")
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
    st.subheader("Diagnosis")
    st.write("**Root cause:**", incident["root_cause"])
    st.write("**Evidence:**")
    st.code(incident["proof"], language=None, wrap_lines=True)

    action = incident["action"]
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
                agent.execute(incident)
                incident.update(agent.verify(incident))
            close(incident)
        if reject.button("Reject", use_container_width=True):
            incident["approved"] = False
            incident["outcome"] = "Fix rejected, nothing was changed"
            close(incident)

    with st.expander("Raw evidence"):
        st.json(incident["evidence"])
