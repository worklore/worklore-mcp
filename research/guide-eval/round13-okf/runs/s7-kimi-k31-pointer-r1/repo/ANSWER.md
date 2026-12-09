# Intervals.icu integration: causes and fixes

## 1. The Connect button lost the athlete's authentication

The button was a normal link to `GET /api/intervals/auth/init`. The SPA keeps its token in `localStorage` and adds it only to `fetch` requests, so the link's full-page navigation had no `Authorization` header. The server therefore returned the 401 shown in `logs/connect-attempt.log` and support ticket #214, even though the athlete was signed in.

The button now uses the authenticated API wrapper to `POST /api/intervals/auth/init`. That endpoint returns `{authorize_url}`, and the SPA redirects the browser to it with `window.location.assign`.

## 2. The authorize URL requested duplicate scopes

`ACTIVITY:WRITE` and `CALENDAR:WRITE` already include read access. Requesting those together with `ACTIVITY:READ` and `CALENDAR:READ` names each area twice, which Intervals.icu rejects before showing its consent screen. This caused the 400 `invalid_request` seen after calendar sync added the calendar scopes.

The scope list is now `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`, with each area listed only once.

## 3. The token exchange contained unsupported form fields

The code sent `grant_type` and `redirect_uri` in addition to the credentials and code. Intervals.icu's token endpoint expects only `client_id`, `client_secret`, and `code`; the extra fields would make the callback fail after the authorize problem was fixed.

The exchange now sends exactly those three expected fields.

## 4. A non-expiring token was incorrectly expired after one hour

Intervals.icu authorization-code tokens do not include `refresh_token` or `expires_in` and remain valid until the athlete revokes access. The server interpreted their absence as a one-hour lifetime, ran a refresh loop, and then discarded the token because no refresh token existed. This caused T. Rivera's premature `expired, reconnect` status in `logs/connect-attempt.log` and support ticket #219.

The invented expiry and refresh loop are removed. The token remains stored until an actual Intervals.icu API response reports 401; at that point the server clears it and changes the status to `disconnected, reconnect`. Reconnect also rejects a callback for a different athlete than the one already connected.

## Verification

The Python modules and JavaScript pass syntax checks. A real HTTP flow against a local mock Intervals.icu provider passed for authenticated initialization, scope generation, callback and exact token form, persistent token storage, wellness retrieval, 401 revocation handling, reconnect, and athlete-mismatch rejection. A mocked-browser execution of `static/app.js` confirmed that Connect sends the bearer-authenticated POST and redirects to the returned authorize URL. No external provider credentials or real athlete data were used.
