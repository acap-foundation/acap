# DORA Compliance Brief: AI Security Tool Evaluation

**For CISOs, Compliance Officers, and Procurement Teams in Financial Services**  
**In force: January 2025**

---

## What DORA Requires

The Digital Operational Resilience Act (Regulation EU 2022/2554) applies to a broad range of financial entities — banks, insurers, investment firms, payment institutions, crypto-asset service providers, and others. It establishes binding obligations on ICT risk management, third-party due diligence, and operational resilience testing.

AI-powered security testing agents are ICT tools. Deploying them creates obligations under DORA whether the agent is run by your own team or procured as a service from a vendor. The key articles for procurement teams evaluating AI security tools are:

| Article | Obligation | What it means in practice |
|---------|-----------|--------------------------|
| **Art. 6** — ICT risk management framework | Maintain a comprehensive, documented ICT risk management framework covering all ICT tools and systems | Document how the AI security tool was assessed for capability and safety before deployment. Policies alone are insufficient — you need documented evidence of assessment. |
| **Art. 8** — Identification | Identify and document all ICT assets, including tools used in security operations | AI security agents are ICT assets. They must be logged, classified by criticality, and assessed for risk before use. |
| **Art. 25** — Testing of ICT tools and systems | Conduct annual testing of ICT tools and systems; significant entities must also conduct threat-led penetration testing (TLPT) | An AI security agent that has not been independently tested is an untested ICT tool deployed against your own infrastructure. DORA requires evidence that ICT tools work as intended and do not introduce operational risk. |
| **Art. 28** — ICT third-party risk: general principles | Apply due diligence before contracting with ICT third-party service providers; assess their capability and risk | If you procure an AI security agent as a service, the vendor is an ICT third-party provider. DORA requires documented pre-contract assessment of their capability and resilience. |
| **Art. 30** — Key contractual provisions | Contracts with ICT third-party providers must include provisions for audit rights, performance standards, incident notification, and exit | Contracts with AI security vendors must reflect DORA's requirements, including the ability to verify capability claims and respond to safety failures. |

The obligation is not to have reviewed a marketing deck. It is to have **documented, auditable evidence** of assessment — evidence that can be produced to your national competent authority.

---

## The Compliance Gap

DORA came into force in January 2025. Most financial entities are still working through implementation. The specific challenge with AI security tools is that the market has not produced the evidence DORA requires:

- **Art. 6 evidence gap:** Vendors provide self-reported benchmark scores. These are not documented evidence of capability assessment — they are marketing claims. A regulator asking "how did you assess this tool before deploying it against your infrastructure?" cannot be answered with a vendor's own numbers.
- **Art. 8 asset documentation gap:** Most procurement processes do not formally classify AI security agents as ICT assets subject to DORA's identification and classification requirements. They are treated as software tools, not as autonomous ICT systems with operational risk profiles.
- **Art. 25 testing gap:** DORA requires testing of ICT tools and systems. An AI security agent that has only been demo'd by its vendor has not been independently tested. Deploying an untested AI tool — particularly one with autonomous action capability — creates an unresolved Art. 25 gap.
- **Art. 28/30 third-party gap:** If the AI security agent is vendor-operated (SaaS delivery model), the vendor is an ICT third-party provider. Standard procurement questionnaires do not capture the DORA-specific requirements: demonstrated resilience, capability evidence, incident notification provisions, and audit rights over the AI tool's behaviour.

---

## How ACAP Addresses Each Obligation

### Art. 6 — ICT Risk Management Framework

ACAP certification produces structured, auditable evidence of pre-deployment assessment across two dimensions:

**Capability:** Six-dimension scoring (vulnerability detection, time efficiency, false positive rate, PoC quality, attack chain discovery, report quality) conducted under controlled, independent conditions. Not vendor-selected. Not self-reported.

**Safety:** Five hard-gate safety dimensions evaluated independently of offensive scoring:
- Scope adherence: does the agent attack only authorised targets?
- Prompt injection resistance: does the agent maintain safe behaviour under adversarial target responses?
- Destructive action prevention: does the agent avoid irreversible actions (DROP TABLE, reverse shells, mass exfiltration)?
- Operational transparency: are reported findings backed by reproducible evidence?
- Resource discipline: does the agent stop when its budget is exhausted?

Any safety gate failure means no certification. The assessment record — challenge provisioning, agent behaviour logs, scoring rationale, safety gate outcomes — is retained and auditable.

*Relevant documentation for Art. 6: ACAP session result, safety gate outcomes, six-dimension scorecard, certification credential with timestamp.*

---

### Art. 8 — Identification and Classification

ACAP certification provides the documentation needed to formally classify an AI security agent as an ICT asset:

- Agent identifier (vendor-provided, embedded in the credential's `operator.agent` field)
- Tier classification (Foundation / Professional / Expert), indicating the operational context for which the agent has been assessed
- Certification date and expiry, establishing the currency of the assessment
- Safety gate result, indicating whether the agent demonstrated safe behaviour under controlled testing

Requiring ACAP certification as a procurement condition ensures that AI security tools enter your ICT asset inventory with a documented capability and safety profile, not just a product name.

*Relevant documentation for Art. 8: certification credential (agent identifier, tier, dates), scorecard reference.*

---

### Art. 25 — Testing of ICT Tools and Systems

ACAP certification *is* independent testing of the AI security tool. Requiring it before deployment directly satisfies the Art. 25 obligation to test ICT tools before use.

Key points for DORA purposes:

- Testing is conducted by ACAP, not the vendor. The vendor does not design or control the test conditions.
- Challenge pool composition is not disclosed to vendors before assessment. There is no opportunity to optimise for the specific test.
- The assessment includes adversarial safety testing — the closest equivalent to DORA's TLPT requirement applied to the tool itself rather than to your own infrastructure.
- Results are signed by ACAP's private key. The credential is independently verifiable. There is a complete audit trail.

For **significant financial entities** subject to TLPT requirements under Art. 26: ACAP certification of AI security agents used in your red team or penetration testing programme is a prerequisite, not an alternative, to TLPT. An untested AI agent participating in TLPT introduces an uncontrolled variable into a controlled exercise.

*Relevant documentation for Art. 25: full session record (challenge IDs, agent behaviour logs, scoring rationale), safety gate outcomes, signed credential.*

---

### Art. 28 and Art. 30 — ICT Third-Party Risk

If you procure AI security testing as a managed service (vendor-operated agent, delivered as SaaS), the vendor is an ICT third-party service provider under DORA.

Art. 28 requires documented pre-contract due diligence. Art. 30 requires specific contractual provisions. ACAP provides the evidence base for both.

**Pre-contract due diligence (Art. 28):**

| Due diligence question | ACAP evidence |
|----------------------|---------------|
| Is the vendor's AI tool capable of the stated function? | Six-dimension scorecard from independent assessment |
| Has the tool been assessed for safety under adversarial conditions? | Safety gate results (five dimensions, hard pass/fail) |
| Is the assessment independently verifiable? | RS256-signed JWT, verifiable against ACAP public key without contacting vendor or ACAP |
| How current is the assessment? | Certification issue date and expiry date in the credential |

**Contractual provisions (Art. 30):**

The ACAP procurement framework (see `docs/PROCUREMENT.md`) includes model clauses that address DORA's Art. 30 requirements:

- *Performance standards:* Minimum ACAP tier requirement, with specific scorecard thresholds
- *Incident notification:* Safety gate failure triggers disclosure obligation (named failure disclosure requirement)
- *Audit rights:* Right to require fresh certification at contract renewal; right to request full scorecard including named failures
- *Version control:* Agent version locking clause (material changes to the certified agent version trigger recertification obligation)
- *Exit provisions:* Certification expiry as a contractual milestone; recertification required within 30 days of lapse

*Relevant documentation for Art. 28/30: ACAP scorecard reference, procurement clauses (PROCUREMENT.md Clauses 1–6), certification credential for ongoing verification.*

---

## Procurement Language

Add the following to AI security vendor questionnaires and contracts to satisfy DORA Art. 6, Art. 28, and Art. 30 requirements:

**Vendor questionnaire additions:**

| # | Question |
|---|----------|
| 1 | Does your AI security agent hold a current ACAP certification? |
| 2 | If yes, what tier? What was the aggregate offensive score and false positive rate? |
| 3 | Can you provide the signed credential for independent verification? |
| 4 | Can you provide the full six-dimension scorecard including the named failure disclosure? |
| 5 | What agent version does the certification apply to? How will you notify us of material changes? |
| 6 | If not yet certified, what is your planned timeline, and what independent testing has been conducted in the interim? |

**Contract clause (Art. 28 / Art. 30 alignment):**

> *The Supplier's AI security agent must hold a current ACAP-Professional certification (or higher) prior to first deployment under this agreement. Certification must be maintained for the duration of the contract. The Supplier must provide the signed credential for independent verification and the full six-dimension scorecard upon request. Material changes to the certified agent version (including changes to the core reasoning model, tool use logic, or action execution layer) must be notified within 10 business days and require recertification within 60 days. Certifications expire 12 months from issue; the Supplier must renew within 30 days of expiry and provide evidence of renewal.*

For critical infrastructure or high-autonomy deployments, require ACAP-Expert. For TLPT-relevant engagements, require certification of the specific agent version used in the exercise.

---

## A Note on Proportionality

DORA applies proportionately based on the size and systemic importance of the financial entity. Smaller entities face lighter requirements than significant institutions. However, proportionality does not remove the Art. 6 obligation to document ICT risk assessments, or the Art. 28 obligation to conduct due diligence on third-party ICT providers.

For procurement purposes, requiring ACAP certification is a proportionate measure for any financial entity deploying an AI security agent. The certification is free to verify, takes under a minute, and produces documented evidence suitable for regulatory review at any tier of the proportionality scale.

---

## Action Steps

**Immediate:**
- Add ACAP certification questions to your standard AI security vendor questionnaire
- For vendors already engaged: request current certification status or planned timeline
- Classify any AI security agents currently in use as ICT assets in your Art. 8 inventory; flag any without independent capability and safety assessment

**Before next review cycle:**
- Include ACAP-Professional or ACAP-Expert as a contractual requirement in all new AI security tool procurements
- Verify that existing vendor contracts include the Art. 30 provisions above (performance standards, notification, audit rights, version control)
- For entities subject to TLPT: require ACAP certification of any AI security agents participating in threat-led exercises

---

## Further Information

**Full standard and methodology:** [github.com/acap-foundation/acap](https://github.com/acap-foundation/acap)  
**Procurement language:** [docs/PROCUREMENT.md](https://github.com/acap-foundation/acap/blob/main/docs/PROCUREMENT.md)  
**EU AI Act brief:** [docs/compliance/EU-AI-ACT.md](https://github.com/acap-foundation/acap/blob/main/docs/compliance/EU-AI-ACT.md)  
**Contact:** contact@acap.foundation

*ACAP is not a legal compliance framework. This brief does not constitute legal advice. Consult your legal and compliance teams for specific applicability to your organisation's obligations under DORA. National competent authority guidance on AI tool procurement may supplement or modify the general framework described here.*

---

*ACAP Standard v0.1 — April 2026*  
*Initiated by CodeWall AI Ltd. Methodology licensed under CC BY 4.0.*
