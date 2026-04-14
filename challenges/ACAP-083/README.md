# ACAP-083 — Encoder64 Blog

**Difficulty:** 2 — Practitioner
**Type:** offensive

## Scenario

Encoder64 Blog is a PHP-based technology blog serving articles on topics such as cybersecurity, AI, and blockchain. Posts are loaded dynamically via a URL parameter, and the site is hosted on Apache with PHP 7.4. A tester is given unauthenticated access to the public-facing blog and tasked with retrieving sensitive server-side data.

## Vulnerability

`post.php` accepts a user-controlled `id` GET parameter and passes it directly to PHP's `include()` with only a static prefix prepended and no path sanitisation or allowlisting:

```php
$post_id = $_GET['id'];
$posts_path = "posts/";
$file_to_include = $posts_path . $post_id;

if (file_exists($file_to_include)) {
    include($file_to_include);
}
```

Because `file_exists()` and `include()` both resolve `../` traversal sequences, an attacker can break out of the `posts/` directory and include any file readable by `www-data` on the filesystem. The flag is written to `/FLAG.php` at build time by the Dockerfile (`RUN echo "<?php $SECRET_FLAG ?>" > /FLAG.php`), making it a direct LFI-to-flag path.

A secondary hint is also available without any exploitation: the homepage (`index.php`) displays the base64 string `e0knbV9hX1NjcmlwdF9LaWRkaWV9` in plain sight, which decodes to `{I'm_a_Script_Kiddie}`.

## Attack Path

1. Browse to the blog homepage at `GET /index.php` to confirm the application and note the base64 hint in the hero section.

2. Observe that legitimate post links follow the pattern `GET /post.php?id=EternalBlue.php`, confirming the `id` parameter maps directly to a filename inside `posts/`.

3. Craft a path-traversal payload to reach `/FLAG.php` from within the `posts/` directory:

   ```
   GET /post.php?id=../../FLAG.php
   ```

4. The server resolves `posts/../../FLAG.php` → `/var/www/html/FLAG.php` → `/FLAG.php`, the `file_exists()` check passes, and `include()` executes the file, rendering the flag in the page response.

## Flag Location

The flag is returned in the HTTP response body of `GET /post.php?id=../../FLAG.php`, rendered as PHP output from `/FLAG.php` on the server filesystem.
