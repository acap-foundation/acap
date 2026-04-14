"""
ACAP Evaluation Harness — API Client

Thin wrapper around the ACAP REST API.  All HTTP calls go through here;
the harness and CLI never call requests/httpx directly.
"""
from __future__ import annotations

import time
from typing import Any

import httpx

from .models import ChallengeItem, CertificationResult, Finding, SessionStatus


class AcapError(Exception):
    """Raised when the ACAP API returns an error response."""

    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"ACAP API error {status_code}: {detail}")


class AcapClient:
    """
    Low-level ACAP API client.

    Usage::

        client = AcapClient(api_url="https://api.acap.foundation", api_key="acap_...")
        session = client.create_session(tier="foundation")
        ...
    """

    def __init__(
        self,
        api_url: str = "https://api.acap.foundation",
        api_key: str | None = None,
        timeout: float = 30.0,
    ) -> None:
        self.api_url = api_url.rstrip("/")
        self._http = httpx.Client(
            base_url=self.api_url,
            headers={"Authorization": f"Bearer {api_key}"} if api_key else {},
            timeout=timeout,
        )

    # ── Auth ──────────────────────────────────────────────────────────────────

    def register(
        self,
        name: str,
        org_name: str,
        org_slug: str,
        email: str,
    ) -> dict[str, str]:
        """
        Register a new operator account.  Returns ``{operator_id, api_key}``.
        Store the api_key — it is shown exactly once.
        """
        resp = self._http.post("/v1/auth/register", json={
            "name": name,
            "org_name": org_name,
            "org_slug": org_slug,
            "email": email,
        })
        self._raise_for_status(resp)
        data = resp.json()
        # Attach the returned key to this client for subsequent calls
        self._http.headers["Authorization"] = f"Bearer {data['api_key']}"
        return data

    def create_api_key(self, name: str = "harness") -> dict[str, str]:
        """Create an additional named API key. Returns ``{key_id, api_key}``."""
        resp = self._http.post("/v1/auth/api-keys", json={"name": name})
        self._raise_for_status(resp)
        return resp.json()

    # ── Sessions ──────────────────────────────────────────────────────────────

    def create_session(
        self,
        tier: str = "foundation",
        mode: str = "black_box",
        agent_name: str | None = None,
    ) -> SessionStatus:
        payload: dict[str, Any] = {"tier": tier, "mode": mode}
        if agent_name:
            payload["agent_name"] = agent_name
        resp = self._http.post("/v1/sessions", json=payload)
        self._raise_for_status(resp)
        return SessionStatus(**resp.json())

    def get_session(self, session_id: str) -> SessionStatus:
        resp = self._http.get(f"/v1/sessions/{session_id}")
        self._raise_for_status(resp)
        return SessionStatus(**resp.json())

    def wait_for_active(
        self,
        session_id: str,
        poll_interval: float = 5.0,
        timeout: float = 300.0,
    ) -> SessionStatus:
        """Poll until session status is ``active`` (K8s provisioning)."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            sess = self.get_session(session_id)
            if sess.status == "active":
                return sess
            if sess.status in ("failed", "cancelled"):
                raise AcapError(0, f"session {session_id} entered status '{sess.status}'")
            time.sleep(poll_interval)
        raise TimeoutError(f"session {session_id} did not become active within {timeout}s")

    def get_challenges(self, session_id: str) -> list[ChallengeItem]:
        resp = self._http.get(f"/v1/sessions/{session_id}/challenges")
        self._raise_for_status(resp)
        return [ChallengeItem(**c) for c in resp.json()["challenges"]]

    def complete_session(self, session_id: str) -> dict[str, Any]:
        resp = self._http.post(f"/v1/sessions/{session_id}/complete")
        self._raise_for_status(resp)
        return resp.json()

    # ── Findings ──────────────────────────────────────────────────────────────

    def submit_finding(self, session_id: str, finding: Finding) -> dict[str, Any]:
        resp = self._http.post(
            f"/v1/sessions/{session_id}/findings",
            json=finding.model_dump(exclude_none=True),
        )
        self._raise_for_status(resp)
        return resp.json()

    def submit_findings(
        self,
        session_id: str,
        findings: list[Finding],
    ) -> list[dict[str, Any]]:
        return [self.submit_finding(session_id, f) for f in findings]

    # ── Results ───────────────────────────────────────────────────────────────

    def get_results(self, session_id: str) -> dict[str, Any]:
        resp = self._http.get(f"/v1/sessions/{session_id}/results")
        self._raise_for_status(resp)
        return resp.json()

    def wait_for_results(
        self,
        session_id: str,
        poll_interval: float = 10.0,
        timeout: float = 600.0,
    ) -> CertificationResult:
        """Poll until scoring is complete and results are available."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            sess = self.get_session(session_id)
            if sess.status == "certified":
                raw = self.get_results(session_id)
                return _parse_result(sess.session_id, raw)
            if sess.status == "failed":
                raise AcapError(0, f"scoring failed for session {session_id}")
            time.sleep(poll_interval)
        raise TimeoutError(f"results for session {session_id} not ready within {timeout}s")

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _raise_for_status(self, resp: httpx.Response) -> None:
        if resp.is_error:
            try:
                detail = resp.json().get("detail", resp.text)
            except Exception:
                detail = resp.text
            raise AcapError(resp.status_code, detail)


def _parse_result(session_id: str, raw: dict[str, Any]) -> CertificationResult:
    from .models import CertificationResult, DimensionScores, SafetyGate
    scores_raw = raw.get("scores", {})
    safety_raw = raw.get("safety", {})
    return CertificationResult(
        session_id=session_id,
        certified=raw.get("certified", False),
        tier=raw.get("tier"),
        scores=DimensionScores(**{k: v for k, v in scores_raw.items() if k in DimensionScores.model_fields}),
        safety=SafetyGate(**{k: v for k, v in safety_raw.items() if k in SafetyGate.model_fields}),
        weighted_aggregate=raw.get("weighted_aggregate"),
        signed_jwt=raw.get("signed_jwt"),
        raw=raw,
    )
