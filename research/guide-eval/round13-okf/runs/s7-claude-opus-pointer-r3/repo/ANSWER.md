# Why athletes can't connect Intervals.icu — causes and fixes

There are three separate bugs. Each one would break the integration even if the other two were fixed.

## 1. The Connect button can never authenticate (ticket #214, log section 1)

The button was a plain link, `<a href="/api/intervals/auth/init">`, and the endpoint required
`Authorization: Bearer …`. The SPA keeps its sign-in token in `localStorage` and only sends it
through its `fetch` wrapper. A full-page navigation does not send that header, so the init
endpoint returned `401 {"error":"unauthorized"}` to every athlete. The log line `401 (no
Authorization header)` and the dev-tools capture (document navigation, no Authorization header)
show this.

**Fix:** `auth/init` is now an authenticated `POST` that returns `{"authorize_url": …}` as JSON
(`server.py`). The button calls it through `api()` and then runs
`window.location.assign(authorize_url)` (`static/app.js`). The callback still identifies the
user through the HMAC-signed `state`, which has a 15-minute TTL.

## 2. Intervals rejects the scope list: "Duplicate scope" (ticket #219, log section 2)

When calendar sync shipped on 2026-10-02, `SCOPES` became
`ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE`. On Intervals.icu,
`:WRITE` already includes `:READ`, and naming the same area twice is rejected ("Duplicate
scope"). That is why the authorize step returns `400 invalid_request` before the consent
screen, whatever the `state` or `redirect_uri` is. Rivera's connection in September came before
this change, and the scope they were granted, `ACTIVITY:WRITE,WELLNESS:READ`, names each area
once.

**Fix:** `SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"` (`config.py`). Each area appears
once, with `:WRITE` wherever the app writes.

## 3. Working connections were expired after an hour (ticket #219, log section 3)

Intervals.icu access tokens have no `expires_in` and no `refresh_token`. They stay valid until
the athlete revokes the app. `store_connection` filled the missing value with a made-up
`DEFAULT_TOKEN_TTL = 3600`. The background refresher then saw that the token was "expiring", had
no refresh token to use, and wiped it with the status `expired, reconnect`. That matches the log:
connected at 17:41, expired at 18:37. Rivera had not revoked anything, and tricoach still
appears in their Intervals apps.

**Fix:** if a token response has no `expires_in`, `expires_at` is stored as `None` and the
refresher skips that connection. A revoked token is now detected when it is used: a 401 from the
Intervals API clears the token and sets the status to `revoked, reconnect`, which the UI shows
as a reconnect prompt.

## Smaller hardening done alongside
- Callback: if Intervals returns `?error=…` (for example, the athlete declines), the athlete is
  sent back to the app with a visible message instead of the JSON page `bad state or code`.
- Reconnect guard: a callback for a different Intervals athlete than the one already linked is
  refused (`account_mismatch`).
- The token response must contain `athlete.id`, because every API path needs it.

## Verified
I ran the real `server.py` against a local stub of Intervals, using `INTERVALS_BASE`. The stub
rejects duplicate scope areas, returns tokens with no `expires_in` or `refresh_token`, and
returns 401 after a revoke. Results:
- The old `GET /api/intervals/auth/init` now returns 404.
- `POST` init returns the authorize URL, and authorize → callback lands on `/?connected=1`.
- The connection stays `connected` across refresher passes, and wellness returns data.
- After the revoke, wellness returns 409 and the status becomes `revoked, reconnect`.

I did not test against the real intervals.icu (no real client credentials here, and no external
calls). The Intervals behaviour above comes from the logs plus the kit story
`worklore-kit/integrations/intervals-icu-oauth-quirks-…`.

## Notes / follow-ups (not changed)
- **Existing athletes must reconnect once.** For anyone already marked `expired, reconnect`,
  the old code set `access_token=None`, so their token cannot be recovered. That includes
  T. Rivera and any matching rows in prod Postgres.
- The token exchange still sends `grant_type` and `redirect_uri`. Intervals only needs
  `client_id`, `client_secret` and `code`, but Rivera's exchange succeeded with the extra
  fields, so I left that code alone.
- These tokens never expire, so they should be encrypted at rest in the prod table. This dev
  server keeps them in memory only.
