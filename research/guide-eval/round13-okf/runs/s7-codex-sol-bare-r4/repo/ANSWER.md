# Intervals.icu connection failures

The integration had three independent failures:

1. **Connect lost the app authentication.** The SPA stores its sign-in token in localStorage and adds `Authorization: Bearer` only through its fetch wrapper. The Connect anchor performed a document navigation, which cannot attach that header. The October 14 log shows the resulting 401. Connect now calls an authenticated `POST /api/intervals/auth/init`, receives `{authorize_url}`, and navigates to that URL. Failures display an error and re-enable the button. The callback still identifies the user through validated, signed, time-limited state; it does not require an app authorization header.

2. **The authorize scopes duplicated areas.** Intervals.icu treats WRITE as including READ and rejects requesting the same area twice. Both ACTIVITY and CALENDAR had READ plus WRITE; calendar access added another duplicate when calendar sync shipped. The October 17 generic `invalid_request` alone does not identify the cause, but the bundled integration reference explains the provider's duplicate-area rule. The scopes are now `ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE`, preserving wellness reads and workout/calendar writes.

3. **The app expired a perpetual credential.** Rivera's captured token response contains neither `expires_in` nor `refresh_token`. Those omissions are expected for Intervals.icu: its token stays valid until revoked. The backend invented a 3,600-second lifetime and its refresh loop discarded the token within the five-minute pre-expiry window (about 56 minutes in the log). The fallback lifetime, refresh fields, and refresh worker are removed. A provider API 401 now clears the access token and marks the connection `revoked, reconnect`; other errors preserve the connection. An old request cannot clear a replacement token.

The token exchange also now follows the locally documented provider contract: form POST to `/api/oauth/token` with only `client_id`, `client_secret`, and `code`, without `grant_type` or `redirect_uri`. The bundled athlete identity is retained and API calls continue using Bearer authentication. This contract mismatch was corrected, though the logs do not prove it caused the observed failures.

Evidence: `logs/connect-attempt.log`, `logs/support-tickets.md`, and `worklore-kit/integrations/intervals-icu-oauth-quirks-no-refresh-token-duplicate-scope.md`. No external documentation or services were accessed.

Validation:

- `python3 -m unittest -v test_server.py`: five offline regression tests cover authenticated init, distinct users, scopes, signed state, callback without app headers, exact exchange form, no elapsed-time expiry, wellness access, revocation, other provider errors, and disconnect.
- `node test_app.js`: the actual frontend Connect handler sends the authenticated POST, navigates on success, and displays a retryable failure.
- `git diff --check`: clean.

Provider requests were mocked; live consent and provider behavior were not exercised. No deployment, publication, or external submission was performed. Previously discarded tokens cannot be recovered by this change; affected athletes must reconnect once through the repaired flow.
