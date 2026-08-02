from __future__ import annotations

import json
from datetime import datetime

import streamlit as st

from src.opspilot.engine import run_agent
from src.opspilot.memory import MemoryStore
from src.opspilot.scenarios import SCENARIOS, scenario_by_id


st.set_page_config(
    page_title="OpsPilot",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(34, 211, 238, 0.14), transparent 28%),
                radial-gradient(circle at top right, rgba(251, 191, 36, 0.12), transparent 24%),
                linear-gradient(180deg, #08111f 0%, #0b1526 50%, #101b2f 100%);
            color: #f3f4f6;
        }
        .hero {
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 24px;
            padding: 1.6rem 1.8rem;
            background: rgba(8, 17, 31, 0.68);
            box-shadow: 0 24px 80px rgba(0,0,0,0.28);
        }
        .hero h1 {
            margin-bottom: 0.4rem;
            font-size: 3rem;
            line-height: 1;
        }
        .hero p {
            color: rgba(243, 244, 246, 0.82);
            font-size: 1.03rem;
            max-width: 760px;
        }
        .card {
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 18px;
            padding: 1rem 1.1rem;
            background: rgba(15, 23, 42, 0.72);
            box-shadow: 0 18px 50px rgba(0,0,0,0.2);
            height: 100%;
        }
        .muted {
            color: rgba(243, 244, 246, 0.68);
            font-size: 0.92rem;
        }
        .tag {
            display: inline-block;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            margin-right: 0.35rem;
            margin-bottom: 0.35rem;
            background: rgba(255,255,255,0.07);
            color: #e5e7eb;
            font-size: 0.8rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_tags(tags: list[str]) -> None:
    for tag in tags:
        st.markdown(f'<span class="tag">{tag}</span>', unsafe_allow_html=True)


def main() -> None:
    inject_styles()

    if "selected_scenario_id" not in st.session_state:
        st.session_state.selected_scenario_id = SCENARIOS[0].scenario_id
    if "notes" not in st.session_state:
        st.session_state.notes = "Customer reports a visible spike after the last deployment."
    if "memory_notes" not in st.session_state:
        st.session_state.memory_notes = []
    if "last_result" not in st.session_state:
        st.session_state.last_result = None

    memory = MemoryStore(st.session_state.memory_notes)

    st.markdown(
        """
        <div class="hero">
            <h1>OpsPilot</h1>
            <p>
                An incident-response agent that does more than answer questions. It classifies signals,
                retrieves the right runbook, scores urgency, and produces a practical plan that an on-call team can use.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    sidebar = st.sidebar
    sidebar.title("Mission Control")
    sidebar.caption("Pick a live-fire scenario and let the agent triage it.")

    selected_id = sidebar.selectbox(
        "Scenario",
        options=[scenario.scenario_id for scenario in SCENARIOS],
        format_func=lambda scenario_id: scenario_by_id(scenario_id).title,
    )
    st.session_state.selected_scenario_id = selected_id

    scenario = scenario_by_id(selected_id)
    sidebar.markdown("### Scenario signals")
    render_tags(scenario.signals)
    sidebar.markdown("### Systems involved")
    render_tags(scenario.systems)

    sidebar.markdown("### Operator notes")
    st.session_state.notes = sidebar.text_area("", value=st.session_state.notes, height=120)

    if sidebar.button("Run triage agent", use_container_width=True):
        st.session_state.last_result = run_agent(scenario, st.session_state.notes, memory)

    result = st.session_state.last_result or run_agent(scenario, st.session_state.notes, memory)

    top_left, top_right = st.columns([1.2, 0.8], gap="large")
    with top_left:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader(result.summary.title)
        st.write(result.summary.body)
        st.markdown(f"**Urgency:** {result.verdict.severity} / 5")
        st.progress(result.verdict.severity / 5)
        st.markdown(f"**Incident type:** {result.verdict.incident_type}")
        st.markdown(f"**Primary recommendation:** {result.verdict.primary_recommendation}")
        st.markdown('</div>', unsafe_allow_html=True)

    with top_right:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Agent memory")
        if result.memory_updates:
            for entry in result.memory_updates:
                st.markdown(f"- {entry}")
        else:
            st.markdown("- No prior learning yet.")
        st.caption(f"Last run: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}")
        st.markdown('</div>', unsafe_allow_html=True)

    left, middle, right = st.columns(3, gap="large")
    with left:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Runbook")
        st.markdown(result.runbook.title)
        st.write(result.runbook.description)
        for step in result.runbook.steps:
            st.markdown(f"- {step}")
        st.markdown('</div>', unsafe_allow_html=True)

    with middle:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Action plan")
        for index, step in enumerate(result.plan.steps, start=1):
            st.markdown(f"{index}. {step}")
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Signal profile")
        st.metric("Affected services", len(scenario.systems))
        st.metric("Evidence items", len(scenario.evidence))
        st.metric("Confidence", f"{int(result.verdict.confidence * 100)}%")
        st.markdown('</div>', unsafe_allow_html=True)

    st.write("")
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Evidence timeline")
    for evidence in scenario.evidence:
        st.markdown(f"- {evidence}")
    st.markdown('</div>', unsafe_allow_html=True)

    st.write("")
    with st.expander("Agent output JSON", expanded=False):
        st.code(json.dumps(result.to_dict(), indent=2), language="json")


if __name__ == "__main__":
    main()
