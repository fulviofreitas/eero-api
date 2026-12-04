---
title: Client options
description: Every EeroClient and EeroAPI constructor option explained, including the cache TTL, the User-Agent, GET retries and a shared aiohttp session, with the exact scope of each option in version 8.5.3, timeouts and request limits.
---

`EeroClient` and `EeroAPI` take the same constructor options, except `cache_timeout`, which only `EeroClient` has. None of them is required: `EeroClient()` is a complete, sensible configuration.

```python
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

The options after `*` are keyword-only. The full table is on the [EeroClient reference](/reference/eero-client/#constructor).

## Options at a glance

| Option | Default | What it controls | Details |
|---|---|---|---|
| `session` | `None` | The `aiohttp` session used for requests | [Sharing an HTTP session](#sharing-an-http-session) |
| `cookie_file` | `None` | Path of the credential file | [Session persistence](/configuration/session-persistence/) |
| `use_keyring` | `True` | Whether to store the token in the OS keyring | [Session persistence](/configuration/session-persistence/) |
| `cache_timeout` | `60` | Cache lifetime in seconds (`EeroClient` only) | [Cache lifetime](#cache-lifetime) |
| `user_agent` | `None` | The `User-Agent` header | [User-Agent](#user-agent) |
| `get_retries` | `0` | Extra attempts for failed GET requests | [Retries](#retries) |
| `accept_language` | `"en-US"` | The `X-Accept-Language` header | [Language and legacy cookie](#language-and-legacy-cookie) |
| `send_legacy_cookie` | `True` | Whether to send the token as a legacy cookie too | [Language and legacy cookie](#language-and-legacy-cookie) |

There is no `timeout`, `config_path` or `session_token` option. Passing one raises `TypeError`.

:::caution[Three options apply only to authentication requests in 8.5.3]
`get_retries`, `accept_language` and `send_legacy_cookie` are applied only to the authentication module's own requests: login, verification, resending the code, logout and session refresh. They do not reach the domain calls, which are all the data reads and writes such as `get_devices()` or `set_sqm()`.

In practice, every data request in 8.5.3:

- is never retried, whatever `get_retries` is set to
- sends `X-Accept-Language: en-US`
- sends the legacy `s=` cookie.

Only `user_agent` applies to every request. The parameter docstrings in the source say "every request", which overstates this. Do not rely on these three options for data calls until a release changes the behaviour.
:::

## Cache lifetime

`cache_timeout` sets how long, in seconds, `EeroClient` serves account, network, eero, device and profile reads from memory. The default is 60.

```python
from eero import EeroClient

interactive = EeroClient()                 # 60 s: fine for scripts and CLIs
poller = EeroClient(cache_timeout=300)     # 5 min: a monitoring loop polling every few minutes
```

A longer lifetime means fewer requests and staler data. You can always force a fresh read with `refresh_cache=True` on the cached methods. The constant `eero.const.CACHE_TIMEOUT` exists but the client does not read it: the constructor argument is the only setting. See [Network targeting and caching](/guides/targeting-and-caching/#the-read-cache).

## User-Agent

Every request carries a `User-Agent` header. The Eero cloud uses it to decide which app version is calling, and therefore which capabilities to advertise in its responses.

| Value | Meaning |
|---|---|
| `None` (default) | `eero.const.DEFAULT_USER_AGENT`, a current mobile-app identifier |
| `eero.const.LEGACY_USER_AGENT` | An older app identifier. Use it to reproduce the older, lower-capability responses |
| Any other string | Sent as given |

```python
from eero import EeroClient
from eero.const import LEGACY_USER_AGENT

client = EeroClient(user_agent=LEGACY_USER_AGENT)
```

Change this only for a reason, such as matching the responses an older release saw. If the cloud ever rejects the client version, the SDK raises `EeroClientBlockedException`.

The value must be printable ASCII with no CR or LF. Otherwise the constructor raises `EeroValidationException`; in 8.5.3 the check misses a single trailing newline, so strip values read from files or the environment.

## Retries

`get_retries` is the number of **extra** attempts for a GET that fails with a network error, a timeout or a 5xx response. The SDK waits a fixed 0.5 s between attempts. The default, `0`, disables retrying.

Some things are never retried, whatever the setting:

- writes (POST, PUT, DELETE, PATCH)
- 4xx responses, including 429 rate limits.

As the caution above explains, in 8.5.3 `get_retries` reaches only authentication requests. Those are all POSTs, so in practice no request is retried at all. For data reads, retry in your own code. [Error handling](/guides/error-handling/#retrying-reads) has a pattern that also honours the server's `Retry-After` hint.

## Language and legacy cookie

- `accept_language` is sent as the `X-Accept-Language` header. It must be printable ASCII with no CR or LF.
- `send_legacy_cookie=True` also sends the session token as an `s=<token>` cookie alongside the `X-User-Token` header. It is a compatibility setting and is expected to be removed in a future major version.

Both reach only authentication requests in 8.5.3.

## Sharing an HTTP session

By default the client creates its own `aiohttp.ClientSession` on entry and closes it on exit. Its cookie jar is a `DummyCookieJar`, so response cookies are never stored.

To share one connection pool across your application, pass your own session. The SDK never closes a session you pass in, so its lifetime is yours to manage:

```python title="shared_session.py"
import asyncio

import aiohttp

from eero import EeroClient


async def main() -> None:
    async with aiohttp.ClientSession() as http:
        async with EeroClient(session=http) as client:
            eeros = await client.get_eeros()
            print(eeros["meta"])
        # `http` is still open here and can be used for other requests.


asyncio.run(main())
```

The session token is never written to the session's cookie jar, so sharing a session does not spread the credential to your other requests.

## Timeouts

Each request uses `aiohttp.ClientTimeout(total=30, sock_read=10)`: 30 seconds overall and at most 10 seconds waiting for each piece of the response body. A request that exceeds either raises `EeroTimeoutException`.

There is no constructor option to change this. The data-usage reads, such as [`get_data_usage()`](/reference/client/data-usage/#get_data_usage), accept a keyword-only `timeout=` for their potentially large responses:

```python
import aiohttp

usage = await client.get_data_usage(
    network_id="YOUR-NETWORK-ID",
    start="2026-11-01T00:00:00Z",
    end="2026-11-08T00:00:00Z",
    cadence="daily",
    timeout=aiohttp.ClientTimeout(total=60),
)
```

## Response size limit

Response bodies larger than `eero.const.MAX_RESPONSE_BYTES` (10 MiB) are rejected with `EeroAPIException`. Normal responses are far smaller. The limit protects your process from unbounded memory use.

## Lifecycle without `async with`

`async with` is the recommended way to use a client. If your framework gives you separate startup and shutdown hooks, call the methods yourself:

```python
client = EeroClient()
await client.__aenter__()   # creates the HTTP session and loads stored credentials
...
await client.close()        # releases the session the client created
```

`close()` is safe to call more than once. The same instance can be entered again later and gets a fresh HTTP session.
