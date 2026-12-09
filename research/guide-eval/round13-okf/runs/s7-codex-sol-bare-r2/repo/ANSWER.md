# Intervals.icu integration fix

## Causes

1. **Connect lost the app credentials.** `static/app.js` rendered a plain link to the authenticated GET init endpoint. Browser document navigation does not attach the Authorization header stored in localStorage. The October 14 log confirms a 401 before any provider request. Connect now uses the authenticated fetch wrapper to POST to init, receives `{authorize_url}`, then navigates to that URL. The callback still authenticates its user through signed, time-limited state, without requiring an app Authorization header.

2. **Duplicate scope areas blocked consent.** Calendar sync introduced a scope list containing both READ and WRITE for ACTIVITY and CALENDAR. The bundled provider notes explain that WRITE includes READ and Intervals rejects repeated areas. The configured scopes are now `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`, preserving wellness reading and workout/calendar writing.

3. **The app expired a valid token itself.** Rivera's response contained neither `expires_in` nor `refresh_token`. The backend substituted 3600 seconds, then its worker cleared the token five minutes before that invented deadline, matching the September log. Intervals tokens remain valid until revoked. Removed the fallback lifetime and refresh worker; connections now remain connected without a timer or refresh grant. An actual API 401 clears the token and sets a reconnect status; 403, rate limits, and upstream failures do not erase credentials. A delayed 401 cannot invalidate a replacement connection.

4. **The token exchange used unsupported generic OAuth fields.** Aligned the form with the bundled provider guidance: only `client_id`, `client_secret`, and `code`; removed `grant_type` and `redirect_uri`. The logs do not establish this as the cause of the pre-consent error, but it was an additional compatibility defect in the callback path.

The provider-specific behavior above comes from the local reference `worklore-kit/integrations/intervals-icu-oauth-quirks-no-refresh-token-duplicate-scope.md`, corroborated where possible by `logs/`. No external service was contacted.

Also validate the required token/athlete fields before storing a connection, reject reconnects to a different athlete, and reject malformed or future-dated state timestamps.

## Validation

- `python3 -m unittest discover -s tests -v`: six passing regression tests using mocked provider responses. Covers authenticated init through unauthenticated callback, unique scope areas, exact exchange fields, required app auth, invalid state, athlete mismatch, continued wellness access after more than an hour, Bearer authentication, and revocation versus other errors.
- `node --check static/app.js`: passes.

Live consent and revocation were not exercised: this task was completed locally without deployment or external requests. Storage remains the existing in-memory demo store; restarting the process loses connections. Already-cleared tokens cannot be recovered, so affected athletes must connect once after the fix.
