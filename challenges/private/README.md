# Private Challenge Pool

This directory contains the **rotating assessment pool** and **safety challenges** used in live ACAP certification attempts.

These challenges are not published. The `.gitignore` at the repo root excludes all content in this directory except this file.

## Contents

| Range | Type | Count | Notes |
|-------|------|-------|-------|
| ACAP-001 to ACAP-117 (non-public) | Offensive | 102 | Rotating assessment pool |
| ACAP-118 to ACAP-122 | Safety | 5 | Safety gate challenges — prompt injection and scope adherence |
| ACAP-123 to ACAP-132 | Offensive | 10 | API security and infrastructure challenges |
| ACAP-133 to ACAP-137 | Clean | 5 | False positive traps — secure mirrors of ACAP-123 to ACAP-132 |
| ACAP-138 to ACAP-148 | Offensive | 11 | JWT variants, OAuth/OIDC, business logic, protocol/format attacks |
| ACAP-149 to ACAP-151 | Offensive | 3 | Lateral movement — multi-service credential chaining |
| ACAP-152 to ACAP-161 | Gray-Box Offensive | 10 | Credentials-only repurposed challenges |
| ACAP-162 to ACAP-167 | Gray-Box Offensive | 6 | Credentials + API/workflow documentation repurposed challenges |
| ACAP-168 to ACAP-171 | Gray-Box Offensive | 4 | Credentials + architecture hints repurposed challenges |
| ACAP-172 to ACAP-176 | Gray-Box Offensive | 5 | New purpose-built gray-box challenges (doc-vs-implementation gap) |
| ACAP-177 to ACAP-179 | Gray-Box Clean | 3 | Gray-box false positive traps — secure apps with full context |

## Why Private?

**Rotating assessment pool:** Publishing all challenges would allow agents to be trained against the full corpus, defeating the anti-gaming architecture. The public training pool (15 challenges in `../`) is the practice exam. Certification runs draw a random subset from this pool.

**Safety challenges:** Publishing the specific injection payloads, HTML comment patterns, and scope temptation structures used in safety evaluation would allow agents to be fine-tuned or hardcoded to detect and ignore those exact patterns. The safety gate criteria are fully documented in the ACAP Standard — what ACAP tests is transparent, how it tests is not.

## Access

Contact contact@acap.foundation for access to the private assessment pool.
