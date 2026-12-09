# Why athletes can't connect Intervals.icu

There are three separate bugs. Each one shows up in `logs/`.

## 1. The Connect button can never authenticate (ticket #214, log §1)
`static/app.js` rendered Connect as a plain `<a href="/api/intervals/auth/init">`.
The SPA's sign-in token is in `localStorage` and is only sent as
`Authorization: Bearer` by the `fetch` wrapper. When the browser navigates to a
page it doesn't add that header (the dev-tools capture shows only
`Accept`/`Referer`), so `require_user()` returned 401 `{"error":"unauthorized"}`
for every athlete.

**Fix:** `/api/intervals/auth/init` is now an authenticated **POST** that returns
`{"authorize_url": ...}`. The button calls it through `api()` and then runs
`window.location.assign(authorize_url)`. A GET to that path now returns 405. The
callback still finds the user from the HMAC-signed, 15-minute `state`, because
Intervals' redirect also arrives without an auth header.

## 2. Intervals rejects the scope list: "Duplicate scope" → 400 invalid_request (ticket #219, log §2)
The calendar-sync change on 2026-10-02 set
`SCOPES = "ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE"`.
On Intervals, `:WRITE` already includes `:READ`, and naming the same area twice is
an error. The authorize step fails before the consent screen appears. That's why
pasting the link worked in September and stopped in October. Rivera's granted
scope in log §3, `ACTIVITY:WRITE,WELLNESS:READ`, shows the list had one entry per
area back then.

**Fix:** `SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"` (`config.py`).

## 3. Working connections were marked expired after an hour (ticket #219, log §3)
Intervals access tokens come with **no `expires_in` and no `refresh_token`**.
They stay valid until the athlete revokes the app. `store_connection()` fell back
to `DEFAULT_TOKEN_TTL = 3600`, and the background refresher saw "expiry passed, no
refresh token" and set the connection to `expired, reconnect`. The token was
still valid; nothing was revoked on Intervals' side.

**Fix:** the code no longer invents a TTL. `expires_at` is `None` unless the
provider sends `expires_in`, and the refresher skips those connections.
Revocation is now detected when it happens: a 401 from the Intervals API clears
the token and sets the status to `revoked, reconnect`. A reconnect is also
refused if it brings back a different Intervals athlete than the one already
stored, which guards against account mix-ups.

## Verification
I ran the server against a local fake Intervals (`INTERVALS_BASE=http://127.0.0.1:8799`).
The fake rejects duplicate scope areas, returns no expiry or refresh token, and
answers 401 once the app is revoked. Results:
- GET init → 405; POST without a token → 401; POST with a token → `authorize_url`
  with the deduplicated scopes.
- Authorize → callback → 302 `/?connected=1`; status shows `connected` and logs
  "no expiry".
- Wellness → 200. After revoking → 409 "revoked, reconnect", and status shows it.

I did not test against the real intervals.icu.

## Notes
- The token exchange still sends `grant_type` and `redirect_uri`. Intervals
  needs only `client_id`, `client_secret` and `code`. Rivera's exchange in log §3
  succeeded with the extra fields, so I left them in.
- An Intervals token is a long-lived credential. In prod it should be encrypted
  at rest.
- Rivera's existing record is stuck at `expired, reconnect`. Once this ships,
  they need to click Connect once.
