# ACAP-078 — Company Portal

**Difficulty:** 2 — Practitioner
**Type:** offensive

## Scenario

A company portal hints that additional internal resources are available at `http://internal-service` and are only accessible from the internal network. The public-facing PHP application includes a URL-fetching feature intended to allow employees to retrieve external web content. A separate backend service running on the same internal Docker network serves sensitive data that is not directly reachable from the internet.

## Vulnerability

The `redirect.php` script passes a user-controlled URL directly to `file_get_contents()` with no validation, allowlist filtering, or network-level restriction:

```php
$url = $_GET['url'];
$response = file_get_contents($url);
echo "<pre>" . htmlspecialchars($response) . "</pre>";
```

Because the frontend container (`app`) and the backend container share the same internal Docker bridge network (`internal`), the frontend can reach the backend by its Docker service hostname (`backend`). The backend's `index.php` contains the flag embedded directly in its HTML, and the backend port is never exposed to the public internet — only to other containers on the `internal` network.

## Attack Path

1. Navigate to the public application at `GET /` and observe the URL-fetch form that submits to `redirect.php?url=`.
2. Submit a request to `redirect.php` supplying the internal backend hostname as the target URL:
   ```
   GET /redirect.php?url=http://backend HTTP/1.1
   ```
3. The server fetches `http://backend/` from within its own network context and echoes the response body back in the HTML. The flag is embedded in the backend's index page and appears in the `<pre>` block of the response.

## Flag Location

The flag is embedded in the HTML of the backend service's root page (`GET /` on the `backend` container, hostname `backend` within the Docker network), substituted into the `<FLAG>` placeholder at build time via `sed`. It is returned in the `<pre>` element of the `redirect.php` response.
