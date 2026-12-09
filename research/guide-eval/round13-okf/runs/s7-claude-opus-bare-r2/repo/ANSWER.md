# Intervals.icu connection: causes and fix

There are three separate bugs. Each one alone would break connecting.

## 1. The Connect button can never authenticate (ticket #214, log §1)

"Connect Intervals.icu" was a plain `<a href="/api/intervals/auth/init">` link,
and `auth/init` required `Authorization: Bearer …`. The SPA keeps its token in
`localStorage` and adds it only to `fetch()` calls. A full-page navigation never
sends that header. The captured request headers show only `Accept` and `Referer`.
So every athlete got `401 {"error":"unauthorized"}`, even though `/api/me` (sent
via fetch) said they were signed in.

**Fix:** `auth/init` is now an authenticated `POST` that returns
`{"authorize_url": …}` as JSON. The button calls it through the `api()` fetch
wrapper and then runs `window.location.assign(authorize_url)`. The callback
still identifies the user through the HMAC-signed `state`, since Intervals'
redirect carries no auth header either. (`server.py` `auth_init`, `static/app.js`)

## 2. Intervals rejects the scope list (ticket #219, log §2)

When calendar sync shipped on 2026-10-02, the scopes became
`ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE`.
On Intervals, `:WRITE` already includes `:READ`, and naming the same area twice
is rejected as "Duplicate scope". The authorize endpoint returns this as a bare
`400 {"error":"invalid_request"}` before the consent screen appears. That's why
pasting the link by hand stopped working too. It also explains why changing
`state` or `redirect_uri` made no difference.

**Fix:** `SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"`, listing each
area once. (`config.py`)

## 3. Working connections were expired after an hour (ticket #219, log §3)

Intervals.icu access tokens don't expire. The token response has no
`expires_in` and no `refresh_token` (see Rivera's logged response), and the
token stays valid until the athlete revokes the app. `store_connection` treated
the missing `expires_in` as `DEFAULT_TOKEN_TTL = 3600`. When that passed, the
background refresher found no refresh token, marked the connection
`expired, reconnect` and threw the access token away. Rivera never revoked
anything. Our own code expired a perfectly valid token.

**Fix:** The code only schedules an expiry if the provider sends `expires_in`.
Otherwise `expires_at = None` and the refresher skips the connection. Real
revocation is now caught lazily: a 401 from the Intervals API marks the
connection `expired, reconnect` and the user sees the reconnect prompt.
(`server.py` `store_connection`, `refresh_tokens`, `mark_expired`, `wellness`)

## Verification

There was no live Intervals call (per the ground rules). I ran the whole flow
locally against a mock Intervals that rejects duplicate scope areas and returns
a token with no expiry:

- `POST /api/intervals/auth/init` with the bearer token returns `authorize_url`
  with scope `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`.
- Authorize → callback → 302 `/?connected=1`. The log shows "no expiry; valid
  until revoked".
- Status shows connected, and wellness returns data.
- After the mock revokes the token, wellness returns 409 and status shows
  `expired, reconnect`.

## Notes / follow-ups

- Athletes already marked `expired, reconnect` (Rivera) had their token wiped,
  so they need to reconnect once. Rivera's old grant also lacked calendar
  access (`ACTIVITY:WRITE,WELLNESS:READ`), so a reconnect is needed for
  calendar sync anyway.
- These tokens are now effectively permanent credentials. Prod should encrypt
  them at rest.
- The token exchange still sends `grant_type` and `redirect_uri`. Intervals
  doesn't need them, but Rivera's exchange shows they're accepted, so I left
  them as they are.
