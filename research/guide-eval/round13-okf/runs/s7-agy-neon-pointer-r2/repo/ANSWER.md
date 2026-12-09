# Intervals.icu Integration — Root Causes & Fixes

## Root Causes

### 1. Connect button returned `401 Unauthorized` for every athlete (`GET` navigation drops the `Authorization` header)
- **Symptom:** Clicking **Connect Intervals.icu** opened a blank page showing `{"error": "unauthorized"}` (ticket #214; `logs/connect-attempt.log` #1).
- **Cause:** The tricoach SPA stores the user's sign-in token in `localStorage` and attaches `Authorization: Bearer <token>` only in its `fetch` wrapper (`api()` in `static/app.js`). The Connect button was a plain `<a href="/api/intervals/auth/init">` link, which triggers a full-page browser navigation that never sends custom `Authorization` headers. Because `GET /api/intervals/auth/init` called `require_user()`, every click failed with `401`.
- **Fix:**
  - Changed `/api/intervals/auth/init` in `server.py` to an authenticated `POST` endpoint returning JSON `{"authorize_url": "..."}` (returning `405 Method Not Allowed` with `Allow: POST` for `GET`).
  - Replaced the `<a href>` link in `static/app.js` with a `<button>` that calls `api("/api/intervals/auth/init", { method: "POST" })` and redirects with `window.location.assign(authorize_url)`.

### 2. Intervals.icu rejected the authorize URL with `HTTP 400 {"error":"invalid_request"}` (duplicate scopes)
- **Symptom:** Even when bypassing the Connect button and opening the authorize URL directly, Intervals.icu returned `400 {"error":"invalid_request"}` before showing a consent screen (ticket #219; `logs/connect-attempt.log` #2).
- **Cause:** On Intervals.icu, `:WRITE` already implies `:READ`, and listing the same scope area twice triggers a `Duplicate scope` / `invalid_request` error. When calendar sync shipped on 2026-10-02, `config.SCOPES` became `"ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE"`, duplicating both `ACTIVITY` and `CALENDAR`. (By contrast, T. Rivera's working 2026-09-19 connection had `"ACTIVITY:WRITE,WELLNESS:READ"`, with each area listed once.)
- **Fix:** Deduplicated `SCOPES` in `config.py` so each area appears at most once:
  `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`.

### 3. Working connection was marked `"expired, reconnect"` after ~1 hour (Intervals.icu tokens do not expire or issue `refresh_token`)
- **Symptom:** T. Rivera connected during onboarding at `17:41:04`, wellness loaded fine, and at `18:37:12` (~56 minutes later) the server wiped the token and marked the connection `"expired, reconnect"` even though the athlete never revoked access (ticket #219; `logs/connect-attempt.log` #3).
- **Cause:** Intervals.icu OAuth access tokens **never expire** and the `/api/oauth/token` response intentionally omits both `expires_in` and `refresh_token` (`logs/connect-attempt.log` #3); tokens stay valid until revoked by the athlete in Intervals.icu settings. Because `expires_in` was absent, `store_connection()` defaulted to `DEFAULT_TOKEN_TTL = 3600` (1 hour). Within the 300-second pre-expiry window, the `refresh_tokens()` background thread saw no `refresh_token` on file, cleared `access_token`, and marked the connection `"expired, reconnect"`.
- **Fix:**
  - Removed `DEFAULT_TOKEN_TTL`, `expires_at`, `refresh_token`, `REFRESH_INTERVAL`, and the `refresh_tokens()` background thread from `server.py` and `config.py`.
  - Implemented lazy revocation handling in `Handler.wellness()` (`server.py`): when Intervals.icu returns HTTP `401`, clear `access_token`, set `status` to `"revoked, reconnect"`, and return `401` so the UI prompts the athlete to reconnect.
  - Note for production: because Intervals.icu tokens are perpetual until revoked, encrypt `access_token` at rest in the production Postgres table.

### 4. Token exchange parameters & OAuth `state` hardening
- **Cause / detail:** Intervals.icu's `POST /api/oauth/token` is standard-lite and expects only `client_id`, `client_secret`, and `code` (no `grant_type` or `redirect_uri`). `exchange_code()` in `server.py` was previously sending `grant_type` and `redirect_uri`.
- **Fix:** Updated `exchange_code()` to send only `client_id`, `client_secret`, and `code`, and added a `purpose` tag (`intervals_oauth`) to the HMAC-signed OAuth `state` token alongside the user ID and 15-minute TTL.
