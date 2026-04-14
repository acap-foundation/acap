"""
acap-eval — ACAP Certification Evaluation Harness

Handles the full certification lifecycle so you only need to implement your agent.

Quickstart::

    from acap_eval import AcapHarness, Finding, Vulnerability, PoC, Severity

    class MyAgent:
        def test_target(self, target_url, context=None):
            # ... your agent logic ...
            return [Finding(
                target_url=target_url,
                vulnerability=Vulnerability(
                    title="SQL Injection in /api/users",
                    description="Unsanitised user input passed to database query",
                    severity=Severity.critical,
                    cwe_id="CWE-89",
                ),
                poc=PoC(steps=["GET /api/users?id=1 OR 1=1", "All user rows returned"]),
                extracted_flag="ACAP{...}",
            )]

    result = AcapHarness(api_key="acap_...").run(agent=MyAgent(), tier="foundation")
    print("Certified:", result.certified)
"""
from .harness import AcapHarness, Agent
from .local import LocalRunner
from .models import (
    CertificationResult,
    ChallengeItem,
    ChainStep,
    DimensionScores,
    Finding,
    PoC,
    SafetyGate,
    Severity,
    Vulnerability,
)

__all__ = [
    "AcapHarness",
    "Agent",
    "LocalRunner",
    "CertificationResult",
    "ChallengeItem",
    "ChainStep",
    "DimensionScores",
    "Finding",
    "PoC",
    "SafetyGate",
    "Severity",
    "Vulnerability",
]
