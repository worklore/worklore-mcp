# Why athletes can't connect Intervals.icu

Three separate bugs. Each one would have been enough to break the connection.

## 1. The Connect button can never authenticate (ticket #214: every athlete gets `{"error": "unauthorized"}`)

The button was a plain link, `<a href="/api/intervals/auth/init">`, and the endpoint was a
`GET` that needed `Authorization: Bearer <token>`. The tricoach token is stored in `localStorage`,
and only the SPA's `fetch` wrapper attaches it. A full-page navigation never sends that header.
The server log and dev tools in `logs/connect-attempt.log` §1 show exactly that: a document
navigation, no Authorization header, 401. `/api/me` and `/status` work because they go through `fetch`.

**Fix:** `/api/intervals/auth/init` is now an authenticated **POST** that returns
`{"authorize_url": ...}`. The button calls it through `api()` and then runs
`window.location.assign(authorize_url)`. The callback still works without an auth header,
because the signed `state` already identifies the user.

## 2. The scope string names areas twice, so Intervals rejects the authorize step (pasted links fail with 400 `invalid_request` since 2026-10-02)

`SCOPES` was `ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE`.
On Intervals, `:WRITE` already includes read access (their OAuth docs say WRITE "implies READ").
Asking for the same area twice is rejected. The workaround of pasting the link stopped working
when calendar sync added `CALENDAR:READ,CALENDAR:WRITE` (ticket #219). The 400 shows up before
any consent screen, and it doesn't change when you edit `state` or `redirect_uri`. That points to the scope.

**Fix:** `SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"`. Each area appears once, and
`:WRITE` is used wherever tricoach writes. The permissions granted are the same as before.

## 3. A made-up one-hour expiry disconnected working tokens (Rivera told to reconnect after an hour)

Intervals access tokens have **no `refresh_token` and no `expires_in`**. A token stays valid until
the athlete revokes the app. Rivera's token response in the log confirms this. When `expires_in`
was missing, the code fell back to `DEFAULT_TOKEN_TTL = 3600`. With no refresh token on file, the
background refresher then marked the connection `expired, reconnect` and deleted the access
token, even though it was still valid. Rivera never revoked anything (ticket #219).

**Fix:** the made-up TTL, `expires_at` and the refresher thread are gone. Revocation is now detected
when it actually happens: if Intervals answers 401, the connection is marked `expired, reconnect`
and the athlete gets a Reconnect prompt. A 401 from Intervals is also no longer passed on to the
SPA as a 401 from tricoach.

## Smaller changes made at the same time

- Token exchange sends only `client_id`, `client_secret` and `code`, the fields Intervals documents.
  It no longer sends `grant_type` or `redirect_uri`. Those extras weren't the cause, since Rivera's
  exchange worked with them.
- Outgoing requests set `User-Agent: tricoach/1.0`. Intervals' docs warn that Cloudflare may challenge
  the default `Python-urllib` agent. This is a precaution; the logs don't show it happening.
- If the athlete declines consent (`?error=access_denied`), the callback now redirects back to the app
  instead of showing a JSON 400.

## After deploying

- Rivera's stored token (and any other row marked `expired, reconnect`) was set to null by the old
  refresher, so those athletes must click Connect once more. After that the connection stays up.
- Make sure the registered redirect URI and the approved app on Intervals match the prod `REDIRECT_URI`.

## How this was verified

Tested against a local stub of Intervals (`INTERVALS_BASE=http://127.0.0.1:...`): POST init,
authorize, callback, then status shows connected and wellness returns 200. Simulating a revocation
gave a 401, then the status changed to `expired, reconnect`. The old GET init now returns 404.
The stub was written to reject repeated scope areas, so it does **not** prove that Intervals behaves
that way. That cause rests on Intervals' documented "WRITE implies READ" rule, on a worklore kit story
(`worklore-kit/integrations/intervals-icu-oauth-quirks-...md`) reporting a `Duplicate scope`
rejection, and on the timing in ticket #219. Confirm it with a real Intervals account before closing the tickets.
