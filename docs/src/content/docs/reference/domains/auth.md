---
title: "auth — AuthAPI"
description: "AuthAPI (api.auth) methods that log in with a one-time code, verify it, log out, and manage the stored session token and credentials, with signatures, parameters, return values, and side effects."
sidebar:
  label: "auth"
  order: 0
---

Access `AuthAPI` as `api.auth` on an [`EeroAPI`](/reference/eero-api/) instance. For the client-level session methods, see [Authentication and session](/reference/client/auth/).

## Methods

| Method | Description |
|---|---|
| [`clear_auth_data`](#clear_auth_data) | Clear all authentication data including stored credentials. |
| [`clear_session_token`](#clear_session_token) | Clear the active session token from in-memory credentials and storage. |
| [`credentials_persisted`](#credentials_persisted) | Report whether the last saved session survived that save. <span class="api-tag api-tag--property" title="Property">property</span> |
| [`ensure_authenticated`](#ensure_authenticated) | Report whether a session token is currently present. |
| [`get_auth_token`](#get_auth_token) | Get the current authentication token. |
| [`is_authenticated`](#is_authenticated) | Check whether a session token is present. <span class="api-tag api-tag--property" title="Property">property</span> |
| [`login`](#login) | Start the login process by requesting a verification code. |
| [`logout`](#logout) | Log out from the Eero API. |
| [`refresh_session`](#refresh_session) | Refresh the current session, coalescing concurrent callers. |
| [`resend_verification_code`](#resend_verification_code) | Resend the verification code. |
| [`set_session_token`](#set_session_token) | Seed the active session with a pre-existing session token. |
| [`verify`](#verify) | Verify login with the code sent to the user. |

## Reference

### clear_auth_data

Clear all authentication data including stored credentials.

```python
async def clear_auth_data() -> None: ...
```

This completely removes all authentication data from storage, in every backend, including the session token.

Called by [`EeroClient.clear_auth_data`](/reference/client/auth/#clear_auth_data).

### clear_session_token

Clear the active session token from in-memory credentials and storage.

```python
async def clear_session_token() -> None: ...
```

This is a narrower counterpart to `clear_auth_data`: it removes only the session token, destroying the persisted record in every storage backend (see `_destroy_stored_credentials`).

Called by [`EeroClient.clear_session_token`](/reference/client/auth/#clear_session_token).

### credentials_persisted

<span class="api-tag api-tag--property" title="Property">property</span>

Report whether the last saved session survived that save.

```python
@property
def credentials_persisted(self) -> bool: ...
```

**Returns:** `bool`: False if the last saved session was not retained by any storage backend, True otherwise.

`login()` and `verify()` report only the API outcome. A backend can accept a write and retain nothing (a failing or no-op keyring with no file fallback), in which case the session works for this process but is lost on exit. Each save is verified by reading it back; this is False only when that read-back found nothing, and is True again after the record is loaded or destroyed, or when `login()` installs a pending token (which is never saved).

### ensure_authenticated

Report whether a session token is currently present.

```python
async def ensure_authenticated() -> bool: ...
```

**Returns:** `bool`: True if authenticated, False otherwise

There is no client-driven refresh-on-expiry path — refreshes are exclusively server-driven (see `BaseAPI._request`'s handling of the `error.session.refresh` signal).

### get_auth_token

Get the current authentication token.

```python
async def get_auth_token() -> Optional[str]: ...
```

**Returns:** `Optional[str]`: Current authentication token or None

### is_authenticated

<span class="api-tag api-tag--property" title="Property">property</span>

Check whether a session token is present.

```python
@property
def is_authenticated(self) -> bool: ...
```

**Returns:** `bool`: True if a session token is present, False otherwise

There is no client-side session expiry — the server is the sole authority on session validity, signaled via 401 responses.

### login

Start the login process by requesting a verification code.

```python
async def login(user_identifier: str) -> bool: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `user_identifier` | `str` | Required | Email address or phone number for the Eero account. |

**Returns:** `bool`: True if a session token was received, False otherwise

**Raises**

- `EeroAuthenticationException`: If the login request itself fails (e.g. the identifier is rejected). This includes the case where the server rejects the identifier with a validation error (HTTP 400, an `error.form.*` code): the transport raises `EeroValidationException` for that response, which is caught here and re-wrapped so every login failure — rejected identifier or otherwise — surfaces uniformly as `EeroAuthenticationException`.
- `EeroNetworkException`: If there's a network error

Pending credentials remain in memory. The stored session is replaced only after successful verification; a failed request also restores the credentials previously held in memory.

Called by [`EeroClient.login`](/reference/client/auth/#login).

### logout

Log out from the Eero API.

```python
async def logout() -> bool: ...
```

**Returns:** `bool`: True if logout was successful (or session was already invalid)

**Raises**

- `EeroNetworkException`: If there's a network error
- `Exception`: Only if every storage backend failed to clear (see `ChainedStorage.clear`); one failing backend is logged and does not escape.

Called by [`EeroClient.logout`](/reference/client/auth/#logout).

### refresh_session

Refresh the current session, coalescing concurrent callers.

```python
async def refresh_session() -> bool: ...
```

**Returns:** `bool`: True if session refresh was successful (HTTP 200), False on any API error.

**Raises**

- `EeroAuthenticationException`: If no session token is available to refresh
- `EeroNetworkException`: If there's a network error

The API's refresh endpoint reuses the existing session token — there is no separate refresh token. A successful refresh response carries a token in its body, but per SDK policy this value is intentionally ignored: the current session token remains the one in use.

Concurrent callers (e.g. several domain APIs each hitting a server-driven `error.session.refresh` signal at once) share a single in-flight refresh: the first caller performs the request, later callers await its outcome instead of issuing their own. A caller that has waited longer than the guard timeout gives up and returns False, which causes its own original authentication error to be raised by the transport rather than fabricating a new one.

### resend_verification_code

Resend the verification code.

```python
async def resend_verification_code() -> bool: ...
```

**Returns:** `bool`: True if resend was successful, False on any API-level failure

**Raises**

- `EeroAuthenticationException`: If no session token is available
- `EeroNetworkException`: If there's a network error

Called by [`EeroClient.resend_verification_code`](/reference/client/auth/#resend_verification_code).

### set_session_token

Seed the active session with a pre-existing session token.

```python
async def set_session_token(token: str) -> None: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `token` | `str` | Required | The opaque session token (the value the API expects as the `s=` cookie / `X-User-Token` header). |

**Raises**

- `EeroValidationException`: If the token is empty, non-string, or contains characters outside printable ASCII (which also excludes CR/LF) — the same rule the transport enforces for any header value it sends, since this token becomes the `X-User-Token` header verbatim.

Bypasses the interactive login + verify flow.  Useful when the token is supplied externally (e.g. from a secret manager, environment variable, or test fixture).

Called by [`EeroClient.set_session_token`](/reference/client/auth/#set_session_token).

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

**Raises**

- `EeroAuthenticationException`: If verification fails (an incorrect code surfaces here with the response envelope and error_code attached)
- `EeroNetworkException`: If there's a network error

Called by [`EeroClient.verify`](/reference/client/auth/#verify).
