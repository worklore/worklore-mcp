# Causes

1. **The Connect button lost the athlete's sign-in token.** The SPA keeps its token in `localStorage` and adds it only in the `fetch` wrapper. Connect was a normal link to a GET endpoint, and browser document navigation does not add that `Authorization` header. The endpoint therefore returned the logged 401 for everyone. Connect now uses an authenticated POST, receives `{authorize_url}` as JSON, and navigates to that URL with `window.location.assign`.

2. **The authorization request contained duplicate scope areas.** `ACTIVITY:WRITE` already includes activity read access, and `CALENDAR:WRITE` already includes calendar read access. Intervals.icu rejects requests that name both `:READ` and `:WRITE` for one area, which is why adding calendar access broke even the manually pasted authorize link. The request now uses `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`.

3. **The authorization-code exchange sent unsupported form fields.** Intervals.icu expects only `client_id`, `client_secret`, and `code`; the app also sent `grant_type` and `redirect_uri`. The exchange now sends exactly the three supported fields.

4. **The app invented a one-hour expiry for a token that does not expire.** Intervals.icu omits both `expires_in` and `refresh_token` because its access token remains valid until the athlete revokes it. The app nevertheless defaulted to 3,600 seconds and then marked Rivera's connection as expired because there was no refresh token. The synthetic expiry and refresh worker are removed. If Intervals.icu later returns 401, the app now clears the access token and reports `revoked, reconnect`; the athlete can then connect again normally.
