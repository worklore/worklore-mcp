# Intervals.icu integration: causes and fixes

## 1. Connect used a browser navigation without the athlete's credentials

The Connect control was an `<a href="/api/intervals/auth/init">`. That document navigation did not include the `Authorization: Bearer ...` header that the SPA adds to `fetch` requests, so `require_user()` rejected every click with 401. This matches `logs/connect-attempt.log` lines 5-13 and support ticket #214.

The control is now a button that makes an authenticated `POST /api/intervals/auth/init`. The endpoint returns `{authorize_url}`, and the SPA opens that URL with `window.location.assign()`.

## 2. The authorize URL contained duplicate scope areas

`ACTIVITY:READ,ACTIVITY:WRITE` and `CALENDAR:READ,CALENDAR:WRITE` each name the same area twice. For Intervals.icu, `:WRITE` implies `:READ`; duplicate areas are invalid. The calendar scopes added on 2026-10-02 introduced the second duplicate, after which even a manually opened authorize URL failed before consent with 400 `invalid_request` (`logs/connect-attempt.log` lines 15-30 and ticket #219).

The scope list is now `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`, preserving read/write access while naming each area once.

## 3. The app invented a one-hour expiry for a perpetual token

Intervals.icu returns an access token without `refresh_token` or `expires_in`; the token remains valid until the athlete revokes it. The app instead substituted a 3600-second lifetime, then marked the connection `expired, reconnect` because there was no refresh token. That is the hour-later failure recorded in `logs/connect-attempt.log` lines 35-40, not an actual provider-side expiration.

The expiry scheduler and refresh-token handling are removed. Connections remain connected until a provider API call returns 401, at which point the stored access token is cleared and the status becomes `disconnected, reconnect`.

## 4. The token exchange sent fields Intervals does not accept

The code sent `grant_type` and `redirect_uri` in addition to the credentials and code. Intervals.icu's token endpoint expects only `client_id`, `client_secret`, and `code`. This was a further failure waiting behind the authorize-step errors. `exchange_code()` now sends exactly those three fields.

## Verification

A local fake Intervals server was used; no external service was contacted. The verified flow covered authenticated POST initialization, the browser authorize redirect, callback and code exchange, the exact token form fields, nonduplicated scopes, perpetual-token storage, connected status, wellness retrieval, 401 revocation handling, and successful reconnection. Python and JavaScript syntax checks also passed.
