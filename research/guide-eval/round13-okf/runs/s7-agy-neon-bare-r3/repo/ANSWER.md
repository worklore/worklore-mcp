# Root Causes & Fixes — Intervals.icu OAuth Integration

## Root Causes

### 1. Connect button fails with `401 Unauthorized` for every athlete (Ticket #214, `logs/connect-attempt.log` §1)
- **What happened:** The SPA keeps the tricoach auth token in `localStorage` and attaches `Authorization: Bearer <token>` only inside its `fetch()` wrapper (`api()` in `static/app.js`). The Connect button was rendered as a plain `<a class="btn" href="/api/intervals/auth/init">` link, causing a full-page browser `GET` navigation that does **not** send the `Authorization` header. `GET /api/intervals/auth/init` in `server.py` called `require_user()`, immediately returning `401 {"error": "unauthorized"}`.
- **Fix:**
  - Changed `/api/intervals/auth/init` in `server.py` from `GET` (302 redirect) to an authenticated `POST` endpoint returning JSON `{"authorize_url": "..."}` (and `405 Method Not Allowed` with `Allow: POST` on `GET`).
  - Changed the Connect control in `static/app.js` from an `<a>` link to a `<button id="connect">` whose click handler calls `await api("/api/intervals/auth/init", { method: "POST" })` and navigates via `window.location.assign(authorize_url)`.

### 2. Authorize URL rejected with `HTTP 400 {"error":"invalid_request"}` (Ticket #219, `logs/connect-attempt.log` §2)
- **What happened:** `config.py` defined:
  ```python
  SCOPES = "ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE"
  ```
  On Intervals.icu, `:WRITE` already implies `:READ`, and requesting the same scope area twice (`ACTIVITY:READ` + `ACTIVITY:WRITE`, and `CALENDAR:READ` + `CALENDAR:WRITE`) causes `/oauth/authorize` to fail with `HTTP 400 {"error":"invalid_request"}` (`Duplicate scope`) before showing the consent screen.
- **Fix:** Deduplicated `SCOPES` in `config.py` to list each scope area at most once:
  ```python
  SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"
  ```

### 3. Valid connections marked `"expired, reconnect"` after ~1 hour (Ticket #219, `logs/connect-attempt.log` §3)
- **What happened:** Intervals.icu OAuth access tokens **never expire** and do **not** include `refresh_token` or `expires_in` in the `/api/oauth/token` response (visible in T. Rivera's logged token response: `{"token_type":"bearer","access_token":"...","scope":"...","athlete":{...}}`). Tokens remain valid until the athlete revokes the app in Intervals.icu settings.
  - `server.py` fell back to `DEFAULT_TOKEN_TTL = 3600` when `expires_in` was missing and ran a background `refresh_tokens()` loop every 60 seconds (`REFRESH_INTERVAL`).
  - About 55 minutes after connecting (`expires_at - now <= 300`), `refresh_tokens()` saw `refresh_token` was `None`, wiped the still-valid `access_token`, and marked the connection `"expired, reconnect"`.
  - Meanwhile, actual API revocations (`401` from Intervals.icu) did not clear the stored token or transition the connection state.
- **Fix:**
  - Removed `DEFAULT_TOKEN_TTL`, `REFRESH_INTERVAL`, `refresh_token`/`expires_at` fields, and the `refresh_tokens()` background thread from `server.py` and `config.py`.
  - Added lazy revocation handling in `Handler.wellness()` in `server.py`: when Intervals.icu returns HTTP `401`, the server clears `access_token` and sets `status` to `"revoked, reconnect"` so `/api/intervals/status` reports `connected: false` and the UI prompts the athlete to reconnect.

### 4. Additional Intervals.icu OAuth quirks & hardening
- **Standard-lite token exchange (`server.py`):** Intervals.icu's `POST /api/oauth/token` expects only `client_id`, `client_secret`, and `code` (no `grant_type` or `redirect_uri`). Updated `exchange_code()` to send only those three parameters.
- **`state` validation & reconnect mismatch guard (`server.py`):** Added an explicit `intervals_oauth` purpose tag and bounds-checked timestamp parsing to `sign_state()`/`verify_state()` (15-minute TTL), and added an athlete-ID mismatch check in `store_connection()`/`callback()` that rejects a reconnect callback with `409` if the returned `athlete.id` differs from the previously stored athlete for that user.
- **Perpetual credential storage note:** Because Intervals.icu access tokens do not expire, production Postgres storage must encrypt `access_token` at rest.
