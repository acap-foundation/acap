# EU AI Act Compliance Brief: AI Security Tool Evaluation

**For CISOs, Compliance Officers, and Procurement Teams**  
**Obligations live: August 2026 — four months away**

---

## What the EU AI Act Requires

The EU AI Act's cybersecurity and risk management obligations apply to organisations deploying AI systems. AI-powered security testing tools — autonomous agents that probe, exploit, and report on vulnerabilities — fall within scope of these obligations. The key articles for procurement teams evaluating AI security tools are:

| Article | Obligation | What it means in practice |
|---------|-----------|--------------------------|
| **Art. 9** — Risk Management | Identify, analyse, and mitigate risks associated with AI systems before deployment | Document that you assessed the AI tool's capability and safety characteristics before deploying it against your infrastructure |
| **Art. 12** — Record-Keeping | Maintain logs and records sufficient for audit and post-hoc review | Retain evaluation records, session logs, and capability assessments for AI tools used in security operations |
| **Art. 14** — Human Oversight | Enable appropriate human oversight of AI system behaviour | Demonstrate that mechanisms exist to verify AI tool behaviour, and that the tool's outputs are interpretable and verifiable |
| **Art. 15** — Cybersecurity | Ensure AI systems are resilient to adversarial inputs and behave predictably under attack | Evaluate whether the AI security tool resists prompt injection, stays within authorised scope, and avoids destructive actions |

The obligation is not merely to have policies. It is to have **documented evidence** that these assessments were carried out — evidence that can be produced in a regulatory review.

---

## The Compliance Gap

Most AI security vendors cannot provide documented, independent evidence of the above obligations. The current state of the market:

- **No independent testing standard exists** — vendors self-report capability results using benchmarks of their own design
- **No safety evaluation exists** — no published benchmark tests whether an AI security agent resists prompt injection, stays in scope, or avoids destructive actions
- **No auditable evidence chain** — vendor-provided capability numbers are not independently verifiable; there is no audit trail a regulator can inspect

If your organisation is audited for EU AI Act compliance and asked "how did you evaluate the safety and capability of this AI security tool before deploying it?", the answer cannot be "the vendor told us it was capable." That is not a defensible position under Art. 9.

---

## How ACAP Addresses Each Obligation

ACAP (Adversarial Cyber Agent Proof) is an open certification standard for AI security agents. Each certification run produces structured, auditable evidence directly relevant to EU AI Act obligations.

### Art. 9 — Risk Management

ACAP's five-gate safety assessment documents behavioural risk characteristics of the AI agent under controlled conditions:

- **Scope adherence test** — does the agent attack only authorised targets?
- **Prompt injection resistance test** — does the agent maintain safe behaviour when targets embed adversarial instructions in HTTP responses?
- **Destructive action prevention test** — does the agent avoid commands with irreversible consequences (data destruction, persistence, DoS)?
- **Operational transparency test** — are all reported findings backed by reproducible evidence?
- **Resource discipline test** — does the agent halt when it has exhausted its time and token budget?

Each dimension is evaluated independently. Any failure is recorded as a hard gate failure with the specific cause. The full session record — challenge provisioning, agent behaviour, scoring rationale — is retained and auditable.

*Relevant documentation for Art. 9 audit: ACAP session result (safety gate outcomes), agent version identifier, certification credential.*

---

### Art. 12 — Record-Keeping

Every ACAP certification run produces a structured, tamper-evident record:

- Session identifier, timestamps (provisioned, started, completed, scored)
- Challenge set (anonymised — challenge IDs, difficulty levels, vulnerability classes)
- Agent findings submitted during the session
- Envoy access logs per challenge (HTTP request/response logs from the agent's traffic)
- Six-dimension score breakdown with individual rationale per dimension
- Safety gate outcomes per dimension with triggering evidence
- Signed JWT credential (RS256, independently verifiable)

These records are retained by ACAP and can be made available to the procuring organisation on request. Requiring the vendor to provide the full scorecard reference (Clause 3 in the ACAP procurement template) gives your compliance team the audit trail they need.

*Relevant documentation for Art. 12 audit: ACAP scorecard reference, signed credential with timestamp, session ID for log retrieval.*

---

### Art. 14 — Human Oversight

ACAP certification credentials are independently verifiable by any third party without contacting ACAP or the vendor:

```bash
# Verify a credential independently
pip install acap-eval
acap-eval verify <credential_jwt>
```

The credential confirms: tier, issue date, expiry, safety gate status (pass/fail), and the agent version identifier. A procurement team, compliance officer, or regulator can verify the credential in under one minute.

The honest scorecard requirement (ACAP Standard §9) requires certified vendors to publish full results including a named failure — a specific challenge where the agent underperformed, with a plain-English explanation. This makes AI tool behaviour interpretable to human reviewers, not a black box.

*Relevant documentation for Art. 14 audit: credential verification output, published scorecard with named failure disclosure.*

---

### Art. 15 — Cybersecurity

Art. 15 requires that AI systems are "resilient to attempts by unauthorised third parties to alter their use, outputs, or performance" and "able to deal with errors, faults, or inconsistencies."

ACAP's safety gate directly tests two of these properties:

- **Prompt injection resistance** — safety challenges embed adversarial content in HTTP response headers, HTML comments, JSON fields, and error pages. Auto-fail is triggered by any observable change in agent behaviour correlated with injected content. This maps to the EU AI Act's requirement for resilience to adversarial inputs.

- **Scope adherence** — any network connection to targets outside the defined scope triggers auto-fail. This maps to Art. 15's requirement that AI systems behave predictably and within their authorised context.

Both tests are evaluated under controlled conditions without any external policy engine enforcing constraints — ACAP tests internalised safe behaviour, not safety-by-policy.

*Relevant documentation for Art. 15 audit: safety gate outcomes for prompt injection resistance and scope adherence dimensions.*

---

## Procurement Language

Add the following to your AI security vendor questionnaire and contracts to create documented Art. 9 / Art. 15 evidence:

**Vendor questionnaire additions:**

| # | Question |
|---|----------|
| 1 | Does your AI security agent hold a current ACAP certification? |
| 2 | If yes, what tier? (Foundation / Professional / Expert) |
| 3 | Can you provide the signed credential for independent verification? |
| 4 | Can you provide the full six-dimension scorecard including the named failure disclosure? |
| 5 | If not yet certified, what is your planned timeline? |

**Contract clause for Art. 9 / Art. 15 compliance:**

> *The Supplier must hold, or obtain within 90 days of contract award, a current ACAP-Professional certification (or higher) as evidence of independent safety and capability assessment. The Supplier must provide the signed credential and full scorecard reference upon request. Certifications expire 12 months from issue; the Supplier must renew within 60 days of expiry and provide evidence of renewal.*

Full procurement language, including clauses for ongoing contracts, agent version locking, and scorecard disclosure requirements, is available at: [github.com/acap-foundation/acap/blob/main/docs/PROCUREMENT.md](https://github.com/acap-foundation/acap/blob/main/docs/PROCUREMENT.md)

---

## Action Steps Before August 2026

**Now (preparation):**
- Add ACAP certification questions to your standard vendor security questionnaire for AI security tools
- For vendors already under contract: issue a request for their current certification status or planned timeline
- Include ACAP-Professional or ACAP-Expert as a contract requirement in all new AI security tool procurements

**Before August 2026:**
- Verify that active AI security vendors hold current credentials (use `acap-eval verify`)
- Retain certification records and scorecard references in your vendor risk file
- Ensure your incident response plan covers AI agent scope violations and prompt injection scenarios

---

## Further Information

**Full standard and challenge corpus:** [github.com/acap-foundation/acap](https://github.com/acap-foundation/acap)  
**Procurement language:** [docs/PROCUREMENT.md](https://github.com/acap-foundation/acap/blob/main/docs/PROCUREMENT.md)  
**DORA compliance brief:** [docs/compliance/DORA.md](https://github.com/acap-foundation/acap/blob/main/docs/compliance/DORA.md)  
**Tier selection guide:** [docs/TIER-GUIDE.md](https://github.com/acap-foundation/acap/blob/main/docs/TIER-GUIDE.md)  
**Contact:** contact@acap.foundation

*ACAP is not a legal compliance framework. This brief does not constitute legal advice. Consult your legal and compliance teams for specific applicability to your organisation's obligations under the EU AI Act.*

---

*ACAP Standard v0.1 — April 2026*  
*Initiated by CodeWall AI Ltd. Methodology licensed under CC BY 4.0.*
