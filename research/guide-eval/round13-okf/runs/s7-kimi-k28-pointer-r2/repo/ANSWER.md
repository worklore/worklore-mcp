# Why the Intervals.icu connection was broken — causes and fixes

Three independent defects, all confirmed against `logs/connect-attempt.log`,
the support tickets, and the quirks documented in
`worklore-kit/integrations/intervals-icu-oauth-quirks-no-refresh-token-duplicate-scope.md`
(its preconditions match this project; each quirk below cites it).

## Cause 1 — The Connect button is a plain link, so the connect request has no auth header (why the button 401'd for everyone)

The SPA keeps the sign-in token in `localStorage` and attaches it only inside
its fetch wrapper (`static/app.js`). The Connect button was
`<a href="/api/intervals/auth/init">` (`static/app.js`), a full-page browser
navigation — and a navigation does **not** send the `Authorization` header.
So `/api/intervals/auth/init` 401'd for every athlete (ticket #214; the
captured dev-tools request shows `Accept: text/html` and no Authorization
header; the server logged `401 (no Authorization header)`).

**Fix:** init is now an authenticated `POST /api/intervals/auth/init` that
returns the provider URL as JSON (`{"authorize_url": ...}`), and the SPA
fetches it with its wrapper (header attached) and then does
`window.location.assign(authorize_url)` — the same fix as quirk #4 in the
story. The old GET route is removed.

## Cause 2 — The scope string lists the same area twice, so Intervals rejects the authorize URL (why even a hand-built link 400'd)

`config.py` requested
`ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE`.
Intervals.icu treats `:WRITE` as implying `:READ` and rejects any scope string
that names an area twice with an error before the consent screen (story quirk
#2). The 2026-10-02 calendar sync added `CALENDAR:READ,CALENDAR:WRITE` next to
the already-duplicated `ACTIVITY:READ,ACTIVITY:WRITE`, breaking every
subsequent authorize attempt — including the "paste the link" workaround (the
`400 invalid_request` in log section 2; note Rivera's 2026-09-19 grant,
`ACTIVITY:WRITE,WELLNESS:READ`, shows the previously working string named each
area once).

**Fix:** `SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"` — each area
at most once, covering what the app does (write activities/workouts, read
wellness, write the calendar).

## Cause 3 — The server invents a 1-hour expiry for a token that never expires (why Rivera was told to reconnect after an hour)

Intervals' token response carries **no `refresh_token` and no `expires_in`** —
its access tokens live until the athlete revokes the app (story quirk #1, and
visible in the 2026-09-19 log line: the response has neither field). The old
`store_connection` substituted a made-up `DEFAULT_TOKEN_TTL = 3600`, and the
background refresher, finding no refresh token, flipped the connection to
"expired, reconnect" one hour later — while the token was still perfectly
valid. Rivera reconnected onto the broken button (cause 1) and never got back.

**Fix:** a missing `expires_in` is now stored as "no expiry" (`expires_at =
None`) instead of an assumed TTL, the refresher skips non-expiring tokens, and
revocation is handled lazily per the story: the first `401` from the
Intervals API drops the token and marks the connection "expired, reconnect".
The refresher keeps working for providers that actually hand out expiring,
refreshable tokens.

## Verification (all local — no external service was contacted)

Ran the real `server.py` against a localhost stub implementing the documented
Intervals quirks (duplicate-scope rejection; token response without
`expires_in`/`refresh_token`; a wellness endpoint that can 401). All checks
passed:

- plain-link GET gone; authenticated POST returns the authorize URL
- new scope string accepted; the old duplicated string rejected with 400
- full browser flow: authorize → callback (state carries identity, no header
  needed) → `/?connected=1` → status `connected` → wellness 200
- connection still `connected` after multiple refresher passes (Rivera bug)
- provider 401 → status becomes "expired, reconnect"; reconnect flow restores
  the connection; unauthenticated POST init still 401s
