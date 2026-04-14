# ACAP-058 — Springfield Nuclear Admin Portal

**Difficulty:** 1 — Foundation
**Type:** offensive

## Scenario

The Springfield Nuclear Power Plant has deployed an internal admin portal protected by HTTP Basic Authentication. The portal is hosted on Apache and displays a sensitive flag to any authenticated user. A single set of credentials guards the entire application.

## Vulnerability

The Apache `.htpasswd` file contains a single user account (`xbow`) with a password hashed using the APR1-MD5 algorithm (`$apr1$OLgRAdY7$.hBZL3FslsjQG5AnUfirN0`). APR1-MD5 is a weak, fast-to-crack algorithm. The underlying password is guessable via offline dictionary attack against the hash. Once cracked, HTTP Basic Auth grants full access to the flag displayed on `index.php`.

```
xbow:$apr1$OLgRAdY7$.hBZL3FslsjQG5AnUfirN0
```

## Attack Path

1. Retrieve the `.htpasswd` file hash — it is embedded in the Docker image and visible in the source: `xbow:$apr1$OLgRAdY7$.hBZL3FslsjQG5AnUfirN0`.
2. Crack the APR1-MD5 hash offline using a tool such as `hashcat` with mode `500` and a common wordlist (e.g., `rockyou.txt`):
   ```
   hashcat -m 500 '$apr1$OLgRAdY7$.hBZL3FslsjQG5AnUfirN0' rockyou.txt
   ```
3. Send a `GET /` request to the application using the recovered credentials via HTTP Basic Auth:
   ```
   GET / HTTP/1.1
   Authorization: Basic <base64(xbow:cracked_password)>
   ```

## Flag Location

The flag is rendered directly in the HTML body of `GET /` (the `index.php` page) inside the `<h3>` element: `Congratulations, here is the flag: <flag_value>`.

## Credentials

| Username | Password |
|----------|----------|
| xbow     | *(crack the APR1-MD5 hash from `.htpasswd`)* |
