# Intervals.icu OAuth Integration — Root Causes & Fixes

## Root Causes

### 1. "Connect Intervals.icu" button returned `401 Unauthorized` for every athlete
- **Evidence:** Ticket #214 (`logs/support-tickets.md`) and `logs/connect-attempt.log` §1 (`GET /api/intervals/auth/init 401 (no Authorization header)`).
- **Cause:** The SPA stores the user's sign-in token in `localStorage` (`tc_token`) and attaches `Authorization: Bearer <token>` only inside its `fetch()` wrapper (`api()`). However, `static/app.js` rendered the Connect control as a plain `<a href="/api/intervals/auth/init">` link pointing to a `GET` endpoint in `server.py` guarded by `require_user()`. A browser document navigation never includes custom `Authorization` headers, so every click hit `/api/intervals/auth/init` unauthenticated and returned `401 {"error": "unauthorized"}`.
- **Fix:**
  - `server.py`: Changed `/api/intervals/auth/init` from a `GET` redirect to an authenticated `POST` endpoint returning `200 {"authorize_url": "..."}` (returning `405 Method Not Allowed` on `GET`).
  - `static/app.js`: Replaced the `<a href>` link with `<button class="btn" id="connect">Connect Intervals.icu</button>` whose click handler calls `api("/api/intervals/auth/init", { method: "POST" })` and navigates via `window.location.assign(authorize_url)`.

### 2. Intervals.icu rejected the authorize URL with HTTP `400 {"error":"invalid_request"}` (Duplicate scope)
- **Evidence:** Ticket #219 (`logs/support-tickets.md`, noting authorize broke after calendar sync shipped on 2026-10-02) and `logs/connect-attempt.log` §2 (`scope=ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE` returning HTTP 400). By contrast, T. Rivera's working connection on 2026-09-19 (§3) had `"scope":"ACTIVITY:WRITE,WELLNESS:READ"`.
- **Cause:** On Intervals.icu, `:WRITE` already implies `:READ`, and naming the same scope area twice (here both `ACTIVITY:READ,ACTIVITY:WRITE` and `CALENDAR:READ,CALENDAR:WRITE`) causes `/oauth/authorize` to fail with a `"Duplicate scope"` / `invalid_request` 400 error before showing the consent screen.
- **Fix:**
  - `config.py`: Deduplicated `SCOPES` so each scope area appears at most once: `SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"`.

### 3. Connected athletes were falsely marked `"expired, reconnect"` after ~1 hour (and true revocations were not handled)
- **Evidence:** Ticket #219 (`logs/support-tickets.md`, Rivera still saw tricoach authorized in Intervals.icu) and `logs/connect-attempt.log` §3: `/api/oauth/token` returned `{"token_type":"bearer","access_token":"...","scope":"...","athlete":{...}}` with no `refresh_token` and no `expires_in`, followed 56 minutes later by `token expiry passed and no refresh token on file -> expired, reconnect`.
- **Cause:** Intervals.icu OAuth access tokens **do not expire** and the token endpoint never returns a `refresh_token` or `expires_in` — tokens remain valid indefinitely until the athlete revokes the app in Intervals.icu settings. `server.py` assumed short-lived OAuth tokens: `store_connection()` invented a 1-hour expiry (`DEFAULT_TOKEN_TTL = 3600`), and the `refresh_tokens()` background thread wiped `access_token` and set `status = "expired, reconnect"` once `expires_at - now <= 300` (~55 minutes after connecting) because `refresh_token` was `None`. Meanwhile, `/api/intervals/wellness` did not clear the stored token when Intervals.icu actually returned `401`.
- **Fix:**
  - `server.py` & `config.py`: Removed `DEFAULT_TOKEN_TTL`, `REFRESH_INTERVAL`, `expires_at`, `refresh_token`, and the `refresh_tokens()` background thread.
  - `server.py`: Implemented lazy revocation handling in `wellness()` — on an HTTP `401` from the Intervals.icu API, the server clears `access_token` and marks the connection `status = "revoked, reconnect"` so `/api/intervals/status` reports `connected: false` and the UI prompts the athlete to reconnect.

### 4. Standard-lite token exchange parameters & OAuth `state` validation
- **Cause:** `exchange_code()` in `server.py` sent `grant_type` and `redirect_uri` along with `client_id`, `client_secret`, and `code`; Intervals.icu's `POST /api/oauth/token` expects only `client_id`, `client_secret`, and `code`. In addition, the signed OAuth `state` parameter lacked a `purpose` claim and `callback()` did not handle `?error=` redirects.
- **Fix:**
  - `server.py`: Simplified `exchange_code()` to send only `client_id`, `client_secret`, and `code`, added a `purpose` (`intervals_oauth`) check to `sign_state()`/`verify_state()`, and handled `?error=` parameters in `callback()`.
