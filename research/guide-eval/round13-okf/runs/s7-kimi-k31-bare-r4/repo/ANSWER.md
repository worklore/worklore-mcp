# Intervals.icu integration: root causes

1. **The Connect button lost the athlete's authentication.** It was a normal link to `GET /api/intervals/auth/init`. A full-page navigation does not include the `Authorization: Bearer` header that the SPA adds to `fetch` requests, so every button click received `401 Unauthorized`. The button now uses the authenticated API wrapper to `POST` to the init endpoint; that endpoint returns `authorize_url`, and the SPA navigates to it (`static/app.js`, `server.py`).

2. **The authorize URL requested duplicate scopes.** Intervals.icu treats `:WRITE` as including `:READ` and rejects requests containing both for the same area. The old URL included `ACTIVITY:READ,ACTIVITY:WRITE` and `CALENDAR:READ,CALENDAR:WRITE`, causing the pre-consent `400 invalid_request`. The scope list is now `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE` (`config.py`).

3. **The code exchange included parameters Intervals.icu does not expect.** Its token endpoint takes only `client_id`, `client_secret`, and `code`. The unsupported `grant_type` and `redirect_uri` fields were removed (`server.py`).

4. **The app invented a one-hour token lifetime.** Intervals.icu access tokens remain valid until the athlete revokes access; its token response normally has neither `refresh_token` nor `expires_in`. The app incorrectly substituted a 3600-second lifetime and then marked the connection expired because there was no refresh token. The expiry scheduler and refresh flow were removed. A real `401` from Intervals.icu now clears the access token and changes the connection status to `revoked, reconnect` (`server.py`).

## Verification

A loopback-only mock Intervals.icu server was used to exercise authenticated init, signed-state callback, exact token-exchange fields, connection status, wellness retrieval, and revocation handling. All checks passed, and `node --check static/app.js` passed. A live Intervals.icu account was not used.
