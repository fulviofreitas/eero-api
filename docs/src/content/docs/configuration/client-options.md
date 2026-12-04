---
title: Client options
description: Configure EeroClient and EeroAPI constructor options (cache lifetime, User-Agent, GET retries, language, legacy cookie, and a shared aiohttp session), including which requests each option reaches in 8.5.3, plus fixed timeouts and response size limits.
---

Tune the cache lifetime, the `User-Agent` header, retries, and the HTTP session that the SDK uses. All options are optional: `EeroClient()` is a complete configuration.

`EeroClient` and `EeroAPI` take the same constructor options, except `cache_timeout`, which only `EeroClient` has. The options after `*` are keyword-only.

```python title="Signature"
EeroClient(
    session=None,             # Optional[aiohttp.ClientSession]
    cookie_file=None,         # Optional[str]
    use_keyring=True,         # bool
    cache_timeout=60,         # int, seconds (EeroClient only)
    *,
    send_legacy_cookie=True,  # bool
    accept_language="en-US",  # str
    user_agent=None,          # Optional[str]
    get_retries=0,            # int
)
```

For types and full descriptions, see the [`EeroClient` constructor reference](/reference/eero-client/#constructor).

## Options at a glance

| Option | Default | What it controls | Details |
|---|---|---|---|
| `session` | `None` | The `aiohttp` session for requests | [Share an HTTP session](#share-an-http-session) |
| `cookie_file` | `None` | The path of the credential file | [Session persistence](/configuration/session-persistence/) |
| `use_keyring` | `True` | Whether to store the session token in the OS keyring | [Session persistence](/configuration/session-persistence/) |
| `cache_timeout` | `60` | The cache lifetime in seconds (`EeroClient` only) | [Cache lifetime](#cache-lifetime) |
| `user_agent` | `None` | The `User-Agent` header | [User-Agent](#user-agent) |
| `get_retries` | `0` | Extra attempts for failed GET requests | [Retries](#retries) |
| `accept_language` | `"en-US"` | The `X-Accept-Language` header | [Language and legacy cookie](#language-and-legacy-cookie) |
| `send_legacy_cookie` | `True` | Whether to also send the session token as a legacy cookie | [Language and legacy cookie](#language-and-legacy-cookie) |

There is no `timeout`, `config_path`, or `session_token` option. Passing one raises `TypeError`.

:::caution[Three options apply only to authentication requests in 8.5.3]
`get_retries`, `accept_language`, and `send_legacy_cookie` apply only to the authentication module's own requests: login, verification, resending the code, logout, and session refresh. They don't reach domain calls, which are all data reads and writes, such as `get_devices()` or `set_sqm()`.

As a result, every data request in 8.5.3 behaves as follows, whatever you set:

- It is never retried.
- It sends `X-Accept-Language: en-US`.
- It sends the legacy `s=` cookie.

Only `user_agent` applies to every request. The parameter docstrings in the source say "every request", which overstates the scope. Don't rely on these three options for data calls until a release changes this behavior.
:::

## Cache lifetime

`cache_timeout` sets how long, in seconds, `EeroClient` serves account, network, eero, device, and profile reads from memory. The default is `60`.

```python title="cache_lifetime.py"
from eero import EeroClient

interactive = EeroClient()              # 60 seconds: suits scripts and CLIs
poller = EeroClient(cache_timeout=300)  # 5 minutes: suits a loop that polls every few minutes
```

Choose a value that matches how your program reads:

| Workload | Suggested `cache_timeout` |
|---|---|
| Interactive CLI or one-off script | `60`, the default |
| Dashboard with a manual refresh button | `30` to `60` |
| Background monitoring or polling loop | `180` to `300` |
| Bulk reporting across many networks | `300` or more, with `refresh_cache=True` only on reads that must be current |

Whatever the lifetime, pass `refresh_cache=True` on a read that follows a write, because not every write drops the cache entry that it changes. For the list, see [Which writes drop which entries](/guides/targeting-and-caching/#which-writes-drop-which-entries).

A longer lifetime means fewer requests and older data. To force a fresh read, pass `refresh_cache=True` to a cached method. The constant `eero.const.CACHE_TIMEOUT` exists, but the client doesn't read it; the constructor argument is the only setting. For details, see [The read cache](/guides/targeting-and-caching/#the-read-cache).

## User-Agent

Every request includes a `User-Agent` header. The Eero cloud uses it to decide which app version is calling, and therefore which capabilities to advertise in its responses.

- **`None` (default):** the SDK sends `eero.const.DEFAULT_USER_AGENT`, a current mobile-app identifier.
- **`eero.const.LEGACY_USER_AGENT`:** an older app identifier. Use it to reproduce the older, lower-capability responses.
- **Any other string:** the SDK sends it as given.

```python title="legacy_user_agent.py"
from eero import EeroClient
from eero.const import LEGACY_USER_AGENT

client = EeroClient(user_agent=LEGACY_USER_AGENT)
```

Change this value only for a specific reason, such as matching the responses that an older release received. If the cloud rejects the client version, the SDK raises `EeroClientBlockedException`.

The value must be printable ASCII with no carriage return (CR) or line feed (LF). Otherwise, the constructor raises `EeroValidationException`. In 8.5.3, the check misses a single trailing newline, so strip values that you read from files or environment variables.

## Retries

`get_retries` is the number of **extra** attempts for a GET request that fails with a network error, a timeout, or a 5xx response. The SDK waits a fixed 0.5 seconds between attempts. The default, `0`, turns off retries.

The SDK never retries these, whatever the setting:

- Writes: POST, PUT, DELETE, and PATCH requests.
- 4xx responses, including 429 rate-limit responses.

In 8.5.3, `get_retries` reaches only authentication requests, as the earlier caution explains. Those are all POST requests, so in practice the SDK retries no request at all. To retry data reads, retry in your own code. For a pattern that also honors the server's `Retry-After` hint, see [Retrying reads](/guides/error-handling/#retrying-reads).

## Language and legacy cookie

- **`accept_language`** is the value of the `X-Accept-Language` header. It must be printable ASCII with no CR or LF.
- **`send_legacy_cookie=True`** also sends the session token as an `s=<token>` cookie, in addition to the `X-User-Token` header. It is a compatibility setting, and a future major version is expected to remove it.

In 8.5.3, both options reach only authentication requests.

## Share an HTTP session

By default, the client creates its own `aiohttp.ClientSession` when you enter it and closes that session when you exit. The session's cookie jar is a `DummyCookieJar`, so the SDK never stores response cookies.

To share one connection pool across your application, pass your own session. The SDK never closes a session that you pass in, so you manage its lifetime:

```python title="shared_session.py"
import asyncio

import aiohttp

from eero import EeroClient


async def main() -> None:
    async with aiohttp.ClientSession() as http:
        async with EeroClient(session=http) as client:
            eeros = await client.get_eeros()
            print(eeros["meta"])
        # `http` is still open here, and you can use it for other requests.


asyncio.run(main())
```

The SDK never writes the session token to the session's cookie jar, so sharing a session doesn't expose the token to your other requests.

## Timeouts

Each request uses `aiohttp.ClientTimeout(total=30, sock_read=10)`: at most 30 seconds in total, and at most 10 seconds of waiting for each chunk of the response body. A request that exceeds either limit raises `EeroTimeoutException`.

No constructor option changes these limits. The data-usage reads, such as [`get_data_usage()`](/reference/client/data-usage/#get_data_usage), accept a keyword-only `timeout=` argument because their responses can be large:

```python title="data_usage_timeout.py"
import asyncio

import aiohttp

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        usage = await client.get_data_usage(
            network_id="YOUR-NETWORK-ID",
            start="2026-11-01T00:00:00Z",
            end="2026-11-08T00:00:00Z",
            cadence="daily",
            timeout=aiohttp.ClientTimeout(total=60),
        )
        print(usage["meta"])


asyncio.run(main())
```

## Response size limit

The SDK rejects response bodies larger than `eero.const.MAX_RESPONSE_BYTES` (10 MiB) with `EeroAPIException`. Normal responses are much smaller. The limit protects your process from unbounded memory use.

## Lifecycle without `async with`

`async with` is the recommended way to use a client. If your framework provides separate startup and shutdown hooks, call the lifecycle methods yourself:

```python title="manual_lifecycle.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    client = EeroClient()
    await client.__aenter__()  # creates the HTTP session and loads stored credentials
    try:
        print((await client.get_eeros())["meta"])
    finally:
        await client.close()   # releases the HTTP session that the client created


asyncio.run(main())
```

You can call `close()` more than once safely. You can enter the same instance again later, and it gets a new HTTP session.

## Related

- [Session persistence](/configuration/session-persistence/): `use_keyring` and `cookie_file` in detail.
- [Network targeting and caching](/guides/targeting-and-caching/): how the cache and the preferred network work.
- [Error handling](/guides/error-handling/): timeouts, rate limits, and retry patterns.
