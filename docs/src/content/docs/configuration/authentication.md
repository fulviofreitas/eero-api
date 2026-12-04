---
title: Authentication
description: Log in to eero-api with a verification code, check and recover the session, log out, and seed a session token for headless and CI jobs, with the exact return values and exceptions of each EeroClient authentication method.
---

Log in to the Eero cloud with a verification code, keep the session working across runs, and run unattended jobs with a session token that you obtained earlier.

The SDK has no password step. Instead, it uses two calls:

1. [`login()`](/reference/client/auth/#login) asks Eero to send a _verification code_, a one-time password (OTP), to an email address or phone number.
2. [`verify()`](/reference/client/auth/#verify) exchanges the code for a _session token_. The SDK saves the token and attaches it to every later request.

All the methods on this page exist on `EeroClient`. For full signatures, see the [`auth` method group](/reference/client/auth/).

## Log in

Before you begin, make sure that the account owns or administers the network, and that you can receive the code at the email address or phone number.

```python title="login.py"
import asyncio

from eero import EeroAuthenticationException, EeroClient, EeroValidationException


async def main() -> None:
    async with EeroClient() as client:
        if client.is_authenticated:
            print("A saved session token was loaded.")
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

### How login() behaves

`login(user_identifier)` takes one string: an email address, such as `"you@example.com"`, or a phone number, such as `"+15555550100"`.

- **Returns:** `True` when Eero started a login, and `False` when the response contained no pending token.
- **Raises:** `EeroAuthenticationException` for every API error, including an identifier that the server rejects. The API's error string is in `err.error_code`. A rate limit raises `EeroRateLimitException` instead. A network failure or timeout raises `EeroNetworkException` or `EeroTimeoutException`.
- **Storage:** the pending token is held in memory and is never saved. A stored session token stays untouched until `verify()` succeeds, so an abandoned login doesn't log you out. If the login request fails, the SDK restores the previous in-memory session.

### How verify() behaves

`verify(verification_code)` sends the code.

- **Returns:** `True` on success. The SDK then saves the session token to the configured storage and clears the client's cache.
- **Raises:** `EeroAuthenticationException` for a wrong or expired code, with `envelope` and `error_code` set from the API's response. With no login pending, it raises `EeroAuthenticationException("No session token available. Login first.")`.

### Resend the verification code

If the code doesn't arrive, call [`resend_verification_code()`](/reference/client/auth/#resend_verification_code) while the login is still pending. The method returns `True` when Eero resent the code and `False` when the API refused. With no login pending, it raises `EeroAuthenticationException`.

```python title="login_with_resend.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        await client.login("you@example.com")
        if input("Did the code arrive? [y/N] ").lower() != "y":
            await client.resend_verification_code()
        await client.verify(input("Verification code: ").strip())


asyncio.run(main())
```

## Check the session

Two [properties](/reference/eero-client/#properties) describe the session. Don't `await` them.

- **`is_authenticated`** is `True` when a session token is present. The SDK stores no expiry date and makes no request to check the token. Only the server decides whether a session is still valid, and you find out on the next call.
- **`credentials_persisted`** is `False` only when the SDK read back the last save and no storage backend had kept it. This happens, for example, with keyring-only storage on a machine that has no keyring. `login()` and `verify()` report only the API outcome, so check this property when losing the session at exit matters. For details, see [Session persistence](/configuration/session-persistence/).

The SDK loads stored credentials when you enter `async with`. Before that, `is_authenticated` is `False` even when a session token is saved.

## Session lifetime and refresh

Sessions are long-lived, and the Eero server controls them.

- **Refresh is automatic.** When the server answers with HTTP 401 and asks for a refresh (`error.session.refresh`), the SDK refreshes the session once and replays the original request. You never see that 401. Concurrent requests that need a refresh at the same time share one refresh.
- **Expiry raises an exception.** When the server reports the session as expired, invalid, or revoked, the call raises `EeroAuthenticationException`, and `err.error_code` says which. A plain 401 on an ordinary call does **not** delete the stored session token. A refresh that the server rejects as final does delete it.

### Recover from an expired session

To recover, clear the session token and log in again:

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

## End a session

| Method | Calls the API | What it removes |
|---|---|---|
| [`logout()`](/reference/client/auth/#logout) | Yes | Ends the session on the server, deletes the stored session token from every backend, and clears the cache |
| [`clear_session_token()`](/reference/client/auth/#clear_session_token) | No | Deletes the session token from memory and from every storage backend, and clears the cache |
| [`clear_auth_data()`](/reference/client/auth/#clear_auth_data) | No | Does the same as `clear_session_token()`, and also resets the preferred network, including one that you set explicitly |

`logout()` behaves as follows:

- With no session to end, it returns `False` and logs a warning.
- Otherwise, it deletes the local session token and returns `True`, even if the server call fails with a 401, another API error, a network error, or a timeout.
- If the call raises `EeroRateLimitException` or `EeroValidationException`, the exception propagates and the SDK keeps the local session token.

## Non-interactive use and CI

If nobody can enter a verification code, give the client a session token that you obtained earlier. [`set_session_token()`](/reference/client/auth/#set_session_token) skips the login flow and saves the token to the configured storage immediately.

```python title="ci_job.py"
import asyncio
import os

from eero import EeroAuthenticationException, EeroClient


async def main() -> None:
    token = os.environ["EERO_SESSION_TOKEN"].strip()  # you choose the variable name

    # Memory-only storage: the job seeds the session token on every run.
    async with EeroClient(use_keyring=False) as client:
        await client.set_session_token(token)
        try:
            account = await client.get_account()
        except EeroAuthenticationException:
            raise SystemExit("The session token is no longer valid.")
        print(account["meta"])


asyncio.run(main())
```

- The SDK reads no environment variables itself. You choose the variable name.
- The session token must be a non-empty string of printable ASCII characters. An empty string, a non-string, or other characters raise `EeroValidationException`. In 8.5.3, the check misses a single trailing newline, such as one read from a secrets file, so always strip the value first.
- `set_session_token()` clears the client's cache.

:::caution[Protect the session token like a password]
Anyone who has the session token can manage your network until the server ends the session. Keep it in a secret store, and never put it in source control or logs. The SDK's own log lines redact it, but your code must not print it.
:::

## How the SDK sends the session token

You don't need to configure this. It explains some behavior that you might observe.

- The session token travels in the `X-User-Token` header, and also as a legacy `s=<token>` cookie. In 8.5.3, `send_legacy_cookie=False` turns off the cookie only for authentication requests: login, verification, logout, and refresh. Data reads and writes always send the cookie. For details, see [Client options](/configuration/client-options/#language-and-legacy-cookie).
- The SDK attaches the session token only to HTTPS requests to the Eero API host. It sends requests to any other host without the token.
- The SDK never follows redirects, so the token can't leak through one. A 3xx response raises `EeroAPIException`.
- The SDK never stores the token in the `aiohttp` cookie jar, including a jar on a session that you pass in with `session=`.

## Accounts that sign in with Amazon

If your Eero account signs in with Amazon, the email or phone login might not work for it. As a workaround, log in with a second account that administers your network:

1. Ask someone in your household to create a standard Eero account with an email address or phone number.
2. In the Eero app, invite that account as an admin of your network.
3. Log in to the SDK with the new account.

The invited admin account has full access to manage the network. [`get_networks()`](/reference/client/networks/#get_networks) lists networks that you administer through an invitation together with any networks that you own. For details, see [Networks](/guides/networks/#networks-you-administer).

## Failure reference

| Situation | Result |
|---|---|
| The server rejects `login()` | `EeroAuthenticationException`, with `error_code` |
| `verify()` gets a wrong or expired code | `EeroAuthenticationException`, with `envelope` and `error_code` |
| `verify()` or `resend_verification_code()` runs with no login pending | `EeroAuthenticationException("No session token available. Login first.")` |
| The API refuses `resend_verification_code()` | Returns `False` |
| `set_session_token()` gets an empty or non-ASCII token | `EeroValidationException` |
| Any call runs after the server ended the session | `EeroAuthenticationException` |
| Too many attempts | `EeroRateLimitException`, with `retry_after` when the server sent one |
| A network failure or timeout | `EeroNetworkException` or `EeroTimeoutException` |

For the full exception hierarchy, see [Exceptions](/reference/exceptions/).

## Related

- [Session persistence](/configuration/session-persistence/): where the SDK stores the session token.
- [Error handling](/guides/error-handling/#authentication-errors): how to handle authentication errors in your code.
- [Troubleshooting](/troubleshooting/#login-and-session): fixes for common login problems.
