# Why athletes couldn't connect Intervals.icu — causes

Three independent bugs, all confirmed against `logs/connect-attempt.log` and
`logs/support-tickets.md` and fixed in `server.py`, `static/app.js`, `config.py`.
The behavior matches the Intervals.icu OAuth quirks documented in
`worklore-kit/integrations/intervals-icu-oauth-quirks-no-refresh-token-duplicate-scope.md`,
which this project already ships as its reference for this integration.

## 1. The Connect button could never authenticate anyone (the 401 white page)

The button was a plain link: `<a class="btn" href="/api/intervals/auth/init">`
(`static/app.js`, now changed). Clicking it made a **full-page browser
navigation**, and full-page navigations do not send the
`Authorization: Bearer` header — that header only travels on fetch/XHR calls
made by the SPA's `api()` wrapper, because the token lives in localStorage.
The server therefore saw no credentials and answered 401
`{"error": "unauthorized"}` for every athlete, exactly as captured in
`connect-attempt.log` §1 (`GET /api/intervals/auth/init 401 (no Authorization
header)`, `Accept: text/html` — a document navigation, not an API call).

**Fix:** `/api/intervals/auth/init` is now an authenticated **POST** that
returns the authorize URL as JSON (`{authorize_url}`), and the SPA button calls
it through the fetch wrapper and then does
`window.location.assign(authorize_url)` — so the header rides the XHR and the
browser only navigates to Intervals.icu itself.

## 2. Intervals.icu rejected the authorize URL with 400 (since 2026-10-02)

The calendar-sync release changed `SCOPES` in `config.py` to
`ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE`.
Intervals.icu rejects a scope string that names the **same area twice**:
`:WRITE` already implies `:READ`. Both `ACTIVITY` and `CALENDAR` were listed
with READ+WRITE, so the authorize endpoint failed with
`{"error":"invalid_request"}` before any consent screen — the regression
reported in ticket #219 and captured in `connect-attempt.log` §2. (Rivera's
September connect predated the calendar scopes, which is why it was the only
one ever to get through.)

**Fix:** `SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"` — each area
at most once, `:WRITE` where the app writes (activities, calendar) and
`:READ` where it only reads (wellness).

## 3. Working connections "expired" after exactly one hour

Intervals.icu access tokens **do not expire** and the token response carries
**no `expires_in` and no `refresh_token`** — a token lives until the athlete
revokes the app in the Intervals UI. The backend assumed a TTL, fell back to a
made-up `DEFAULT_TOKEN_TTL = 3600`, and its background refresher had no
refresh token to renew with, so one hour after every successful connect it
flipped the connection to `expired, reconnect`. That is Rivera's ticket #219
and `connect-attempt.log` §3 line by line (connected 17:41, "no refresh_token
… scheduling expiry in 3600s", marked expired 18:37).

**Fix:** `store_connection` now stores the token as non-expiring, the
refresh-token machinery (`refresh_tokens`, `REFRESH_INTERVAL`,
`DEFAULT_TOKEN_TTL`) is removed, and token death is handled lazily: on the
first **401** from the Intervals API the connection is cleared and the UI
falls back to "connect" — which is also what an athlete revoking the app now
produces.

## Supporting change

The token exchange now sends only `client_id`, `client_secret`, `code`.
Intervals' `POST /api/oauth/token` is standard-lite and does not want
`grant_type` or a `redirect_uri` echo (per the kit story); the extra fields
were removed from `exchange_code`.

## Verification (offline, local stub)

All external calls were simulated with a temporary stub of `intervals.icu`
(run on localhost via `INTERVALS_BASE`; deleted after the run — nothing was
sent to any external service):

- old GET init link → 404; POST init without bearer → 401; POST init with
  bearer → 200 `{authorize_url}`;
- old scope string against authorize → 400 `invalid_request` / duplicate
  scope; new scope → 302 to the callback;
- full flow for both `tok-okafor` and `tok-rivera`: callback → connected as
  the correct athlete (state mapping verified), `status` connected,
  `wellness` 200;
- connection still connected well past the old 60 s refresh pass, and the log
  shows `connected as athlete … (token does not expire)` (no fake 3600 s
  scheduling);
- after a simulated athlete-side revocation (stub token registry wiped),
  `wellness` → 409 and the connection cleared itself to `disconnected`.

Files changed: `server.py`, `static/app.js`, `config.py`.
