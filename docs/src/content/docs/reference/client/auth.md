---
title: "Authentication and session"
description: "EeroClient methods for Authentication and session (api.auth): signatures, parameters, return values and side effects."
sidebar:
  order: 0
---

These are `EeroClient` methods. None of these return an API envelope: each returns what its signature states. Each entry links to the method it wraps; the domain class is documented on [`api.auth`](/reference/domains/auth/).

## Methods

| Method | Summary |
|---|---|
| [`clear_auth_data`](#clear_auth_data) | Remove every stored credential record without contacting the API |
| [`clear_session_token`](#clear_session_token) | Clear the active session token from cookie jar, in-memory creds, and storage |
| [`close`](#close) | Release the HTTP session this client created, if any |
| [`login`](#login) | Start the login process by requesting a verification code |
| [`logout`](#logout) | Log out from the Eero API |
| [`resend_verification_code`](#resend_verification_code) | Resend the verification code for a pending login |
| [`set_session_token`](#set_session_token) | Seed the active session with a pre-existing session token |
| [`verify`](#verify) | Verify login with the code sent to the user |

## Reference

### clear_auth_data

```python
async def clear_auth_data() -> None: ...
```

:::note[Network and cache]
- Invalidates the related cached sections after the call.
:::

Remove every stored credential record without contacting the API.

Unlike `clear_session_token`, which clears the session only, and
`logout`, which invalidates the session on the server and then
clears it, this removes every stored credential record from every
storage backend (keyring and file) and makes no API call. The
preferred network, including one chosen with
`set_preferred_network`, is reset and the cache is emptied,
since nothing cached is attributable to a session any more.

**Wraps:** [`api.auth.clear_auth_data`](/reference/domains/auth/#clear_auth_data)

### clear_session_token

```python
async def clear_session_token() -> None: ...
```

:::note[Network and cache]
- Invalidates the related cached sections after the call.
:::

Clear the active session token from cookie jar, in-memory creds, and storage.

Any in-memory cache entries are invalidated alongside the token so that
subsequent requests are not served stale data from a previous session.
An auto-discovered preferred network is forgotten as well (see
`set_preferred_network`).

**Wraps:** [`api.auth.clear_session_token`](/reference/domains/auth/#clear_session_token)

### close

```python
async def close() -> None: ...
```

Release the HTTP session this client created, if any.

For callers that do not use `async with`. Idempotent: it is a no-op
when no session was created (never entered, or already closed) and
when the session was supplied by the caller, which is never closed
by the SDK.

**Wraps:** `EeroAPI.close` (see [`EeroAPI`](/reference/eero-api/))

### login

```python
async def login(user_identifier: str) -> bool: ...
```

Start the login process by requesting a verification code.

**Parameters**

- `user_identifier`: Email address or phone number for the Eero account

**Returns:** True if login request was successful

:::note
A successful request forgets an auto-discovered preferred network,
since the credentials are about to change. See
`set_preferred_network`.
:::

**Wraps:** `EeroAPI.login`, which calls [`api.auth.login`](/reference/domains/auth/#login)

### logout

```python
async def logout() -> bool: ...
```

:::note[Network and cache]
- Invalidates the related cached sections after the call.
:::

Log out from the Eero API.

**Returns:** True if logout was successful

**Wraps:** `EeroAPI.logout`, which calls [`api.auth.logout`](/reference/domains/auth/#logout)

### resend_verification_code

```python
async def resend_verification_code() -> bool: ...
```

Resend the verification code for a pending login.

A `login` call must be pending. Without one there is no session
token to resend against, and this raises, exactly as `verify`
does.

**Returns:** True if the code was resent, False on an API-level failure

**Raises**

- `EeroAuthenticationException`: If no login is pending
- `EeroNetworkException`: If there is a network error

**Wraps:** [`api.auth.resend_verification_code`](/reference/domains/auth/#resend_verification_code)

### set_session_token

```python
async def set_session_token(token: str) -> None: ...
```

:::note[Network and cache]
- Invalidates the related cached sections after the call.
:::

Seed the active session with a pre-existing session token.

Bypasses the interactive login + verify flow.  Useful when the token
is supplied externally (e.g. from a secret manager, environment
variable, or test fixture).

Any in-memory cache entries are invalidated so that the very next
request uses the new session, and an auto-discovered preferred network
is forgotten (see `set_preferred_network`).

**Parameters**

- `token`: The opaque session-cookie value (the `s=` cookie).

**Raises**

- `EeroValidationException`: If the token is empty or non-string.

**Wraps:** [`api.auth.set_session_token`](/reference/domains/auth/#set_session_token)

### verify

```python
async def verify(verification_code: str) -> bool: ...
```

:::note[Network and cache]
- Invalidates the related cached sections after the call.
:::

Verify login with the code sent to the user.

**Parameters**

- `verification_code`: The verification code sent to the user

**Returns:** True if verification was successful

**Wraps:** `EeroAPI.verify`, which calls [`api.auth.verify`](/reference/domains/auth/#verify)
