# Intervals.icu OAuth Integration — Root Causes & Fixes

## 1. Connect button fails with `401 Unauthorized` for every athlete
- **Symptom** (`logs/support-tickets.md` #214, `logs/connect-attempt.log` §1): Clicking **Connect Intervals.icu** navigates to a blank page showing `{"error": "unauthorized"}`.
- **Root cause**: tricoach keeps the user's sign-in token in `localStorage` and attaches `Authorization: Bearer <token>` only on `fetch()` requests (`static/app.js`). However, the Connect button was rendered as a plain link (`<a href="/api/intervals/auth/init">`) to a `GET` handler (`server.py`) that required `Authorization: Bearer`. Full-page browser navigations do not send custom `Authorization` headers, so every click arrived unauthenticated and received `401`.
- **Fix**:
  - Changed `/api/intervals/auth/init` in `server.py` from `GET` (302 redirect) to an authenticated `POST` returning JSON `{"authorize_url": "..."}` (and `405 Method Not Allowed` on `GET`).
  - Replaced the `<a>` link in `static/app.js` with a `<button id="connect">` that calls `api("/api/intervals/auth/init", { method: "POST" })` and navigates via `window.location.assign(authorize_url)`.

## 2. Authorize URL rejected by Intervals.icu with `400 {"error":"invalid_request"}`
- **Symptom** (`logs/support-tickets.md` #219, `logs/connect-attempt.log` §2): Even when building the authorize URL manually, Intervals.icu returns HTTP 400 (`{"error":"invalid_request"}`) before showing the consent screen. This started after calendar sync shipped on 2026-10-02 (earlier on 2026-09-19, Rivera's connection succeeded with `ACTIVITY:WRITE,WELLNESS:READ`).
- **Root cause**: `config.py` requested:
  `ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE`.
  In Intervals.icu OAuth, `:WRITE` already implies `:READ`, and listing the same scope area twice (`ACTIVITY` and `CALENDAR`) triggers a `"Duplicate scope"` error on `/oauth/authorize`.
- **Fix**: Deduplicated `SCOPES` in `config.py` so each scope area appears at most once:
  `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`.

## 3. Connected athlete forced to reconnect after ~1 hour (and missing revocation handling)
- **Symptom** (`logs/support-tickets.md` #219, `logs/connect-attempt.log` §3): T. Rivera connected at `17:41:04` and wellness loaded fine, but at `18:37:12` (~56 minutes later) the server cleared the token and set status to `"expired, reconnect"` even though the athlete never revoked the app in Intervals.icu.
- **Root cause**: Intervals.icu OAuth access tokens **never expire** and Intervals.icu returns neither `refresh_token` nor `expires_in` — tokens remain valid until the athlete revokes them in Intervals.icu. `server.py` assumed standard expiring tokens: `store_connection()` defaulted missing `expires_in` to `DEFAULT_TOKEN_TTL = 3600`, and the background `refresh_tokens()` thread ran every 60s and invalidated any connection within 300s of `expires_at` (~55 minutes after connecting) when no `refresh_token` was present. Conversely, `/api/intervals/wellness` did not clear the stored token when Intervals.icu actually returned `401` on a revoked token.
- **Fix**:
  - Removed `DEFAULT_TOKEN_TTL`, `REFRESH_INTERVAL`, `expires_at`/`refresh_token` fields, and the `refresh_tokens()` background thread from `server.py` and `config.py`.
  - Added lazy revocation handling in `/api/intervals/wellness`: when Intervals.icu returns `401`, clear `access_token` and set `status` to `"revoked, reconnect"` so the UI prompts the athlete to reconnect.
  - (Production note: because Intervals.icu tokens are perpetual until revoked, store `access_token` encrypted at rest in the database.)

## 4. Token exchange payload and OAuth `state` hardening
- **Root cause**: `exchange_code()` in `server.py` sent `grant_type=authorization_code` and `redirect_uri` to `POST /api/oauth/token`, whereas Intervals.icu's token endpoint expects only `client_id`, `client_secret`, and `code`. Additionally, `sign_state()`/`verify_state()` lacked a `purpose` binding and parsed `int(ts)` outside the `try` block.
- **Fix**: Updated `exchange_code()` to send only `client_id`, `client_secret`, and `code`, and updated `sign_state()`/`verify_state()` to bind `purpose="intervals_oauth"`, use a full HMAC-SHA256 digest, and validate timestamps safely inside `try/except`.
