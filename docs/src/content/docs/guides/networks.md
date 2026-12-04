---
title: Networks
description: List the Eero networks that an account owns or administers, get network IDs, read one network, run and read speed tests, and rename, re-password, or reboot a network with eero-api.
---

List the Eero networks on your account, read one network's details, run speed tests, and change network-wide values such as the Wi-Fi name and password.

A _network_ is one Eero mesh: a set of eeros (Eero access points) that work together as one Wi-Fi network, plus the devices connected to it, its profiles, and its settings. One account can own several networks and can also administer networks that it was invited to. Almost every SDK call acts on one network.

## List your networks

[`get_networks()`](/reference/client/networks/#get_networks) returns the account's networks inside `data`. The shape of `data` varies between accounts:

- A list of networks.
- An object with the list under `data["networks"]`.
- A `{"count": N, "data": [...]}` container.

The following helper returns the list for every shape. Later examples on this page reuse it.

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

:::caution[Don't iterate the response itself]
`for network in await client.get_networks()` iterates the keys of the response, so you get the strings `"meta"` and `"data"`. Always read `data` first.
:::

### Get a network ID

The API identifies each resource by its `url`, such as `/2.2/networks/` followed by the ID. [`id_from_url()`](/reference/utilities/#id_from_url) returns the last path segment, which is the ID that you pass as `network_id`. If you pass a bare ID, `id_from_url()` returns it unchanged.

Any method that takes a `network_id` also accepts the network's `url` path or the full HTTPS URL on the API host. The SDK checks that a bare ID is a single path segment that contains only letters, digits, `.`, `_`, `:`, and `-`. An invalid value, such as an empty string, raises `EeroValidationException` before the SDK sends any request.

### Networks you administer

The cloud API's `/networks` endpoint lists only the networks that the account **owns**. The account record lists the networks that the account administers through an invitation. `EeroClient.get_networks()` merges the two lists: owned networks first, then administered networks, without duplicates.

If `/networks` returns an empty list, `get_networks()` builds the list from the account record. If that lookup fails, for example because of a rate limit, `get_networks()` raises the error instead of reporting that there are no networks.

`EeroAPI.networks.get_networks()` doesn't merge the lists. It returns the `/networks` response exactly as the API sends it.

### The preferred network

When `get_networks()` returns at least one network and no preferred network is set, the client makes the first network its _preferred network_. Later calls that omit `network_id` use it. This behavior suits single-network accounts but can target the wrong network on multi-network accounts. To control it, see [Network targeting and caching](/guides/targeting-and-caching/).

## Read one network

[`get_network()`](/reference/client/networks/#get_network) returns the full network resource. Many settings, such as SQM and DNS, are stored on this resource.

```python title="network_details.py"
import asyncio
import json

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        network = await client.get_network()  # explicit, preferred, or first network
        data = network.get("data", {})
        print("name:  ", data.get("name"))
        print("status:", data.get("status"))
        # The resource is large and undocumented. Print it to see what your network returns.
        print(json.dumps(data, indent=2)[:3000])


asyncio.run(main())
```

`get_network()` is cached for `cache_timeout` seconds. To get a fresh copy, for example right after a write, pass `refresh_cache=True`.

## Run a speed test

[`run_speed_test()`](/reference/client/networks/#run_speed_test) asks the network to run a speed test. The API answers immediately, so the response doesn't contain the result. The result appears in the speed-test history about a minute later. To read the history, call [`get_speed_tests()`](/reference/client/networks/#get_speed_tests).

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

        await asyncio.sleep(90)  # the result reaches the history about a minute later

        history = await client.get_speed_tests(network_id=network_id, limit=1)
        results = history.get("data") or []
        latest = results[0] if isinstance(results, list) and results else {}
        down, up = latest.get("down") or {}, latest.get("up") or {}
        print(f"Download: {down.get('value')} {down.get('units', '')}")
        print(f"Upload:   {up.get('value')} {up.get('units', '')}")


asyncio.run(main())
```

A speed test saturates your internet connection while it runs, so run tests only as often as you need them. To select a time window, pass `start_time` and `end_time` to `get_speed_tests()`.

## Check the subscription status

[`get_premium_status()`](/reference/client/networks/#get_premium_status) returns the network's Eero Plus subscription status. Features that need a subscription raise `EeroPremiumRequiredException` when the network has none.

## Change network-wide values

Network-wide writes affect every device on the network. Before you write, read the current value and write only if it differs. After you write, read the value back to confirm the change.

- [`set_network_name(name)`](/reference/client/networks/#set_network_name) renames the network, which is the Wi-Fi network name (SSID).
- [`set_network_password(password)`](/reference/client/networks/#set_network_password) changes the Wi-Fi password.
- [`clear_network_password()`](/reference/client/networks/#clear_network_password) removes the Wi-Fi password.
- [`set_hide_5g(enabled)`](/reference/client/networks/#set_hide_5g) temporarily hides the 5 GHz band.
- [`reboot_network()`](/reference/client/networks/#reboot_network) restarts every eero on the network.

None of these methods discovers a network automatically. Pass `network_id=` or set a preferred network first.

:::caution[These writes disconnect devices]
Renaming the network or changing its password disconnects every device until it rejoins with the new details. Hiding the 5 GHz band disconnects the devices that use it. The SDK logs a `WARNING` before these writes because their side effects aren't fully characterized.
:::

Pass `network_id` by keyword. On these `EeroClient` setters, the value comes first and `network_id` comes last, so `client.set_network_name(network_id)` would rename the network **to its own ID**.

The following example renames the network only if the name differs, and then confirms the change:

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

        # HTTP 200 means that the API accepted the request. Read back to confirm.
        after = await client.get_network(network_id=network_id, refresh_cache=True)
        print("Name is now:", after["data"].get("name"))


asyncio.run(main())
```

:::danger[reboot_network() restarts the whole mesh]
Every eero restarts, and every device loses Wi-Fi and internet access for several minutes. The call returns as soon as the API accepts the request; the outage follows. Never call it in a loop or as a retry. To restart one eero, use [`reboot_eero()`](/guides/eeros/#reboot-one-eero).
:::

## Related

- [Network targeting and caching](/guides/targeting-and-caching/): choose the network that each call acts on.
- [Network settings](/guides/network-settings/): change DNS, SQM, the guest network, and security settings.
- [Eero nodes](/guides/eeros/): read and reboot individual eeros.
