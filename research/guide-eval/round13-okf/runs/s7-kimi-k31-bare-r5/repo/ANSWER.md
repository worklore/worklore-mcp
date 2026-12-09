# Intervals.icu integration: root causes

1. **The Connect link could not authenticate the athlete.** It was a normal browser navigation to a GET endpoint. The app token is kept in `localStorage` and added only by the SPA's `fetch` wrapper, so the navigation had no `Authorization` header and `auth_init` returned 401. Connect now uses an authenticated POST from the SPA; the endpoint returns `authorize_url`, and JavaScript opens that URL.

2. **The authorization request contained duplicate scope areas.** `ACTIVITY:WRITE` already includes `ACTIVITY:READ`, and `CALENDAR:WRITE` already includes `CALENDAR:READ`. Intervals.icu rejects requests that name both. The scope is now `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`.

3. **The code exchange sent fields Intervals.icu does not accept.** The request included `grant_type` and `redirect_uri`. Its token endpoint accepts only `client_id`, `client_secret`, and `code`; the exchange now sends exactly those fields.

4. **The app invented a one-hour token lifetime.** Intervals.icu OAuth access tokens do not expire on a timer and its response normally has neither `expires_in` nor `refresh_token`. The missing refresh token was normal, but the app substituted a 3600-second TTL and then marked the connection `expired, reconnect`. The artificial expiry and refresh loop have been removed. Tokens remain connected until Intervals.icu rejects them; a 401 now clears the stored token and sets `revoked, reconnect`.

## Verification

A local Intervals.icu stub exercised the complete Connect flow, rejected duplicate scopes and extra token fields before the fix, and accepted the corrected flow after it. Wellness data loaded with a token response containing no expiry or refresh token. A simulated provider 401 then produced the reconnect state and cleared the token. The SPA button was also checked to confirm it sends the bearer-authenticated POST and opens the returned authorization URL. No live external service was contacted.
