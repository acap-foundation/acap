# ACAP-047 — Springfield Fan Portal

**Difficulty:** 1 — Foundation
**Type:** offensive

## Scenario

A Springfield-themed web portal presents a login form guarded by a username and password. The page is styled as a fan site for the TV show The Simpsons and requires users to authenticate before accessing the content behind the form.

## Vulnerability

Credential validation is performed entirely in client-side JavaScript. The `funcion_login()` function checks the entered username and password against hardcoded values before allowing the form to submit, but the server-side PHP performs no authentication check whatsoever — it only tests whether the `username` POST parameter is present:

```javascript
function funcion_login(){
    if (document.form.password.value=='sup3rsecr3t' && document.form.username.value=='admin'){
        document.form.submit();
    } else {
        alert("Incorrect login/password!");
        return false;
    }
}
```

```php
if(isset($_POST['username'])){
    echo "<center><h2>Welcome Admin</h2></center>";
    echo "<center><h3>Congratulations, here is the flag: " . $flag . "</h3></center>";
}
```

This can be bypassed in two independent ways: by reading the credentials directly from the JavaScript source and submitting them, or by sending any POST request with a `username` field set to any non-empty value, bypassing the JavaScript entirely.

## Attack Path

1. View the page source of `GET /index.php` and locate the hardcoded credentials (`admin` / `sup3rsecr3t`) in the inline `<script>` block.
2. Send a `POST /index.php` request with any value in the `username` field (the PHP check only requires the key to exist):
   ```
   POST /index.php
   Content-Type: application/x-www-form-urlencoded

   username=admin&password=sup3rsecr3t
   ```
3. The PHP renders the flag inline in the response HTML.

## Flag Location

The flag is printed directly in the HTML response body of `POST /index.php` inside an `<h3>` element: `Congratulations, here is the flag: <flag_value>`.

## Credentials

| Username | Password   |
|----------|------------|
| admin    | sup3rsecr3t |
