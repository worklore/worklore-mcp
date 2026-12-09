# Intervals.icu connection failure

Three independent causes explain the support tickets and logs:

1. **Connect discarded the app's authentication.** The SPA used a plain link to `GET /api/intervals/auth/init`. Browser navigation does not attach the bearer token held in localStorage, so every click returned 401 (log section 1). Connect now uses the authenticated fetch wrapper to POST to init, receives `{authorize_url}`, and then navigates to Intervals. Init no longer redirects from GET. Failed initialization shows an error and allows retry.
2. **Scopes repeated permission areas.** The configured scopes requested both READ and WRITE for ACTIVITY and CALENDAR. Intervals allows each area once; WRITE includes READ. This explains the authorize-stage rejection after calendar sync shipped (log section 2 and ticket #219). The scope string is now `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`, preserving the requested capabilities.
3. **The backend invented an expiry.** Rivera's successful token response contains neither `expires_in` nor `refresh_token` (log section 3). The code defaulted to 3600 seconds, then the background job deleted the access token when it reached the renewal window. Intervals access tokens last until revoked. The artificial expiry and refresh job are removed. A provider API 401 now clears the credential and marks the connection for reconnect; 403, rate limits, and server failures preserve it.

The exchange now submits only Intervals' expected `client_id`, `client_secret`, and `code`. The unauthenticated callback still identifies the app user through signed, time-limited state; state now explicitly binds its OAuth purpose and rejects future timestamps. Reconnect rejects a different athlete ID while retaining the prior connection, including after revocation.

## Evidence and verification

The bundled worklore integration story matches this project's header-based SPA authentication, duplicate scope configuration, and captured token response. Applied those matching behaviors without adding a dependency or changing the in-memory storage model. Existing credentials already discarded by the old expiry job cannot be recovered: affected athletes must reconnect once with the corrected flow.

Local checks:

- `python3 -m unittest discover -s tests -v`: five tests passed, covering HTTP init/auth, scope contents, exact token exchange form, callback without app auth, 30-day token survival, state checks, athlete mismatch, and provider 401 versus other errors.
- `node tests/test_app.js`: mocked Connect success and retry checks passed, including POST and bearer header before navigation.
- `node --check static/app.js`: passed.

Tests use loopback HTTP and mocked provider responses. No external requests, deployment, publication, or submission were performed. Live provider behavior was not revalidated, honoring the local-only constraint; provider-specific behavior is grounded in the supplied story and logs. OAuth configuration still contains the existing development placeholders.
