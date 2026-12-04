---
title: Devices
description: List and find the devices connected to an Eero network, read one device, pause or block a device's internet access, rename a device, and measure live per-device throughput with eero-api.
---

List the devices on your Eero network, find one by name or MAC address, pause or block its internet access, rename it, and measure its current throughput.

A _device_ is any client on the network, such as a phone, laptop, TV, or smart plug. The SDK identifies a device by its MAC address. Wherever a method takes a `device_id`, you can also pass the device's `url` from an earlier response.

## Which network the device methods use

The following methods discover a network automatically when you pass no `network_id` and no preferred network is set: `get_devices()`, `get_device()`, `pause_device()`, `block_device()`, `unblock_device()`, `set_device_nickname()`, `set_device_type()`, `set_device_labels()`, and `update_device_via_link()`. The other methods on this page don't; each section says what they need. For details, see [Network targeting and caching](/guides/targeting-and-caching/).

## List devices

[`get_devices()`](/reference/client/devices/#get_devices) returns the devices that the network knows about. In this response, `data` is a **list**.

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

Read every field with `.get()`. The fields that are present vary between device types, and the API is undocumented. To see every field that a device has, print one: `print(json.dumps(devices[0], indent=2))`.

`get_devices()` is cached for `cache_timeout` seconds. Two keyword-only filters, `thread=` and `proxied_node=`, narrow the list on the server. A filtered call always goes to the API and is never cached.

## Find a device

There is no search endpoint. Fetch the list once and match in memory, which also keeps you well under the rate limit:

```python title="find_device.py"
import asyncio
import sys
from typing import Any, Optional

from eero import EeroClient


async def find_device(client: EeroClient, query: str) -> Optional[dict[str, Any]]:
    """Match a device by nickname, hostname, or MAC address, ignoring case."""
    wanted = query.lower()
    for device in (await client.get_devices()).get("data") or []:
        candidates = (device.get("nickname"), device.get("hostname"), device.get("mac"))
        if wanted in ((value or "").lower() for value in candidates):
            return device
    return None


async def main() -> None:
    query = sys.argv[1] if len(sys.argv) > 1 else input("Nickname, hostname, or MAC: ")
    async with EeroClient() as client:
        device = await find_device(client, query)
        if device is None:
            print(f"No device matched {query!r}")
            return
        for key in ("nickname", "hostname", "mac", "ip", "connected", "manufacturer"):
            print(f"{key:<13} {device.get(key)}")


asyncio.run(main())
```

To read one device directly, call [`get_device(device_id)`](/reference/client/devices/#get_device) with its MAC address. `get_device()` is cached like the list. Every common spelling of a MAC address, such as `00:00:5e:00:53:01`, `00-00-5E-00-53-01`, or `00005e005301`, refers to the same cache entry.

## Pause internet access

[`pause_device(device_id, paused)`](/reference/client/devices/#pause_device) stops or restores internet access for one device. While paused, the device stays connected to the Wi-Fi network but has no internet access.

The following example pauses a device for 10 minutes and always resumes it, even if you stop the script with Ctrl+C:

```python title="pause_device.py"
import asyncio

from eero import EeroClient

MAC = "00:00:5e:00:53:01"  # replace with a MAC address from get_devices()


async def main() -> None:
    async with EeroClient() as client:
        await client.pause_device(MAC, True)
        print("Paused for 10 minutes.")
        try:
            await asyncio.sleep(600)
        finally:
            await client.pause_device(MAC, False)
            print("Resumed.")


asyncio.run(main())
```

To pause a group of devices, such as a child's phone and tablet, put them in a profile and pause the profile. For details, see [Profiles and schedules](/guides/profiles-and-schedules/).

An HTTP 200 response from a write means that the API accepted the request, not that the change took effect. To confirm a change, read the device again with `get_device(MAC, refresh_cache=True)`. Inspect a response from your own network first to find the field that reports the state.

## Block a device

Blocking removes the device from the network entirely, instead of pausing only its internet access.

- [`block_device(device_id)`](/reference/client/devices/#block_device) adds the device's MAC address to the network's block list.
- [`unblock_device(device_id)`](/reference/client/devices/#unblock_device) removes the device from the block list. It also accepts the ID of the block-list entry.

To read the block list, call [`get_blacklist()`](/reference/client/blacklist/#get_blacklist). It needs an explicit `network_id` or a preferred network.

## Rename a device or set its type

- [`set_device_nickname(device_id, nickname)`](/reference/client/devices/#set_device_nickname) sets the name that the Eero app shows.
- [`set_device_type(device_id, device_type)`](/reference/client/devices/#set_device_type) sets the device's category.

```python title="rename_device.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        await client.set_device_nickname("00:00:5e:00:53:01", "Living room TV")


asyncio.run(main())
```

Each device write drops the cache entry for that device and the cached device list, so your next read is fresh.

:::caution[Writes to avoid]
- [`set_device_labels()`](/reference/client/devices/#set_device_labels) returns HTTP 200, but the labels don't change. Don't rely on it.
- [`update_device_via_link()`](/reference/client/devices/#update_device_via_link) isn't verified against a live network and logs a `WARNING`. Use `set_device_nickname()` and `pause_device()` for those fields instead.
:::

## Measure live throughput

The network has no field for total throughput. Each device reports its current usage in `usage.down_mbps` and `usage.up_mbps`, but the cloud refreshes those values only after you request a _burst_. [`create_burst_reporter()`](/reference/client/burst-reporters/#create_burst_reporter) requests one, and the per-device values are current about 12 seconds later.

`create_burst_reporter()` doesn't discover a network automatically, so the following example resolves the network first:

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
        response = await client.get_devices(network_id=network_id, refresh_cache=True)
        devices = response.get("data") or []

        for device in devices:
            if not device.get("connected"):
                continue
            down, up = mbps(device, "down_mbps"), mbps(device, "up_mbps")
            name = device.get("nickname") or device.get("hostname") or device.get("mac")
            print(f"{name}: down={down} up={up} Mbps")


asyncio.run(main())
```

Request at most one burst per minute per network, and never request bursts in a tight loop.

## Read historical usage

For usage over time, use the data-usage methods, such as [`get_device_data_usage()`](/reference/client/data-usage/#get_device_data_usage) and [`get_devices_data_usage()`](/reference/client/data-usage/#get_devices_data_usage). They take an ISO 8601 `start` and `end`, and a `cadence` of `"daily"` or `"hourly"`. They need an explicit `network_id` or a preferred network.

## Related

- [Profiles and schedules](/guides/profiles-and-schedules/): pause groups of devices on demand or on a schedule.
- [Network targeting and caching](/guides/targeting-and-caching/): how the device cache works.
- [Recipes](/guides/recipes/): complete scripts for common automation tasks.
