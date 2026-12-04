---
title: Error handling
description: Catch eero-api exceptions in the right order, branch on error_code, handle rate limits, validation errors, and expired sessions, and retry failed reads with backoff while never retrying writes.
---

Catch the exceptions that eero-api raises, decide which failures to retry, and recover safely from failed writes.

Every exception that the SDK raises is a subclass of `EeroException`. For the full class list, attributes, and mapping rules, see the [Exceptions reference](/reference/exceptions/).

## Exception classes

```text
EeroException
├── EeroAuthenticationException     no session, expired session, HTTP 401
├── EeroRateLimitException          HTTP 429 or a rate-limit error string
├── EeroNetworkException            connection failed (aiohttp.ClientError)
├── EeroTimeoutException            the request timed out
├── EeroValidationException         an argument was rejected, locally or by the API
└── EeroAPIException                any other error response
    ├── EeroAccessDeniedException       HTTP 403 with error.access.denied
    ├── EeroClientBlockedException      this client version is rejected
    ├── EeroNotFoundException           HTTP 404
    ├── EeroPremiumRequiredException    needs an Eero Plus subscription
    └── EeroFeatureUnavailableException not available on this device or network
```

:::caution[Rate-limit and validation errors aren't API errors]
`EeroRateLimitException` and `EeroValidationException` derive directly from `EeroException`, not from `EeroAPIException`. An `except EeroAPIException` handler doesn't catch an HTTP 429 response. Catch these classes explicitly, or catch `EeroException` as a final fallback.
:::

## Catch exceptions

List specific classes before general ones, and end with `EeroException`:

```python title="handle_errors.py"
import asyncio

from eero import (
    EeroAPIException,
    EeroAuthenticationException,
    EeroClient,
    EeroException,
    EeroNetworkException,
    EeroNotFoundException,
    EeroPremiumRequiredException,
    EeroRateLimitException,
    EeroTimeoutException,
    EeroValidationException,
)


async def main() -> None:
    async with EeroClient() as client:
        try:
            devices = (await client.get_devices()).get("data") or []
            print(f"{len(devices)} devices")
        except EeroAuthenticationException:
            print("Not logged in, or the session has expired. Log in again.")
        except EeroRateLimitException as err:
            print(f"Rate limited. The server suggests waiting {err.retry_after} seconds.")
        except EeroValidationException as err:
            print(f"Rejected argument {err.field!r}: {err.message}")
        except EeroNotFoundException:
            print("The API answered 404 for this network or resource.")
        except EeroPremiumRequiredException:
            print("This feature needs an Eero Plus subscription.")
        except (EeroNetworkException, EeroTimeoutException) as err:
            print(f"Could not reach the Eero cloud: {err}")
        except EeroAPIException as err:
            print(f"API error {err.status_code}: {err.error_code}")
        except EeroException as err:
            print(f"Failed: {err}")


asyncio.run(main())
```

### Exception attributes

| Attribute | Available on | Use it for |
|---|---|---|
| `message` | Every class | Human-readable text. It never contains the response body |
| `error_code` | Every class | The API's error string (`meta.error`) exactly as sent, or `None`. Branch on this value, not on `message` |
| `envelope` | Every class | The parsed error body, or `None` |
| `status_code` | `EeroAPIException` and its subclasses, `EeroAuthenticationException`, and `EeroRateLimitException` | The HTTP status code |
| `retry_after` | `EeroRateLimitException` | The number of seconds to wait, from the `Retry-After` header, or `None` |
| `field` | `EeroValidationException` | The name of the rejected argument |

`EeroException`, `EeroNetworkException`, `EeroTimeoutException`, and `EeroValidationException` have no `status_code` attribute. When one handler covers several classes, read it with `getattr(err, "status_code", None)`.

When the API rejects a request with details, `envelope` holds them exactly as sent. Log `envelope` when you investigate a rejected request.

## Authentication errors

`EeroAuthenticationException` means that there is no usable session. It occurs in these cases:

- You called a method before you logged in, or before you entered the client with `async with`.
- The session expired and the SDK couldn't refresh it.
- The API answered with HTTP 401.

The SDK maps every 401 response to this class, whatever the error string says. When the API asks for a session refresh, the SDK refreshes once and replays the request, and raises only if the refresh fails. To recover, log in again. For the steps, see [Recover from an expired session](/configuration/authentication/#recover-from-an-expired-session).

`EeroAccessDeniedException` (HTTP 403) is different: the session is valid, but this account isn't allowed to perform the action. The SDK keeps the stored credentials, and logging in again doesn't help.

## Validation errors

The SDK raises `EeroValidationException` in two cases:

- **Before any request,** when the SDK rejects an argument, such as an empty ID, a malformed DNS server address, too many DNS servers, or a header value with control characters. The SDK sends nothing, and `field` names the argument.
- **After an API response,** for an HTTP 400 response that carries a validation error string. `field` is `"request"`, and `envelope` holds the details.

Both cases indicate a bug in the calling code or its input. Fix the input; don't retry.

## Rate limits

The Eero cloud doesn't publish its limits. Plan for about 100 requests a minute per account. When you exceed the limit, the SDK raises `EeroRateLimitException`. It doesn't wait or retry for you.

`retry_after` holds the server's `Retry-After` value in seconds, capped at 86400 (one day). It is `None` when the header was missing or couldn't be read.

The best response to a rate limit is to send fewer requests. Share one `EeroClient` so that calls use its cache, fetch lists instead of single items, and increase polling intervals. For details, see [Rate limits in Network targeting and caching](/guides/targeting-and-caching/#rate-limits).

## Retrying reads

Retry only reads, and only for failures that can succeed on a later attempt:

- **`EeroNetworkException` and `EeroTimeoutException`:** retry with backoff.
- **`EeroAPIException` with a 5xx `status_code`:** retry with backoff.
- **`EeroRateLimitException`:** retry after `retry_after` seconds if the server sent a value; otherwise, retry after a long backoff.
- **`EeroAuthenticationException`:** don't retry. Log in again.
- **`EeroValidationException`, `EeroNotFoundException`, `EeroAccessDeniedException`, `EeroPremiumRequiredException`, and `EeroFeatureUnavailableException`:** don't retry. A repeated request gets the same answer.

In 8.5.3, the `get_retries` constructor option doesn't cover data reads (see [Retries](/configuration/client-options/#retries)), so retry in your own code:

```python title="retry_reads.py"
import asyncio
import random
from typing import Any, Awaitable, Callable

from eero import (
    EeroAPIException,
    EeroClient,
    EeroNetworkException,
    EeroRateLimitException,
    EeroTimeoutException,
)


async def retry_read(
    read: Callable[[], Awaitable[dict[str, Any]]],
    attempts: int = 4,
    base_delay: float = 2.0,
    max_delay: float = 120.0,
) -> dict[str, Any]:
    """Call a read-only coroutine factory, retrying transient failures.

    Use this for reads only. Never wrap a write in it.
    """
    for attempt in range(1, attempts + 1):
        try:
            return await read()
        except EeroRateLimitException as err:
            if attempt == attempts:
                raise
            delay = err.retry_after if err.retry_after is not None else base_delay * 2**attempt
        except (EeroNetworkException, EeroTimeoutException):
            if attempt == attempts:
                raise
            delay = base_delay * 2 ** (attempt - 1)
        except EeroAPIException as err:
            status = err.status_code or 0
            if status < 500 or attempt == attempts:
                raise
            delay = base_delay * 2 ** (attempt - 1)

        delay = min(delay, max_delay) + random.uniform(0, 1)
        print(f"Attempt {attempt} failed; retrying in {delay:.1f} s")
        await asyncio.sleep(delay)

    raise AssertionError("unreachable")


async def main() -> None:
    async with EeroClient() as client:
        response = await retry_read(lambda: client.get_eeros(refresh_cache=True))
        print(f"{len(response.get('data') or [])} eeros")


asyncio.run(main())
```

`EeroAPIException` subclasses such as `EeroNotFoundException` have 4xx status codes, so the helper raises them again immediately. The helper shortens a `retry_after` value that is longer than `max_delay`. To honor long waits instead, raise the exception and reschedule the work.

## Never retry writes

:::danger[Don't repeat a failed write automatically]
Don't retry a write automatically, whatever the exception. A timeout or a 5xx response can arrive **after** the API has accepted the change. Several writes restart one eero (access point) or the whole mesh a few minutes after the API accepts them. A retry can queue a second restart, and a series of restarts can keep the network from recovering.
:::

When a write fails, follow these steps:

1. Read the current state with a fresh read: pass `refresh_cache=True`, or use a method that is never cached.
2. If the change is already there, stop.
3. Otherwise, decide in your code, or with a person, whether to try once more later.

Apply the same check after a write that **succeeds**. HTTP 200 means that the API accepted the request, and the API is known to accept some requests that change nothing. Confirm the change by reading it back. For details, see [The safe write pattern](/guides/network-settings/#the-safe-write-pattern).

## Errors when logging out

`logout()` clears the local session even when the server call fails, with two exceptions. A rate-limit error or a validation error propagates, and the SDK keeps the local session token, because the session might still be valid on the server. Try again later. For details, see [End a session](/configuration/authentication/#end-a-session).

## Related

- [Exceptions reference](/reference/exceptions/): every class and attribute.
- [Error catalog](/reference/errors/): the API error strings and how the SDK maps them.
- [Troubleshooting](/troubleshooting/): fixes for common errors.
