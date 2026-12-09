# Why athletes can't connect Intervals.icu

There were three separate problems. Each one breaks the integration by itself.

## 1. The Connect button can never authenticate (ticket #214, log section 1)

The button was a plain link, `<a href="/api/intervals/auth/init">`, and the
server's handler for that route was GET-only and required
`Authorization: Bearer …`. The SPA keeps the sign-in token in `localStorage`,
and only its `fetch` wrapper adds that header. A full-page navigation (clicking
a link) never sends it. So every click arrived with no header and got
`401 {"error": "unauthorized"}`. That matches the log: a document navigation
with `Accept: text/html` and no Authorization header.

**Fix:** `/api/intervals/auth/init` is now an authenticated **POST** that
returns `{"authorize_url": …}` as JSON. The button calls it through `api()`,
so the header goes along, and then runs `window.location.assign(authorize_url)`.
The callback still finds the user from the signed `state` parameter, because
a redirect from Intervals carries no auth header either.

## 2. Intervals rejects the scope list (log section 2, "since calendar sync shipped 2026-10-02")

Intervals scopes allow **one entry per area**, and `:WRITE` already includes
`:READ`. Listing an area twice fails at the authorize step, before the consent
screen. The calendar-sync change set
`SCOPES = "ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE"`,
which names both ACTIVITY and CALENDAR twice. Intervals answered with
`400 {"error":"invalid_request"}` whatever the state or redirect_uri, so those
two parameters were not the cause. Rivera's connection in September, which
worked, was granted `ACTIVITY:WRITE,WELLNESS:READ`: one entry per area.

**Fix:** `SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"` (`config.py`).

## 3. Working connections were thrown away after an hour (ticket #219, log section 3)

Intervals.icu access tokens **do not expire and have no refresh token**. The
token response has no `expires_in` and no `refresh_token`, and the token stays
valid until the athlete revokes the app. `store_connection()` made up an expiry
(`DEFAULT_TOKEN_TTL = 3600`). The background refresher then found no refresh
token to use, so it marked the connection `expired, reconnect` and deleted the
access token, which was still valid. That is why Rivera was told to reconnect
even though tricoach is still listed in their Intervals apps.

**Fix:** the code no longer invents an expiry. `expires_at` is `None` unless the
provider sends `expires_in`, and the refresher skips those connections.
Revocation is now detected when it actually happens: a `401` from the
Intervals API marks the connection `expired, reconnect` and asks the athlete
to reconnect.

## Verified

I ran it locally against a fake Intervals server on 127.0.0.1 (no external
calls). The fake rejects repeated scope areas and returns tokens with no
expiry and no refresh token, like the captured log.
- `GET /api/intervals/auth/init` → 404 (the old GET route is gone).
  `POST` with the Bearer token → `authorize_url` with the fixed scope.
- Authorize → callback → `/?connected=1`. Status shows connected, and the
  wellness proxy returns data.
- The refresher leaves the connection `connected`. A 401 from Intervals makes
  it `expired, reconnect`.

## Notes / follow-ups

- In prod, athletes whose rows are already `expired, reconnect` (like Rivera)
  have had their access token set to NULL by the old refresher, so they need to
  click Connect once more. It will work now.
- The token exchange still sends `grant_type` and `redirect_uri`. Intervals
  only needs `client_id`, `client_secret` and `code`, but Rivera's exchange
  succeeded with the extra fields, so I left that request as it was.
- The tokens never expire, so they are long-lived credentials. They should be
  encrypted at rest in the prod tables.
- The scope rule and the "no refresh token" behaviour match the Intervals
  story in `worklore-kit/integrations/` and the captured logs. I could not
  check them against the live Intervals.icu service (no external calls).
