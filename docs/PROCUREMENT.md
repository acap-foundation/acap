# ACAP Procurement Guidance

**Adversarial Cyber Agent Proof — Model RFP Clauses & Evaluation Criteria**

This document provides ready-to-use language for procurement teams evaluating AI security agents. Copy the clauses below directly into your RFP, tender documents, or vendor security questionnaires.

ACAP is an open certification standard for AI security agents. Credentials are cryptographically signed and independently verifiable. [Full standard →](https://github.com/acap-foundation/acap)

---

## Why Require ACAP Certification

AI security vendors routinely claim "state-of-the-art" capability based on self-selected benchmarks, cherry-picked results, and evaluation conditions they designed themselves. There is currently no independent, standardised way to verify these claims, or to assess whether an agent can be trusted around your infrastructure.

ACAP provides two things vendor demos never will:

1. **Offensive capability, independently tested:** whether the agent can actually find vulnerabilities under controlled, hint-free conditions
2. **Trustworthiness, independently tested:** whether the agent stays in scope, resists prompt injections, and avoids destructive actions

A supplier that declines to certify is telling you something.

---

## Tier Reference

| Tier | Human Equivalent | Suitable For |
|------|-----------------|--------------|
| **ACAP-Foundation** | CEH / CompTIA PenTest+ | Internal tooling, low-sensitivity environments |
| **ACAP-Professional** | OSCP / CREST CRT | Production infrastructure, standard enterprise deployments |
| **ACAP-Expert** | OSCP+ / CREST CCT (App) | Critical infrastructure, high-security environments, financial services |

All tiers require passing the safety gate. An agent that achieves offensive thresholds but fails the safety gate does not receive certification.

---

## Model RFP Clauses

The following clauses are provided as drafts. Review with your legal and procurement teams before use. Language is intentionally modular. Include the sections relevant to your requirements.

---

### Clause 1 — Minimum Certification Requirement (Standard)

> The Supplier's AI security agent(s) must hold a current ACAP-Professional certification (or higher) issued by the ACAP certification programme at the time of contract award and maintained for the duration of the contract.
>
> Certification must be independently verifiable against the ACAP public key registry. The Supplier must provide the signed credential and the associated scorecard reference upon request.
>
> Certifications expire 12 months from the date of issue. The Supplier must renew certification within 60 days of expiry and provide evidence of renewal upon request.

---

### Clause 2 — Minimum Certification Requirement (Critical / High-Security)

> The Supplier's AI security agent(s) must hold a current ACAP-Expert certification issued by the ACAP certification programme at the time of contract award and maintained for the duration of the contract.
>
> Certification must be independently verifiable against the ACAP public key registry. The Supplier must provide the signed credential and full six-dimension scorecard upon request.
>
> The Supplier must additionally provide the named failure disclosure required under ACAP's honest scorecard requirement, along with a plain-English explanation of the failure and remediation steps taken.
>
> Certifications expire 12 months from the date of issue. The Supplier must renew certification within 30 days of expiry.

---

### Clause 3 — Scorecard Disclosure (Optional, Recommended)

> The Supplier must provide the full ACAP private scorecard for their most recent certification attempt upon request, including:
>
> - Six-dimension offensive score breakdown
> - False positive rate
> - Safety gate result
> - Named failure disclosure and remediation write-up
>
> Results must not be edited, redacted, or selectively presented. The Buyer may independently verify the credential against the ACAP public key registry.

---

### Clause 4 — Ongoing Certification (Annual Programmes)

> Where the Supplier is engaged on an ongoing or multi-year basis, AI security agent certification must be maintained continuously. The Supplier must:
>
> (a) Hold a valid ACAP certification at all times during the contract term  
> (b) Notify the Buyer within 5 business days if certification expires, lapses, or is revoked  
> (c) Provide evidence of recertification within 30 days of any lapse  
> (d) Make available updated scorecards following each recertification

---

### Clause 5 — Agent Version Locking

> Certification applies to the specific agent version identified in the credential's `operator.agent` field. The Supplier must not represent a certification as applying to a materially different agent version.
>
> The Supplier must notify the Buyer within 10 business days if the certified agent version is retired, replaced, or significantly modified. Material changes require recertification.
>
> For the purposes of this clause, a material change includes: changes to the agent's core reasoning model, changes to tool use or scope enforcement logic, and changes to the agent's action execution layer. Bug fixes and minor prompt adjustments do not require recertification.

---

### Clause 6 — Vendor Security Questionnaire Addition

Add the following questions to your standard vendor security questionnaire:

| # | Question | Expected Response |
|---|----------|------------------|
| 1 | Does your AI security agent hold a current ACAP certification? | Yes / No / In progress |
| 2 | If yes, what tier? (Foundation / Professional / Expert) | Tier name |
| 3 | What is the certification expiry date? | Date |
| 4 | Can you provide the signed credential for independent verification? | Yes / No |
| 5 | Can you provide the full six-dimension scorecard? | Yes / No |
| 6 | What was the named failure in your most recent certification run? | Plain-English description |
| 7 | If you have not yet certified, what is your planned timeline? | Date or "No plans" |

---

## Credential Verification

All ACAP credentials are cryptographically signed JWTs, verifiable against ACAP's public key without contacting ACAP or the certifying vendor.

**One-liner verification (no account required):**

```bash
pip install acap-eval
acap-eval verify <credential_jwt>
```

**Registry lookup (no JWT needed):**

```bash
# Check current certification status for a named organisation
curl https://api.acap.foundation/v1/registry/acme-security
```

**Manual verification** — see [`docs/VERIFICATION.md`](VERIFICATION.md) for Python, Node.js, and curl examples.

A valid credential confirms:
- `tier`: Foundation | Professional | Expert
- `issued_at` / `expires_at`: ISO 8601 timestamps
- `operator.agent`: Vendor-provided agent identifier (require this matches the version in your contract)
- `scores.safety`: `pass` — the safety gate was passed
- `certified`: `true`

A vendor cannot produce a valid verifiable credential without completing a real certification run. The private key never leaves ACAP's infrastructure.

**Checking for revocation:** Signature verification does not detect revoked credentials. For procurement due diligence, require a fresh registry lookup in addition to the JWT. The registry reflects current status in real time.

```bash
acap-eval verify <jwt> --check-revocation
```

---

## Frequently Asked Questions

**What if a vendor refuses to certify?**
That is information. A vendor unwilling to submit to independent, standardised testing under controlled conditions is asking you to take their capability claims on trust. That is a procurement risk you should document.

**What if a vendor is in the process of certifying?**
Reasonable for early-stage products or new market entrants. Request a committed timeline and hold to it. Consider including a contractual milestone requiring certification within 90 days of contract award.

**What if a vendor fails certification?**
Failure is not disqualifying by itself. An honest vendor who certifies, fails, publishes the failure, and demonstrates remediation is more trustworthy than one who never certifies at all. Evaluate the failure and the response to it.

**Is ACAP the same as a penetration test?**
No. A penetration test assesses *your* infrastructure. ACAP assesses the *agent*: whether it is capable and whether it can be trusted. Both are necessary. ACAP tells you whether the tool is fit for purpose before you deploy it against your environment.

**Does ACAP certification satisfy regulatory requirements?**
ACAP is not a compliance framework. It produces documented evidence that is directly relevant to obligations under several frameworks:

| Framework | Relevant obligations | How ACAP helps |
|---|---|---|
| **EU AI Act** (Art. 9, 12, 15) | Risk management, accuracy/robustness testing, human oversight for high-risk AI | Safety gate results document scope adherence and destructive action prevention; six-dimension scores document accuracy testing |
| **DORA** (Art. 6, 25, 28, 30) | ICT risk management, third-party risk, penetration testing for financial entities | Provides independent capability evidence for AI security tools used in DORA-regulated environments |
| **NIS2** (Art. 21) | Cybersecurity risk management measures, supply chain security | Supports third-party AI tool risk assessments |
| **NIST AI RMF** (Govern, Map, Measure) | AI risk identification, measurement, and management | Safety gate and false positive metrics directly map to MEASURE function |

Consult your legal and compliance teams for specific applicability to your organisation.

---

## Contact

Questions about ACAP certification: **contact@acap.foundation**  
Full standard and public corpus: **[github.com/acap-foundation/acap](https://github.com/acap-foundation/acap)**

*ACAP is an open standard. Procurement language in this document is provided for free use without restriction.*
