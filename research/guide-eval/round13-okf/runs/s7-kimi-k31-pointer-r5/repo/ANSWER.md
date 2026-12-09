# Causes

1. **The Connect link bypassed the app's authentication wrapper.** `static/app.js` used a normal link to `GET /api/intervals/auth/init`. A browser navigation does not add the SPA's `Authorization: Bearer` header, so `server.py` rejected every click with 401. Connect now uses the authenticated fetch wrapper to POST to the init endpoint, receives `{authorize_url}`, and navigates to that URL.

2. **The authorize request contained duplicate scope areas.** It requested both `ACTIVITY:READ` and `ACTIVITY:WRITE`, and both `CALENDAR:READ` and `CALENDAR:WRITE`. Intervals.icu `:WRITE` includes `:READ`, and each area may appear only once. Adding the calendar pair made the manually opened authorize URL fail with `invalid_request` before consent. The scope is now `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`.

3. **The token exchange used fields Intervals.icu does not expect.** It sent `grant_type` and `redirect_uri` in addition to the client credentials and code. The exchange now sends only `client_id`, `client_secret`, and `code`.

4. **The app invented a one-hour expiry for a token that does not expire hourly.** Intervals.icu omits `refresh_token` and `expires_in` because its OAuth access token remains valid until the athlete revokes it. The old fallback nevertheless set `expires_at` to one hour, and the background refresher marked the connection expired when no refresh token existed. That is why Rivera was told to reconnect about an hour after a successful connection. The expiry/refresher path has been removed; a provider 401 now clears the token and surfaces `expired, reconnect`, which handles actual revocation.

## Verification

A local end-to-end test ran the real HTTP handler against a strict local fake Intervals.icu provider. It covered authenticated POST initialization, the complete authorize/callback redirect flow, the exact token form, a token response without `refresh_token` or `expires_in`, wellness access, revocation handling, and invalid-state rejection. Python compilation, JavaScript syntax checking, and `git diff --check` also passed. No external service was contacted.
