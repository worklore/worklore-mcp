# Why athletes can't connect Intervals.icu

There are three separate causes. Each one blocks a different step of the connection.

## 1. The Connect button sends no credentials, so everyone gets 401 (ticket #214)

The button was a plain link, `<a href="/api/intervals/auth/init">`, and the
`auth/init` endpoint called `require_user()`, which reads the
`Authorization: Bearer` header. Following a link is a full-page navigation.
The browser sends no `Authorization` header on a navigation; the SPA only
attaches the token from `localStorage` inside its `fetch` wrapper. So every
click returned `401 {"error":"unauthorized"}`. The log shows this:
`401 (no Authorization header)`, and the request is a document navigation
with `Accept: text/html`.

**Fix:** `auth/init` is now an authenticated `POST` that returns
`{"authorize_url": ...}` as JSON. The SPA calls it through `api()`, so the
Bearer token goes with it, and then does `window.location.assign(authorize_url)`.
The user identity still reaches the callback through the HMAC-signed `state`
parameter, which expires after 15 minutes.

## 2. Duplicate scopes make Intervals reject the authorize step (400 `invalid_request`)

Calendar sync shipped on 2026-10-02 and changed `SCOPES` to
`ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE`.
On Intervals.icu, `AREA:WRITE` already includes `AREA:READ`, and naming the
same area twice is rejected ("Duplicate scope"). That is why the hand-pasted
link now fails before the consent screen appears, and why changing `state` or
`redirect_uri` made no difference.
The working grant in September came back with scope
`ACTIVITY:WRITE,WELLNESS:READ`: one entry per area.

**Fix:** `config.SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"`.
This keeps the same permissions, with each area listed once.

## 3. Working connections were marked expired after an hour (ticket #219)

Intervals.icu access tokens have no `expires_in` and no `refresh_token`. They
stay valid until the athlete revokes the app. The server replaced the missing
`expires_in` with a made-up `DEFAULT_TOKEN_TTL = 3600`. The background refresher
then saw an "expired" token with no refresh token and set Rivera to
`expired, reconnect` while the token was still valid. Rivera never revoked
anything, and the app is still listed in their Intervals account.

**Fix:** if the provider gives no `expires_in`, no expiry is stored
(`expires_at = None`), and the refresher skips those connections. A revoked
token is now detected when it is used: a 401 from the Intervals API marks the
connection `expired, reconnect`, and the client gets 409 so the SPA can ask the
athlete to reconnect.

## Verification

I ran the backend locally against a fake Intervals server on 127.0.0.1. The
fake rejects duplicate scope areas and returns a token with no
expiry or refresh token. Results:
- `POST /api/intervals/auth/init` with the Bearer token returned 200 and the authorize URL.
- The authorize step passed the scope check, and the callback ran the code exchange and redirected to 302 `/?connected=1`.
- Status showed connected. Wellness was proxied correctly.
- The refresher no longer expires the connection.
- A 401 from Intervals moves the connection to `expired, reconnect`.

No real Intervals.icu endpoint was called.

## Notes / follow-ups (not changed)
- Rivera's live token was probably never revoked. In prod, rows marked
  `expired, reconnect` by the old refresher still have the token cleared, so
  those athletes must reconnect once. They can do that now.
- The token exchange still sends `grant_type` and `redirect_uri`. Intervals
  only needs `client_id`, `client_secret` and `code`, but it accepted the extra
  fields in September, so I left them as they are.
- Because the tokens never expire, store them encrypted at rest in prod.
