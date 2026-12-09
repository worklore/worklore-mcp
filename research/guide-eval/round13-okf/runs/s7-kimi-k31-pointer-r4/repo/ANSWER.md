# Causes

1. **The Connect button lost the athlete's authentication.** It was a normal link to `GET /api/intervals/auth/init`. A document navigation does not include the `Authorization: Bearer ...` header that the SPA adds to `fetch` calls, so every button click reached the endpoint unauthenticated and received the logged 401. The button now makes an authenticated POST, receives `authorize_url` as JSON, and redirects the browser to that URL.

2. **The authorization request contained duplicate scope areas.** It requested both `ACTIVITY:READ` and `ACTIVITY:WRITE`, and both `CALENDAR:READ` and `CALENDAR:WRITE`. Intervals.icu treats `:WRITE` as including `:READ` and rejects duplicate areas, which caused the 400 before the consent screen. The request now uses `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`.

3. **The authorization-code exchange sent fields Intervals.icu does not accept.** The app included `grant_type` and `redirect_uri`; this provider's token endpoint expects only `client_id`, `client_secret`, and `code`. The exchange now sends exactly those three fields.

4. **The app invented a one-hour expiry for a non-expiring token.** Intervals.icu omits `refresh_token` and `expires_in` because its access token remains valid until the athlete revokes it. The app incorrectly substituted a 3600-second lifetime and then marked the connection expired when no refresh token existed. The expiry/refresher has been removed. A real provider 401 now clears the token and changes the status to `disconnected, reconnect`, while later API calls require reconnection instead of failing unexpectedly.
