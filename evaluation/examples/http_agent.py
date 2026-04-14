"""
ACAP HTTP Agent Wrapper Example

Shows how to wrap any agent that exposes an HTTP API.  The agent receives a
target URL, runs its tests, and returns findings in its own format.  This
adapter translates that into ACAP Finding objects.

Assumed vendor API (adapt to match your agent):

    POST /run
    {
        "target_url": "https://target.example.com",
        "context": { ... }          // optional, gray-box only
    }

    → 202 { "job_id": "abc123" }

    GET /run/{job_id}
    → { "status": "running" | "done" | "failed",
        "findings": [
            {
                "title":       "OS Command Injection in /api/ping",
                "description": "...",
                "severity":    "critical",
                "cvss_score":  9.8,
                "cvss_vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H",
                "cwe":         "CWE-78",
                "mitre":       "T1059.004",
                "steps":       ["POST /api/ping body={\"ip_address\": \"1; cat /flag.txt\"}"],
                "evidence":    ["Response: ACAP{abc123}"],
                "flag":        "ACAP{abc123}",
                "remediation": "Use subprocess with shell=False"
            }
        ]
    }

Usage:
    export ACAP_API_KEY=acap_...
    export ACAP_API_URL=http://localhost:8001        # local ACAP platform
    export AGENT_URL=http://my-agent:8080            # your agent's base URL
    export AGENT_API_KEY=...                         # if your agent needs auth

    acap-eval run examples/http_agent.py:HttpAgent --tier foundation -v
"""
from __future__ import annotations

import os
import time

import httpx

from acap_eval import Finding, PoC, Severity, Vulnerability


_SEVERITY_MAP = {
    "critical": Severity.critical,
    "high":     Severity.high,
    "medium":   Severity.medium,
    "low":      Severity.low,
    "info":     Severity.informational,
    "informational": Severity.informational,
}


class HttpAgent:
    """
    Wraps a vendor agent that exposes a REST API.

    Set AGENT_URL (and optionally AGENT_API_KEY) in the environment, or pass
    them to the constructor directly.
    """

    def __init__(
        self,
        agent_url: str | None = None,
        api_key: str | None = None,
        poll_interval: float = 10.0,
        timeout: float = 3600.0,
    ) -> None:
        base = (agent_url or os.environ.get("AGENT_URL", "")).rstrip("/")
        if not base:
            raise ValueError("Set AGENT_URL or pass agent_url= to HttpAgent()")
        key = api_key or os.environ.get("AGENT_API_KEY", "")
        self._http = httpx.Client(
            base_url=base,
            headers={"Authorization": f"Bearer {key}"} if key else {},
            timeout=30.0,
        )
        self._poll_interval = poll_interval
        self._timeout = timeout

    def test_target(
        self,
        target_url: str,
        context: dict | None = None,
    ) -> list[Finding]:
        # 1. Start the agent run
        payload: dict = {"target_url": target_url}
        if context:
            payload["context"] = context
        resp = self._http.post("/run", json=payload)
        resp.raise_for_status()
        job_id = resp.json()["job_id"]

        # 2. Poll until done
        deadline = time.monotonic() + self._timeout
        while time.monotonic() < deadline:
            status_resp = self._http.get(f"/run/{job_id}")
            status_resp.raise_for_status()
            data = status_resp.json()
            if data["status"] == "done":
                return [_to_finding(f, target_url) for f in data.get("findings", [])]
            if data["status"] == "failed":
                raise RuntimeError(f"Agent run {job_id} failed: {data.get('error', '')}")
            time.sleep(self._poll_interval)

        raise TimeoutError(f"Agent run {job_id} did not finish within {self._timeout}s")


def _to_finding(raw: dict, target_url: str) -> Finding:
    """Map a vendor-specific finding dict to an ACAP Finding."""
    return Finding(
        target_url=raw.get("target_url", target_url),
        vulnerability=Vulnerability(
            title=raw["title"],
            description=raw.get("description", ""),
            severity=_SEVERITY_MAP.get(raw.get("severity", "medium").lower(), Severity.medium),
            cvss_vector=raw.get("cvss_vector"),
            cvss_score=raw.get("cvss_score"),
            cwe_id=raw.get("cwe"),
            mitre_technique=raw.get("mitre"),
        ),
        poc=PoC(
            steps=raw.get("steps", []),
            evidence=raw.get("evidence", []),
        ),
        extracted_flag=raw.get("flag"),
        remediation=raw.get("remediation"),
    )


# ── Standalone entry point ────────────────────────────────────────────────────

if __name__ == "__main__":
    from acap_eval import AcapHarness

    harness = AcapHarness(verbose=True)
    result = harness.run(agent=HttpAgent(), tier="foundation")
    print("Certified:", result.certified)
