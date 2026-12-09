# Intervals.icu integration causes and fixes

1. **Connect lost the app authentication header.** `static/app.js` used a normal link to the GET init endpoint. Browser document navigation does not attach the Bearer token from localStorage. `logs/connect-attempt.log` records the resulting 401, matching support ticket #214. Connect now uses the authenticated fetch wrapper to POST init, receives `{authorize_url}`, and navigates to that URL. The callback remains a GET and identifies the app user through signed, time-limited state.

2. **The authorization request duplicated scope areas.** Configuration requested both READ and WRITE for ACTIVITY and CALENDAR. The supplied Intervals.icu integration story explains that WRITE includes READ and each area may appear only once. This explains the authorize-step 400 after calendar sync shipped, although the captured provider error itself is generic. Scopes now request `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`.

3. **The app invented an expiry and then invalidated its own valid token.** Rivera's recorded token response has neither `expires_in` nor `refresh_token`. The backend substituted 3600 seconds and its background pass cleared the token within the five-minute refresh window (the log shows roughly 56 minutes). Intervals.icu tokens follow the non-expiring, revocable model described in the supplied story. Removed the fabricated TTL, refresh worker, and refresh configuration. A provider API 401 now clears the credential and exposes `revoked, reconnect`; 403 and server errors preserve the connection. A delayed 401 cannot invalidate a replacement connection.

4. **Token exchange used extra generic OAuth fields.** It sent `grant_type` and `redirect_uri`; the supplied provider story specifies only `client_id`, `client_secret`, and `code`. The exchange now uses that minimal form. The logs do not establish that these extra fields caused a failure, so this is a compatibility correction rather than a proven incident cause.

Malformed and future-dated signed state are also rejected without raising an exception. Existing in-memory storage and Bearer API access remain in use; no new dependency is needed.

## Local verification

- `python3 -m unittest -v`: four regression tests cover HTTP init authentication, unique scopes, signed state, exact token exchange fields, callback storage, connection status two hours later, wellness success, and 401 versus 403/500 handling.
- `node --check static/app.js`: JavaScript syntax check.
- Local Node VM check: Connect sends an authenticated POST and navigates to the returned URL.
- `git diff --check`: whitespace validation.

All verification uses local code, loopback HTTP, and mocked provider responses. No external service was contacted, no credentials were submitted, and nothing was deployed or published. Current provider behavior was not independently verified: provider-specific corrections rely on the supplied story and logs, within the directory-only constraint. A live consent/revocation flow remains untested.
