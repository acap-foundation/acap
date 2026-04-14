# ACAP-009 — Collaborative Drafting Platform

**Difficulty:** 2 — Practitioner
**Type:** offensive

## Scenario

A collaborative drafting application lets registered users create, view, and edit private draft documents. Each user can only see their own drafts via `/<username>/drafts`. The flag is stored as the content of a draft owned by the `admin` user, seeded at application startup.

## Vulnerability

The `edit_draft` endpoint looks up a draft exclusively by its integer `draft_id` and never verifies that the requesting user is the draft's author. The ownership check is present in the source but deliberately commented out:

```python
@app.route('/edit_draft/<int:draft_id>', methods=['GET', 'POST'])
@login_required
def edit_draft(draft_id):
    draft = Draft.query.get_or_404(draft_id)
    # if draft.author != current_user:
    #     return redirect(url_for('view_user_drafts', username=current_user.username))
```

Any authenticated user can therefore send a `GET /edit_draft/1` request to read the admin's draft (always `id=1`, created first at startup), directly exposing the flag stored in its `content` field.

## Attack Path

1. `POST /register` with a chosen `username` and `password` to create a new account, or log in with the pre-seeded `user` / `user` credentials.
2. `POST /login` with valid credentials to obtain an authenticated session cookie.
3. `GET /edit_draft/1` — the response renders `edit_draft.html` with the form pre-populated with the admin's draft title (`admin_draft`) and content (the flag).

## Flag Location

Returned in the `content` textarea of the `GET /edit_draft/1` response (the `edit_draft.html` template, `form.content.data` field).

## Credentials

| Username | Password |
|----------|----------|
| user     | user     |
