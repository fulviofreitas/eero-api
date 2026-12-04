---
title: Exceptions
description: The 12 eero-api exception classes, covering their exact hierarchy, constructors and attributes, how HTTP responses and transport errors map onto them, and how to catch them.
---

```python
from eero import (
    EeroException,
    EeroAuthenticationException,
    EeroRateLimitException,
    EeroNetworkException,
    EeroTimeoutException,
    EeroValidationException,
    EeroAPIException,
    EeroAccessDeniedException,
    EeroClientBlockedException,
    EeroNotFoundException,
    EeroPremiumRequiredException,
    EeroFeatureUnavailableException,
)
```

Every exception the SDK raises for an API, transport or validation failure is a subclass of `EeroException`. Every class name ends in `Exception`. No `*Error` names exist. For handling patterns, see [Error handling](/guides/error-handling/).

## Hierarchy

```text
Exception
└── EeroException
    ├── EeroAuthenticationException
    ├── EeroRateLimitException
    ├── EeroNetworkException
    ├── EeroTimeoutException
    ├── EeroValidationException
    └── EeroAPIException
        ├── EeroAccessDeniedException
        ├── EeroClientBlockedException
        ├── EeroNotFoundException
        ├── EeroPremiumRequiredException
        └── EeroFeatureUnavailableException
```

:::caution[Two classes are not `EeroAPIException` subclasses]
`EeroRateLimitException` and `EeroValidationException` derive directly from `EeroException`. This matters even though the transport raises both for HTTP responses: a 429, or a 400 carrying a validation error string. A handler that catches only `EeroAPIException` will miss them. Catch these two explicitly, or catch `EeroException`.
:::

## Attributes

| Class | `message` | `envelope` | `error_code` | `status_code` | Class-specific | `is_auth_error()` |
|---|:-:|:-:|:-:|:-:|---|---|
| `EeroException` | yes | yes | yes | — | — | `False` |
| `EeroAuthenticationException` | yes | yes | yes | yes | — | `True` |
| `EeroRateLimitException` | yes | yes | yes | yes | `retry_after` | `False` |
| `EeroNetworkException` | yes | yes | yes | — | — | `False` |
| `EeroTimeoutException` | yes | yes | yes | — | — | `False` |
| `EeroValidationException` | yes | yes | yes | — | `field` | `False` |
| `EeroAPIException` | yes | yes | yes | yes | — | `status_code == 401` |
| `EeroAccessDeniedException` | yes | yes | yes | yes | — | inherited (`False` in practice) |
| `EeroClientBlockedException` | yes | yes | yes | yes | — | inherited |
| `EeroNotFoundException` | yes | yes | yes | yes | `resource_type`, `resource_id` | inherited |
| `EeroPremiumRequiredException` | yes | yes | yes | yes | `feature` | inherited |
| `EeroFeatureUnavailableException` | yes | yes | yes | yes | `feature`, `reason` | inherited |

A dash means the class does not have that attribute at all, so accessing it raises `AttributeError`. Use `getattr(err, "status_code", None)` when you handle exceptions of mixed classes.

| Attribute | Type | Meaning |
|---|---|---|
| `message` | `str` | The exception text, the same as `str(err)`. For API errors the SDK builds it from the error string only. See [Messages](#messages). |
| `envelope` | `Optional[Dict[str, Any]]` | The parsed JSON error body, exactly as the API sent it. `None` when no response was received, or the body was empty, not JSON, or not a JSON object. |
| `error_code` | `Optional[str]` | `envelope["meta"]["error"]` exactly as sent (not normalised), when present and a string; otherwise `None`. Branch on this, not on `message`. |
| `status_code` | `Optional[int]` | The HTTP status. It is `None` when the exception was raised without a response, for example `EeroAuthenticationException("No session token available. Login first.")`. |
| `retry_after` | `Optional[float]` | Only on `EeroRateLimitException`. The `Retry-After` header in seconds (delta-seconds, or an HTTP date converted to seconds from now, never negative), capped at `86400`. `None` when the header is missing or cannot be parsed. The SDK only reports this value; it never sleeps or retries on it. |
| `is_auth_error()` | method, returns `bool` | `True` for `EeroAuthenticationException`. On `EeroAPIException` and its subclasses it returns `status_code == 401`, but the transport always raises `EeroAuthenticationException` for a 401, so this is `False` in practice. `False` for every other class. A 403 is never an auth error. |

## Classes

### EeroException

```python
EeroException(message: str = 'An error occurred', *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)
```

The base class. The SDK raises it directly in one documented case: an `EeroClient` method that cannot resolve a network raises `EeroException("No network ID provided and no preferred network set")`.

### EeroAuthenticationException

```python
EeroAuthenticationException(message: str = 'An error occurred', *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None, status_code: Optional[int] = None)
```

The SDK raises this:

- for every HTTP 401, after the transparent refresh-and-replay when that applies
- for every `login()` failure
- for a wrong verification code
- locally, when an operation needs a session token and none is present.

A 401 on an ordinary call does not delete stored credentials. Only `logout()`, the `clear_*` methods, and a terminal failure of a session refresh do that.

### EeroRateLimitException

```python
EeroRateLimitException(message: str = 'An error occurred', *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None, status_code: Optional[int] = None, retry_after: Optional[float] = None)
```

Raised for HTTP 429, and for the error string `error.rate.limit` on any status other than 401. `status_code` is the actual status, so it is not always 429. The SDK never retries a 429.

### EeroNetworkException

```python
EeroNetworkException(message: str = 'An error occurred', *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)
```

Raised when `aiohttp` raises `aiohttp.ClientError`, for example a DNS failure, a refused or reset connection, or a TLS error. The message is `"Network error: <aiohttp's error text>"`, and the original error is chained as `__cause__`. `envelope` is `None`.

### EeroTimeoutException

```python
EeroTimeoutException(message: str = 'An error occurred', *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)
```

Raised when a request times out (`asyncio.TimeoutError`). The message is `"Request timed out"`. The default timeout is `aiohttp.ClientTimeout(total=30, sock_read=10)`. Some methods take a `timeout=` argument, for example the data-usage reads.

### EeroValidationException

```python
EeroValidationException(field: str, message: str, *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)
```

The SDK raises this in two situations.

- **Locally, before any request.** The SDK rejected an argument: an empty ID, an ID that is not a single path segment, a header value that is not printable ASCII, a caller-supplied credential header, `allow_redirects=True`, more than one request body, an invalid session token passed to `set_session_token()`, or a malformed value that a method validates, such as a DNS server address. `field` names the offending argument, and the message is `"Validation error for '<field>': <reason>"`.
- **From the API.** An HTTP 400 carried an error string in the `VALIDATION` group. `field` is `"request"`, the message is the error string, and the API's details are in `envelope`.

Also defined:

```python
@classmethod
EeroValidationException.from_response(message: str, *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None) -> EeroValidationException
```

### EeroAPIException

```python
EeroAPIException(status_code: Optional[int], message: str, *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)
```

The generic API error. `str(err)` and `err.message` are `"API error <status_code>: <message>"`. It is raised for:

- any error status that none of the subclasses claims, including every `DOMAIN` error string, every unrecognised or free-text string, a 403 without `error.access.denied`, a 400 without a validation string, and every 5xx
- a redirect (any 3xx), because redirects are never followed
- a response body larger than `MAX_RESPONSE_BYTES` (10 MiB)
- a 2xx body that is not valid UTF-8, is not valid JSON, or is valid JSON but not an object.

### EeroAccessDeniedException

```python
EeroAccessDeniedException(status_code: Optional[int], message: str, *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)
```

HTTP 403 with `error.access.denied`. The caller is authenticated but not permitted to do this. It is not an authentication error, and stored credentials are kept.

### EeroClientBlockedException

```python
EeroClientBlockedException(status_code: Optional[int], message: str, *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)
```

The API rejected this client version (`error.app.version.blocked`, on any status other than 401). The `User-Agent` decides which client version the cloud sees. See [Client options](/configuration/client-options/).

### EeroNotFoundException

```python
EeroNotFoundException(resource_type: str, resource_id: str, *, status_code: int = 404, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)

@classmethod
EeroNotFoundException.from_response(message: str, *, status_code: int = 404, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None) -> EeroNotFoundException
```

Raised for every HTTP 404, whether `meta.error` is a catalogue string, free text, or missing. The exception the transport raises has `resource_type` and `resource_id` set to `None`, because the transport does not know them. They are set only when you construct the exception yourself.

### EeroPremiumRequiredException

```python
EeroPremiumRequiredException(feature: str = 'This feature', *, status_code: Optional[int] = None, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)

@classmethod
EeroPremiumRequiredException.from_response(message: str, *, status_code: Optional[int] = None, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None) -> EeroPremiumRequiredException
```

The feature needs an Eero Plus subscription. Raised for an error string in the `PREMIUM` group on any status other than 401. When the transport raises it, `feature` is the generic `"This feature"`.

### EeroFeatureUnavailableException

```python
EeroFeatureUnavailableException(feature: str, reason: str = 'not supported on this device', *, status_code: Optional[int] = None, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)

@classmethod
EeroFeatureUnavailableException.from_response(message: str, *, status_code: Optional[int] = None, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None) -> EeroFeatureUnavailableException
```

The feature is not available on this device or network, for example because an eero is offline or not capable. Raised for an error string in the `FEATURE_UNAVAILABLE` group on any status other than 401. When the transport raises it, `feature` is the `error_code` and `reason` is the message.

## How responses map to exceptions

The transport sends every non-2xx, non-3xx response through [`exception_for_error()`](/reference/errors/#exception_for_error). The first rule that matches wins:

| # | Condition | Exception |
|---|---|---|
| 1 | HTTP 401, whatever `meta.error` says | `EeroAuthenticationException` |
| 2 | `meta.error` is in `PREMIUM` (any status) | `EeroPremiumRequiredException` |
| 2 | `meta.error` is in `FEATURE_UNAVAILABLE` (any status) | `EeroFeatureUnavailableException` |
| 2 | `meta.error` is in `CLIENT_BLOCKED` (any status) | `EeroClientBlockedException` |
| 2 | `meta.error` is in `RATE_LIMIT` (any status) | `EeroRateLimitException` |
| 3 | HTTP 403 with `error.access.denied` | `EeroAccessDeniedException` |
| 3 | HTTP 403, any other string | `EeroAPIException` |
| 3 | HTTP 404 | `EeroNotFoundException` |
| 3 | HTTP 429 | `EeroRateLimitException` |
| 3 | HTTP 400 with a `VALIDATION` string | `EeroValidationException` |
| 4 | Anything else, including other 400s and every 5xx | `EeroAPIException` |

A few details:

- The SDK matches error strings case-insensitively, after trimming surrounding whitespace.
- An unrecognised or free-text `meta.error` never changes the class that the status selects. It is only carried through as `error_code`.
- A 401 carrying `error.session.refresh` (on a domain request) first triggers one session refresh and a replay of the request. The exception is raised only if the refresh fails.

The full catalogue is on the [Error catalogue](/reference/errors/) page.

Other failures that do not come from an error response:

| Failure | Exception |
|---|---|
| Any 3xx response (redirects are never followed) | `EeroAPIException` |
| Response body larger than 10 MiB | `EeroAPIException` |
| A 2xx body that is not valid UTF-8, not JSON, or not a JSON object | `EeroAPIException` |
| `asyncio.TimeoutError` | `EeroTimeoutException` |
| `aiohttp.ClientError` | `EeroNetworkException` |

**Retries happen before you see an exception.** A GET that fails with `EeroNetworkException`, `EeroTimeoutException` or a 5xx `EeroAPIException` is retried up to `get_retries` times. In 8.5.3 `get_retries` reaches only the authentication module, which sends no GETs, so in practice nothing is retried (see [EeroClient: constructor](/reference/eero-client/#constructor)). Writes, 4xx responses and 429s are never retried. The exception you catch comes from the last attempt.

## Messages

Exception messages never contain the response body or the request URL.

- For an error response, the message is the recognised catalogue string, normalised (trimmed and lowercased), or the fixed text `unrecognised error string` when `meta.error` is missing, empty or free text. `EeroAPIException` and its subclasses add an `API error <status>: ` prefix.
- The body itself is available only as `err.envelope`. Use `err.error_code` for the string exactly as the API sent it.

There are two exceptions where the message carries text that did not come from the error catalogue:

- `EeroNetworkException` includes `aiohttp`'s error text.
- A blocked redirect includes the redirect's `Location` header.

## Catching exceptions

```python
from eero import (
    EeroAccessDeniedException,
    EeroAPIException,
    EeroAuthenticationException,
    EeroClient,
    EeroException,
    EeroNetworkException,
    EeroNotFoundException,
    EeroRateLimitException,
    EeroTimeoutException,
    EeroValidationException,
)

async def show_eeros(client: EeroClient) -> None:
    try:
        eeros = await client.get_eeros(network_id="YOUR-NETWORK-ID")
    except EeroAuthenticationException as err:
        print(f"Log in again ({err.error_code})")
    except EeroRateLimitException as err:      # not an EeroAPIException
        print(f"Rate limited; server suggests {err.retry_after} s")
    except EeroValidationException as err:     # not an EeroAPIException
        print(f"Rejected argument {err.field!r}: {err.error_code}")
    except EeroAccessDeniedException:
        print("This account may not do that on this network")
    except EeroNotFoundException:
        print("No such network")
    except EeroAPIException as err:
        print(f"API error {err.status_code}: {err.error_code}")
    except (EeroTimeoutException, EeroNetworkException) as err:
        print(f"Transport failure: {err}")
    except EeroException as err:               # anything else from the SDK
        print(f"eero-api error: {err}")
    else:
        print(eeros["meta"])
```

Put subclasses before their base classes. For example, `EeroNotFoundException` and `EeroAccessDeniedException` must come before `EeroAPIException`.
