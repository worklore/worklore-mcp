# Intervals.icu integration: causes and fixes

## 1. The Connect button dropped the athlete's authentication

The button was a normal link to `GET /api/intervals/auth/init`. The SPA keeps its token in `localStorage` and adds it only to `fetch` requests, so the browser's full-page navigation sent no `Authorization` header. `require_user()` therefore returned the 401 seen by every athlete.

The button now calls an authenticated `POST /api/intervals/auth/init` through the existing fetch wrapper. The endpoint returns `{authorize_url}`, and the SPA redirects the browser to that URL.

## 2. The authorize request contained duplicate scopes

`ACTIVITY:READ,ACTIVITY:WRITE` and `CALENDAR:READ,CALENDAR:WRITE` each name the same scope area twice. Intervals.icu treats `:WRITE` as including `:READ` and rejects duplicate areas, which caused the authorize-step 400 before consent.

The scope is now `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`, preserving the required access while naming each area once.

## 3. A valid, non-expiring token was incorrectly expired after one hour

Intervals.icu returns neither `refresh_token` nor `expires_in`: its access token remains valid until the athlete revokes it. The server interpreted the missing fields as a one-hour token, then cleared it when no refresh token was available. This caused Rivera's "expired, reconnect" status even though Intervals.icu still listed the app as authorized.

The invented expiry and refresh worker are removed. The token remains stored as connected; if Intervals.icu later returns 401, the server clears it and reports `revoked, reconnect` so a genuine revocation is handled.

## 4. The code-exchange request did not match Intervals.icu's contract

The exchange also sent `grant_type` and `redirect_uri`. Intervals.icu's token endpoint accepts only `client_id`, `client_secret`, and `code`; these extra fields were another incompatibility after the authorize step.

The exchange now sends exactly those three supported fields.

## Verification

Python and JavaScript syntax checks passed. A local end-to-end test with a fake Intervals.icu provider verified authenticated initialization, unique scopes, callback and code exchange, connected status, wellness access, persistent token storage with no artificial expiry, provider-401 revocation handling, and successful reconnect. No external service was contacted.
