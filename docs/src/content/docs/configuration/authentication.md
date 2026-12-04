---
title: Authentication
description: How eero-api logs in with a one-time code, reuses and refreshes the session, logs out, and seeds a session token for headless and CI use. Covers every authentication method on EeroClient and its failure modes.
---

Eero has no password step in this SDK. You log in with a **one-time code**: `login()` asks Eero to send a code to an email address or phone number, and `verify()` exchanges that code for a **session token**. The SDK saves the token and attaches it to every later request.

All the methods on this page exist on `EeroClient`. The [`auth` method group](/reference/client/auth/) has their full signatures.

## The login flow

```python title="login.py"
import asyncio

from eero import EeroAuthenticationException, EeroClient, EeroValidationException


async def main() -> None:
    async with EeroClient() as client:
        if client.is_authenticated:
            print("A saved session was loaded.")
            return

        try:
            await client.login("you@example.com")
        except EeroAuthenticationException as err:
            print(f"Eero rejected the login request: {err.error_code}")
            return

        code = input("Verification code: ").strip()
        try:
            await client.verify(code)
        except (EeroAuthenticationException, EeroValidationException) as err:
            print(f"Verification failed: {err.error_code}")
            return

        print("Logged in. Saved:", client.credentials_persisted)


asyncio.run(main())
```

### `login(user_identifier)`

[`login()`](/reference/client/auth/#login) takes one string: an email address such as `"you@example.com"` or a phone number such as `"+15555550100"`.

- It returns `True` when Eero started a login, and `False` when the response carried no pending token.
- Every API error, including an identifier the server rejects, raises `EeroAuthenticationException`. The API's error string is on `err.error_code`. The exceptions are a rate limit, which raises `EeroRateLimitException`, and network failures or timeouts, which raise `EeroNetworkException` or `EeroTimeoutException`.
- The pending token is held in memory only and is **never saved**. A stored session stays untouched until `verify()` succeeds, so an abandoned login does not log you out. If the login request fails, the previous in-memory session is restored.

### `verify(verification_code)`

[`verify()`](/reference/client/auth/#verify) sends the code. On success it returns `True`, saves the session to the configured storage and clears the client's cache.

- A wrong or expired code raises `EeroAuthenticationException`, with `envelope` and `error_code` set from the API's response.
- Calling `verify()` with no login pending raises `EeroAuthenticationException("No session token available. Login first.")`.

### `resend_verification_code()`

If the code does not arrive, call [`resend_verification_code()`](/reference/client/auth/#resend_verification_code) while the login is still pending. It returns `True` when the code was resent and `False` when the API refused. With no login pending it raises `EeroAuthenticationException`.

```python
await client.login("you@example.com")
if input("Did the code arrive? [y/N] ").lower() != "y":
    await client.resend_verification_code()
await client.verify(input("Verification code: ").strip())
```

## Checking the session

[`is_authenticated`](/reference/eero-client/#properties) is a **property**. Do not `await` it.

It means only that a session token is present. The SDK keeps no expiry date and makes no request to check the token. The server is the only judge of whether a session is still valid, and you find out on the next call.

Stored credentials are loaded when you enter `async with`. Before that, `is_authenticated` is `False` even when a session is saved.

`credentials_persisted` is the other property to know. It is `False` only when the last save was read back and no storage backend had kept it, for example a keyring-only setup on a machine without a keyring. `login()` and `verify()` return the API outcome only, so check this property when losing the session at exit would matter. See [Session persistence](/configuration/session-persistence/).

## Session lifetime and refresh

Sessions are long-lived and the server controls them:

- **Refresh is automatic.** When the server answers a request with a 401 asking for a refresh (`error.session.refresh`), the SDK refreshes the session once and replays the original request. You never see the 401. Concurrent requests that hit this at the same time share one refresh.
- **Expiry surfaces as an exception.** When the server reports the session as expired, invalid or revoked, the call raises `EeroAuthenticationException`, and `err.error_code` says which. A plain 401 on an ordinary call does **not** delete the stored token. A refresh that the server rejects as terminal does delete it.

To recover, clear the token and log in again:

```python title="relogin.py"
import asyncio

from eero import EeroAuthenticationException, EeroClient


async def main() -> None:
    async with EeroClient() as client:
        try:
            await client.get_account()
        except EeroAuthenticationException as err:
            print(f"Session rejected ({err.error_code}); logging in again.")
            await client.clear_session_token()
            await client.login("you@example.com")
            await client.verify(input("Verification code: ").strip())


asyncio.run(main())
```

## Ending a session

| Method | Calls the API | What it removes |
|---|---|---|
| [`logout()`](/reference/client/auth/#logout) | Yes | Ends the session on the server, then deletes the stored token from every backend and clears the cache |
| [`clear_session_token()`](/reference/client/auth/#clear_session_token) | No | Deletes the token from memory and from every storage backend, and clears the cache |
| [`clear_auth_data()`](/reference/client/auth/#clear_auth_data) | No | Same as `clear_session_token()`, and also resets the preferred network, including one you set explicitly |

`logout()` returns `False`, and logs a warning, when there is no session to end. Otherwise it deletes the local token even if the server call fails with a 401, another API error, a network error or a timeout, and returns `True`. A rate limit (`EeroRateLimitException`) or validation error (`EeroValidationException`) from the logout call propagates, and the local token is kept.

## Non-interactive use and CI

Where nobody can type a code, give the client a session token you obtained earlier with [`set_session_token()`](/reference/client/auth/#set_session_token). It skips the one-time-code flow and saves the token to the configured storage immediately.

```python title="ci_job.py"
import asyncio
import os

from eero import EeroAuthenticationException, EeroClient


async def main() -> None:
    token = os.environ["EERO_SESSION_TOKEN"].strip()  # your own variable name

    # Memory-only storage: the token is re-seeded on every run.
    async with EeroClient(use_keyring=False) as client:
        await client.set_session_token(token)
        try:
            account = await client.get_account()
        except EeroAuthenticationException:
            raise SystemExit("The session token is no longer valid.")
        print(account["meta"])


asyncio.run(main())
```

- The SDK reads no environment variables itself. The variable name above is your choice.
- The token must be a non-empty string of printable ASCII. An empty string, a non-string, or other characters raise `EeroValidationException`. In 8.5.3 the check misses a single trailing newline, such as one read from a secrets file, so always strip the value first.
- `set_session_token()` clears the client's cache.

:::caution[Treat the session token like a password]
Anyone holding the token can manage your network until the server ends the session. Keep it in a secret store, never in source control or logs. The SDK's own log lines redact it, but your code must not print it.
:::

## How the token is sent

You do not need to configure this, but it explains some behaviour:

- The token travels in the `X-User-Token` header, and also as a legacy `s=<token>` cookie. In 8.5.3, `send_legacy_cookie=False` turns the cookie off only for the authentication requests (login, verification, logout and refresh). Data reads and writes always send it.
- It is attached only to requests to the Eero API host over HTTPS. A request to any other host is sent without it.
- Redirects are never followed, so the token cannot leak through one. A 3xx response raises `EeroAPIException`.
- The token is never stored in the `aiohttp` cookie jar, including one you pass in through `session=`.

See [Client options](/configuration/client-options/) for `send_legacy_cookie`.

## Accounts that sign in with Amazon

If your Eero account signs in with Amazon, this email or phone login may not work for it.

The workaround:

1. Have someone in your household create a standard Eero account with an email address or phone number.
2. In the Eero app, invite that account as an admin of your network.
3. Log in to the SDK with the new account.

The invited admin account has full access to manage the network. Networks you administer through an invitation appear in `get_networks()` alongside any networks you own. See [Networks](/guides/networks/).

## Failure reference

| Situation | What you get |
|---|---|
| `login()` rejected by the server | `EeroAuthenticationException`, with `error_code` |
| `verify()` with a wrong or expired code | `EeroAuthenticationException`, with `envelope` and `error_code` |
| `verify()` or `resend_verification_code()` with no login pending | `EeroAuthenticationException("No session token available. Login first.")` |
| `resend_verification_code()` refused by the API | Returns `False` |
| `set_session_token()` with an empty or non-ASCII token | `EeroValidationException` |
| Any call after the server ended the session | `EeroAuthenticationException` |
| Too many attempts | `EeroRateLimitException`, with `retry_after` when the server sent one |
| Network failure or timeout | `EeroNetworkException` or `EeroTimeoutException` |

The full hierarchy is on the [Exceptions](/reference/exceptions/) page.
