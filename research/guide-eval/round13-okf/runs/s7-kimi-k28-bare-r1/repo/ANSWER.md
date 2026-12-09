# Why the Intervals.icu connection was failing — and what changed

The integration had three independent bugs, one per symptom in the logs.
All fixes are in `server.py`, `config.py`, `static/app.js`.

## Cause 1 — The Connect button was a plain link, so it 401'd for everyone

The SPA rendered Connect as `<a href="/api/intervals/auth/init">`
(`static/app.js`). That is a full-page navigation, and full-page navigations
do **not** carry the `Authorization: Bearer` header — the athlete's token only
exists in the SPA's fetch wrapper. So `/api/intervals/auth/init` saw no auth
header and returned 401 to every athlete, every time (log section 1, ticket
#214). It only ever "worked" when the coach copied the authorize URL by hand.

**Fix:** `/api/intervals/auth/init` is now an authenticated **POST** that
returns the authorize URL as JSON (`{authorize_url}`), and the SPA calls it
through its fetch wrapper and then does `window.location.assign(authorize_url)`
(`server.py` `auth_init`, `static/app.js`). GET on that path now returns 405
so a stale cached page fails loudly instead of mysteriously.

## Cause 2 — The authorize URL listed the same scope area twice

When the calendar sync shipped (2026-10-02), `SCOPES` became
`ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE`.
Intervals.icu rejects a scope that names an area more than once (`:WRITE`
implies `:READ`) — the authorize step dies with `400 {"error":
"invalid_request"}` before the athlete ever sees the consent screen (log
section 2, ticket #219). That is why even the coach's hand-pasted link
stopped working.

**Fix:** `config.py` now requests each area once:
`ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`.

## Cause 3 — Intervals.icu tokens never expire; tricoach expired them after an hour

Intervals.icu's token response contains **no `refresh_token` and no
`expires_in`** — the access token lives until the athlete revokes the app.
tricoach invented a 3600-second TTL whenever the provider omitted
`expires_in` (`DEFAULT_TOKEN_TTL`), and its background refresher then marked
Rivera's connection "expired, reconnect" exactly one hour after the
onboarding call (log section 3, ticket #219). Nothing was actually wrong on
the Intervals side — the app was still authorized there.

**Fix:** `store_connection` now stores no expiry when the token response has
no `expires_in`, and the refresher skips such connections instead of killing
them. Because the token can still die (athlete revokes the app), the wellness
proxy now treats a 401 from Intervals as revocation: it clears the stored
token and surfaces the "reconnect" prompt. Connections that do carry an
expiry + refresh token are still renewed as before.

## Verification (all local, against a mock Intervals.icu)

- POST `/api/intervals/auth/init` without a Bearer token → 401; with `tok-okafor` → `authorize_url` whose scope has each area once; a hand-built URL with the old duplicate scope is rejected with 400, reproducing log section 2.
- Full OAuth round trip: authorize redirect → callback → 302 to `/?connected=1` → `/api/intervals/status` reports connected as the mock athlete; `/api/intervals/wellness` proxies data with 200.
- Refresher harness: a no-expiry token stays `connected` indefinitely (was the Rivera bug); an expiring token with a refresh token gets renewed; an expiring token without one still goes "expired, reconnect".
- Simulated revocation: mock returns 401 → wellness answers 409 and status flips to "expired, reconnect".
