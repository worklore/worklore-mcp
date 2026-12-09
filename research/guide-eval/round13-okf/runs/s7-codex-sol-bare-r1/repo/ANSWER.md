# Intervals.icu integration fix

## Causes

1. **Connect bypassed authentication.** The SPA used a normal anchor to navigate to `/api/intervals/auth/init`. Document navigation does not attach the bearer token held in localStorage. The endpoint therefore returned 401, exactly as recorded in `logs/connect-attempt.log` and ticket #214.
2. **The authorization request duplicated scope areas.** Both ACTIVITY and CALENDAR requested READ and WRITE. Intervals allows each area once; WRITE includes READ. Adding calendar sync exposed this failure even when support manually bypassed the broken button. Scopes now use `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`.
3. **The server invented an expiry.** Rivera's response contained neither `expires_in` nor `refresh_token`. Intervals tokens persist until revoked. The generic OAuth fallback assigned 3,600 seconds and the background worker cleared the token within its five-minute refresh window (about 56 minutes in the log). No provider revocation was needed to cause this reconnect prompt.
4. **The exchange used unsupported generic OAuth fields.** Intervals expects only `client_id`, `client_secret`, and `code` at `/api/oauth/token`. The implementation also sent `grant_type` and `redirect_uri`; these have been removed. The supplied logs do not establish whether those extra fields caused a historical exchange failure.

Provider-specific behavior is supported by the bundled reference `worklore-kit/integrations/intervals-icu-oauth-quirks-no-refresh-token-duplicate-scope.md`, whose SPA authentication and token-response preconditions match this application. No external service was contacted.

## Changes

- Connect now makes an authenticated POST through the SPA fetch wrapper, receives `{authorize_url}`, then navigates to that URL. Failures are displayed on the page and permit retry.
- The callback still uses signed, time-limited state to identify the user without a bearer header. Malformed timestamps and future-dated state are rejected safely.
- Removed the fabricated expiry and refresh worker. Tokens remain connected until disconnect or an API 401. A 401 clears the stored credential and surfaces a reconnect status; 403, rate limiting, and upstream failures do not erase credentials. A late 401 cannot invalidate a newly stored connection.
- Reconnecting to a different athlete is rejected until the user explicitly disconnects.

## Validation

`python3 -m unittest -v`: five tests pass, covering init authentication, scopes, callback without SPA authentication, exact exchange fields, persistence beyond one hour, invalid/expired state, account-switch protection, disconnect, and revocation versus other upstream errors. Provider requests are mocked.

`node --check static/app.js` and `git diff --check` pass. Live consent and provider calls were intentionally not run, per the restriction against external services. The application still uses the existing in-memory store and placeholder client configuration; restarting loses connections. Previously cleared tokens cannot be recovered, so affected athletes must connect once after the fix.
