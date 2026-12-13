import streamlit as st
import uuid
import json
from langchain_core.runnables import RunnableConfig
from langgraph.types import Command
from src.graph import app_graph

st.set_page_config(page_title="Talent Market Scout Agent", page_icon="🎯", layout="wide")

# Theme & Box Styling
st.markdown("""
<style>
    :root {
        --bg-color: #F8FAFC;
        --card-bg: #FFFFFF;
        --text-main: #0F172A;
        --cta-color: #E11D48;
    }
    [data-theme="dark"] {
        --bg-color: #0B0F19;
        --card-bg: #1E293B;
        --text-main: #F8FAFC;
        --cta-color: #F43F5E;
    }
    .stApp { background-color: var(--bg-color); }
    h1, h2, h3, p, label { color: var(--text-main) !important; }

    .stForm {
        background-color: var(--card-bg) !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 16px !important;
        padding: 2.5rem !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }

    div.stButton > button {
        background-color: var(--cta-color) !important;
        color: #FFFFFF !important;
        font-weight: bold !important;
        border: none !important;
    }
</style>
""", unsafe_allow_html=True)

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

config = {"configurable": {"thread_id": st.session_state.thread_id}}

# Header Section
st.markdown("<h1 style='text-align: center;'>🎯 Talent Market Scout Agent</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>AI-powered hiring intelligence and market analysis.</p>", unsafe_allow_html=True)

# Main Form Container (Always visible at the top)
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    with st.form("scout_form"):
        st.subheader("Configure Hiring Request")
        role_input = st.text_input("Job Role / Title", value="Engineer", help="Try ambiguous roles like 'Engineer' or clear ones like 'Senior Data Analyst'")
        location_input = st.text_input("Location / Region", value="Texas", help="Try broader locations like 'Texas' or specific ones like 'Austin, TX'")

        with st.expander("Advanced Search Parameters"):
            max_days_old = st.slider("Max Posting Age (Days)", min_value=7, max_value=90, value=30, step=1)
            target_postings = st.slider("Target Postings Count", min_value=10, max_value=100, value=20, step=10)

        submitted = st.form_submit_button("Run Talent Market Scout", type="primary")

        if submitted:
            # Generate a fresh thread_id for every new run to start cleanly
            st.session_state.thread_id = str(uuid.uuid4())
            config = {"configurable": {"thread_id": st.session_state.thread_id}}

            initial_state = {
                "raw_input_text": f"{role_input}, {location_input}",
                "request": {"role": role_input, "location": location_input},
                "search_plan": {
                    "title_variants": [role_input],
                    "location": location_input,
                    "max_days_old": max_days_old,
                    "target_postings": target_postings
                }
            }
            with st.spinner("Analyzing request and scouting market..."):
                try:
                    for event in app_graph.stream(initial_state, config, stream_mode="values"):
                        pass
                except Exception as e:
                    st.error(f"Error: {e}")
            st.rerun()

# Results section directly underneath the form
state_snapshot = app_graph.get_state(config)

# 1. Human-in-the-Loop Validation View (Handles BOTH Ambiguity Questions and Plan Approvals)
if state_snapshot.next:
    st.markdown("---")
    col_a, col_b, col_c = st.columns([1, 2, 1])
    with col_b:
        st.warning("⚡ Human-in-the-Loop Action Required")
        req = state_snapshot.values.get("request", {})
        st.write(f"**Target Role:** {req.get('role', 'N/A')}")
        st.write(f"**Location:** {req.get('location', 'N/A')}")

        for task in state_snapshot.tasks:
            for intr in task.interrupts:
                val = intr.value
                st.info(f"**Prompt:** {val.get('question', 'Action Required')}")

                # Display targeted 1-3 clarification questions if ambiguous
                if val.get('details'):
                    st.write("**Clarifying Questions:**")
                    for d in val.get('details', []):
                        st.markdown(f"- {d}")

                # Display search plan details if at the plan approval step
                if val.get('plan'):
                    p = val.get('plan')
                    st.write("**Proposed Search Details:**")
                    st.write(f"- Titles: {', '.join(p.get('title_variants', []))}")
                    st.write(f"- Location: {p.get('location')}")
                    st.write(f"- Max Posting Age: {p.get('max_days_old')} days")
                    st.write(f"- Target Postings: {p.get('target_postings')}")

                with st.form("resume_form"):
                    placeholder_text = "e.g. Software Engineer in Austin (or 'yes' if approving plan)"
                    user_reply = st.text_input("Your Response / Clarification:", value="", placeholder=placeholder_text)
                    resume_submitted = st.form_submit_button("Submit Response & Continue", type="primary")

                    if resume_submitted:
                        with st.spinner("Resuming agent workflow..."):
                            try:
                                for event in app_graph.stream(Command(resume=user_reply), config, stream_mode="values"):
                                    pass
                            except Exception as e:
                                st.error(f"Error resuming graph: {e}")
                        st.rerun()

# 2. Final Brief Results View
elif state_snapshot.values.get("final_brief_markdown"):
    st.markdown("---")
    col_x, col_y, col_z = st.columns([1, 3, 1])
    with col_y:
        st.success("Market Brief Generated Successfully!")
        res_tab1, res_tab2, res_tab3 = st.tabs(["Market Brief", "Raw JSON", "Audit Trail"])
        with res_tab1:
            st.markdown(state_snapshot.values.get("final_brief_markdown"))
        with res_tab2:
            st.json(state_snapshot.values.get("final_brief_json", {}))
        with res_tab3:
            st.json(state_snapshot.values.get("run_notes", {}))
