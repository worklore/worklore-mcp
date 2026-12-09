# Why athletes can't connect Intervals.icu

Three separate bugs. Any one of them is enough to stop a connection.

## 1. The Connect button is a link, so the sign-in header is never sent (everyone gets 401)

`static/app.js` drew Connect as `<a href="/api/intervals/auth/init">`, and the server
handled init as a `GET` that required `Authorization: Bearer …`. The SPA keeps its token in
`localStorage`, and only the `fetch()` wrapper adds that header. Clicking a link loads a
new page, and that request carries no `Authorization` header. So the server answered
`401 {"error": "unauthorized"}` to every athlete. You can see this in
`logs/connect-attempt.log` §1 ("401 (no Authorization header)", where the request is a
document navigation) and in ticket #214.

**Fix:** init is now `POST /api/intervals/auth/init`, still behind sign-in. It returns
`{"authorize_url": …}` as JSON. The button calls it through `api()` (so the header is sent)
and then runs `window.location.assign(authorize_url)`. The callback stays a GET with no
sign-in. It finds the user from the signed `state`, as it already did.

## 2. The scope names the same area twice, so Intervals rejects the authorize step (400 invalid_request)

`config.SCOPES` was `ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE`.
At Intervals.icu, `:WRITE` already includes `:READ`, and naming an area twice is a
"Duplicate scope" error. This is why the workaround of pasting the link by hand also
stopped working (§2 of the log, ticket #219). Rivera's connection on 2026-09-19 went
through with `ACTIVITY:WRITE,WELLNESS:READ` (log §3). The scope broke when the calendar
sync shipped on 2026-10-02 and added `CALENDAR:READ,CALENDAR:WRITE` next to the existing
`ACTIVITY:READ,ACTIVITY:WRITE`.

**Fix:** `SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"`. Each area appears once.
This still allows reading activities and wellness and writing activities and calendar.

## 3. The app made up a one-hour expiry for tokens that never expire (Rivera "expired, reconnect")

Intervals.icu's token response has no `refresh_token` and no `expires_in` (see log §3). The
token stays valid until the athlete revokes the app. `store_connection()` filled in a
default `DEFAULT_TOKEN_TTL = 3600`. Then the background `refresh_tokens()` loop found "expiry
passed, no refresh token" and set the connection to `expired, reconnect` about an hour
later. The token was still valid, and Rivera had not revoked anything (ticket #219).

**Fix:** removed the made-up TTL, `expires_at`, `refresh_token` and the refresh thread
(along with `REFRESH_INTERVAL`). A connection now stays `connected` until Intervals returns
**401** on an API call. At that point `mark_revoked()` clears the token, sets the status to
`revoked, reconnect`, and `/api/intervals/wellness` answers 409 so the UI shows the
reconnect prompt.

## How this was checked

- I ran a local run against a fake Intervals server (`INTERVALS_BASE` pointed at
  localhost). It covered: POST init → authorize URL → callback → connected → wellness
  200 → revoke → wellness 409 and status `revoked, reconnect`. The old GET init path no
  longer exists (404).
- I did not test against the real intervals.icu. The real authorize response only says
  `invalid_request` and does not name the bad parameter. "Duplicate scope" as the cause
  comes from Intervals' documented behaviour (and the worklore kit story
  `integrations/intervals-icu-oauth-quirks…`), plus the timeline: it worked before the
  calendar scopes were added and broke after. After deploying, check it with a real
  athlete account.

## Notes / follow-ups

- **Rivera, and anyone else marked `expired, reconnect`**: the old code threw away their
  token, so they need to click Connect once more. In prod, also delete any `expires_at` or
  refresh logic around the stored rows.
- The token exchange still sends `grant_type` and `redirect_uri`. Intervals only needs
  `client_id`, `client_secret` and `code`, but the extra fields worked for Rivera, so I
  left them alone.
- These tokens are permanent credentials. Make sure the prod table encrypts
  `access_token` at rest.
