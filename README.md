# OpsPilot

OpsPilot is a non-generic agentic AI project for incident triage and response.
It is designed around a real workflow: classify an incident, retrieve the right runbook, score urgency, generate a response plan, and retain operational memory across runs.

## What it does

- Ingests curated incident scenarios for checkout latency, authentication failures, ETL lag, and API outages.
- Runs a deterministic agent loop that identifies the incident type, pulls a matching runbook, and drafts an action plan.
- Tracks incident memory so the next recommendation can take prior actions and notes into account.
- Presents the workflow in a polished Streamlit dashboard.

## Run locally

1. Create and activate a Python virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Start the app:

```bash
streamlit run app.py
```

## Project shape

- `app.py` contains the Streamlit UI.
- `src/opspilot/engine.py` contains the agent orchestration logic.
- `src/opspilot/scenarios.py` contains realistic incident scenarios.
- `src/opspilot/models.py` defines the data structures.
- `src/opspilot/memory.py` handles simple local learning notes.
