---
title: "auth — AuthAPI"
description: "Authentication API for Eero: the 12 public members of AuthAPI (api.auth)."
sidebar:
  label: "auth"
  order: 0
---

`AuthAPI` is reached as `api.auth` on an [`EeroAPI`](/reference/eero-api/) instance. None of these return an API envelope: each returns what its signature states. The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `AuthAPI` |
| Module | `eero.api.auth` |
| Access | `api.auth` |

## Class docstring

Authentication API for Eero.

## Members

| Member | Kind | Summary |
|---|---|---|
| [`clear_auth_data`](#clear_auth_data) | async | Clear all authentication data including stored credentials |
| [`clear_session_token`](#clear_session_token) | async | Clear the active session token from in-memory credentials and storage |
| [`credentials_persisted`](#credentials_persisted) | property | Report whether the last saved session survived that save |
| [`ensure_authenticated`](#ensure_authenticated) | async | Report whether a session token is currently present |
| [`get_auth_token`](#get_auth_token) | async | Get the current authentication token |
| [`is_authenticated`](#is_authenticated) | property | Check whether a session token is present |
| [`login`](#login) | async | Start the login process by requesting a verification code |
| [`logout`](#logout) | async | Log out from the Eero API |
| [`refresh_session`](#refresh_session) | async | Refresh the current session, coalescing concurrent callers |
| [`resend_verification_code`](#resend_verification_code) | async | Resend the verification code |
| [`set_session_token`](#set_session_token) | async | Seed the active session with a pre-existing session token |
| [`verify`](#verify) | async | Verify login with the code sent to the user |

## Reference

### clear_auth_data

```python
async def clear_auth_data() -> None: ...
```

Clear all authentication data including stored credentials.

This completely removes all authentication data from storage, in
every backend, including the session token.

**Client wrapper:** [`EeroClient.clear_auth_data`](/reference/client/auth/#clear_auth_data)

### clear_session_token

```python
async def clear_session_token() -> None: ...
```

Clear the active session token from in-memory credentials and storage.

This is a narrower counterpart to `clear_auth_data`: it removes
only the session token, destroying the persisted record in every
storage backend (see `_destroy_stored_credentials`).

**Client wrapper:** [`EeroClient.clear_session_token`](/reference/client/auth/#clear_session_token)

### credentials_persisted

```python
@property
def credentials_persisted(self) -> bool: ...
```

Report whether the last saved session survived that save.

`login()` and `verify()` report only the API outcome. A backend
can accept a write and retain nothing (a failing or no-op keyring
with no file fallback), in which case the session works for this
process but is lost on exit. Each save is verified by reading it
back; this is False only when that read-back found nothing, and is
True again after the record is loaded or destroyed, or when
`login()` installs a pending token (which is never saved).

**Returns:** False if the last saved session was not retained by any storage backend, True otherwise.

### ensure_authenticated

```python
async def ensure_authenticated() -> bool: ...
```

Report whether a session token is currently present.

There is no client-driven refresh-on-expiry path -- refreshes are
exclusively server-driven (see `BaseAPI._request`'s handling of the
`error.session.refresh` signal).

**Returns:** True if authenticated, False otherwise

### get_auth_token

```python
async def get_auth_token() -> Optional[str]: ...
```

Get the current authentication token.

**Returns:** Current authentication token or None

### is_authenticated

```python
@property
def is_authenticated(self) -> bool: ...
```

Check whether a session token is present.

There is no client-side session expiry -- the server is the sole
authority on session validity, signalled via 401 responses.

**Returns:** True if a session token is present, False otherwise

### login

```python
async def login(user_identifier: str) -> bool: ...
```

Start the login process by requesting a verification code.

Pending credentials remain in memory. The stored session is replaced
only after successful verification; a failed request also restores the
credentials previously held in memory.

**Parameters**

- `user_identifier`: Email address or phone number for the Eero account

**Returns:** True if a session token was received, False otherwise

**Raises**

- `EeroAuthenticationException`: If the login request itself fails (e.g. the identifier is rejected). This includes the case where the server rejects the identifier with a validation error (HTTP 400, an `error.form.*` code): the transport raises `EeroValidationException` for that response, which is caught here and re-wrapped so every login failure -- rejected identifier or otherwise -- surfaces uniformly as `EeroAuthenticationException`.
- `EeroNetworkException`: If there's a network error

**Client wrapper:** [`EeroClient.login`](/reference/client/auth/#login)

### logout

```python
async def logout() -> bool: ...
```

Log out from the Eero API.

**Returns:** True if logout was successful (or session was already invalid)

**Raises**

- `EeroNetworkException`: If there's a network error
- `Exception`: Only if every storage backend failed to clear (see `ChainedStorage.clear`); one failing backend is logged and does not escape.

**Client wrapper:** [`EeroClient.logout`](/reference/client/auth/#logout)

### refresh_session

```python
async def refresh_session() -> bool: ...
```

Refresh the current session, coalescing concurrent callers.

The API's refresh endpoint reuses the existing session
token -- there is no separate refresh token. A successful refresh
response carries a token in its body, but per SDK policy this value
is intentionally ignored: the current session token remains the one
in use.

Concurrent callers (e.g. several domain APIs each hitting a
server-driven `error.session.refresh` signal at once) share a
single in-flight refresh: the first caller performs the request,
later callers await its outcome instead of issuing their own. A
caller that has waited longer than the guard timeout gives up and
returns False, which causes its own original authentication error
to be raised by the transport rather than fabricating a new one.

**Returns:** True if session refresh was successful (HTTP 200), False on any API error.

**Raises**

- `EeroAuthenticationException`: If no session token is available to refresh
- `EeroNetworkException`: If there's a network error

### resend_verification_code

```python
async def resend_verification_code() -> bool: ...
```

Resend the verification code.

**Returns:** True if resend was successful, False on any API-level failure

**Raises**

- `EeroAuthenticationException`: If no session token is available
- `EeroNetworkException`: If there's a network error

**Client wrapper:** [`EeroClient.resend_verification_code`](/reference/client/auth/#resend_verification_code)

### set_session_token

```python
async def set_session_token(token: str) -> None: ...
```

Seed the active session with a pre-existing session token.

Bypasses the interactive login + verify flow.  Useful when the token
is supplied externally (e.g. from a secret manager, environment
variable, or test fixture).

**Parameters**

- `token`: The opaque session token (the value the API expects as the `s=` cookie / `X-User-Token` header).

**Raises**

- `EeroValidationException`: If the token is empty, non-string, or contains characters outside printable ASCII (which also excludes CR/LF) -- the same rule the transport enforces for any header value it sends, since this token becomes the `X-User-Token` header verbatim.

**Client wrapper:** [`EeroClient.set_session_token`](/reference/client/auth/#set_session_token)

### verify

```python
async def verify(verification_code: str) -> bool: ...
```

Verify login with the code sent to the user.

**Parameters**

- `verification_code`: The verification code sent to the user

**Returns:** True if verification was successful

**Raises**

- `EeroAuthenticationException`: If verification fails (an incorrect code surfaces here with the response envelope and error_code attached)
- `EeroNetworkException`: If there's a network error

**Client wrapper:** [`EeroClient.verify`](/reference/client/auth/#verify)
