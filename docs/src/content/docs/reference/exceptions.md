---
title: Exceptions
description: Reference for the 12 eero-api exception classes, covering their hierarchy, constructors, attributes, messages, and the exact rules that map HTTP responses and transport failures to each class.
---

Every exception that the SDK raises for an API, transport, or validation failure is a subclass of `EeroException`. Every class name ends in `Exception`. The SDK has no `*Error` class names. For handling patterns, see [Error handling](/guides/error-handling/).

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

:::caution[Two HTTP exceptions aren't `EeroAPIException` subclasses]
`EeroRateLimitException` and `EeroValidationException` derive directly from `EeroException`, even though the transport raises both for HTTP responses: a 429, or a 400 with a validation error string. A handler that catches only `EeroAPIException` misses them. Catch these two classes explicitly, or catch `EeroException`.
:::

## Attributes

Each class has the attributes marked "yes". A dash means the class doesn't have that attribute, so reading it raises `AttributeError`. When you handle exceptions of mixed classes, use `getattr(err, "status_code", None)`.

| Class | `message` | `envelope` | `error_code` | `status_code` | Class-specific | `is_auth_error()` |
|---|:-:|:-:|:-:|:-:|---|---|
| `EeroException` | yes | yes | yes | — | — | `False` |
| `EeroAuthenticationException` | yes | yes | yes | yes | — | `True` |
| `EeroRateLimitException` | yes | yes | yes | yes | `retry_after` | `False` |
| `EeroNetworkException` | yes | yes | yes | — | — | `False` |
| `EeroTimeoutException` | yes | yes | yes | — | — | `False` |
| `EeroValidationException` | yes | yes | yes | — | `field` | `False` |
| `EeroAPIException` | yes | yes | yes | yes | — | `status_code == 401` |
| `EeroAccessDeniedException` | yes | yes | yes | yes | — | Inherited (`False` in practice) |
| `EeroClientBlockedException` | yes | yes | yes | yes | — | Inherited |
| `EeroNotFoundException` | yes | yes | yes | yes | `resource_type`, `resource_id` | Inherited |
| `EeroPremiumRequiredException` | yes | yes | yes | yes | `feature` | Inherited |
| `EeroFeatureUnavailableException` | yes | yes | yes | yes | `feature`, `reason` | Inherited |

| Name | Type | Description |
|---|---|---|
| `message` | `str` | The exception text, the same as `str(err)`. For API errors, the SDK builds it from the error string only. See [Messages](#messages). |
| `envelope` | `Optional[Dict[str, Any]]` | The parsed JSON error body, exactly as the API sent it. `None` when the SDK received no response, or the body was empty, not JSON, or not a JSON object. |
| `error_code` | `Optional[str]` | `envelope["meta"]["error"]` exactly as sent, without normalization, when it's present and a string. Otherwise `None`. Branch on this value, not on `message`. |
| `status_code` | `Optional[int]` | The HTTP status. `None` when the SDK raised the exception without a response, for example `EeroAuthenticationException("No session token available. Login first.")`. |
| `retry_after` | `Optional[float]` | `EeroRateLimitException` only. The `Retry-After` header value in seconds, capped at `86400`. An HTTP date is converted to seconds from now and is never negative. `None` when the header is missing or can't be parsed. The SDK only reports this value. It never waits or retries based on it. |
| `field` | `str` | `EeroValidationException` only. The name of the rejected argument, or `"request"` for a validation error from the API. |
| `is_auth_error()` | method, returns `bool` | `True` for `EeroAuthenticationException`. On `EeroAPIException` and its subclasses, it returns `status_code == 401`. The transport always raises `EeroAuthenticationException` for a 401, so this is `False` in practice. `False` for every other class. A 403 is never an authentication error. |

## Classes

### EeroException

```python
EeroException(message: str = 'An error occurred', *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)
```

The base class of every SDK exception. The SDK raises it directly in one documented case: an `EeroClient` method that can't resolve a network raises `EeroException("No network ID provided and no preferred network set")`.

### EeroAuthenticationException

```python
EeroAuthenticationException(message: str = 'An error occurred', *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None, status_code: Optional[int] = None)
```

The SDK raises this exception in these cases:

- Every HTTP 401, after the automatic session refresh and replay when that applies.
- Every `login()` failure.
- A wrong verification code.
- Locally, when an operation needs a session token and none is present.

A 401 on an ordinary call doesn't delete stored credentials. Only `logout()`, the `clear_*` methods, and a final failure of a session refresh delete them.

### EeroRateLimitException

```python
EeroRateLimitException(message: str = 'An error occurred', *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None, status_code: Optional[int] = None, retry_after: Optional[float] = None)
```

Raised for HTTP 429, and for the error string `error.rate.limit` on any status except 401. `status_code` is the actual status, so it isn't always 429. The SDK never retries a 429.

### EeroNetworkException

```python
EeroNetworkException(message: str = 'An error occurred', *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)
```

Raised when `aiohttp` raises `aiohttp.ClientError`, for example for a DNS lookup failure, a refused or reset connection, or a TLS error. The message is `Network error: ` followed by the `aiohttp` error text. The original error is chained as `__cause__`. `envelope` is `None`.

### EeroTimeoutException

```python
EeroTimeoutException(message: str = 'An error occurred', *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)
```

Raised when a request times out (`asyncio.TimeoutError`). The message is `Request timed out`. The default timeout is `aiohttp.ClientTimeout(total=30, sock_read=10)`. Some methods, such as the data-usage reads, take a `timeout=` argument.

### EeroValidationException

```python
EeroValidationException(field: str, message: str, *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)

@classmethod
EeroValidationException.from_response(message: str, *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None) -> EeroValidationException
```

The SDK raises this exception in two situations:

- **Locally, before any request**: the SDK rejected an argument. `field` names the argument, and the message is `Validation error for '<field>': <reason>`. Examples of rejected arguments:
  - An empty ID, or an ID that isn't a single path segment.
  - A header value that isn't printable ASCII.
  - A caller-supplied credential header, or `allow_redirects=True`.
  - More than one request body.
  - An invalid session token passed to `set_session_token()`.
  - A malformed value that a method validates, such as a DNS server address.
- **From the API**: an HTTP 400 carried an error string in the `VALIDATION` group. `field` is `"request"`, the message is the error string, and `envelope` holds the API's details.

### EeroAPIException

```python
EeroAPIException(status_code: Optional[int], message: str, *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)
```

The generic API error. Both `str(err)` and `err.message` are `API error <status_code>: <message>`. The SDK raises it for:

- Any error status that no subclass claims. This includes every `DOMAIN` error string, every unrecognized or free-text string, a 403 without `error.access.denied`, a 400 without a validation string, and every 5xx.
- A redirect (any 3xx), because the SDK never follows redirects.
- A response body larger than `MAX_RESPONSE_BYTES` (10 MiB).
- A 2xx body that isn't valid UTF-8, isn't valid JSON, or is valid JSON but not an object.

### EeroAccessDeniedException

```python
EeroAccessDeniedException(status_code: Optional[int], message: str, *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)
```

HTTP 403 with `error.access.denied`. The caller is authenticated but isn't permitted to perform the operation. This isn't an authentication error, and the SDK keeps stored credentials.

### EeroClientBlockedException

```python
EeroClientBlockedException(status_code: Optional[int], message: str, *, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)
```

The API rejected this client version with `error.app.version.blocked`, on any status except 401. The `User-Agent` header decides which client version the cloud sees. See [Client options](/configuration/client-options/).

### EeroNotFoundException

```python
EeroNotFoundException(resource_type: str, resource_id: str, *, status_code: int = 404, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)

@classmethod
EeroNotFoundException.from_response(message: str, *, status_code: int = 404, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None) -> EeroNotFoundException
```

Raised for every HTTP 404, whether `meta.error` is a catalog string, free text, or missing. When the transport raises this exception, `resource_type` and `resource_id` are `None`, because the transport doesn't know them. They're set only when you construct the exception yourself.

### EeroPremiumRequiredException

```python
EeroPremiumRequiredException(feature: str = 'This feature', *, status_code: Optional[int] = None, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)

@classmethod
EeroPremiumRequiredException.from_response(message: str, *, status_code: Optional[int] = None, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None) -> EeroPremiumRequiredException
```

The feature needs an Eero Plus subscription. Raised for an error string in the `PREMIUM` group on any status except 401. When the transport raises it, `feature` is the generic `"This feature"`.

### EeroFeatureUnavailableException

```python
EeroFeatureUnavailableException(feature: str, reason: str = 'not supported on this device', *, status_code: Optional[int] = None, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None)

@classmethod
EeroFeatureUnavailableException.from_response(message: str, *, status_code: Optional[int] = None, envelope: Optional[Dict[str, Any]] = None, error_code: Optional[str] = None) -> EeroFeatureUnavailableException
```

The feature isn't available on this eero or network, for example because an eero is offline or not capable. Raised for an error string in the `FEATURE_UNAVAILABLE` group on any status except 401. When the transport raises it, `feature` is the `error_code` and `reason` is the message.

## How responses map to exceptions

The transport passes every response that isn't 2xx or 3xx to [`exception_for_error()`](/reference/errors/#exception_for_error). The rules apply in order of precedence, and the first rule that matches wins. Rules with the same precedence can't both match.

| Precedence | Condition | Exception |
|---|---|---|
| 1 | HTTP 401, whatever `meta.error` contains | `EeroAuthenticationException` |
| 2 | `meta.error` is in `PREMIUM`, on any status | `EeroPremiumRequiredException` |
| 2 | `meta.error` is in `FEATURE_UNAVAILABLE`, on any status | `EeroFeatureUnavailableException` |
| 2 | `meta.error` is in `CLIENT_BLOCKED`, on any status | `EeroClientBlockedException` |
| 2 | `meta.error` is in `RATE_LIMIT`, on any status | `EeroRateLimitException` |
| 3 | HTTP 403 with `error.access.denied` | `EeroAccessDeniedException` |
| 3 | HTTP 403 with any other string | `EeroAPIException` |
| 3 | HTTP 404 | `EeroNotFoundException` |
| 3 | HTTP 429 | `EeroRateLimitException` |
| 3 | HTTP 400 with a `VALIDATION` string | `EeroValidationException` |
| 4 | Anything else, including other 400 responses and every 5xx | `EeroAPIException` |

- The SDK matches error strings without regard to case, after it removes surrounding whitespace.
- An unrecognized or free-text `meta.error` never changes the class that the status selects. The SDK only passes it through as `error_code`.
- On a domain request, a 401 that carries `error.session.refresh` first triggers one session refresh and a replay of the request. The SDK raises the exception only if the refresh fails.

For the full list of error strings, see [Error catalog](/reference/errors/).

These failures don't come from an error response:

| Failure | Exception | Message |
|---|---|---|
| Any 3xx response (the SDK never follows redirects) | `EeroAPIException` | `API error <status>: Redirect not followed: <status> -> <Location>` |
| Response body larger than 10 MiB | `EeroAPIException` | `API error <status>: Response body exceeded max size of 10485760 bytes` |
| A 2xx body that isn't valid UTF-8 | `EeroAPIException` | `API error <status>: Response body is not valid UTF-8` |
| A 2xx body that isn't valid JSON | `EeroAPIException` | `API error <status>: Invalid JSON response (<n> bytes)` |
| A 2xx body that is JSON but not an object | `EeroAPIException` | `API error <status>: Unexpected JSON response: expected an object` |
| `asyncio.TimeoutError` | `EeroTimeoutException` | `Request timed out` |
| `aiohttp.ClientError` | `EeroNetworkException` | `Network error: <aiohttp error text>` |

A redirect without a `Location` header has the message `API error <status>: Redirect not followed: <status> (no Location header)`.

### Retries

Retries happen before you see an exception. The SDK retries a GET that fails with `EeroNetworkException`, `EeroTimeoutException`, or a 5xx `EeroAPIException` up to `get_retries` times. The exception you catch comes from the last attempt. The SDK never retries writes, 4xx responses, or 429 responses.

In 8.5.3, `get_retries` reaches only the authentication module, which sends no GET requests. In practice, the SDK retries nothing. See the [`EeroClient` constructor](/reference/eero-client/#constructor).

## Messages

Exception messages never contain the response body or the request URL.

- For an error response, the message is the recognized catalog string, normalized (trimmed and lowercased). When `meta.error` is missing, empty, or free text, the message is the fixed text `unrecognised error string`.
- `EeroAPIException` and its subclasses add the prefix `API error <status>: `.
- The response body is available only as `err.envelope`. For the error string exactly as the API sent it, use `err.error_code`.

Two messages contain text that doesn't come from the error catalog:

- `EeroNetworkException` includes the `aiohttp` error text.
- A blocked redirect includes the redirect's `Location` header.

## Catching exceptions

Put subclasses before their base classes. For example, `EeroNotFoundException` and `EeroAccessDeniedException` must come before `EeroAPIException`.

```python
import asyncio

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


async def main() -> None:
    async with EeroClient() as client:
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


asyncio.run(main())
```

## Related

- [Error catalog](/reference/errors/): every API error string and its group.
- [Error handling](/guides/error-handling/): patterns for catching errors, retrying reads, and branching on `error_code`.
- [Troubleshooting](/troubleshooting/): fixes for specific error messages.
