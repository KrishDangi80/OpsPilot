from __future__ import annotations

from .memory import MemoryStore
from .models import AgentResult, AgentSummary, Plan, Runbook, Scenario, Verdict


RUNBOOKS = {
    "checkout-latency": Runbook(
        title="Checkout latency containment",
        description="Stabilize the payment path before widening the investigation.",
        steps=[
            "Freeze non-essential checkout deploys and confirm the rollout window.",
            "Compare cache hit rate and upstream DB latency against the previous hour.",
            "Shift payment traffic to the safest available retry profile.",
            "Page the service owner with a focused rollback decision.",
        ],
    ),
    "auth-failure": Runbook(
        title="Authentication failure recovery",
        description="Verify signing material and isolate the failing region before rotating again.",
        steps=[
            "Check signing key metadata, timestamps, and region rollout state.",
            "Confirm whether the mobile client is using stale OIDC discovery data.",
            "Hotfix the region config or temporarily pin the previous valid key.",
            "Notify support with a customer-facing mitigation note.",
        ],
    ),
    "etl-backlog": Runbook(
        title="Pipeline backlog reduction",
        description="Clear the oldest blocking job and restore delivery cadence.",
        steps=[
            "Identify the transform step that introduced the schema mismatch.",
            "Pause non-critical batches so retries do not amplify the backlog.",
            "Run the stuck job with a corrected schema or compatibility patch.",
            "Backfill the stale dashboard datasets once lag is below threshold.",
        ],
    ),
    "api-outage": Runbook(
        title="Vendor outage isolation",
        description="Reduce retry pressure and keep the order pipeline from thrashing.",
        steps=[
            "Switch retry workers to a circuit-broken mode or drain them entirely.",
            "Stop fan-out retries until the vendor service recovers.",
            "Queue affected orders with explicit customer-visible status markers.",
            "Track vendor recovery and re-enable traffic gradually.",
        ],
    ),
}


def infer_incident_type(scenario: Scenario) -> str:
    signal_blob = " ".join([scenario.title, scenario.summary, *scenario.signals]).lower()
    if any(keyword in signal_blob for keyword in ["login", "auth", "signing", "token"]):
        return "authentication"
    if any(keyword in signal_blob for keyword in ["etl", "warehouse", "dashboard", "schema"]):
        return "data_pipeline"
    if any(keyword in signal_blob for keyword in ["vendor", "shipping", "retry", "partner"]):
        return "third_party_dependency"
    return "checkout_performance"


def score_severity(scenario: Scenario) -> int:
    impact_blob = " ".join([scenario.business_impact, scenario.summary, *scenario.evidence]).lower()
    score = 2
    for keyword in ["revenue", "customer", "outage", "breach", "threatens", "blocked"]:
        if keyword in impact_blob:
            score += 1
    if any(keyword in impact_blob for keyword in ["high", "critical", "stop", "abandoning"]):
        score += 1
    return min(score, 5)


def select_runbook(scenario_id: str) -> Runbook:
    return RUNBOOKS[scenario_id]


def build_plan(verdict: Verdict, scenario: Scenario, memory: MemoryStore) -> list[str]:
    plan = [
        f"Assign {verdict.incident_type} owner to lead the first 15-minute response window.",
        f"Validate the incident hypothesis against {', '.join(scenario.systems)}.",
        f"Communicate the business impact: {scenario.business_impact}",
    ]
    prior_notes = memory.recall()
    if prior_notes:
        plan.append(f"Reuse the last learning note: {prior_notes[-1]}")
    plan.append(verdict.primary_recommendation)
    return plan


def run_agent(scenario: Scenario, operator_notes: str, memory: MemoryStore) -> AgentResult:
    incident_type = infer_incident_type(scenario)
    severity = score_severity(scenario)
    confidence = 0.74 if severity >= 4 else 0.82
    runbook = select_runbook(scenario.scenario_id)
    recommendation = runbook.steps[0]
    verdict = Verdict(
        incident_type=incident_type,
        severity=severity,
        confidence=confidence,
        primary_recommendation=recommendation,
    )
    plan_steps = build_plan(verdict, scenario, memory)
    memory_note = f"{scenario.title}: prioritize {incident_type} containment before broad investigation."
    memory.store(memory_note)
    if operator_notes.strip():
        memory.store(operator_notes)
    summary = AgentSummary(
        title=f"{scenario.title} triaged as {incident_type.replace('_', ' ')}",
        body=f"The agent sees a severity {severity} event with {int(confidence * 100)}% confidence and recommends immediate containment.",
    )
    return AgentResult(
        summary=summary,
        verdict=verdict,
        runbook=runbook,
        plan=Plan(steps=plan_steps),
        memory_updates=[memory_note] + ([operator_notes.strip()] if operator_notes.strip() else []),
    )
