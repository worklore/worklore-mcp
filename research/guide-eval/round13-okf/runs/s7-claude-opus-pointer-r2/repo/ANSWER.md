# Why athletes can't connect Intervals.icu

There were three separate causes. Fixing only one still leaves the integration broken.

## 1. The Connect button can never authenticate (everyone gets 401; ticket #214)

The button was a plain link: `<a href="/api/intervals/auth/init">`. Clicking it loads a whole
new page. A page load sends no `Authorization` header, because the sign-in token lives in
`localStorage` and only the SPA's `fetch` wrapper adds it. So `require_user()` returned 401
`{"error": "unauthorized"}` for every athlete. You can see this in `logs/connect-attempt.log` §1:
the request is a document navigation with no Authorization header.

**Fix:** `POST /api/intervals/auth/init` is now called through the authenticated `fetch`
wrapper and returns `{"authorize_url": ...}`. The SPA then calls
`window.location.assign(authorize_url)` (`static/app.js`). A plain `GET` now returns a 405 with
an explanation instead of a misleading 401. The callback still identifies the user by the
HMAC-signed `state` (15‑minute TTL), because the redirect back from Intervals also arrives
without the header.

## 2. The scope string asks for the same area twice (the authorize step returns 400 `invalid_request`)

`SCOPES` was `ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE`.
Intervals.icu rejects a scope string that names an area more than once, since `:WRITE` already
includes `:READ`. Adding `CALENDAR:READ,CALENDAR:WRITE` for the calendar sync is what started
the rejections. That is why pasting the authorize link stopped working after 2026‑10‑02, and why
removing `state` or changing `redirect_uri` made no difference (§2 of the log).

**Fix:** `SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"` (`config.py`). This still
covers reading wellness, reading and writing activities, and pushing planned workouts to the
calendar.

## 3. Working connections were marked expired after an hour (ticket #219)

The Intervals token response has no `expires_in` and no `refresh_token`. The token stays valid
until the athlete revokes the app. Rivera's token response in the log shows exactly this. The
code filled the missing value with a made-up `DEFAULT_TOKEN_TTL = 3600`. An hour later the
refresher found no refresh token, set the connection to "expired, reconnect" and **deleted the
access token**, even though Intervals had revoked nothing.

**Fix (`server.py`):** a connection gets an expiry only when the provider actually sends one.
Tokens without an expiry are never expired by the background refresher. Revocation is now
detected when it happens: a 401 from the Intervals API marks the connection "expired,
reconnect", and the wellness endpoint returns 409 "intervals access revoked, reconnect". I also
added a check that rejects a reconnect from a different Intervals athlete than the one already
linked.

## What athletes need to do

Rivera's stored token was erased when the connection was marked expired, so Rivera, and any
other athlete in the same state, has to click Connect once more. That now works, and the
connection will stay up.

## How this was checked

I ran the full flow end to end against a local stand-in for Intervals.icu. It rejects duplicate
scope areas, returns tokens without `expires_in` or `refresh_token`, and answers 401 after
revocation. Results:

- old GET link → 405
- POST init → authorize URL
- authorize → callback → connected ("no expiry; valid until revoked")
- wellness → 200
- after revocation: wellness → 409 and status "expired, reconnect"

I did not test against the real intervals.icu.

Optional and not changed: according to the worklore kit story on Intervals OAuth, the token
endpoint needs only `client_id`, `client_secret` and `code`. The extra `grant_type` and
`redirect_uri` we send were accepted in Rivera's exchange, so I left them as they are.
