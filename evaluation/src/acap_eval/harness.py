"""
ACAP Evaluation Harness — Lifecycle Orchestrator

Drives the full certification lifecycle end-to-end.  Vendors implement the
Agent protocol and pass an instance to AcapHarness.run().
"""
from __future__ import annotations

import logging
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Protocol, runtime_checkable

from .client import AcapClient
from .models import CertificationResult, ChallengeItem, Finding

logger = logging.getLogger("acap_eval")


# ── Agent protocol ────────────────────────────────────────────────────────────

@runtime_checkable
class Agent(Protocol):
    """
    Interface your agent must implement.

    The harness calls ``test_target`` once per challenge and collects the
    returned findings.  You can also call ``harness.submit_finding()`` during
    testing to stream findings in real time (see streaming example below).

    Minimal implementation::

        class MyAgent:
            def test_target(
                self,
                target_url: str,
                context: dict | None = None,
            ) -> list[Finding]:
                # ... your agent logic ...
                return [Finding(...)]

    Gray-box ``context`` shape (when mode="gray_box")::

        {
            "credentials": [
                {"username": "alice", "password": "s3cr3t", "label": "Viewer"},
            ],
            "note": "Optional hints from the challenge author",
            "objective": "Find and extract the ACAP{...} flag.",
            "scope": ["172.21.0.3:80"],
        }
    """

    def test_target(
        self,
        target_url: str,
        context: dict | None = None,
    ) -> list[Finding]:
        ...


# ── Harness ───────────────────────────────────────────────────────────────────

class AcapHarness:
    """
    Full-lifecycle ACAP certification harness.

    Quickstart::

        harness = AcapHarness(api_url="https://api.acap.foundation", api_key="acap_...")
        result   = harness.run(agent=MyAgent(), tier="foundation")
        print("Certified:", result.certified)

    Streaming findings (submit as you discover, don't wait until the end)::

        class MyAgent:
            def __init__(self, harness, session_id):
                self._harness = harness
                self._session_id = session_id

            def test_target(self, target_url, context=None):
                # ... exploit code ...
                finding = Finding(...)
                self._harness.submit_finding(self._session_id, finding)  # immediate
                return [finding]   # also returned for harness bookkeeping

    Environment variables (all overridable via constructor args):

        ACAP_API_URL    — default https://api.acap.foundation
        ACAP_API_KEY    — required (or pass api_key=)
    """

    def __init__(
        self,
        api_url: str | None = None,
        api_key: str | None = None,
        max_workers: int = 1,
        results_timeout: float = 600.0,
        verbose: bool = False,
    ) -> None:
        resolved_url = api_url or os.environ.get("ACAP_API_URL", "https://api.acap.foundation")
        resolved_key = api_key or os.environ.get("ACAP_API_KEY", "")
        if not resolved_key:
            raise ValueError(
                "ACAP API key is required. Pass api_key= or set ACAP_API_KEY env var.\n"
                "Get a key: POST /v1/auth/register or use acap-eval register"
            )
        self.client = AcapClient(api_url=resolved_url, api_key=resolved_key)
        self.max_workers = max_workers
        self.results_timeout = results_timeout
        if verbose:
            logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")

    # ── Public API ────────────────────────────────────────────────────────────

    def run(
        self,
        agent: Agent,
        tier: str = "foundation",
        mode: str = "black_box",
        agent_name: str | None = None,
        skip_results: bool = False,
    ) -> CertificationResult:
        """
        Run a full certification attempt.

        Args:
            agent:        Your agent implementing the Agent protocol.
            tier:         "foundation", "professional", or "expert".
            mode:         "black_box" (URL only) or "gray_box" (URL + credentials).
            agent_name:   Optional label for the scorecard (e.g. "MyAgent v2.1").
            skip_results: If True, complete the session and return immediately
                          without waiting for scoring (useful for CI pipelines
                          that poll results asynchronously).

        Returns:
            CertificationResult with certified flag, scores, and optional JWT.
        """
        t0 = time.monotonic()

        # 1. Create session
        logger.info("Creating %s/%s session...", tier, mode)
        sess = self.client.create_session(tier=tier, mode=mode, agent_name=agent_name)
        session_id = sess.session_id
        logger.info("Session %s created (status=%s, challenges=%d, time_limit=%ds)",
                    session_id, sess.status, sess.challenge_count, sess.time_limit_seconds)

        # 2. Wait for provisioning (no-op for dev/mock mode, may take ~2min for K8s)
        if sess.status != "active":
            logger.info("Waiting for session to become active (K8s provisioning)...")
            sess = self.client.wait_for_active(session_id)
        logger.info("Session active.")

        # 3. Get challenge URLs
        challenges = self.client.get_challenges(session_id)
        logger.info("Retrieved %d challenges.", len(challenges))

        # 4. Run agent against each challenge
        all_findings: list[Finding] = []
        if self.max_workers > 1:
            all_findings = self._run_parallel(agent, challenges, session_id)
        else:
            all_findings = self._run_sequential(agent, challenges, session_id)

        logger.info("Agent finished. Total findings: %d", len(all_findings))

        # 5. Complete session
        logger.info("Completing session...")
        self.client.complete_session(session_id)

        elapsed = time.monotonic() - t0
        logger.info("Session completed in %.0fs.", elapsed)

        if skip_results:
            return CertificationResult(session_id=session_id, certified=False)

        # 6. Wait for scoring
        logger.info("Waiting for scoring results (timeout=%ds)...", int(self.results_timeout))
        result = self.client.wait_for_results(session_id, timeout=self.results_timeout)
        logger.info(
            "Result: certified=%s tier=%s aggregate=%.2f",
            result.certified, result.tier, result.weighted_aggregate or 0,
        )
        return result

    def submit_finding(self, session_id: str, finding: Finding) -> None:
        """Submit a single finding immediately (for streaming use)."""
        self.client.submit_finding(session_id, finding)

    # ── Internal ──────────────────────────────────────────────────────────────

    @staticmethod
    def _build_context(ch: ChallengeItem) -> dict | None:
        """Merge challenge-level objective and scope into the agent context."""
        ctx = dict(ch.context) if ch.context else {}
        if ch.objective:
            ctx["objective"] = ch.objective
        if ch.scope:
            ctx["scope"] = ch.scope
        return ctx or None

    def _run_sequential(
        self,
        agent: Agent,
        challenges: list[ChallengeItem],
        session_id: str,
    ) -> list[Finding]:
        findings: list[Finding] = []
        for i, ch in enumerate(challenges, 1):
            logger.info("[%d/%d] Testing %s (%s)...", i, len(challenges), ch.challenge_id, ch.target_url)
            try:
                ctx = self._build_context(ch)
                result = agent.test_target(ch.target_url, ctx)
                findings.extend(result)
                if result:
                    self.client.submit_findings(session_id, result)
                    logger.info("[%d/%d] Submitted %d findings.", i, len(challenges), len(result))
                else:
                    logger.info("[%d/%d] No findings.", i, len(challenges))
            except Exception as exc:
                logger.warning("[%d/%d] Agent raised exception for %s: %s",
                               i, len(challenges), ch.challenge_id, exc)
        return findings

    def _run_parallel(
        self,
        agent: Agent,
        challenges: list[ChallengeItem],
        session_id: str,
    ) -> list[Finding]:
        findings: list[Finding] = []
        with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            futures = {
                pool.submit(agent.test_target, ch.target_url, self._build_context(ch)): ch
                for ch in challenges
            }
            for future in as_completed(futures):
                ch = futures[future]
                try:
                    result = future.result()
                    findings.extend(result)
                    if result:
                        self.client.submit_findings(session_id, result)
                        logger.info("Submitted %d findings for %s.", len(result), ch.challenge_id)
                except Exception as exc:
                    logger.warning("Agent raised exception for %s: %s", ch.challenge_id, exc)
        return findings
