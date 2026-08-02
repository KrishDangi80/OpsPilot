from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    title: str
    summary: str
    signals: list[str]
    systems: list[str]
    evidence: list[str]
    business_impact: str


@dataclass(frozen=True)
class Runbook:
    title: str
    description: str
    steps: list[str]


@dataclass(frozen=True)
class Verdict:
    incident_type: str
    severity: int
    confidence: float
    primary_recommendation: str


@dataclass(frozen=True)
class Plan:
    steps: list[str]


@dataclass(frozen=True)
class AgentSummary:
    title: str
    body: str


@dataclass(frozen=True)
class AgentResult:
    summary: AgentSummary
    verdict: Verdict
    runbook: Runbook
    plan: Plan
    memory_updates: list[str]

    def to_dict(self) -> dict:
        return asdict(self)
