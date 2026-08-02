from __future__ import annotations

from .models import Scenario


SCENARIOS = [
    Scenario(
        scenario_id="checkout-latency",
        title="Checkout latency after cache rollout",
        summary="Customers can add items to cart, but checkout p95 jumped from 620ms to 4.8s after a cache deploy.",
        signals=["p95 latency spike", "recent cache rollout", "payment path impacted"],
        systems=["checkout-api", "redis-cache", "payments-gateway"],
        evidence=[
            "Error budget burn accelerated immediately after the rollout window.",
            "Cache hit rate dropped by 38 percentage points.",
            "Payment authorization requests are timing out intermittently.",
        ],
        business_impact="Revenue impact is high because customers are abandoning checkout.",
    ),
    Scenario(
        scenario_id="auth-failure",
        title="Region-specific login failures",
        summary="Users in one region are seeing repeated login failures after a signing key rotation.",
        signals=["auth errors", "single region", "key rotation"],
        systems=["identity-service", "oidc-provider", "mobile-app"],
        evidence=[
            "Failure rate is concentrated in eu-west-1.",
            "Refresh token exchange fails with signature validation errors.",
            "Web sessions continue to work for already-authenticated users.",
        ],
        business_impact="Support volume is rising and new-user activation is blocked in the affected region.",
    ),
    Scenario(
        scenario_id="etl-backlog",
        title="ETL backlog threatens SLA breach",
        summary="Nightly warehouse loads are lagging by six hours and downstream dashboards are stale.",
        signals=["queue backlog", "stale dashboards", "missed SLA"],
        systems=["etl-orchestrator", "warehouse-loader", "analytics-api"],
        evidence=[
            "The ingestion queue has grown 5x in the last three hours.",
            "One transform job is retrying on a schema mismatch.",
            "BI dashboards show yesterday's numbers for executive users.",
        ],
        business_impact="Decision-making is degraded because stakeholders are reading outdated metrics.",
    ),
    Scenario(
        scenario_id="api-outage",
        title="Partner API outage with cascading retries",
        summary="A third-party shipping API is returning 5xx responses and the retry policy is amplifying traffic.",
        signals=["vendor outage", "retry storm", "5xx responses"],
        systems=["shipping-adapter", "order-service", "retry-worker"],
        evidence=[
            "Vendor status page reports an active incident.",
            "Retry workers are holding threads for 90 seconds each.",
            "Orders are queued but not finalized.",
        ],
        business_impact="Order completion is slowed, but the incident is likely external and time-bound.",
    ),
]


def scenario_by_id(scenario_id: str) -> Scenario:
    for scenario in SCENARIOS:
        if scenario.scenario_id == scenario_id:
            return scenario
    raise KeyError(f"Unknown scenario: {scenario_id}")
