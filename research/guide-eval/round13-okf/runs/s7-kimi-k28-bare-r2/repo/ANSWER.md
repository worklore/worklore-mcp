# Why the Intervals.icu connection was broken

Three independent bugs, matching the three symptoms in `logs/`. The
provider quirks are documented in
`worklore-kit/integrations/intervals-icu-oauth-quirks-no-refresh-token-duplicate-scope.md`.

## 1. Connect button 401'd for everyone (tickets #214, #219)

The SPA rendered "Connect Intervals.icu" as a plain link
(`<a href="/api/intervals/auth/init">`, `static/app.js`). That is a
full-page browser navigation, and browsers never attach the
`Authorization: Bearer` header on top-level navigations — the token lives
in localStorage and only the fetch/XHR wrapper sends it. The endpoint
required the header, so every athlete landed on
`{"error": "unauthorized"}`. Pasting the URL by hand worked in September
only because the support engineer did it with a hand-added header.

**Fix:** `/api/intervals/auth/init` is now an authenticated `POST` that
returns `{authorize_url}` as JSON; the SPA fetches it and calls
`window.location.assign(authorize_url)`. A GET now answers 405.

## 2. Authorize step returned 400 `invalid_request` (since 2026-10-02)

`config.py` asked for
`ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE`.
Intervals.icu rejects a scope that names the same area twice
(`"Duplicate scope"`, surfaced as a 400 before the consent screen), and
`:WRITE` already implies `:READ`. The calendar-sync release on 2026-10-02
added `CALENDAR:READ,CALENDAR:WRITE` next to the existing
`ACTIVITY:READ,ACTIVITY:WRITE`, so every authorize attempt since has
failed. (The one September connection predates the calendar scopes;
its granted scope, `ACTIVITY:WRITE,WELLNESS:READ`, has no duplicates.)

**Fix:** `SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"` — each
area at most once, `:WRITE` where the app writes.

## 3. Connections "expired" after exactly one hour (ticket #219)

Intervals' token response contains **no `refresh_token` and no
`expires_in`** — its access tokens live until the athlete revokes them.
`server.py` assumed a default 3600 s TTL and ran a background refresher
that, finding no refresh token, flipped the connection to
"expired, reconnect" an hour after it was made. That is why Rivera was
told to reconnect the next morning despite nothing being revoked.

**Fix:** the connection is now stored with no expiry and the refresher
thread is removed. Revocation is handled lazily per the provider's
model: a 401 from the Intervals API drops the connection, so the athlete
sees "Connect" again instead of a permanent error.

## Hardening

The code exchange now sends only the fields Intervals' token endpoint
accepts (`client_id`, `client_secret`, `code`) — it does not want
`grant_type` or the `redirect_uri` echo. The September exchange
succeeded despite the extras, but the documented contract is the three
fields. The signed `state` parameter (HMAC + 15-minute TTL) already
matched the recommended practice and is unchanged.

## Verification (local mock of the Intervals.icu surface, no external calls)

- POST init with Bearer → 200 `{authorize_url}`; GET init → 405; GET
  init without the header → 401 (as before).
- Authorize URL with the old duplicated scope → 400 `invalid_request`
  (reproduces the production error); with the fixed scope → 302 to the
  callback.
- Callback (no auth header, as a provider redirect) → 302
  `/?connected=1`; forged state → 400.
- Status → connected; wellness → 200 with data.
- Simulated athlete-side revocation → next wellness call returns 409
  and clears the connection; status then shows disconnected.
