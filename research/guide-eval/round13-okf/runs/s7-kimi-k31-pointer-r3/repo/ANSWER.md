# Intervals.icu integration: causes and fixes

## Causes

1. **The Connect button lost the athlete's authentication.** It was a normal link to `GET /api/intervals/auth/init`. A full-page navigation does not include the SPA's `Authorization: Bearer` header, which its fetch wrapper normally adds, so every button click received 401 Unauthorized. This matches `logs/connect-attempt.log`, where the failing GET explicitly has no Authorization header.

2. **The authorize URL requested duplicate scope areas.** `ACTIVITY:READ,ACTIVITY:WRITE` and `CALENDAR:READ,CALENDAR:WRITE` each name the same area twice. Intervals.icu treats `:WRITE` as including `:READ` and rejects duplicate areas at authorization. The duplicates involving calendar scopes explain why manually built links stopped working after calendar sync shipped.

3. **The app invented a one-hour token lifetime.** Intervals.icu returns a long-lived access token with neither `refresh_token` nor `expires_in`; it remains valid until the athlete revokes access. The app instead defaulted to 3600 seconds, then its background refresher cleared the token and marked the connection expired. That directly caused T. Rivera's reconnect prompt after one hour.

## Related OAuth protocol defect

The token exchange sent `grant_type` and `redirect_uri` in addition to the credentials and code. Intervals.icu's token endpoint expects only `client_id`, `client_secret`, and `code`; the exchange now sends exactly those fields.

## Fixes

- The Connect control is now a button whose click handler makes an authenticated `POST /api/intervals/auth/init`. The endpoint returns `{authorize_url}`, and the SPA navigates to that URL with `window.location.assign`.
- Scopes are now `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`, with each area listed once.
- Connections no longer have a synthetic expiry or refresh job. Their access tokens remain stored while connected.
- A 401 from Intervals.icu now clears the stored token and changes the status to `revoked, reconnect`, handling actual revocation lazily.

## Verification

Local-only checks used the real app HTTP handlers with a loopback mock of Intervals.icu. They covered authenticated and unauthenticated init requests, unique scopes, callback exchange with a token response containing no expiry or refresh token, wellness access, and reconnect handling after a provider 401. A separate frontend check simulated the Connect click and confirmed the authenticated POST followed by navigation to the returned URL. No external service was contacted.
