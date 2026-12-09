# Intervals.icu OAuth Integration — Root Causes & Fixes

## 1. Connect button fails with `401 Unauthorized` for every athlete

- **Symptom / Evidence:** Support ticket #214 (`logs/support-tickets.md`) and `logs/connect-attempt.log` §1 show every athlete clicking **Connect Intervals.icu** getting `401 {"error": "unauthorized"}` with `GET /api/intervals/auth/init 401 (no Authorization header)`.
- **Root cause:** The SPA stores its auth token in `localStorage` (`tc_token`) and sends `Authorization: Bearer <token>` only on `fetch()` requests through `api()`. Rendering Connect as a plain link (`<a href="/api/intervals/auth/init">`) triggers a full-page browser `GET` navigation, which never attaches custom `Authorization` headers. `server.py` required `Authorization` on `GET /api/intervals/auth/init`, so every click failed with `401`.
- **Fix:**
  - `server.py`: Moved `/api/intervals/auth/init` to an authenticated `POST` endpoint returning JSON `{"authorize_url": "..."}` (and returning `405 Method Not Allowed` on `GET`).
  - `static/app.js`: Replaced the `<a href>` link with a `<button id="connect">` that calls `api("/api/intervals/auth/init", { method: "POST" })` and navigates the browser with `window.location.assign(authorize_url)`.

## 2. Authorize URL rejected by Intervals.icu with `400 {"error":"invalid_request"}` (Duplicate scope)

- **Symptom / Evidence:** Support ticket #219 notes that manually pasting the authorize URL stopped working after calendar sync shipped on 2026-10-02, and `logs/connect-attempt.log` §2 shows Intervals.icu returning `HTTP 400 {"error":"invalid_request"}` before the consent screen for `scope=ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE` (whereas T. Rivera's working 2026-09-19 connection in §3 had `scope=ACTIVITY:WRITE,WELLNESS:READ`).
- **Root cause:** On Intervals.icu OAuth, `:WRITE` implies `:READ`, and requesting the same scope area twice (`ACTIVITY:READ,ACTIVITY:WRITE` and `CALENDAR:READ,CALENDAR:WRITE`) triggers a `"Duplicate scope"` error.
- **Fix:**
  - `config.py`: Changed `SCOPES` to list each area once — `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`.

## 3. Connected athlete forced to reconnect after ~1 hour (no `refresh_token` / non-expiring tokens)

- **Symptom / Evidence:** Support ticket #219 and `logs/connect-attempt.log` §3 show T. Rivera's token exchange returning `{"token_type":"bearer","access_token":"...","scope":"...","athlete":{...}}` with no `refresh_token` and no `expires_in`. `server.py` logged `no refresh_token in response, scheduling expiry in 3600s` at `17:41:04` and then wiped the valid connection 56 minutes later at `18:37:12` (`token expiry passed and no refresh token on file -> expired, reconnect`) even though the athlete never revoked the app.
- **Root cause:** Intervals.icu OAuth access tokens **do not expire** and **do not issue `refresh_token` or `expires_in`**; a token stays valid until the athlete revokes the app in Intervals.icu settings. `server.py` assumed standard short-lived refreshable tokens, defaulted missing `expires_in` to `DEFAULT_TOKEN_TTL = 3600`, and ran a `refresh_tokens()` background loop that cleared any token without a `refresh_token` once `expires_at - now <= 300`. At the same time, `wellness()` did not clear dead tokens on a real `401` from Intervals.icu.
- **Fix:**
  - `server.py` & `config.py`: Removed `DEFAULT_TOKEN_TTL`, `expires_at`, `REFRESH_INTERVAL`, and the `refresh_tokens()` background thread so valid connections stay connected indefinitely.
  - `server.py`: Added lazy revocation handling in `wellness()` — if Intervals.icu returns `401`, clear `access_token` and set `status="revoked, reconnect"` so the UI prompts the athlete to reconnect.
  - **Production note:** Because Intervals.icu access tokens are perpetual credentials, `access_token` should be encrypted at rest in the production Postgres table.

## 4. Non-standard token exchange payload & callback hardening

- **Root cause:** `exchange_code()` sent `grant_type` and `redirect_uri` to `POST /api/oauth/token`, whereas Intervals.icu's token endpoint expects only `client_id`, `client_secret`, and `code`. Additionally, the OAuth `state` token had no `purpose` claim and reconnecting did not guard against accidentally linking a different Intervals.icu athlete account.
- **Fix:**
  - `server.py`: Trimmed `exchange_code()` to send only `client_id`, `client_secret`, and `code`.
  - `server.py`: Added a `purpose: "intervals_oauth"` claim to the HMAC-signed `state` payload (keeping the 15-minute TTL) and an athlete-ID mismatch guard (`409`) on reconnect when an existing linked `athlete_id` is still on file.
