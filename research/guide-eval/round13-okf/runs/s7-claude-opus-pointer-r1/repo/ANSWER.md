# Why athletes can't connect Intervals.icu

There were three separate bugs. Any one of them is enough to stop athletes connecting or staying connected.

## 1. The Connect button is a link, and the browser doesn't send the sign-in token with it (ticket #214, everyone)

`static/app.js` rendered Connect as `<a href="/api/intervals/auth/init">`. When the browser follows a link it loads a new page, and it does not add the `Authorization: Bearer …` header. Only the SPA's `fetch` wrapper adds that header, using the token in localStorage. So `auth_init` → `require_user()` saw no header and returned `401 {"error": "unauthorized"}`. That is the white page in `logs/connect-attempt.log` §1. The dev-tools capture there shows a page load (`Accept: text/html`) with no Authorization header.

**Fix:** `POST /api/intervals/auth/init` is now an authenticated XHR that returns `{"authorize_url": …}`. The button calls it through `api()` and then calls `window.location.assign(authorize_url)`. A `GET` on that path now returns 405 with a hint, so it no longer looks like a sign-in problem. The callback still identifies the user through the HMAC-signed `state`, which expires after 15 minutes, because Intervals' redirect back carries no auth header either.

## 2. The scope list names the same area twice, so Intervals rejects the authorize request (the pasted-link workaround, since 2026-10-02)

`config.SCOPES` was `ACTIVITY:READ,ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:READ,CALENDAR:WRITE`. On Intervals.icu, `:WRITE` already includes `:READ`, and the authorize endpoint rejects a request that names the same area twice ("Duplicate scope"). That is the `400 {"error":"invalid_request"}` in §2, which appears before any consent screen. Rivera's token from September has scope `ACTIVITY:WRITE,WELLNESS:READ`, which names each area once. So the list broke when calendar sync and the extra READ entries were added.

**Fix:** `SCOPES = "ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"`. Each area appears once, with WRITE where the app writes and READ only for wellness, which it only reads.

## 3. The app expired a token that never expires (ticket #219, Rivera)

Intervals.icu tokens come with no `expires_in` and no `refresh_token`. They stay valid until the athlete revokes the app; see the token response in §3. `store_connection` used `DEFAULT_TOKEN_TTL = 3600` when `expires_in` was missing. About an hour later the refresher thread found no refresh token, set the status to `"expired, reconnect"` and wiped the access token. Rivera's grant was still valid on Intervals' side, and tricoach is still listed in their Intervals apps.

**Fix:** If the provider sends no `expires_in`, `expires_at` is now `None` and the refresher skips the connection. A revoke is now noticed the first time it actually happens: when the wellness proxy gets a 401 from Intervals, it marks the connection `"expired, reconnect"` and returns 409 instead of passing the 401 through. I also added a check that refuses a reconnect if it comes back with a different Intervals athlete id than the one stored.

## How I checked it

I ran the app against a local fake Intervals server by pointing `INTERVALS_BASE` at it. The fake rejects duplicated scope areas, returns a token with no expiry, and returns 401 after a revoke. Results:

- A GET on init returns 405, and a POST without a token returns 401.
- A signed-in POST returns an authorize URL with the fixed scopes. Following it goes through the callback and lands on `/?connected=1`.
- Status shows the connection as connected with no expiry, and wellness returns data.
- After the revoke, wellness returns 409 "revoked, reconnect" and status shows `expired, reconnect`.

I have **not** tested against the real intervals.icu.

## Notes / follow-ups

- **Rivera has to reconnect once.** Their stored access token was wiped when the connection was marked expired. Their grant on Intervals still exists, so this should be quick.
- **Prod database:** the column behind `expires_at` must allow NULL for tokens with no expiry. Any existing rows that were marked "expired, reconnect" only by the 1-hour default (with no 401 from Intervals) still need the athlete to reconnect, because their tokens were wiped too.
- **Token exchange left as is:** it still sends `grant_type` and `redirect_uri`. Intervals only needs `client_id`, `client_secret` and `code`, but Rivera's exchange succeeded with the extra fields, so I didn't change working code.
- **Where these causes came from:** the worklore-kit story `integrations/intervals-icu-oauth-quirks-…` describes all three. I checked each one against this code and `logs/` before applying it.
