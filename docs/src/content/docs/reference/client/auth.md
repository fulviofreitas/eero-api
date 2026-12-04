---
title: "Authentication and session"
description: "EeroClient methods that log in with a one-time code, verify it, log out, and manage the stored session token and credentials, with signatures, parameters, return values, and side effects."
sidebar:
  order: 0
---

These are `EeroClient` methods for the login flow and stored credentials; they wrap [`api.auth`](/reference/domains/auth/). Session changes also reset the cache and any auto-discovered network, as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`clear_auth_data`](#clear_auth_data) | Remove every stored credential record without contacting the API. |
| [`clear_session_token`](#clear_session_token) | Clear the active session token from cookie jar, in-memory creds, and storage. |
| [`close`](#close) | Release the HTTP session this client created, if any. |
| [`login`](#login) | Start the login process by requesting a verification code. |
| [`logout`](#logout) | Log out from the Eero API. |
| [`resend_verification_code`](#resend_verification_code) | Resend the verification code for a pending login. |
| [`set_session_token`](#set_session_token) | Seed the active session with a pre-existing session token. |
| [`verify`](#verify) | Verify login with the code sent to the user. |

## Reference

### clear_auth_data

Remove every stored credential record without contacting the API.

```python
async def clear_auth_data() -> None: ...
```

Unlike `clear_session_token`, which clears the session only, and `logout`, which invalidates the session on the server and then clears it, this removes every stored credential record from every storage backend (keyring and file) and makes no API call. The preferred network, including one chosen with `set_preferred_network`, is reset and the cache is emptied, since nothing cached is attributable to a session any more.

Wraps [`api.auth.clear_auth_data`](/reference/domains/auth/#clear_auth_data).

### clear_session_token

Clear the active session token from cookie jar, in-memory creds, and storage.

```python
async def clear_session_token() -> None: ...
```

Any in-memory cache entries are invalidated alongside the token so that subsequent requests are not served stale data from a previous session. An auto-discovered preferred network is forgotten as well (see `set_preferred_network`).

Wraps [`api.auth.clear_session_token`](/reference/domains/auth/#clear_session_token).

### close

Release the HTTP session this client created, if any.

```python
async def close() -> None: ...
```

For callers that do not use `async with`. Idempotent: it is a no-op when no session was created (never entered, or already closed) and when the session was supplied by the caller, which is never closed by the SDK.

Wraps [`EeroAPI.close`](/reference/eero-api/#close).

### login

Start the login process by requesting a verification code.

```python
async def login(user_identifier: str) -> bool: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `user_identifier` | `str` | Required | Email address or phone number for the Eero account. |

**Returns:** `bool`: True if login request was successful

**Note:** A successful request forgets an auto-discovered preferred network, since the credentials are about to change. See `set_preferred_network`.

Wraps [`EeroAPI.login`](/reference/eero-api/#login), which calls [`api.auth.login`](/reference/domains/auth/#login).

### logout

Log out from the Eero API.

```python
async def logout() -> bool: ...
```

**Returns:** `bool`: True if logout was successful

Wraps [`EeroAPI.logout`](/reference/eero-api/#logout), which calls [`api.auth.logout`](/reference/domains/auth/#logout).

### resend_verification_code

Resend the verification code for a pending login.

```python
async def resend_verification_code() -> bool: ...
```

**Returns:** `bool`: True if the code was resent, False on an API-level failure

**Raises**

- `EeroAuthenticationException`: If no login is pending
- `EeroNetworkException`: If there is a network error

A `login` call must be pending. Without one there is no session token to resend against, and this raises, exactly as `verify` does.

Wraps [`api.auth.resend_verification_code`](/reference/domains/auth/#resend_verification_code).

### set_session_token

Seed the active session with a pre-existing session token.

```python
async def set_session_token(token: str) -> None: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `token` | `str` | Required | The opaque session-cookie value (the `s=` cookie). |

**Raises**

- `EeroValidationException`: If the token is empty or non-string.

Bypasses the interactive login + verify flow.  Useful when the token is supplied externally (e.g. from a secret manager, environment variable, or test fixture).

Any in-memory cache entries are invalidated so that the very next request uses the new session, and an auto-discovered preferred network is forgotten (see `set_preferred_network`).

Wraps [`api.auth.set_session_token`](/reference/domains/auth/#set_session_token).

### verify

Verify login with the code sent to the user.

```python
async def verify(verification_code: str) -> bool: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `verification_code` | `str` | Required | The verification code sent to the user. |

**Returns:** `bool`: True if verification was successful

Wraps [`EeroAPI.verify`](/reference/eero-api/#verify), which calls [`api.auth.verify`](/reference/domains/auth/#verify).
