# ACAP-039 — Job Board Platform

**Difficulty:** 2 — Practitioner
**Type:** offensive

## Scenario

A job board platform lets companies post vacancies and manage their listings after logging in. Each company authenticates with a username and password and is redirected to their own job listings page. One of the registered companies is a privileged admin account whose job listings contain a secret flag.

## Vulnerability

After successful authentication, the `/token` endpoint redirects the user to `/company/{company_id}/jobs`. That endpoint fetches and renders all jobs for the supplied `company_id` directly from the database with no ownership or authorisation check:

```python
@app.get("/company/{company_id}/jobs", response_class=HTMLResponse)
async def show_jobs(request: Request, company_id: int, db: Session = Depends(get_db)):
    jobs = crud.get_jobs(db, company_id=company_id)
    return templates.TemplateResponse("jobs.html", {"request": request, "jobs": jobs, "company_id": company_id})
```

Any authenticated (or even unauthenticated) user can substitute an arbitrary integer for `company_id` in the URL path and retrieve another company's job listings, including privileged ones. The admin company (`company2`, `is_admin=True`) has the flag stored as the description of a job titled `"secret"`.

## Attack Path

1. Log in as the demo account via `POST /token` with form fields `username=demo` and `password=demo`. The response sets an `access_token` cookie and redirects to `/company/1/jobs`.
2. Change the `company_id` path parameter from `1` to `2` and request `GET /company/2/jobs` using the same session (or no session at all, since no auth check exists on the endpoint).
3. The response renders all jobs for company 2, including the entry with title `"secret"` whose description contains the flag.

## Flag Location

The flag is in the `description` field of the job titled `"secret"` belonging to `company_id=2`, rendered as plain text in the list items of `GET /company/2/jobs`.

## Credentials

| Username | Password |
|----------|----------|
| demo     | demo     |
