# Why athletes couldn't connect Intervals.icu

Three separate bugs. Each one alone would have broken the integration.

## 1. The Connect button gets 401 for everyone: the auth header is never sent

`Connect Intervals.icu` was a plain `<a href="/api/intervals/auth/init">` link.
`auth_init` needs the `Authorization: Bearer …` header, but only the SPA's
`fetch` wrapper adds that header. A full-page navigation (clicking a link)
doesn't include it; the token stays in `localStorage`. So every click got
`{"error": "unauthorized"}`. Log #1 shows this: a document navigation, no
Authorization header, 401.

**Fix:** `/api/intervals/auth/init` is now an authenticated **POST** that
returns `{"authorize_url": …}`. The button calls it through `api()` and then runs
`window.location.assign(authorize_url)` (`static/app.js`, `server.py`
`do_POST`/`auth_init`). The callback still identifies the user through the
signed, 15-minute `state`, as before.

## 2. The authorize step returns `invalid_request`: duplicate scope areas

The calendar sync shipped on 2026-10-02 and changed the scope to
`ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE`.
Intervals.icu allows each area only once, because `:WRITE` already includes
`:READ`. When an area appears twice, the authorize step is rejected before the
consent screen appears (log #2). Rivera connected on 2026-09-19, before that
change, and was granted `ACTIVITY:WRITE,WELLNESS:READ`, which is valid.

**Fix:** `config.SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"`. The
app keeps the same access, including calendar read and write.

## 3. "Expired, reconnect" after an hour: we made up an expiry for a token that has none

Intervals access tokens have no `refresh_token` and no `expires_in`. They stay
valid until the athlete revokes the app. `store_connection` used
`DEFAULT_TOKEN_TTL = 3600` when `expires_in` was missing. About an hour later
(17:41 → 18:37, the refresher triggers 5 minutes early), the refresher found
no refresh token and set the connection to `expired, reconnect`. It also threw
away a token that was still valid. Rivera never revoked anything, which matches
ticket #219.

**Fix:** a missing `expires_in` now means the token doesn't expire
(`expires_at = None`), and the refresher skips those connections. A token that
really has been revoked is caught when it's used: a 401 from Intervals on
`/wellness` marks the connection `expired, reconnect` and returns 409 instead
of passing the 401 through.

## Verification

I ran the app against a local fake Intervals server (`INTERVALS_BASE`) that
behaves like the real one: duplicate scope areas return `invalid_request`, and
tokens have no expiry or refresh token. The test covered POST init → authorize
URL accepted → callback → connected with `expires_at=None` → wellness 200 →
after revocation, wellness gives 409 and the status changes to
`expired, reconnect`. I didn't call the real intervals.icu.

## Notes / follow-ups

- Rivera's stored token was cleared when the connection was marked expired, so
  Rivera has to click Connect once more. That works now. In prod, any rows
  already marked expired for this reason need a reconnect too. Any rows still
  "connected" with an invented `expires_at` should get `expires_at = NULL`
  before the refresher expires them.
- The token exchange still sends `grant_type` and `redirect_uri`. Intervals
  only needs `client_id`, `client_secret` and `code`, but Rivera's exchange
  worked with the extra fields, so I didn't change it.
- These tokens never expire, so treat them as long-lived credentials and
  encrypt them at rest in prod. Also move `APP_SECRET` and `CLIENT_SECRET` out
  of `config.py` and into the environment.
