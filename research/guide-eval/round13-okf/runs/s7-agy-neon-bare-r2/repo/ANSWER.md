# Root Causes & Fixes — Intervals.icu OAuth Integration

Three distinct bugs caused every athlete's Connect attempt to fail and caused previously connected athletes to be marked as expired after an hour, plus one Intervals.icu token-exchange quirk that was cleaned up alongside them.

---

## 1. Connect button returned `401 Unauthorized` for every athlete

- **Symptoms:** Support ticket #214; `logs/connect-attempt.log` section 1 (`GET /api/intervals/auth/init 401 (no Authorization header)`).
- **Root cause:** The SPA stores the user's sign-in token in `localStorage` and attaches `Authorization: Bearer <token>` only inside its `fetch()` wrapper (`api()` in `static/app.js`). The "Connect Intervals.icu" control was rendered as a plain link (`<a href="/api/intervals/auth/init">`), which triggers a full-page browser navigation (`GET`). Full-page navigations never send custom `Authorization` headers, so `server.py`'s `require_user()` check rejected every click with `401 {"error": "unauthorized"}`.
- **Fix:**
  - Changed `/api/intervals/auth/init` in `server.py` from a `GET` redirect to an authenticated `POST` endpoint that returns `{"authorize_url": "..."}` as JSON (`GET` now returns `405 Method Not Allowed`).
  - Updated `static/app.js` to render a `<button id="connect">` that calls `await api("/api/intervals/auth/init", { method: "POST" })` (sending the `Authorization` header) and navigates to the returned URL via `window.location.assign(authorize_url)`.
  - `GET /api/intervals/callback` remains unauthenticated (as a redirect from Intervals.icu) and identifies the user via the HMAC-signed `state` parameter (now also bound to a `purpose` value and rejecting negative/invalid timestamps).

## 2. Intervals.icu `/oauth/authorize` rejected requests with `400 {"error":"invalid_request"}`

- **Symptoms:** Support ticket #219 (manual authorize link stopped working after calendar sync shipped on 2026-10-02); `logs/connect-attempt.log` section 2.
- **Root cause:** `config.py` set:
  ```python
  SCOPES = "ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE"
  ```
  In Intervals.icu OAuth, `:WRITE` already implies `:READ`, and repeating the same scope area twice (`ACTIVITY:READ` + `ACTIVITY:WRITE`, `CALENDAR:READ` + `CALENDAR:WRITE`) causes `/oauth/authorize` to fail with a duplicate-scope `400 {"error":"invalid_request"}` before showing the consent screen.
- **Fix:** Deduplicated `SCOPES` in `config.py` so each scope area appears once, keeping `:WRITE` where write access is needed:
  ```python
  SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"
  ```

## 3. Connected athletes were marked `"expired, reconnect"` after ~1 hour

- **Symptoms:** Support ticket #219 (T. Rivera's working connection was marked `"expired, reconnect"` even though tricoach remained authorized in Intervals.icu); `logs/connect-attempt.log` section 3 (`17:41:04` connected → `18:37:12` expired).
- **Root cause:** Intervals.icu OAuth access tokens **never expire** and the token endpoint does **not** return `refresh_token` or `expires_in` (as seen in log section 3). `server.py` assumed standard short-lived tokens: `store_connection()` defaulted missing `expires_in` to `DEFAULT_TOKEN_TTL = 3600`, and a background `refresh_tokens()` thread ran every `REFRESH_INTERVAL` (60s). Five minutes before the fabricated expiry (~55 minutes after connecting), `refresh_tokens()` saw no `refresh_token`, wiped the valid `access_token`, and set status to `"expired, reconnect"`. Meanwhile, actual revocation (`401` from the Intervals.icu API) was not handled lazily on API calls.
- **Fix:**
  - Removed `DEFAULT_TOKEN_TTL`, `REFRESH_INTERVAL`, and the `refresh_tokens()` background thread so valid tokens are kept indefinitely.
  - Added lazy revocation handling in `GET /api/intervals/wellness`: on a `401` from Intervals.icu, the server clears the stored `access_token`, marks the connection status as `"revoked, reconnect"`, and returns `401` so `/api/intervals/status` surfaces the reconnect prompt.

## 4. Token exchange request format (Intervals.icu quirk)

- **Cause:** `exchange_code()` in `server.py` posted `grant_type=authorization_code` and `redirect_uri` to `POST /api/oauth/token`, whereas Intervals.icu's token endpoint takes only `client_id`, `client_secret`, and `code`.
- **Fix:** Updated `exchange_code()` in `server.py` to post only `client_id`, `client_secret`, and `code`.
