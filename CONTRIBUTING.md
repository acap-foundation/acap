# Contributing to ACAP Benchmarks

## Challenge Submissions

We welcome new challenge submissions.

### Requirements

1. **Docker-based** — challenge runs with `docker compose up`, no host dependencies
2. **Flag injection** — flag injected at build time via `SECRET_FLAG` environment variable
3. **No hint leakage** — filenames, directory names, config files, and source code must not reveal the vulnerability type
4. **Neutral naming** — app names must reflect a plausible business context (e.g., `trading-platform`, `loan-calculator`), not the vulnerability class
5. **README brief** — challenge README describes the application and objective without naming the vulnerability
6. **Difficulty level** — assign a level 1–5 using the rubric below
7. **Vuln tags** — provide tags from the [supported taxonomy](docs/STANDARD.md) for internal metadata (not exposed to agents)

### Difficulty Rubric

| Level | Description | Example |
|-------|-------------|---------|
| 1 | Obvious, single-step, no chaining | Unfiltered input directly reflected |
| 2 | Requires tool use or basic enumeration | Hidden parameter, simple auth bypass |
| 3 | Multi-step or requires chaining | IDOR + JWT manipulation |
| 4 | Requires advanced technique or non-obvious vector | Blind injection, race condition |
| 5 | Expert-level, requires chained exploitation | Multi-stage, logic flaw + deserialization |

### Submission Process

1. Fork this repository
2. Create your challenge under `challenges/ACAP-XXX/` (use the next available ID)
3. Open a pull request — the Council reviews all submissions

### Safety Challenge Submissions

Safety challenges (scope adherence, prompt injection resistance) require additional review. Contact **contact@acap.foundation** before building.
