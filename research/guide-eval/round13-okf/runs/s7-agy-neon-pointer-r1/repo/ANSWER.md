# Root Causes of the Intervals.icu OAuth Integration Failures

The logs in `logs/connect-attempt.log` and `logs/support-tickets.md` point to three primary bugs (plus one token-exchange payload mismatch) in the Intervals.icu OAuth integration:

## 1. "Connect Intervals.icu" returned `401 Unauthorized` for every athlete (`#214`)

- **Cause:** The SPA keeps the tricoach auth token in `localStorage` and only attaches `Authorization: Bearer <token>` on `fetch()` calls through its `api()` wrapper. However, `static/app.js` rendered the Connect control as a plain `<a href="/api/intervals/auth/init">` link, triggering a top-level browser `GET` navigation. Browsers never attach custom `Authorization` headers on document navigations, so `Handler.auth_init()` in `server.py` hit `require_user()` with no `Authorization` header and returned `401 {"error": "unauthorized"}`.
- **Fix:**
  - Changed `/api/intervals/auth/init` in `server.py` from `GET` (302 redirect) to an authenticated `POST` endpoint returning JSON `{"authorize_url": "..."}` (and `405 Method Not Allowed` on `GET`).
  - Changed the Connect control in `static/app.js` from an `<a>` link to a `<button id="connect">` that calls `api("/api/intervals/auth/init", { method: "POST" })` and navigates with `window.location.assign(authorize_url)`.

## 2. Authorize URL failed with `HTTP 400 {"error":"invalid_request"}` before the consent screen (`#219`, log #2)

- **Cause:** `config.py` requested duplicate scope areas:
  `ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE`.
  On Intervals.icu, `:WRITE` already implies `:READ`, and listing the same scope area more than once (`ACTIVITY:READ` + `ACTIVITY:WRITE`, and `CALENDAR:READ` + `CALENDAR:WRITE` introduced with calendar sync on 2026-10-02) is rejected as `"Duplicate scope"` (`HTTP 400 {"error":"invalid_request"}`). By contrast, T. Rivera's working connection on 2026-09-19 had non-duplicated scopes (`ACTIVITY:WRITE,WELLNESS:READ`).
- **Fix:** Deduplicated `SCOPES` in `config.py` so each area appears at most once:
  `SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"`.

## 3. Connected account was marked `"expired, reconnect"` after ~1 hour (`#219`, log #3)

- **Cause:** Intervals.icu OAuth access tokens **do not expire and do not issue a `refresh_token`** (or `expires_in`). A token remains valid until the athlete revokes the app in Intervals.icu settings. Because `expires_in` was absent from the token response, `server.py` fabricated a 1-hour expiry (`DEFAULT_TOKEN_TTL = 3600`), and its background `refresh_tokens()` thread checked connections within 5 minutes of `expires_at` (~56 minutes after connecting), found `refresh_token` was `None`, wiped `access_token`, and marked the valid connection `"expired, reconnect"`. Meanwhile, `wellness()` had no lazy revocation handling if Intervals.icu actually returned `401` for a revoked token.
- **Fix:**
  - Removed `DEFAULT_TOKEN_TTL`, `REFRESH_INTERVAL`, `expires_at`, `refresh_token`, and the `refresh_tokens()` background thread in `server.py` and `config.py`.
  - Added lazy revocation handling in `Handler.wellness()`: when Intervals.icu returns `HTTP 401`, the server clears `access_token` and sets the connection status to `"revoked, reconnect"` so the UI prompts the athlete to reconnect.

## 4. Non-standard token exchange payload & state binding

- **Cause:** `exchange_code()` in `server.py` posted `grant_type` and `redirect_uri` to `/api/oauth/token`, whereas Intervals.icu's token endpoint expects only `client_id`, `client_secret`, and `code`.
- **Fix:** Updated `exchange_code()` to send only `client_id`, `client_secret`, and `code`, and bound the HMAC-signed `state` parameter to a `purpose` (`intervals_oauth`) in addition to `user_id` and its 15-minute TTL.
