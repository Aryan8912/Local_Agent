import streamlit as st
import requests
import json

API_URL = "http://localhost:8000/run"

st.set_page_config(page_title="AI Ops Assistant", layout="wide")

st.title("🤖 AI Operations Assistant")
st.write("Natural language → Plan → Execute Tools → Verify")

task = st.text_area(
    "Enter task",
    placeholder="Example: Get weather in Delhi and repo stats for pytorch/pytorch"
)

run = st.button("Run Agent")

if run and task:

    with st.spinner("Running agents..."):
        response = requests.post(API_URL, json={"task": task}).json()

    plan = response["plan"]
    results = response["results"]
    verification = response["verification"]

    st.success("Done ✅")

    col1, col2, col3 = st.columns(3)

    # -----------------------
    # Planner
    # -----------------------
    with col1:
        st.subheader("🧠 Planner")
        st.json(plan)

    # -----------------------
    # Executor
    # -----------------------
    with col2:
        st.subheader("⚙ Executor")
        for step in results:
            with st.expander(f"{step['tool']}"):
                st.json(step)

    # -----------------------
    # Verifier
    # -----------------------
    with col3:
        st.subheader("🔍 Verifier")
        st.json(verification)

    # Final summary
    if verification["status"] == "complete":
        st.success(verification.get("summary", "Task completed"))
    else:
        st.error("Verification failed")
