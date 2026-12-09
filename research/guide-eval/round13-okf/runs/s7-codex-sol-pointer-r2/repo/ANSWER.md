# Intervals.icu integration fix

## Causes

1. **Connect used a document navigation.** `static/app.js` rendered an anchor to the GET init endpoint. The browser does not attach the SPA's localStorage bearer token to that navigation. The October 14 log records precisely this missing-header 401. Connect now uses the authenticated fetch wrapper to POST init, receives JSON containing `authorize_url`, and navigates to that URL. GET init returns 405.

2. **The authorization request repeated scope areas.** `config.py` requested both READ and WRITE for ACTIVITY and CALENDAR. Intervals requires one permission per area; WRITE already includes READ. This explains the authorization rejection after calendar sync added the duplicate calendar permissions. The provider's generic `invalid_request` log alone did not identify the offending parameter. The corrected scopes are `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`, preserving existing write capabilities.

3. **The app invented a one-hour token lifetime.** Rivera's successful response had neither `expires_in` nor `refresh_token`. `DEFAULT_TOKEN_TTL` nevertheless assigned 3600 seconds, and the background refresher cleared the credential within five minutes of that artificial deadline (18:37 versus the 17:41 connection). Intervals access tokens persist until revoked; there is no refresh-token flow. Removed the fabricated expiry and refresher. A provider API 401 now clears the token and records `revoked, reconnect`; other failures preserve the connection.

## Related corrections

- Code exchange sends only `client_id`, `client_secret`, and `code`.
- Callback remains accessible without an app auth header and validates signed state with a dedicated purpose, known user, and a 15-minute lifetime before exchanging the code. Malformed and future state is rejected.
- Reconnection cannot silently replace an existing athlete with a different athlete. Explicit disconnect still permits linking another account.
- The existing in-memory development store remains in memory. No production persistence or encryption system was introduced.

The matching worklore integration story applies because this SPA authenticates fetch requests with an Authorization header and uses Intervals OAuth. Its relevant provider assumptions were checked against [Intervals.icu's OAuth guidance](https://forum.intervals.icu/t/intervals-icu-oauth-support/2759), which specifies WRITE-implies-READ scopes, the three-field token exchange, and access tokens without refresh tokens.

## Validation

`python3 -m unittest discover -s tests -v` passes six regression tests using a loopback HTTP server and mocked provider calls. Coverage includes authenticated POST init, unique scopes, callback without app auth, invalid/expired/future state, exchange fields, connection survival beyond an hour, athlete mismatch, and provider 401 versus other errors. The frontend Connect handler was also exercised locally with mocked fetch and DOM objects.

No real athlete authorization, provider mutation, deployment, publication, submission, or external reporting was performed. Live consent and revoked-token behavior were simulated locally; a real provider flow was not run with the placeholder credentials.
