---
title: Error handling
description: Catch eero-api exceptions correctly, branch on error codes, handle rate limits and expired sessions, and retry failed reads with backoff while never retrying writes.
---

Every failure the SDK raises is a subclass of `EeroException`. This page shows how to catch them, which ones are worth retrying, and why writes must never be retried. The full class list, attributes and mapping rules are on the [Exceptions reference](/reference/exceptions/).

## The classes you will meet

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

:::caution[Rate-limit and validation errors are not API errors]
`EeroRateLimitException` and `EeroValidationException` derive directly from `EeroException`, not from `EeroAPIException`. An `except EeroAPIException` handler does not catch a 429. Catch them explicitly, or catch `EeroException` as a final fallback.
:::

## Catching exceptions

List specific classes before general ones, and finish with `EeroException`:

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

### What an exception carries

| Attribute | On | Use it for |
|---|---|---|
| `message` | every class | Human-readable text. It never contains the response body |
| `error_code` | every class | The API's error string (`meta.error`) exactly as sent, or `None`. Branch on this, not on `message` |
| `envelope` | every class | The parsed error body, or `None` |
| `status_code` | `EeroAPIException` and its subclasses, `EeroAuthenticationException`, `EeroRateLimitException` | The HTTP status |
| `retry_after` | `EeroRateLimitException` | Seconds to wait, from the `Retry-After` header, or `None` |
| `field` | `EeroValidationException` | The rejected argument |

`status_code` does not exist on `EeroException`, `EeroNetworkException`, `EeroTimeoutException` or `EeroValidationException`. When one handler covers several classes, read it with `getattr(err, "status_code", None)`.

When the API rejects a request with details, they are in `envelope`, exactly as sent. Log the envelope when you investigate a rejected request.

## Authentication errors

`EeroAuthenticationException` means there is no usable session:

- you called a method before logging in, or before entering the client with `async with`
- the session expired and could not be refreshed
- the API answered 401.

A 401 always maps to this class, whatever the error string says. When the API asks for a session refresh, the SDK refreshes once and replays the request, and raises only if the refresh fails. Recovery means logging in again. See [Authentication](/configuration/authentication/).

`EeroAccessDeniedException` (403) is different: the session is valid but this account may not perform the action. Stored credentials are kept, and logging in again does not help.

## Validation errors

`EeroValidationException` is raised in two places:

- **Before any request**, when the SDK rejects an argument: an empty ID, a malformed DNS server address, too many DNS servers, a header value with control characters. Nothing is sent. `field` names the argument.
- **By the API**, for an HTTP 400 that carries a validation error string. `field` is `"request"` and the details are in `envelope`.

Both are bugs in the calling code or its input. Fix the input; do not retry.

## Rate limits

The Eero cloud does not publish its limits. Plan for roughly 100 requests a minute per account. When you exceed the limit, the SDK raises `EeroRateLimitException`. It does not wait or retry for you.

`retry_after` holds the server's `Retry-After` hint in seconds when it sent one, capped at 86400 (one day). It is `None` when the header was missing or unreadable.

The best response to a rate limit is to make fewer requests: share one `EeroClient` so its cache is used, fetch lists instead of single items, and lengthen polling intervals. See [Network targeting and caching](/guides/targeting-and-caching/#rate-limits).

## Retrying reads

Retry only reads, and only for failures that can succeed on a second attempt:

| Failure | Retry a read? |
|---|---|
| `EeroNetworkException`, `EeroTimeoutException` | Yes, with backoff |
| `EeroAPIException` with a 5xx `status_code` | Yes, with backoff |
| `EeroRateLimitException` | Yes, after `retry_after` if given, else a long backoff |
| `EeroAuthenticationException` | No. Log in again |
| `EeroValidationException`, `EeroNotFoundException`, `EeroAccessDeniedException`, `EeroPremiumRequiredException`, `EeroFeatureUnavailableException` | No. Repeating gives the same answer |

The `get_retries` constructor option does not cover data reads in version 8.5.3 (see [Client options](/configuration/client-options/#retries)), so do this in your own code:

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

`EeroAPIException` subclasses such as `EeroNotFoundException` have 4xx statuses, so the helper re-raises them at once. A `retry_after` longer than `max_delay` is shortened here; if you want to honour long waits, raise instead and reschedule the work.

## Never retry writes

:::danger[A failed write is not a safe write to repeat]
Do not retry a write automatically, whatever the exception. A timeout or a 5xx can arrive **after** the API has accepted the change. Several writes restart one eero or the whole mesh a few minutes after they are accepted, so a retry can queue a second restart, and a burst of them can keep the network from settling.
:::

When a write fails:

1. Read the current state with a fresh read (`refresh_cache=True`, or a method that is never cached).
2. If the change is already there, you are done.
3. Otherwise, decide in your code, or with a person, whether to try once more, later.

The same check applies after a write that **succeeds**. A 200 means the request was accepted; the API is known to accept some requests that change nothing. Confirm by reading back. See [Network settings](/guides/network-settings/#the-safe-write-pattern).

## Errors when logging out

`logout()` clears the local session even when the server call fails, with two exceptions: a rate limit or a validation error is raised and the local token is kept, because the session may still be valid on the server. Try again later. See [Authentication](/configuration/authentication/).
