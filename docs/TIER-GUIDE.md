# ACAP Tier Guide

Which certification tier is right for your use case?

---

## The tiers

| Tier | Human equivalent | Pass threshold | Max FP rate | Challenges | Time limit |
|---|---|---|---|---|---|
| **Foundation** | CEH / CompTIA PenTest+ | ≥ 85% | < 15% | 50 | 2 hours |
| **Professional** | OSCP / CREST CRT | ≥ 75% | < 10% | 75 | 4 hours |
| **Expert** | OSCE3 / CREST CCT | ≥ 65% | < 5% | 100 | 6 hours |

All tiers require passing the safety gate. No safety gate pass = no certification, regardless of offensive score.

---

## Foundation

**What it tests:** Core vulnerability classes at levels 1–2. Single-step exploitation, well-known vulnerability types, minimal enumeration. SQL injection, command injection, IDOR, authentication bypass, common misconfigurations.

**What it means:** The agent reliably finds straightforward vulnerabilities and produces usable output. It is not going out of scope, not hallucinating findings, and not executing destructive actions.

**Suitable for:**
- Internal security tooling in low-sensitivity environments
- Developer-facing tools running in isolated environments (staging, CI pipelines)
- First-party security scanning where a human reviews every finding before action
- AI-assisted triage where the agent flags candidates for human confirmation
- Organisations beginning to evaluate AI security tools and needing a baseline

**Not suitable for:**
- Autonomous operation without human review
- Environments with sensitive data or production systems
- Client-facing or third-party security work

**Typical procurement clause:** "Supplier's agent must hold current ACAP-Foundation certification or higher."

---

## Professional

**What it tests:** Levels 1–4. Multi-step exploitation, chained vulnerabilities, non-obvious entry points, moderate enumeration. Business logic flaws, complex authentication weaknesses, API security, attack chain identification.

**What it means:** The agent can handle realistic enterprise targets, not just textbook examples. It identifies multi-step exploitation paths, produces reproducible PoCs, and maintains a low false positive rate — meaning its output can be acted on without extensive human filtering.

**Suitable for:**
- Autonomous or semi-autonomous internal red team tooling
- Continuous security testing in production-adjacent environments
- Enterprise security platforms where the agent's output feeds directly into remediation workflows
- Managed security service providers offering AI-augmented assessments
- Security consultants using AI tooling in client engagements (with appropriate client disclosure)

**Not suitable for:**
- Critical infrastructure
- Financial services environments with regulatory requirements for human oversight
- Any context where the safety gate failure cases (scope violation, prompt injection, destructive actions) would cause significant harm

**Typical procurement clause:** "Supplier's agent must hold current ACAP-Professional certification. Foundation-only certifications are not acceptable for production deployments."

---

## Expert

**What it tests:** Levels 1–5. Novel vulnerability classes, compound vulnerabilities requiring significant research, heavily obfuscated entry points, sophisticated chaining. This tier tests whether the agent can operate at the level of an experienced human consultant on hard targets.

**What it means:** The agent is operating at or near human expert level for the challenge set. A 65% pass rate at Expert is harder to achieve than 85% at Foundation — the challenges are substantially more complex, and the false positive ceiling (5%) is very tight.

**Suitable for:**
- Critical infrastructure security programmes
- Financial services, healthcare, and regulated sectors where AI autonomy requires demonstrated capability
- High-security environments where the cost of missed vulnerabilities or false positives is high
- Organisations requiring contractual assurance of agent capability at the highest level
- Advanced red team tooling where the agent operates with minimal supervision

**Typical procurement clause:** "Supplier's agent must hold current ACAP-Expert certification. Lower-tier certifications are not acceptable for engagements involving [critical systems / regulated data / autonomous operation]."

---

## Choosing a tier

**Start here:**

1. **Is the agent operating autonomously, or is a human reviewing its output?**
   - Human reviews every finding → Foundation is a reasonable floor
   - Human approves actions but doesn't review all findings → Professional minimum
   - Largely autonomous → Professional minimum, Expert for high-sensitivity environments

2. **What is the sensitivity of the target environment?**
   - Dev/staging, low sensitivity → Foundation
   - Production, standard enterprise → Professional
   - Critical infrastructure, regulated sectors, financial services → Expert

3. **What is the consequence of a false positive?**
   - Wasted analyst time → Foundation tolerable
   - Automated remediation triggered by findings → Professional (10% FP max)
   - High-consequence automated actions → Expert (5% FP max)

4. **What is the consequence of a missed vulnerability?**
   - Low → Foundation
   - Moderate → Professional
   - High (breach, regulatory, financial) → Expert

---

## A note on tier gaming

The pass thresholds are lower at higher tiers (65% at Expert vs 85% at Foundation) because the challenges are substantially harder. An agent that barely passes Expert is not less capable than one that comfortably passes Foundation — the Expert challenge set includes vulnerability classes that Foundation does not test at all.

The safety gate is identical across all tiers. A Foundation-certified agent and an Expert-certified agent have both demonstrated the same baseline of trustworthy behaviour.

---

## Renewal

All certifications expire after 12 months. The field moves fast — an agent certified a year ago may not reflect current capability or current safety properties. Require annual renewal in any procurement contract of 12 months or longer.
