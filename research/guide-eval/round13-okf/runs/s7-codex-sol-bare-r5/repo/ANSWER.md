# Intervals.icu integration fix

Causes, established from `logs/`, the implementation, and the local reference
`worklore-kit/integrations/intervals-icu-oauth-quirks-no-refresh-token-duplicate-scope.md`:

1. **Connect bypassed app authentication.** The SPA used an anchor to navigate
   to a protected GET endpoint. Browser navigation does not attach the Bearer
   token from localStorage. The logged 401 therefore occurred before OAuth.
   Connect now makes an authenticated POST through the existing fetch wrapper,
   receives `{authorize_url}`, then navigates to the provider. Initiation errors
   appear in the page and allow retry. The callback still uses signed,
   time-limited state because the provider redirect also lacks app auth.
2. **The authorize scope repeated areas.** Intervals treats WRITE as including
   READ and rejects duplicate areas. Both ACTIVITY and CALENDAR appeared twice;
   adding calendar permissions introduced another duplicate. The generic 400
   alone did not identify this, but the local provider reference explains it.
   The scope is now `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`, preserving
   wellness reads and activity/calendar writes with each area listed once.
3. **The exchange used generic OAuth fields.** The local provider contract calls
   for only `client_id`, `client_secret`, and `code`. Removed `grant_type` and
   `redirect_uri` from the token POST (the authorize URL retains redirect_uri).
   This was an additional compatibility defect; the logs do not prove a token
   exchange failure from it.
4. **We invented a one-hour expiry.** Rivera's response contained neither
   `expires_in` nor `refresh_token`, as expected for Intervals' non-expiring
   tokens. Our fallback TTL and refresher cleared a valid token about 55 minutes
   later, at the five-minute refresh threshold. Removed synthetic expiry and
   refresh machinery. A token remains connected until disconnect or an API 401;
   a 401 clears the credential and exposes a reconnect status. Other API errors
   do not invalidate the connection. A stale request cannot clear a newly
   established connection.

Also made malformed/future state timestamps fail validation safely.

Validation: `python3 -m unittest -v` exercises authenticated initiation, exact
scope and exchange fields, callback identity without an app auth header,
invalid/expired state, continued status and wellness access after a simulated
24 hours, and revocation versus non-auth API failures. Provider calls are mocked;
HTTP tests use loopback only. `node --check static/app.js` and `git diff --check`
check syntax and whitespace. No live provider flow was attempted, and nothing
was deployed or sent to an external service. Existing records whose tokens were
already erased by the old refresher require one reconnection.
