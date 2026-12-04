---
title: Networks
description: List the Eero networks an account owns or administers, extract network IDs, read a single network, run and read speed tests, and rename or reboot a network safely with eero-api.
---

A **network** is one Eero mesh: its eero nodes, the devices connected to it, its profiles and its settings. One account can own several networks, and can also administer networks it was invited to. Almost every call in the SDK is scoped to a network.

## List your networks

[`get_networks()`](/reference/client/networks/#get_networks) returns the account's networks. The list sits inside `data`, but its shape varies between accounts. It can be a bare list, a list under `data["networks"]`, or a `{"count": N, "data": [...]}` container. Use a small helper so the rest of your code does not care:

```python title="list_networks.py"
import asyncio
from typing import Any

from eero import EeroClient, id_from_url


def network_list(response: dict[str, Any]) -> list[dict[str, Any]]:
    """Return the networks from a get_networks() response, whatever its shape."""
    data = response.get("data") or {}
    if isinstance(data, list):
        return data
    items = data.get("networks") or data.get("data") or []
    if isinstance(items, dict):  # {"count": N, "data": [...]}
        items = items.get("data") or []
    return items if isinstance(items, list) else []


async def main() -> None:
    async with EeroClient() as client:
        for network in network_list(await client.get_networks()):
            network_id = id_from_url(network["url"])
            print(f"{network_id}  {network.get('name')}  ({network.get('status')})")


asyncio.run(main())
```

The later examples on this page reuse `network_list()`.

:::caution[Never iterate the response itself]
`for network in await client.get_networks()` iterates the envelope's keys, so you get the strings `"meta"` and `"data"`. Always go through `data` first.
:::

### Network IDs

The API identifies a resource by its `url`, for example `/2.2/networks/` followed by the ID. [`id_from_url()`](/reference/utilities/#id_from_url) returns the last path segment, which is the ID you pass as `network_id`. It also accepts a bare ID and returns it unchanged.

Wherever a method takes a `network_id`, you can also pass the network's `url` path, or the full HTTPS URL on the API host. The SDK checks that a bare ID is a single path segment of letters, digits, `.`, `_`, `:` and `-`, so mistakes such as an empty string raise `EeroValidationException` before any request is sent.

### Networks you administer

`/networks` on the cloud API lists only the networks the account **owns**. Networks the account was invited to as an admin are listed on the account record instead. `EeroClient.get_networks()` merges the two for you: owned networks come first, then administered ones, without duplicates.

If `/networks` comes back empty, `get_networks()` builds the list from the account record. If that lookup fails, for example with a rate limit, the error is raised rather than reported as "no networks".

`EeroAPI.networks.get_networks()` does **not** do this merging. It returns the `/networks` response exactly as sent.

### The preferred network

The first time `get_networks()` returns a network and no preferred network is set, the client makes that network its **preferred network**. Later calls that omit `network_id` use it. This is convenient for single-network accounts and a trap for multi-network ones. [Network targeting and caching](/guides/targeting-and-caching/) explains how to control it.

## Read one network

[`get_network()`](/reference/client/networks/#get_network) returns the full network resource. Many settings live on it, so it is also how you read settings such as SQM or DNS.

```python title="network_details.py"
import asyncio
import json

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        network = await client.get_network()   # explicit, preferred, or first network
        data = network.get("data", {})
        print("name:  ", data.get("name"))
        print("status:", data.get("status"))
        # The resource is large and undocumented. Print it to see what your network returns.
        print(json.dumps(data, indent=2)[:3000])


asyncio.run(main())
```

`get_network()` is cached for `cache_timeout` seconds. Pass `refresh_cache=True` when you need a fresh copy, for example just after a write.

## Speed tests

[`run_speed_test()`](/reference/client/networks/#run_speed_test) asks the network to run a test. The response does not contain the result: the API answers immediately, and the result appears in the history about a minute later. Read the history with [`get_speed_tests()`](/reference/client/networks/#get_speed_tests).

```python title="speed_test.py"
import asyncio

from eero import EeroClient, EeroException, id_from_url


async def main() -> None:
    async with EeroClient() as client:
        network = await client.get_network()
        network_id = id_from_url(network["data"]["url"])

        try:
            await client.run_speed_test(network_id=network_id)
        except EeroException as err:
            print(f"Could not start a speed test: {err.error_code or err}")
            return

        await asyncio.sleep(90)   # the result lands in the history about a minute later

        history = await client.get_speed_tests(network_id=network_id, limit=1)
        results = history.get("data") or []
        latest = results[0] if isinstance(results, list) and results else {}
        down, up = latest.get("down") or {}, latest.get("up") or {}
        print(f"Download: {down.get('value')} {down.get('units', '')}")
        print(f"Upload:   {up.get('value')} {up.get('units', '')}")


asyncio.run(main())
```

A speed test saturates your internet connection while it runs. Do not schedule them more often than you need.

`get_speed_tests()` also accepts `start_time` and `end_time` to select a window.

## Subscription status

[`get_premium_status()`](/reference/client/networks/#get_premium_status) returns the network's Eero Plus subscription status. Features that need a subscription raise `EeroPremiumRequiredException` when the network does not have one.

## Changing the network

Network-level writes affect every client on the network. Read first, write only when the value differs, and read back afterwards.

| Method | Effect |
|---|---|
| [`set_network_name(name)`](/reference/client/networks/#set_network_name) | Renames the network (the Wi-Fi SSID) |
| [`set_network_password(password)`](/reference/client/networks/#set_network_password) | Changes the Wi-Fi password |
| [`clear_network_password()`](/reference/client/networks/#clear_network_password) | Removes the Wi-Fi password |
| [`set_hide_5g(enabled)`](/reference/client/networks/#set_hide_5g) | Temporarily hides the 5 GHz band |
| [`reboot_network()`](/reference/client/networks/#reboot_network) | Restarts every eero on the network |

None of these auto-discovers a network. Pass `network_id=` or set a preferred network first.

:::caution[These writes disconnect clients]
Renaming the network or changing its password disconnects every device until it rejoins with the new details. Hiding 5 GHz disconnects 5 GHz clients. The SDK logs a `WARNING` before these writes because their side effects are not fully characterised.
:::

```python title="rename_network.py"
import asyncio

from eero import EeroClient, id_from_url

WANTED_NAME = "Home"


async def main() -> None:
    async with EeroClient() as client:
        network = await client.get_network(refresh_cache=True)
        data = network["data"]
        network_id = id_from_url(data["url"])

        if data.get("name") == WANTED_NAME:
            print("Name already matches; nothing to do.")
            return

        await client.set_network_name(WANTED_NAME, network_id=network_id)

        # A 200 means "accepted". Read back to confirm.
        after = await client.get_network(network_id=network_id, refresh_cache=True)
        print("Name is now:", after["data"].get("name"))


asyncio.run(main())
```

:::danger[`reboot_network()` restarts the whole mesh]
Every eero restarts and every client loses Wi-Fi and internet for several minutes. The call returns as soon as the request is accepted; the outage follows. Never call it in a loop or as a retry. To restart a single node, use [`reboot_eero()`](/guides/eeros/#rebooting-a-node).
:::

:::note[Pass `network_id` by keyword]
On `EeroClient` setters such as these, the value you are setting comes first and `network_id` is a trailing parameter. `client.set_network_name(network_id)` would rename the network **to its own ID**. Always write `network_id=...`.
:::
