# Intervals.icu integration fix

## Causes

1. **The Connect link loses authentication.** `static/app.js` used a normal link to the protected GET init endpoint. Document navigation does not include the bearer token supplied by the SPA's fetch wrapper. The October 14 log confirms a 401 with no Authorization header, even though `/api/me` succeeded. Connect now calls authenticated POST `/api/intervals/auth/init`, receives `{authorize_url}`, and navigates to that URL. GET init returns 405.

2. **The authorization scopes repeat permission areas.** The configuration requested both READ and WRITE for ACTIVITY and CALENDAR. Intervals WRITE implies READ, and each area must appear once. The integration story explains this provider constraint; the captured provider response only says `invalid_request`, so the logs alone do not establish its precise meaning. The corrected scope is `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`, preserving wellness reads and workout/calendar writes.

3. **The application invents a one-hour token lifetime.** Rivera's captured response has neither `expires_in` nor `refresh_token`. The old code defaulted to 3600 seconds and the refresh worker cleared the token within the final five minutes of that period. This matches the 17:41 connection and 18:37 forced reconnect. Intervals tokens remain valid until revoked; the artificial expiry and refresh worker are removed. A provider API 401 now clears the credential and marks the connection as needing reconnection. Other provider errors preserve it.

## Related corrections

The code exchange sends only `client_id`, `client_secret`, and `code`, following the local integration story's provider contract. The existing signed state now includes an integration purpose and rejects malformed, future-dated, expired, or tampered values before exchange. The callback continues to work without the app Authorization header. Reconnection rejects a different athlete ID without overwriting the stored connection; an explicit disconnect permits a new account.

## Validation and limits

`python3 -m unittest -v test_intervals.py` passes six local tests covering initiation/authentication, unique scopes, exchange fields, callback without app auth, state validation, continued connection after two hours, account mismatch, and revocation versus other provider errors. Provider calls are mocked; HTTP tests run on loopback only.

The matching `worklore-kit/integrations/intervals-icu-oauth-quirks-no-refresh-token-duplicate-scope.md` applies because this app uses SPA bearer authentication, authorization-code OAuth, and the captured token response omits expiry/refresh fields. Its live verification steps were not run: no external service was contacted and no deployment or publication was performed. Provider behavior has not been independently rechecked against a live service. The app remains the documented in-memory development implementation; persistent encrypted credential storage is outside this patch.
