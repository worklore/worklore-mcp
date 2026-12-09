# Intervals.icu OAuth Integration — Root Causes & Fixes

Three distinct root causes (plus a token-exchange payload mismatch) broke the Intervals.icu connection flow for athletes:

## 1. Connect button returned `401 Unauthorized` for every athlete (GET navigation drops `Authorization` header)

- **Symptom:** Clicking **Connect Intervals.icu** showed `{"error": "unauthorized"}` even while signed in (ticket `#214`, `logs/connect-attempt.log` §1).
- **Cause:** `tricoach` keeps the user's auth token in `localStorage` and sends `Authorization: Bearer <token>` only on `fetch()` requests through `api()` in `static/app.js`. However, the Connect control was a plain link (`<a href="/api/intervals/auth/init">`) backed by `GET /api/intervals/auth/init` in `server.py`. A full-page browser navigation does not attach custom headers, so `require_user()` saw no `Authorization` header and returned `401`.
- **Fix:**
  - Changed `/api/intervals/auth/init` in `server.py` from `GET` (302 redirect) to an authenticated `POST` endpoint that returns `200 {"authorize_url": "..."}` as JSON (`GET /api/intervals/auth/init` now returns `405 Method Not Allowed`).
  - Replaced the `<a>` link in `static/app.js` with a `<button>` that calls `api("/api/intervals/auth/init", { method: "POST" })` and navigates the browser via `window.location.assign(authorize_url)`.

## 2. Intervals.icu rejected the authorize URL with `400 {"error":"invalid_request"}` (duplicate scopes)

- **Symptom:** Even when building the authorize URL by hand (bypassing the broken Connect button), Intervals.icu returned HTTP `400 {"error":"invalid_request"}` before showing any consent screen after calendar sync shipped on 2026-10-02 (ticket `#219`, `logs/connect-attempt.log` §2).
- **Cause:** `config.py` requested:
  ```
  ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE
  ```
  In Intervals.icu OAuth, `:WRITE` already implies `:READ`, and specifying the same scope area more than once (`ACTIVITY:READ` + `ACTIVITY:WRITE` and `CALENDAR:READ` + `CALENDAR:WRITE`) is rejected as a duplicate scope.
- **Fix:** Deduplicated `SCOPES` in `config.py` so each area appears at most once (`:WRITE` where write access is needed, `:READ` only for read-only areas):
  ```
  ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE
  ```

## 3. Working connections were marked `"expired, reconnect"` after ~1 hour (Intervals.icu tokens never expire and have no `refresh_token`)

- **Symptom:** T. Rivera connected successfully during onboarding on 2026-09-19, wellness data loaded, and ~56 minutes later (`17:41:04` → `18:37:12`) the server marked the connection `"expired, reconnect"` and wiped `access_token`, even though the athlete never revoked the app on Intervals.icu (ticket `#219`, `logs/connect-attempt.log` §3).
- **Cause:** Intervals.icu OAuth access tokens do **not** expire and do **not** issue a `refresh_token` or `expires_in` — they stay valid until the athlete revokes the app in Intervals.icu settings. `server.py` assumed short-lived refreshable tokens:
  - `store_connection()` invented a 1-hour expiry (`DEFAULT_TOKEN_TTL = 3600`) when `expires_in` was absent.
  - The background `refresh_tokens()` thread woke every 60 seconds and, once within 300 seconds of that synthetic `expires_at`, saw `refresh_token` was `None`, wiped `access_token`, and set `status = "expired, reconnect"`.
  - Conversely, real revocation was unhandled: an upstream `401` from Intervals.icu on `/api/intervals/wellness` left the dead token stored as `"connected"`.
- **Fix:**
  - Removed `DEFAULT_TOKEN_TTL`, `expires_at`, `refresh_token`, `REFRESH_INTERVAL`, and the `refresh_tokens()` background thread from `server.py` and `config.py`.
  - Added lazy revocation handling in `wellness()`: when Intervals.icu returns `401`, `server.py` clears `access_token` and marks the connection `"revoked, reconnect"` so the UI prompts the athlete to reconnect.

## 4. Token exchange parameters & callback hardening

- **Cause:** `exchange_code()` in `server.py` sent `grant_type` and `redirect_uri` to `POST /api/oauth/token`, whereas Intervals.icu's token endpoint takes only `client_id`, `client_secret`, and `code`.
- **Fix:**
  - Updated `exchange_code()` to send only `client_id`, `client_secret`, and `code`.
  - Added an explicit `purpose` (`intervals_oauth`) to the HMAC-signed `state` parameter and an athlete-ID mismatch guard in `store_connection()`/`callback()` on reconnect (returning `409` if a reconnect returns a different `athlete.id` than the one already associated with the user without an explicit disconnect).
