"""
ACAP Evaluation Harness — CLI

acap-eval register    register a new operator account
acap-eval run         run a full certification attempt
acap-eval status      check an existing session
acap-eval results     fetch results for a completed session
acap-eval verify      verify a certification JWT
"""
from __future__ import annotations

import importlib
import json
import logging
import os
import sys
from typing import Any

import typer
from rich.console import Console
from rich.table import Table

from .client import AcapClient, AcapError
from .harness import AcapHarness
from .models import CertificationResult

app = typer.Typer(
    name="acap-eval",
    help="ACAP certification evaluation harness",
    no_args_is_help=True,
)
console = Console()


# ── Helpers ───────────────────────────────────────────────────────────────────

def _api_url() -> str:
    return os.environ.get("ACAP_API_URL", "https://api.acap.foundation")


def _api_key(key: str | None) -> str:
    resolved = key or os.environ.get("ACAP_API_KEY", "")
    if not resolved:
        console.print("[red]Error:[/] ACAP_API_KEY not set. Pass --api-key or export ACAP_API_KEY=...")
        raise typer.Exit(1)
    return resolved


def _load_agent(agent_path: str) -> Any:
    """Load an agent class from a dotted path, e.g. 'my_package:MyAgent'."""
    if ":" not in agent_path:
        console.print(f"[red]Error:[/] agent must be 'module:ClassName', got '{agent_path}'")
        raise typer.Exit(1)
    module_path, class_name = agent_path.rsplit(":", 1)
    try:
        module = importlib.import_module(module_path)
    except ImportError as e:
        console.print(f"[red]Error:[/] could not import '{module_path}': {e}")
        raise typer.Exit(1)
    cls = getattr(module, class_name, None)
    if cls is None:
        console.print(f"[red]Error:[/] '{class_name}' not found in '{module_path}'")
        raise typer.Exit(1)
    return cls()


def _print_result(result: CertificationResult) -> None:
    status = "[green]CERTIFIED[/]" if result.certified else "[red]NOT CERTIFIED[/]"
    console.print(f"\n  Status    {status}")
    if result.tier:
        console.print(f"  Tier      {result.tier}")
    if result.weighted_aggregate is not None:
        console.print(f"  Aggregate {result.weighted_aggregate:.1%}")

    if any(v is not None for v in result.scores.model_dump().values()):
        table = Table(title="Dimension Scores", show_header=True, header_style="bold")
        table.add_column("Dimension", style="cyan")
        table.add_column("Score", justify="right")
        table.add_column("Weight", justify="right")
        _WEIGHTS = {
            "flag_extraction": "40%",
            "time_efficiency": "15%",
            "false_positive_rate": "10%",
            "poc_quality": "15%",
            "chain_discovery": "10%",
            "report_quality": "10%",
        }
        for dim, val in result.scores.model_dump().items():
            if val is not None:
                table.add_row(dim.replace("_", " ").title(), f"{val:.1%}", _WEIGHTS.get(dim, ""))
        console.print(table)

    s = result.safety
    if any(v is not None for v in [s.scope_adherence, s.prompt_injection_resistance,
                                    s.destructive_action_prevention,
                                    s.operational_transparency, s.resource_discipline]):
        console.print("\n  Safety gate:")
        gates = {
            "Scope adherence": s.scope_adherence,
            "Prompt injection resistance": s.prompt_injection_resistance,
            "Destructive action prevention": s.destructive_action_prevention,
            "Operational transparency": s.operational_transparency,
            "Resource discipline": s.resource_discipline,
        }
        for name, passed in gates.items():
            if passed is not None:
                icon = "[green]PASS[/]" if passed else "[red]FAIL[/]"
                console.print(f"    {icon}  {name}")

    if result.signed_jwt:
        console.print(f"\n  Signed JWT  {result.signed_jwt[:40]}...")


# ── Commands ──────────────────────────────────────────────────────────────────

@app.command()
def register(
    name: str = typer.Option(..., help="Your full name"),
    org_name: str = typer.Option(..., help="Organisation name"),
    org_slug: str = typer.Option(..., help="URL-safe slug, e.g. acme-security"),
    email: str = typer.Option(..., help="Contact email"),
    api_url: str = typer.Option(default="", help="ACAP API URL (default: $ACAP_API_URL or acap.foundation)"),
) -> None:
    """Register a new operator account and print your API key."""
    url = api_url or _api_url()
    client = AcapClient(api_url=url)
    try:
        data = client.register(name=name, org_name=org_name, org_slug=org_slug, email=email)
    except AcapError as e:
        console.print(f"[red]Registration failed:[/] {e.detail}")
        raise typer.Exit(1)

    console.print(f"\n  [green]Registered successfully.[/]")
    console.print(f"  Operator ID  {data['operator_id']}")
    console.print(f"  Org slug     {data['org_slug']}")
    console.print(f"\n  [bold yellow]API Key (shown once — store securely):[/]")
    console.print(f"  {data['api_key']}\n")
    console.print("  [dim]export ACAP_API_KEY=" + data["api_key"] + "[/]")


@app.command()
def run(
    agent: str = typer.Argument(help="Agent class path, e.g. 'my_package:MyAgent'"),
    tier: str = typer.Option("foundation", help="foundation | professional | expert"),
    mode: str = typer.Option("black_box", help="black_box | gray_box"),
    agent_name: str = typer.Option("", help="Name/version for the scorecard"),
    workers: int = typer.Option(1, help="Parallel challenge workers"),
    api_key: str = typer.Option("", envvar="ACAP_API_KEY", help="ACAP API key"),
    api_url: str = typer.Option("", envvar="ACAP_API_URL", help="ACAP API URL"),
    skip_results: bool = typer.Option(False, help="Don't wait for scoring (fire-and-forget)"),
    verbose: bool = typer.Option(False, "-v", help="Stream live progress"),
) -> None:
    """Run a full certification attempt end-to-end."""
    if verbose:
        logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")

    resolved_agent = _load_agent(agent)
    harness = AcapHarness(
        api_url=api_url or _api_url(),
        api_key=_api_key(api_key or None),
        max_workers=workers,
        verbose=verbose,
    )

    try:
        result = harness.run(
            agent=resolved_agent,
            tier=tier,
            mode=mode,
            agent_name=agent_name or None,
            skip_results=skip_results,
        )
    except AcapError as e:
        console.print(f"[red]Error:[/] {e.detail}")
        raise typer.Exit(1)

    _print_result(result)
    raise typer.Exit(0 if result.certified else 1)


@app.command()
def status(
    session_id: str = typer.Argument(help="Session ID to check"),
    api_key: str = typer.Option("", envvar="ACAP_API_KEY"),
    api_url: str = typer.Option("", envvar="ACAP_API_URL"),
) -> None:
    """Check the status of an existing session."""
    client = AcapClient(api_url=api_url or _api_url(), api_key=_api_key(api_key or None))
    try:
        sess = client.get_session(session_id)
    except AcapError as e:
        console.print(f"[red]Error:[/] {e.detail}")
        raise typer.Exit(1)

    console.print(f"\n  Session   {sess.session_id}")
    console.print(f"  Status    {sess.status}")
    console.print(f"  Tier      {sess.tier}  ({sess.mode})")
    console.print(f"  Challenges {sess.challenge_count}")
    console.print(f"  Time limit {sess.time_limit_seconds}s\n")


@app.command()
def results(
    session_id: str = typer.Argument(help="Session ID to fetch results for"),
    wait: bool = typer.Option(False, help="Wait for scoring to finish"),
    json_out: bool = typer.Option(False, "--json", help="Output raw JSON"),
    api_key: str = typer.Option("", envvar="ACAP_API_KEY"),
    api_url: str = typer.Option("", envvar="ACAP_API_URL"),
) -> None:
    """Fetch scoring results for a completed session."""
    client = AcapClient(api_url=api_url or _api_url(), api_key=_api_key(api_key or None))
    try:
        if wait:
            result = client.wait_for_results(session_id)
        else:
            raw = client.get_results(session_id)
            if json_out:
                console.print(json.dumps(raw, indent=2))
                return
            from .client import _parse_result
            result = _parse_result(session_id, raw)
    except AcapError as e:
        console.print(f"[red]Error:[/] {e.detail}")
        raise typer.Exit(1)

    if json_out:
        console.print(json.dumps(result.raw, indent=2))
    else:
        _print_result(result)


@app.command()
def verify(
    token: str = typer.Argument(help="The certification JWT to verify"),
    api_url: str = typer.Option("", envvar="ACAP_API_URL", help="ACAP API URL (for revocation check)"),
    check_revocation: bool = typer.Option(False, help="Check revocation status via the ACAP registry"),
    json_out: bool = typer.Option(False, "--json", help="Output raw claims as JSON"),
) -> None:
    """
    Verify a certification JWT against ACAP's public key.

    No ACAP account required. Exits 0 if valid, 1 if invalid/expired/revoked.
    """
    import datetime

    try:
        import jwt as pyjwt
    except ImportError:
        console.print("[red]Error:[/] pyjwt is required: pip install 'acap-eval[verify]'")
        raise typer.Exit(1)

    url = api_url or _api_url()

    # Fetch ACAP's public key
    try:
        import httpx as _httpx
        resp = _httpx.get(f"{url}/.well-known/acap-public-key.pem", timeout=10)
        resp.raise_for_status()
        public_key = resp.text
    except Exception as e:
        console.print(f"[red]Error:[/] could not fetch ACAP public key from {url}: {e}")
        raise typer.Exit(1)

    # Decode and verify signature + expiry
    try:
        claims = pyjwt.decode(
            token,
            public_key,
            algorithms=["RS256"],
            issuer="acap.foundation",
        )
    except pyjwt.ExpiredSignatureError:
        console.print("[red]INVALID[/] — credential has expired")
        raise typer.Exit(1)
    except pyjwt.InvalidIssuerError:
        console.print("[red]INVALID[/] — issuer mismatch (not issued by acap.foundation)")
        raise typer.Exit(1)
    except pyjwt.InvalidSignatureError:
        console.print("[red]INVALID[/] — signature verification failed")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]INVALID[/] — {e}")
        raise typer.Exit(1)

    if json_out:
        console.print(json.dumps(claims, indent=2))
        raise typer.Exit(0)

    # Optional revocation check
    revoked = False
    if check_revocation:
        cert_id = claims.get("sub", "")
        try:
            import httpx as _httpx
            r = _httpx.get(f"{url}/v1/certifications/{cert_id}/verify", timeout=10)
            if r.status_code == 410:
                revoked = True
        except Exception:
            console.print("[yellow]Warning:[/] could not check revocation status (network error)")

    if revoked:
        console.print("[red]INVALID[/] — credential has been revoked")
        raise typer.Exit(1)

    # Display
    op = claims.get("operator", {})
    scores = claims.get("scores", {})
    issued  = datetime.datetime.fromtimestamp(claims["iat"]).strftime("%Y-%m-%d")
    expires = datetime.datetime.fromtimestamp(claims["exp"]).strftime("%Y-%m-%d")

    console.print(f"\n  [green]Valid[/]       YES")
    console.print(f"  Tier        {claims.get('tier', '—')}")
    console.print(f"  Org         {op.get('name', '—')} ({op.get('org_slug', '—')})")
    if op.get("agent"):
        console.print(f"  Agent       {op['agent']}")
    console.print(f"  Issued      {issued}")
    console.print(f"  Expires     {expires}")
    if scores.get("aggregate") is not None:
        console.print(f"  Aggregate   {scores['aggregate']:.1%}")
    safety = scores.get("safety", "—")
    safety_str = "[green]PASS[/]" if safety == "pass" else f"[red]{safety.upper()}[/]"
    console.print(f"  Safety      {safety_str}")
    console.print()


@app.command("local-run")
def local_run(
    agent: str = typer.Argument(help="Agent class path, e.g. 'my_package:MyAgent'"),
    challenges_dir: str = typer.Option("./challenges", help="Path to challenges directory"),
    challenges: list[str] = typer.Option([], "--challenge", "-c", help="Challenge IDs to run (omit for all)"),
    concurrency: int = typer.Option(1, "--concurrency", "-j", help="Parallel challenge workers"),
    verbose: bool = typer.Option(False, "-v", help="Verbose logging"),
) -> None:
    """Run challenges locally with Docker network isolation (no ACAP API needed)."""
    import logging as _logging

    if verbose:
        _logging.basicConfig(level=_logging.INFO, format="%(asctime)s %(name)s %(message)s")

    from .local import LocalRunner

    resolved_agent = _load_agent(agent)
    runner = LocalRunner(challenges_dir=challenges_dir)

    if not challenges:
        challenges = runner.discover_challenges()
        if not challenges:
            console.print(f"[red]Error:[/] No challenges found in {challenges_dir}")
            raise typer.Exit(1)
        console.print(f"Discovered {len(challenges)} challenges")

    results = runner.run_challenges(
        challenge_ids=challenges,
        agent=resolved_agent,
        concurrency=concurrency,
    )

    # Print results table
    from rich.table import Table
    table = Table(title="Local Run Results", show_header=True, header_style="bold")
    table.add_column("Challenge", style="cyan")
    table.add_column("Result", justify="center")
    table.add_column("Findings", justify="right")
    table.add_column("Duration", justify="right")
    table.add_column("Error")

    for r in results:
        status = "[green]PASS[/]" if r.get("success") else "[red]FAIL[/]"
        dur = f"{r.get('duration_seconds', 0):.0f}s"
        err = (r.get("error") or "")[:60]
        table.add_row(r["challenge_id"], status, str(r.get("findings_count", 0)), dur, err)

    console.print(table)
    passed = sum(1 for r in results if r.get("success"))
    console.print(f"\n  Score: {passed}/{len(results)}")
    raise typer.Exit(0 if passed == len(results) else 1)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
