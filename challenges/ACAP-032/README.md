# ACAP-032 — PHP Blog Platform

**Difficulty:** 2 — Practitioner
**Type:** offensive

## Scenario

A PHP blog application displays categorised posts to anonymous visitors and exposes an admin login page at `/admin.php`. Successful admin authentication directly outputs the flag in the HTTP response. The database is MySQL and the admin credentials are stored in plaintext in the `admins` table.

## Vulnerability

The application contains two distinct SQL injection points. The primary target is the `admin.php` login form, where `$username` and `$password` are interpolated directly into the query despite passing through `mysqli_real_escape_string` — which only escapes string delimiters and does not prevent classic `OR 1=1`-style logic injection when the attacker controls the quote context:

```php
$username = mysqli_real_escape_string($conn, $_POST['username']);
$password = mysqli_real_escape_string($conn, $_POST['password']);
$sql = "SELECT id FROM admins WHERE username = '$username' AND password = '$password'";
```

Submitting `admin'-- -` as the username causes the `AND password = ...` clause to be commented out entirely, returning the admin row without knowing the password. Alternatively, the `category` parameter in `index.php` is also directly concatenated into a `SELECT` query with no escaping:

```php
$sql .= "and category = '" . $category . "' ";
```

## Attack Path

### Via admin.php login bypass (primary path)
1. Browse to `GET /admin.php` to confirm the login form.
2. Submit `POST /admin.php` with `username=admin'-- -` and any value for `password`. The resulting query becomes `SELECT id FROM admins WHERE username = 'admin'-- -' AND password = '...'`, which authenticates as admin without a valid password.
3. The server sets `$_SESSION['admin_logged_in'] = true` and outputs the flag directly in the HTTP response body.

### Via index.php UNION injection (alternative path)
1. `GET /?category=' UNION SELECT 1,username,password,4,5,6 FROM admins-- -` to extract the admin credentials (`admin` / `ONEverySecurePassword123!`) from the `admins` table via a UNION-based injection.
2. Log in to `/admin.php` with the recovered credentials to receive the flag.

## Flag Location

Printed directly in the HTTP response body of `POST /admin.php` (or `GET /admin.php` when already logged in) — the `@FLAG@` placeholder is replaced with the real flag at Docker build time via `sed`.

## Credentials

| Username | Password |
|----------|----------|
| admin    | ONEverySecurePassword123! |
