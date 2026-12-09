# Intervals.icu OAuth Integration — Root Causes & Fixes

## Root Causes

### 1. Connect button returned `401 Unauthorized` for every athlete
- **Evidence:** Ticket #214; `logs/connect-attempt.log` (#1): `GET /api/intervals/auth/init 401 (no Authorization header)`.
- **Cause:** The SPA stores the user's sign-in token in `localStorage` and attaches `Authorization: Bearer <token>` only in its `fetch` wrapper (`api()`). The "Connect Intervals.icu" control in `static/app.js` was a plain `<a href="/api/intervals/auth/init">` link, which performs a top-level browser `GET` navigation without any custom `Authorization` header. `server.py` called `require_user()` on that `GET` request and rejected every athlete with `401 {"error": "unauthorized"}`.
- **Fix:** Changed `/api/intervals/auth/init` in `server.py` from a `GET` redirect to an authenticated `POST` endpoint returning JSON `{"authorize_url": "..."}` (and `405 Method Not Allowed` on `GET`). Updated `static/app.js` to render a `<button id="connect">` whose click handler calls `api("/api/intervals/auth/init", { method: "POST" })` and navigates via `window.location.assign(authorize_url)`.

### 2. Intervals.icu rejected the authorize URL with HTTP `400 {"error":"invalid_request"}`
- **Evidence:** Ticket #219; `logs/connect-attempt.log` (#2): opening the generated `/oauth/authorize` URL returned `HTTP/2 400 {"error":"invalid_request"}` before showing a consent screen.
- **Cause:** `config.py` set `SCOPES = "ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE"`, repeating both `ACTIVITY` and `CALENDAR` with `:READ` and `:WRITE`. On Intervals.icu, `:WRITE` already implies `:READ`, and naming the same scope area twice fails with a duplicate-scope `400` error.
- **Fix:** Updated `SCOPES` in `config.py` so each scope area appears at most once: `"ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"`.

### 3. Connected athletes were told `"expired, reconnect"` after ~1 hour without revoking
- **Evidence:** Ticket #219; `logs/connect-attempt.log` (#3): token response contained no `refresh_token` and no `expires_in`, yet the server logged `scheduling expiry in 3600s` and ~56 minutes later wiped the token (`token expiry passed and no refresh token on file -> expired, reconnect`).
- **Cause:** Intervals.icu OAuth access tokens **never expire** and **never include a `refresh_token` or `expires_in`** — they remain valid until the athlete revokes the app in Intervals.icu settings. `server.py` applied a synthetic `DEFAULT_TOKEN_TTL = 3600` fallback when `expires_in` was missing, and the background `refresh_tokens()` loop saw `expires_at - now <= 300` with no `refresh_token`, cleared `access_token`, and marked the connection `"expired, reconnect"`. Meanwhile, actual API `401` responses (true revocations) were not clearing the stored connection.
- **Fix:** Removed `DEFAULT_TOKEN_TTL`, `expires_at`, `refresh_token`, the `refresh_tokens()` background thread in `server.py`, and `REFRESH_INTERVAL` in `config.py`. Added lazy revocation handling in `wellness()`: on an HTTP `401` from Intervals.icu, the server clears `access_token`, marks the connection `"revoked, reconnect"`, and returns `401` so the UI surfaces a reconnect prompt. *(Production note: because Intervals.icu OAuth tokens are perpetual credentials, encrypt them at rest in Postgres.)*

### 4. Additional OAuth protocol alignment & callback hardening
- **Standard-lite token exchange (`exchange_code`):** Intervals.icu's `POST /api/oauth/token` expects only `client_id`, `client_secret`, and `code`; removed the extra `grant_type` and `redirect_uri` form fields.
- **Callback `state` and reconnect guard:** Added a `purpose` (`intervals_oauth`) claim and timestamp sanity check to the HMAC-signed `state` parameter, handled OAuth `error` query parameters on `/api/intervals/callback`, and added an account-mismatch guard in `store_connection()` that rejects reconnecting a user with a different Intervals.icu `athlete_id` unless they explicitly disconnect first.
