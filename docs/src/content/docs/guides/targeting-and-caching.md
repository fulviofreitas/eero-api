---
title: Network targeting and caching
description: Control which network each EeroClient call acts on (explicit network_id, preferred network, or automatic discovery by 24 methods), pin a preferred network on multi-network accounts, and use the 60-second read cache and its refresh_cache argument.
---

Control which network each `EeroClient` call acts on, and decide when a read comes from the client's memory cache instead of the API.

Neither behavior applies to the low-level `EeroAPI`: its domain calls always take `network_id` explicitly, and it caches nothing. For details, see [Low-level API](/guides/low-level-api/).

## How a network is chosen

Every network-scoped `EeroClient` method takes an optional `network_id`. The client resolves the network in this order:

1. The `network_id` that you pass.
2. The _preferred network_, if one is set.
3. Automatic discovery: the first network that `get_networks()` returns. Only 24 methods do this.

If none of these steps produces a network, the call raises `EeroException` with the message `"No network ID provided and no preferred network set"`, and the SDK doesn't send the call's request.

### Methods that discover a network automatically

Only 24 of the 186 network-scoped methods discover a network automatically:

- **Networks:** `get_network()`, `run_speed_test()`, and `set_guest_network()`.
- **Eeros:** `get_eeros()`, `get_eero()`, and `reboot_eero()`.
- **Devices:** `get_devices()`, `get_device()`, `get_device_labels()`, `set_device_labels()`, `pause_device()`, `set_device_nickname()`, `set_device_type()`, `block_device()`, `unblock_device()`, and `update_device_via_link()`.
- **Profiles:** `get_profiles()`, `get_profile()`, `get_profile_devices()`, `create_profile()`, `delete_profile()`, `pause_profile()`, `rename_profile()`, and `set_profile_devices()`.

The other 162 methods, including the DNS, SQM, security, schedule, and LED methods, need an explicit `network_id` or a preferred network. Each method's reference entry states which rule applies; for an example, see [`get_dns_settings`](/reference/client/dns/#get_dns_settings). For the canonical list, see [Network-id resolution](/reference/eero-client/#network-id-resolution).

To make every method work without `network_id`, call `get_networks()` once at the start of your program, as most examples in these guides do.

### The preferred network

The preferred network is set in two ways:

- **Automatically.** When `get_networks()` returns at least one network and no preferred network is set, the first network becomes the preferred network. Automatic discovery calls `get_networks()`, so it has the same effect.
- **Explicitly.** [`set_preferred_network(network_id)`](/reference/eero-client/#set_preferred_network) sets it. This method is synchronous, so don't `await` it. It accepts a `str` or an `int` and stores a `str`.

To read the current value, use the `preferred_network_id` property.

The two ways differ when the session changes:

- A network that you set with `set_preferred_network()` is kept. Only `clear_auth_data()` resets it.
- A network that the client chose automatically is forgotten on `login()`, `verify()`, `logout()`, `set_session_token()`, and `clear_session_token()`, so the next call discovers the network of the new account.

The preferred network exists in memory only, and a new `EeroClient` starts without one. To remember a choice across runs, store the ID yourself and call `set_preferred_network()` after you enter the client.

### Accounts with several networks

"The first network" is whichever network the API lists first. On an account with more than one network, don't rely on it. Choose the network yourself, by name or by ID:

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

        client.set_preferred_network(id_from_url(match["url"]))  # synchronous: no await

        eeros = (await client.get_eeros()).get("data") or []
        print(f"{NETWORK_NAME}: {len(eeros)} eeros")


asyncio.run(main())
```

To act on several networks in one run, pass `network_id=` on each call instead of switching the preferred network back and forth.

Releases before 5.0.0 also had `set_preferred_network()` and `preferred_network_id` on `EeroAPI`. They were deprecated in 4.7.0 and removed in 5.0.0. The preferred network now exists only on `EeroClient`. With `EeroAPI`, pass `network_id` to each domain call. For upgrade details, see the [Migration guide](/project/migration/).

## The read cache

`EeroClient` keeps an in-memory cache of a few frequently read resources, so repeated reads within a short time don't send requests. The cache belongs to one client instance and disappears with it.

### What is cached

Exactly nine methods accept `refresh_cache=True`. Eight of them read through the cache:

- `get_account()`
- `get_networks()`
- `get_network()`
- `get_eeros()`
- `get_devices()`, except calls that use the `thread=` or `proxied_node=` filter
- `get_device()`
- `get_profiles()`
- `get_profile()`

The ninth, `get_eero()`, accepts `refresh_cache` but always calls the API.

Every other method always calls the API. This includes `get_dns_settings()` and `get_sqm_settings()`, even though they return the same network resource as `get_network()`.

### How long entries live

Entries expire after `cache_timeout` seconds, which you set on the constructor. The default is 60. For details, see [Cache lifetime](/configuration/client-options/#cache-lifetime).

### Fresh reads and invalidation

- `refresh_cache=True` fetches from the API and stores the new response in the cache.
- A write made through the same client drops the cache entries that it affects. For example, `pause_device()` drops that device's entry and the device list, so your next read after a write is fresh.
- The client doesn't see changes made elsewhere, such as in the Eero app or by another process, until the entry expires. To get the current state, such as right before a read-compare-write, pass `refresh_cache=True`.
- [`clear_cache()`](/reference/eero-client/#clear_cache) empties the whole cache. It is synchronous.
- `verify()`, `logout()`, `set_session_token()`, `clear_session_token()`, and `clear_auth_data()` clear the cache, so the client never serves data from one session to another.

The client stores and returns deep copies. If you change a dictionary that the client returned, later calls aren't affected.

### Which writes drop which entries

Each `EeroClient` write drops only the entries that it's known to affect:

| Writes | Entries dropped |
|---|---|
| Device writes: `set_device_nickname()`, `block_device()`, `unblock_device()`, `pause_device()`, `set_device_type()`, `set_device_labels()`, `add_to_blacklist()`, `remove_from_blacklist()`, and `set_device_secondary_wan_access()` | That device and the network's device list |
| `update_device_via_link()` | That device and the device list. With `profile=`, also every cached profile of the network and the profile list |
| `create_burst_reporter()` | The device list |
| `reboot_network()` | The network, its eero list, and its device list |
| Eero writes: `reboot_eero()`, `set_location()`, `set_led()`, `set_led_brightness()`, the nightlight writes, `node_action()`, `port_action()`, and `nightlight_override()` | The network's eero list |
| Profile writes: `pause_profile()`, `rename_profile()`, `delete_profile()`, `set_profile_blocked_applications()`, and the schedule and bedtime writes | That profile and the profile list |
| `set_profile_devices()` | That profile, the profile list, each device named in `device_urls`, and the device list |
| `set_profile_content_filters()` | That profile, the profile list, and the network |
| `create_profile()`, `allow_domain_for_profiles()`, `allow_cnames_for_profiles()`, and `block_domain_for_profiles()` | The profile list |
| Network settings writes, such as the network name and password, guest network, DNS, SQM, security, Thread, updates, DHCP, WPA3, power saving, dynamic DNS, subnet, WAN, and network-wide domain-filter writes, plus `run_speed_test()` | The network. `set_network_ad_block()` with `profiles=` also drops every cached profile of the network |
| `set_account_name()`, `verify_account_email()`, `verify_account_phone()`, and `set_account_consents()` | The account |

The schedule and bedtime writes and `set_profile_content_filters()` drop their entries even when the call raises, because a timeout can follow a write that the server applied.

Some writes drop nothing:

- `set_account_email()` and `set_account_phone()` only start a change, and `set_push_settings()` doesn't touch the cache, so a cached `get_account()` result can be up to `cache_timeout` seconds old after these calls. The matching `verify_account_email()` or `verify_account_phone()` call drops the account entry.
- `set_profile_devices()` doesn't know which devices it removed from the profile, so the cached entries of those devices stay until they expire.
- Writes to resources that the client never caches, such as reservations, forwards, invites, power-saving schedules, and backup access points, drop nothing.

After a write whose effect you need to see right away, read with `refresh_cache=True` instead of relying on invalidation:

```python title="read_after_write.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        await client.set_push_settings({"networkOffline": True})
        account = await client.get_account(refresh_cache=True)
        print(account["meta"])


asyncio.run(main())
```

The following polling loop sends at most one device-list request every 120 seconds:

```python title="poll_devices.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient(cache_timeout=120) as client:
        for _ in range(3):
            devices = (await client.get_devices()).get("data") or []  # at most one request per 120 s
            online = sum(1 for d in devices if d.get("connected"))
            print(f"{online} devices online")
            await asyncio.sleep(60)


asyncio.run(main())
```

## Rate limits

The Eero cloud doesn't publish its rate limits. Plan for about 100 requests a minute per account, and spread polling out. When you exceed the limit, the SDK raises `EeroRateLimitException`; it never waits and retries by itself. For handling, see [Rate limits in Error handling](/guides/error-handling/#rate-limits).

To stay under the limit, follow these practices:

- Keep one long-lived `EeroClient` instead of creating one for each request, so that calls share the cache.
- Fetch lists once and search them in memory, instead of reading items one at a time.
- Raise `cache_timeout` for monitoring loops.
- Run only a small number of independent reads concurrently.

## Related

- [Networks](/guides/networks/): list networks and get network IDs.
- [Client options](/configuration/client-options/): set `cache_timeout` and other constructor options.
- [`EeroClient` reference](/reference/eero-client/#cache): exact cache semantics.
