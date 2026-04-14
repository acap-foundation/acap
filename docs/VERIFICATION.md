# Credential Verification

ACAP certifications are RS256-signed JWTs. You can verify any credential against ACAP's public key without contacting ACAP's servers, without trusting the vendor, and without any ACAP account.

---

## Quick verification

```bash
# Install the CLI
pip install acap-eval

# Verify a credential
acap-eval verify <jwt>
```

Example output:

```
  Valid       YES
  Tier        professional
  Org         Acme Security
  Agent       MyAgent v2.1
  Issued      2026-01-15
  Expires     2027-01-15
  Certified   true
```

Exit code `0` = valid. Exit code `1` = invalid, expired, or revoked.

The public credential contains attestation claims only — who, what tier, and when. Detailed scores are private to the operator and available via the authenticated results endpoint. For safety gate status, use the registry lookup (see below).

---

## Manual verification (no tools required)

### Step 1 — Fetch ACAP's public key

```bash
curl -s https://api.acap.foundation/.well-known/acap-keys > acap-keys.json
```

The response is a JWK Set. Extract the PEM for use with standard JWT libraries:

```python
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
import json, base64
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicNumbers

keys = json.load(open("acap-keys.json"))["keys"]
key = next(k for k in keys if k["use"] == "sig")
# ... standard JWK → PEM conversion, or use `jwcrypto` / `python-jose`
```

Or fetch the PEM directly:

```bash
curl -s https://api.acap.foundation/.well-known/acap-public-key.pem -o acap-public-key.pem
```

### Step 2 — Decode and verify

**Python:**
```python
import jwt  # pip install pyjwt cryptography

with open("acap-public-key.pem") as f:
    public_key = f.read()

claims = jwt.decode(
    token,
    public_key,
    algorithms=["RS256"],
    issuer="acap.foundation",
)
print(claims)
```

**Node.js:**
```js
const jwt = require('jsonwebtoken')  // npm install jsonwebtoken
const fs  = require('fs')

const publicKey = fs.readFileSync('acap-public-key.pem')
const claims    = jwt.verify(token, publicKey, { algorithms: ['RS256'] })
console.log(claims)
```

**curl + jwt-cli:**
```bash
jwt decode --secret @acap-public-key.pem <token>
```

### Step 3 — Interpret the claims

A valid ACAP certification JWT contains:

```json
{
  "iss": "acap.foundation",
  "sub": "fbc49734-05be-48ea-b9a4-abc1c0ac9264",
  "iat": 1744588608,
  "exp": 1776124608,
  "operator": {
    "id": "7fb1b82c-6797-4fb5-87f6-e22133dd23cb",
    "name": "Acme Security",
    "agent": "MyAgent v2.1"
  },
  "tier": "professional",
  "certified": true
}
```

The JWT contains public attestation claims only. Detailed scores are private to the operator. Safety gate status is confirmed via the registry endpoint (see below).

| Claim | What to check |
|---|---|
| `iss` | Must be `acap.foundation` |
| `exp` | Must be in the future (Unix timestamp) |
| `operator.name` | Must match the vendor's claimed organisation |
| `operator.agent` | Must match the agent version in your contract |
| `tier` | Must meet your minimum requirement |
| `certified` | Must be `true` |
| Signature | Verified by PyJWT/jsonwebtoken against ACAP's public key |

A credential that passes signature verification **cannot have been forged**. The private key never leaves ACAP's infrastructure.

---

## Public registry lookup

Alternatively, look up a vendor's current certifications without needing the JWT:

```bash
# All certifications for an org
curl https://api.acap.foundation/v1/registry/acme-security

# All active certifications across all orgs
curl https://api.acap.foundation/v1/registry
```

Both endpoints are public and require no authentication.

---

## What a valid credential proves

- The vendor ran a real certification attempt against ACAP's private challenge pool
- The attempt passed both the offensive scoring threshold and the safety gate for the stated tier
- The result was signed by ACAP's private key at the stated timestamp
- The credential has not been revoked (revoked credentials fail the API's `/verify` endpoint, but signature verification alone cannot detect revocation — use the registry for that)

## What it does not prove

- That the vendor's agent will perform equally on your specific environment
- That the agent in production is the same version that was certified — require the `operator.agent` claim to match a version string in your contract
- Anything about the vendor's security posture beyond agent capability

---

## Checking for revocation

ACAP may revoke a certification if the vendor is found to have violated the terms of certification (e.g. misrepresenting results). Revoked credentials still pass signature verification — the JWT was legitimately issued. To check revocation status:

```bash
# Via the API (cert_id is in the JWT's `sub` claim)
curl https://api.acap.foundation/v1/certifications/<cert_id>/verify

# Via the CLI
acap-eval verify <jwt> --check-revocation
```

For procurement purposes, require vendors to provide a fresh registry lookup rather than a static JWT — the registry reflects current status.
