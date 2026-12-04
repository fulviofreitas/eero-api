---
title: Devices
description: List and search the devices connected to an Eero network, read one device, pause or block a device's internet access, rename it, and measure live per-device throughput with eero-api.
---

A **device** is any client on the network: a phone, a laptop, a TV, a smart plug. The SDK identifies a device by its MAC address. It also accepts the device's `url` from a previous response.

The device reads and writes on this page (`get_devices()`, `get_device()`, `pause_device()`, `block_device()`, `unblock_device()`, `set_device_nickname()`, `set_device_type()`, `set_device_labels()` and `update_device_via_link()`) auto-discover a network when you pass no `network_id` and no preferred network is set. The other methods on this page do not; each section says so. See [Network targeting and caching](/guides/targeting-and-caching/).

## List devices

[`get_devices()`](/reference/client/devices/#get_devices) returns the devices the network knows about. Here `data` is a **list**.

```python title="list_devices.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        response = await client.get_devices()
        devices = response.get("data") or []

        connected = [d for d in devices if d.get("connected")]
        print(f"{len(connected)} of {len(devices)} devices connected\n")

        for device in connected:
            name = device.get("nickname") or device.get("hostname") or device.get("mac") or "?"
            print(f"{name:<32} {device.get('mac') or '-':<18} {device.get('ip') or '-'}")


asyncio.run(main())
```

Read every field with `.get()`. Which fields are present varies between device types, and the API is undocumented. To see everything a device carries, print one: `print(json.dumps(devices[0], indent=2))`.

`get_devices()` is cached for `cache_timeout` seconds. Two keyword-only filters, `thread=` and `proxied_node=`, narrow the list server-side. A filtered call always goes to the API and is never cached.

## Find a device

There is no search endpoint. Fetch the list once and match in memory, which also keeps you well under the rate limit:

```python title="find_device.py"
import asyncio
import sys
from typing import Any, Optional

from eero import EeroClient


async def find_device(client: EeroClient, query: str) -> Optional[dict[str, Any]]:
    """Match a device by nickname, hostname or MAC address, ignoring case."""
    wanted = query.lower()
    for device in (await client.get_devices()).get("data") or []:
        candidates = (device.get("nickname"), device.get("hostname"), device.get("mac"))
        if wanted in ((value or "").lower() for value in candidates):
            return device
    return None


async def main() -> None:
    query = sys.argv[1] if len(sys.argv) > 1 else input("Nickname, hostname or MAC: ")
    async with EeroClient() as client:
        device = await find_device(client, query)
        if device is None:
            print(f"No device matched {query!r}")
            return
        for key in ("nickname", "hostname", "mac", "ip", "connected", "manufacturer"):
            print(f"{key:<13} {device.get(key)}")


asyncio.run(main())
```

To read one device directly, use [`get_device(device_id)`](/reference/client/devices/#get_device) with its MAC address. It is cached like the list, and a MAC address in any common spelling (`00:00:5e:00:53:01`, `00-00-5E-00-53-01`, `00005e005301`) refers to the same cache entry.

## Pause internet access

[`pause_device(device_id, paused)`](/reference/client/devices/#pause_device) stops or restores internet access for one device. The device stays connected to the Wi-Fi but has no internet access while paused.

```python title="pause_device.py"
import asyncio

from eero import EeroClient

MAC = "00:00:5e:00:53:01"   # replace with a MAC address from get_devices()


async def main() -> None:
    async with EeroClient() as client:
        await client.pause_device(MAC, True)
        print("Paused for 10 minutes.")
        try:
            await asyncio.sleep(600)
        finally:
            await client.pause_device(MAC, False)   # always resume, even on Ctrl+C
            print("Resumed.")


asyncio.run(main())
```

To pause a whole group of devices, such as a child's phone and tablet, put them in a profile and pause the profile instead. See [Profiles and schedules](/guides/profiles-and-schedules/).

:::tip[Confirm with a read-back]
A 200 from a write means the API accepted the request, not that the change took effect. Re-read the device with `get_device(MAC, refresh_cache=True)` and check its state in the response, after inspecting a response from your own network to see which field reports it.
:::

## Block a device

Blocking removes the device from the network entirely, rather than pausing its internet access.

- [`block_device(device_id)`](/reference/client/devices/#block_device) adds the device's MAC address to the network's block list.
- [`unblock_device(device_id)`](/reference/client/devices/#unblock_device) removes it. It also accepts the block-list entry's ID.

The block list itself is readable with [`get_blacklist()`](/reference/client/blacklist/#get_blacklist), which needs an explicit or preferred network.

## Rename a device and set its type

- [`set_device_nickname(device_id, nickname)`](/reference/client/devices/#set_device_nickname) sets the name shown in the Eero app.
- [`set_device_type(device_id, device_type)`](/reference/client/devices/#set_device_type) sets the device's category.

```python
await client.set_device_nickname("00:00:5e:00:53:01", "Living room TV")
```

Each device write drops that device's cached entry and the cached device list, so your next read is fresh.

:::caution[Writes to avoid]
- [`set_device_labels()`](/reference/client/devices/#set_device_labels) returns 200 but the labels do not change. Do not rely on it.
- [`update_device_via_link()`](/reference/client/devices/#update_device_via_link) is not verified against a live network and logs a `WARNING`. Prefer `set_device_nickname()` and `pause_device()` for those fields.
:::

## Live throughput

The network has no total-throughput field. Each device carries current usage under `usage.down_mbps` and `usage.up_mbps`, but those values are only refreshed after a **burst** is requested. [`create_burst_reporter()`](/reference/client/burst-reporters/#create_burst_reporter) requests one. About 12 seconds later the per-device values are current.

```python title="live_throughput.py"
import asyncio
from typing import Any, Optional

from eero import EeroClient, EeroException, id_from_url


def mbps(device: dict[str, Any], key: str) -> Optional[float]:
    value = (device.get("usage") or {}).get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


async def main() -> None:
    async with EeroClient() as client:
        network = await client.get_network()
        network_id = id_from_url(network["data"]["url"])

        try:
            await client.create_burst_reporter(network_id=network_id)
        except EeroException as err:
            print(f"Burst request failed: {err.error_code or err}")
            return

        await asyncio.sleep(12)
        devices = (await client.get_devices(network_id=network_id, refresh_cache=True)).get("data") or []

        for device in devices:
            if not device.get("connected"):
                continue
            down, up = mbps(device, "down_mbps"), mbps(device, "up_mbps")
            name = device.get("nickname") or device.get("hostname") or device.get("mac")
            print(f"{name}: down={down} up={up} Mbps")


asyncio.run(main())
```

Request at most one burst per minute per network, and never in a tight loop. `create_burst_reporter()` does not auto-discover a network, which is why the example resolves it first.

## Historical usage

For usage over time rather than right now, use the data-usage methods, such as [`get_device_data_usage()`](/reference/client/data-usage/#get_device_data_usage) and [`get_devices_data_usage()`](/reference/client/data-usage/#get_devices_data_usage). They take an ISO 8601 `start` and `end` and a `cadence` of `"daily"` or `"hourly"`, and need an explicit or preferred network.
