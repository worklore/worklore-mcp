# Intervals.icu OAuth Integration — Root Causes & Fixes

## Root Causes

### 1. Connect button failed with `401 Unauthorized` for every athlete
- **Evidence:** Support ticket `#214` and `logs/connect-attempt.log` (§1): `GET /api/intervals/auth/init` returned `401 {"error": "unauthorized"}` with `(no Authorization header)`.
- **Cause:** The SPA keeps the athlete's sign-in token in `localStorage` and attaches `Authorization: Bearer <token>` only on `fetch` requests made through `api()` (`static/app.js`). The Connect button was a plain `<a href="/api/intervals/auth/init">` link, which triggers a full-page browser navigation. Browsers do not attach custom `Authorization` headers to document navigations, so `Handler.require_user()` in `server.py` rejected every athlete.
- **Fix:**
  - Changed `/api/intervals/auth/init` in `server.py` from `GET` (302 redirect) to an authenticated `POST` returning `200 {"authorize_url": "..."}` as JSON (`GET /api/intervals/auth/init` now returns `405 Method Not Allowed` with `Allow: POST`).
  - Changed the Connect control in `static/app.js` to a `<button id="connect">` whose click handler calls `api("/api/intervals/auth/init", { method: "POST" })` (which sends `Authorization: Bearer`) and navigates to the returned URL via `window.location.assign(authorize_url)`.

### 2. Intervals.icu rejected the authorize URL with `400 {"error":"invalid_request"}` (duplicate scopes)
- **Evidence:** Support ticket `#219` (started after calendar sync shipped on 2026-10-02) and `logs/connect-attempt.log` (§2), where the authorize URL requested `scope=ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE` and Intervals.icu returned HTTP 400 `{"error":"invalid_request"}` with no consent screen.
- **Cause:** On Intervals.icu, `:WRITE` implies `:READ`, and naming the same scope area more than once (both `ACTIVITY:READ` + `ACTIVITY:WRITE` and `CALENDAR:READ` + `CALENDAR:WRITE`) is rejected with a `"Duplicate scope"` error.
- **Fix:** Updated `SCOPES` in `config.py` so each scope area appears once: `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`.

### 3. Valid connections were marked `"expired, reconnect"` after ~1 hour, and revocation was not handled on `401`
- **Evidence:** Support ticket `#219` and `logs/connect-attempt.log` (§3): T. Rivera connected at `17:41:04`; the Intervals.icu token response contained no `refresh_token` and no `expires_in`. `store_connection()` fell back to `DEFAULT_TOKEN_TTL = 3600`, and 56 minutes later (`18:37:12`, inside the 300-second pre-expiry window) `refresh_tokens()` saw no `refresh_token`, cleared `access_token`, and set `status="expired, reconnect"` even though Rivera had never revoked the app.
- **Cause:** Intervals.icu OAuth access tokens do not expire and do not return `expires_in` or `refresh_token` — they remain valid until the athlete revokes the app in Intervals.icu settings. The backend incorrectly assumed standard short-lived OAuth tokens and self-expired valid connections via a background refresh loop, while `wellness()` forwarded `401` responses from Intervals.icu without clearing a genuinely revoked token.
- **Fix:**
  - Removed `DEFAULT_TOKEN_TTL`, `REFRESH_INTERVAL` (`config.py`), and the `refresh_tokens()` background thread (`server.py`); `store_connection()` now stores the token as connected with no artificial expiry.
  - Added lazy revocation handling (`mark_revoked()` in `server.py`): when an Intervals.icu API call returns `401`, the server clears `access_token`, sets `status = "revoked, reconnect"` (so `GET /api/intervals/status` reports `connected: false` and the UI prompts the athlete to reconnect), and returns `401`.
  - Noted in `server.py` that because Intervals.icu tokens are perpetual credentials, production Postgres storage should encrypt `access_token` at rest.

### 4. Non-standard token exchange payload (and `state` purpose binding)
- **Cause:** `exchange_code()` in `server.py` sent `grant_type=authorization_code` and `redirect_uri` to `POST /api/oauth/token`, whereas Intervals.icu's token endpoint expects only `client_id`, `client_secret`, and `code`.
- **Fix:** Trimmed `exchange_code()` to send only `client_id`, `client_secret`, and `code`, and included a `purpose` prefix (`intervals_oauth`) in the HMAC-signed `state` token verified on callback.
