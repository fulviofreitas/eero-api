---
title: Network targeting and caching
description: How EeroClient decides which network a call acts on, when it auto-discovers one, how to pin a preferred network on multi-network accounts, and how its 60-second read cache works.
---

This page explains two behaviours of `EeroClient` that are easy to miss: how a call picks its network when you do not pass `network_id`, and which reads are served from memory. Neither applies to the low-level `EeroAPI`, where every domain call takes `network_id` explicitly and nothing is cached. See [Low-level API](/guides/low-level-api/).

## How a network is chosen

Every network-scoped `EeroClient` method takes an optional `network_id`. The client resolves it in this order:

1. The `network_id` you pass.
2. The **preferred network**, if one is set.
3. **Auto-discovery**: the first network returned by `get_networks()`. Only some methods do this.

If none of these produces a network, the call raises `EeroException` with the message `"No network ID provided and no preferred network set"`. The call's own request is never sent.

### Only some methods auto-discover

Most methods skip step 3. Only 24 of the 184 network-scoped methods auto-discover a network, among them:

- `get_network()`, `get_eeros()`, `get_eero()`, `get_devices()`, `get_device()`
- the profile read and management methods, such as `get_profiles()`, `create_profile()` and `pause_profile()`
- the device writes, such as `pause_device()`, `block_device()` and `set_device_nickname()`
- `reboot_eero()`, `run_speed_test()` and `set_guest_network()`.

Every other method that takes a `network_id`, including the DNS, SQM, security, schedule and LED methods, needs an explicit `network_id` or a preferred network. Each method's reference entry states which rule applies, for example [`get_dns_settings`](/reference/client/dns/#get_dns_settings).

The simplest way to make every method work without `network_id` is to call `get_networks()` once at the start, as most examples in these guides do.

### The preferred network

The preferred network is set in two ways:

- **Automatically.** When `get_networks()` returns at least one network and no preferred network is set, the first network becomes the preferred network. Auto-discovery calls `get_networks()`, so it has the same effect.
- **Explicitly.** [`set_preferred_network(network_id)`](/reference/eero-client/#set_preferred_network) sets it. This method is synchronous; do not `await` it. It accepts a `str` or an `int`, and stores a `str`.

Read the current value from the `preferred_network_id` property.

The two differ on session changes. A network chosen with `set_preferred_network()` is kept. A network picked automatically is forgotten on `login()`, `verify()`, `logout()`, `set_session_token()` and `clear_session_token()`, so the next call discovers the network of the new account.

The preferred network lives in memory only. A new `EeroClient` starts without one. If your application needs to remember a choice, store the ID yourself and call `set_preferred_network()` after entering the client.

### Accounts with several networks

"The first network" is whatever the API lists first. On an account with more than one network, relying on it is fragile: pick the network yourself, by name or by ID.

```python title="pick_network.py"
import asyncio
from typing import Any

from eero import EeroClient, id_from_url

NETWORK_NAME = "Cabin"


def network_list(response: dict[str, Any]) -> list[dict[str, Any]]:
    data = response.get("data") or {}
    if isinstance(data, list):
        return data
    items = data.get("networks") or data.get("data") or []
    if isinstance(items, dict):
        items = items.get("data") or []
    return items if isinstance(items, list) else []


async def main() -> None:
    async with EeroClient() as client:
        networks = network_list(await client.get_networks())
        match = next((n for n in networks if n.get("name") == NETWORK_NAME), None)
        if match is None:
            print(f"No network named {NETWORK_NAME!r}")
            return

        client.set_preferred_network(id_from_url(match["url"]))   # sync: no await

        eeros = (await client.get_eeros()).get("data") or []
        print(f"{NETWORK_NAME}: {len(eeros)} eeros")


asyncio.run(main())
```

To act on several networks in one run, pass `network_id=` on each call instead of switching the preferred network back and forth.

:::note
Releases before 5.0.0 also had `set_preferred_network()` and `preferred_network_id` on `EeroAPI`. They were deprecated in 4.7.0 and removed in 5.0.0. The preferred network now exists only on `EeroClient`; with `EeroAPI`, pass `network_id` to each domain call.
:::

## The read cache

`EeroClient` keeps an in-memory cache of a few frequently read resources, so repeated reads within a short window cost no requests. The cache belongs to one client instance and disappears with it.

### What is cached

Exactly these nine methods read through the cache, and each accepts `refresh_cache=True` to skip it:

| Method | Cached |
|---|---|
| `get_account()` | Yes |
| `get_networks()` | Yes |
| `get_network()` | Yes |
| `get_eeros()` | Yes |
| `get_devices()` | Yes, except calls with the `thread=` or `proxied_node=` filters |
| `get_device()` | Yes |
| `get_profiles()` | Yes |
| `get_profile()` | Yes |
| `get_eero()` | No. It accepts `refresh_cache` but always calls the API |

Every other method always calls the API. That includes `get_dns_settings()` and `get_sqm_settings()`, even though they return the same network resource as `get_network()`.

### How long entries live

Entries expire after `cache_timeout` seconds, set on the constructor. The default is 60. See [Client options](/configuration/client-options/#cache-lifetime).

```python
from eero import EeroClient

client = EeroClient(cache_timeout=300)   # five minutes
```

### Fresh reads and invalidation

- `refresh_cache=True` fetches from the API and stores the new response.
- Writes made through the same client drop the cache entries they affect. For example, `pause_device()` drops that device's entry and the device list. Your next read after a write is therefore fresh.
- Changes made elsewhere, in the Eero app or by another process, are not seen until the entry expires. Pass `refresh_cache=True` when you need the current state, such as just before a read-compare-write.
- [`clear_cache()`](/reference/eero-client/#clear_cache) empties the whole cache. It is synchronous.
- `verify()`, `logout()`, `set_session_token()` and `clear_session_token()` clear the cache, so data from one session is never served to another.

The client stores and returns deep copies. Changing a dictionary you got back cannot affect what later calls return.

```python title="poll_devices.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient(cache_timeout=120) as client:
        for _ in range(3):
            devices = (await client.get_devices()).get("data") or []   # at most one request per 120 s
            online = sum(1 for d in devices if d.get("connected"))
            print(f"{online} devices online")
            await asyncio.sleep(60)


asyncio.run(main())
```

## Rate limits

The Eero cloud does not publish its rate limits. Plan for roughly 100 requests a minute per account, and spread polling out. When the limit is hit the SDK raises `EeroRateLimitException`; it never waits and retries by itself. See [Error handling](/guides/error-handling/#rate-limits).

Ways to stay under the limit:

- Keep one long-lived `EeroClient` instead of creating one per request, so the cache is shared.
- Fetch lists once and search them in memory, instead of reading items one by one.
- Raise `cache_timeout` for monitoring loops.
- Run independent reads concurrently only in small numbers.
