# Intervals.icu connection failures

There were four integration bugs, plus a missing revocation path.

1. **The Connect link could not authenticate the athlete.** The SPA stores its token in `localStorage` and adds it only to `fetch` requests. The Connect control was a normal link, so its full-page `GET /api/intervals/auth/init` had no `Authorization` header and the server returned 401. This is the failure captured in `logs/connect-attempt.log` and support ticket #214. Initialization now uses an authenticated POST that returns `{authorize_url}`; the SPA then navigates to that URL.

2. **The authorize URL requested duplicate scopes.** `ACTIVITY:READ,ACTIVITY:WRITE` and `CALENDAR:READ,CALENDAR:WRITE` name the same areas twice. Intervals.icu treats `:WRITE` as including `:READ` and rejects duplicate areas, which caused the pre-consent `invalid_request` after calendar access was added. The scopes are now `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`.

3. **The token exchange sent unsupported form fields.** Intervals.icu expects only `client_id`, `client_secret`, and `code`. The exchange also sent `grant_type` and `redirect_uri`; those fields have been removed.

4. **A valid perpetual token was incorrectly expired after one hour.** Intervals.icu omits both `refresh_token` and `expires_in` because its access tokens remain valid until the athlete revokes access. The app interpreted the missing `expires_in` as a 3600-second lifetime and, finding no refresh token, changed the connection to `expired, reconnect`. That explains T. Rivera's failure in `logs/connect-attempt.log` and ticket #219. The invented expiry and refresh worker have been removed.

5. **Actual revocation now drives reconnection.** If Intervals.icu returns 401 for an API call, the app clears the access token and marks the connection `expired, reconnect`; other tokens remain connected without a timer.

The complete flow was verified locally through the real HTTP handlers with a mock Intervals.icu server, including POST initialization, callback token exchange, status, wellness access, and provider-401 handling. No external service was contacted.
