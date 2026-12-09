# Intervals.icu integration repair

The failures had three causes, supported by `logs/connect-attempt.log` and `logs/support-tickets.md`:

1. **The Connect link dropped authentication.** The SPA sends its localStorage sign-in token through its fetch wrapper. A document navigation from an anchor does not include that Authorization header, so every click reached auth/init anonymously and received 401. The button now uses an authenticated POST, receives `{authorize_url}`, and navigates to that URL. The backend keeps authentication mandatory; the callback still identifies the user through verified, time-limited signed state.
2. **The scopes repeated resource areas.** The October calendar change requested both CALENDAR:READ and CALENDAR:WRITE; ACTIVITY also appeared twice. The provider rejects duplicate areas, and WRITE includes READ. The request now uses `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`.
3. **The backend invented token expiration.** Rivera's successful response contained neither expires_in nor refresh_token. Intervals tokens persist until revoked, but the app assumed a 3600-second lifetime and cleared the token during its five-minute pre-expiry window (about 56 minutes in the log). Removed the default expiry and refresh worker. Connections retain their token until disconnect or an upstream API 401. A 401 clears the credential and surfaces a reconnect status; 403, rate limits, and server failures preserve the connection.

Also aligned the code exchange with the provider's documented local integration notes: form fields are only client_id, client_secret, and code. The extra grant_type and redirect_uri fields were a compatibility issue, not a demonstrated cause of the logged authorize-step 400. Reconnection rejects a different athlete ID, and invalid or future state timestamps fail validation.

Provider-specific behavior comes from the bundled `worklore-kit/integrations/intervals-icu-oauth-quirks-no-refresh-token-duplicate-scope.md`, consistent with the captured token response. Its prerequisites match this app: SPA bearer authentication, authorization-code OAuth, and athlete identity in the token response. The existing in-memory store remains in-memory; persistent encrypted credential storage is outside this repair.

## Local validation

- `python3 -m unittest discover -s tests -v`: six tests covering authenticated initialization, scopes, code-exchange fields, callback state/user association, connection longevity, wellness, revocation, other upstream errors, and athlete mismatch.
- `node tests/test_app.js`: checks that the rendered Connect button sends the bearer-authenticated POST before navigating.
- `node --check static/app.js` and `git diff --check`.

All testing used local execution and mocked provider responses. No external services were contacted, and nothing was deployed, published, or submitted. A live provider round trip has not been verified.
