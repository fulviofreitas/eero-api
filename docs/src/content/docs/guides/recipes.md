---
title: Recipes
description: Complete, runnable eero-api scripts for common Eero tasks, such as listing offline devices, polling eero status, reporting data usage, reserving an IP address, and rotating the guest password.
---

Copy a complete script for a common Eero task, run it, and adapt it. Each recipe states what it needs, shows the whole program, and explains how it works.

Every script needs a saved session token. If you haven't logged in yet, follow the [quick start](/getting-started/quick-start/) first. The scripts read every field with `.get()`, because the cloud API is undocumented and any field can be missing. To see every field that a response has, print it with `json.dumps(response, indent=2)`.

Some tasks already have a complete script in another guide:

| Task | Where |
|---|---|
| Log in for the first time | [Quick start](/getting-started/quick-start/) |
| Reuse a session token in CI or a container | [Authentication](/configuration/authentication/#non-interactive-use-and-ci) |
| Find a device by name or MAC address | [Devices](/guides/devices/#find-a-device) |
| Measure live throughput per device | [Devices](/guides/devices/#measure-live-throughput) |
| Pause and resume a profile | [Profiles and schedules](/guides/profiles-and-schedules/#pause-and-resume-a-profile) |
| Run a speed test and read the result | [Networks](/guides/networks/#run-a-speed-test) |
| Set custom DNS servers only when they differ | [Network settings](/guides/network-settings/#set-custom-dns-servers) |
| Turn on SQM only when it's off | [Network settings](/guides/network-settings/#smart-queue-management-sqm) |
| Act on each of several networks | [Network targeting and caching](/guides/targeting-and-caching/#accounts-with-several-networks) |

## List devices that are offline

Print the devices that the network remembers but that aren't connected right now, for example to spot a sensor that dropped off the Wi-Fi network.

```python title="offline_devices.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        devices = (await client.get_devices()).get("data") or []
        offline = [d for d in devices if not d.get("connected")]

        print(f"{len(offline)} of {len(devices)} devices are offline\n")
        for device in offline:
            name = device.get("nickname") or device.get("hostname") or device.get("mac") or "?"
            print(f"{name:<32} {device.get('mac') or '-'}")


asyncio.run(main())
```

How it works:

- [`get_devices()`](/reference/client/devices/#get_devices) returns every device that the network knows about. In this response, `data` is a list.
- `get_devices()` discovers a network automatically, so the script works on a single-network account without a `network_id`.
- The script treats a missing `connected` field as offline.

## Print an inventory of networks, eeros, and devices

Print every network on the account, with its eeros and its devices, as an indented tree. This script is a quick way to check that your setup works end to end.

```python title="inventory.py"
import asyncio
from typing import Any

from eero import EeroClient, EeroException, id_from_url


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
        if not client.is_authenticated:
            raise SystemExit("No saved session. Log in first; see the quick start.")

        for network in network_list(await client.get_networks()):
            network_id = id_from_url(network["url"])
            print(f"{network.get('name') or network_id} ({network.get('status') or 'unknown'})")

            try:
                eeros = (await client.get_eeros(network_id=network_id)).get("data") or []
                devices = (await client.get_devices(network_id=network_id)).get("data") or []
            except EeroException as err:
                print(f"  Could not read this network: {err.error_code or err}")
                continue

            for eero in eeros:
                role = "gateway" if eero.get("gateway") else "eero"
                print(f"  [{role}] {eero.get('location') or '?'}: {eero.get('model') or '?'} ({eero.get('status') or '?'})")

            for device in devices:
                name = device.get("nickname") or device.get("hostname") or device.get("mac") or "?"
                state = "connected" if device.get("connected") else "offline"
                print(f"    - {name} [{state}]")


asyncio.run(main())
```

How it works:

- `network_list()` handles every shape of the `get_networks()` response. For the shapes, see [Raw response format](/reference/raw-responses/#the-networks-listing).
- [`id_from_url()`](/reference/utilities/#id_from_url) turns each network's `url` into the ID that you pass as `network_id`.
- The script passes `network_id` explicitly on every call, so it reads each network in turn instead of the preferred network only.
- An error on one network, such as a missing permission, doesn't stop the other networks from printing.

## Count connected devices on every network

Print one line per network with the number of connected devices. On an account with several networks, this script shows the pattern for acting on each one.

```python title="device_counts.py"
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
            devices = (await client.get_devices(network_id=network_id)).get("data") or []
            connected = sum(1 for d in devices if d.get("connected"))
            print(f"{network.get('name') or network_id}: {connected} of {len(devices)} connected")


asyncio.run(main())
```

How it works:

- The script passes `network_id=` on every call. It never relies on the preferred network, which is shared state on the client and points at only one network.
- `get_networks()` includes the networks that the account administers through an invitation, after the networks that it owns.
- Don't call [`set_preferred_network()`](/reference/eero-client/#set_preferred_network) in a loop over networks. For the reasons, see [Network targeting and caching](/guides/targeting-and-caching/#accounts-with-several-networks).

## Measure total live throughput

Request fresh usage figures and add up the current download and upload rates of all connected devices. The network has no field for total throughput, so the sum over devices is the closest figure available.

Prerequisite: request at most one burst per minute per network.

```python title="total_throughput.py"
import asyncio
import math
from typing import Any, Optional

from eero import EeroClient, EeroException, id_from_url


def mbps(device: dict[str, Any], key: str) -> Optional[float]:
    """Return a finite, non-negative rate, or None when the value is missing or unusable."""
    value = (device.get("usage") or {}).get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) and value >= 0 else None


def total(devices: list[dict[str, Any]], key: str) -> Optional[float]:
    """Sum one rate over the connected devices; None if any of them is unknown."""
    values = [mbps(d, key) for d in devices if d.get("connected") is True]
    if any(v is None for v in values):
        return None  # unknown is not zero
    return sum(v for v in values if v is not None)


async def main() -> None:
    async with EeroClient() as client:
        network = await client.get_network()
        network_id = id_from_url(network["data"]["url"])

        try:
            await client.create_burst_reporter(network_id=network_id)
        except EeroException as err:
            raise SystemExit(f"Burst request failed: {err.error_code or err}")

        await asyncio.sleep(12)  # the per-device figures refresh about 12 seconds later
        data = (await client.get_devices(network_id=network_id, refresh_cache=True)).get("data")
        devices = data if isinstance(data, list) else []

        down, up = total(devices, "down_mbps"), total(devices, "up_mbps")
        print("Down:", "unknown" if down is None else f"{down:.1f} Mbps")
        print("Up:  ", "unknown" if up is None else f"{up:.1f} Mbps")


asyncio.run(main())
```

How it works:

1. [`create_burst_reporter()`](/reference/client/burst-reporters/#create_burst_reporter) asks the cloud to refresh each device's `usage.down_mbps` and `usage.up_mbps`. It doesn't discover a network, so the script resolves one with `get_network()` first.
2. The script waits about 12 seconds, then reads the device list with `refresh_cache=True` so that it doesn't get a cached copy.
3. `total()` adds the rates of connected devices. If any connected device has a missing or invalid rate, the total is reported as unknown rather than counted as zero.

The burst request is a write that changes no setting. Still, never call it in a tight loop or retry it automatically. To see the rate per device instead of the total, see [Devices](/guides/devices/#measure-live-throughput).

## Poll eero status for monitoring

Print one status line per eero every minute, for a cron job, a log shipper, or a metrics exporter. The script backs off when the API rate-limits it or times out.

```python title="poll_eeros.py"
import asyncio
from typing import Any

from eero import EeroClient, EeroRateLimitException, EeroTimeoutException, id_from_url


def network_list(response: dict[str, Any]) -> list[dict[str, Any]]:
    """Return the networks from a get_networks() response, whatever its shape."""
    data = response.get("data") or {}
    if isinstance(data, list):
        return data
    items = data.get("networks") or data.get("data") or []
    if isinstance(items, dict):  # {"count": N, "data": [...]}
        items = items.get("data") or []
    return items if isinstance(items, list) else []


async def scrape_once(client: EeroClient) -> None:
    for network in network_list(await client.get_networks()):
        network_id = id_from_url(network["url"])
        for eero in (await client.get_eeros(network_id=network_id)).get("data") or []:
            print(
                f"network={network_id} location={eero.get('location') or '?'} "
                f"status={eero.get('status') or 'unknown'} "
                f"clients={eero.get('connected_clients_count')}"
            )


async def main() -> None:
    # A cache longer than the polling interval keeps request volume low.
    async with EeroClient(cache_timeout=300) as client:
        backoff = 1.0
        while True:
            try:
                await scrape_once(client)
                backoff = 1.0
            except (EeroRateLimitException, EeroTimeoutException) as err:
                wait = getattr(err, "retry_after", None) or backoff
                print(f"Backing off {wait:.0f} s after {type(err).__name__}")
                await asyncio.sleep(wait)
                backoff = min(backoff * 2, 60)
                continue
            await asyncio.sleep(60)


asyncio.run(main())
```

How it works:

- `cache_timeout=300` makes `EeroClient` serve repeated reads of the network list and each network's eeros from memory for five minutes. For the trade-offs, see [Client options](/configuration/client-options/#cache-lifetime).
- The loop catches only rate-limit and timeout errors, which are worth waiting out. Other errors, such as an expired session, stop the script so that you notice them.
- On a rate limit, the script waits for `retry_after` seconds when the API sends a `Retry-After` header, and otherwise doubles its wait up to 60 seconds. The SDK itself never waits or retries a rate-limited request.
- The script only reads. Never put a write in a polling loop.

## Report data usage for the last seven days

Print the network's data-usage breakdown for the last seven days, in daily buckets.

```python title="usage_last_week.py"
import asyncio
import json
from datetime import datetime, timedelta, timezone

from eero import EeroClient, EeroException


def iso(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


async def main() -> None:
    end = datetime.now(timezone.utc).replace(microsecond=0)
    start = end - timedelta(days=7)

    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network
        try:
            breakdown = await client.get_data_usage_breakdown(
                start=iso(start),
                end=iso(end),
                cadence="daily",
                timezone="UTC",
            )
        except EeroException as err:
            raise SystemExit(f"Could not read usage: {err.error_code or err}")

        print(json.dumps(breakdown.get("data"), indent=2))


asyncio.run(main())
```

How it works:

- The data-usage reads don't discover a network, so the script calls `get_networks()` first. That call sets the preferred network, which the following calls use.
- `start` and `end` are ISO 8601 timestamps in UTC. `cadence` is `"daily"` or `"hourly"`, and `timezone` is an optional IANA time zone name.
- [`get_data_usage_breakdown()`](/reference/client/data-usage/#get_data_usage_breakdown) is never cached, because each call covers a different time window. For a slow account, pass `timeout=aiohttp.ClientTimeout(total=60)`.
- The script prints `data` unchanged. Inspect it once, then extract the fields that you need. For usage per device, eero, or profile, see the other methods in [Data usage](/reference/client/data-usage/).

## Rank devices by blocked requests

Find the devices with the most blocked requests over the last seven days, then read the detail for the first few. Blocked-request figures come from the network's insights, which need an Eero Plus subscription.

```python title="blocked_by_device.py"
import asyncio
from datetime import datetime, timedelta, timezone

from eero import EeroClient, EeroPremiumRequiredException


def iso(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


async def main() -> None:
    end = datetime.now(timezone.utc).replace(microsecond=0)
    window = {
        "start": iso(end - timedelta(days=7)),
        "end": iso(end),
        "cadence": "daily",
        "insight_type": "blocked",
    }

    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network
        try:
            every_device = await client.get_devices_insights(**window)
        except EeroPremiumRequiredException:
            raise SystemExit("Insights need an Eero Plus subscription on this network.")
        print("All devices:", every_device.get("data"))

        devices = (await client.get_devices()).get("data") or []
        for device in devices[:3]:
            mac = device.get("mac")
            if not mac:
                continue
            detail = await client.get_device_insights(mac, **window)
            print(device.get("nickname") or mac, "->", detail.get("data"))


asyncio.run(main())
```

How it works:

- [`get_devices_insights()`](/reference/client/insights/#get_devices_insights) returns a series per device. `insight_type` is the category, such as `"blocked"`, `"adblock"`, or `"inspected"`.
- On these per-device methods, `cadence` is required. Only [`get_insights()`](/reference/client/insights/#get_insights), the network-wide series, defaults it to `"daily"`.
- [`get_device_insights()`](/reference/client/insights/#get_device_insights) takes the device's MAC address, which the script reads from the device list rather than guessing.
- The script catches `EeroPremiumRequiredException`, which the SDK raises when the network has no subscription for this feature.

## Fetch a day of channel utilization

Read the last 24 hours of Wi-Fi channel utilization for each radio band, in 15-minute samples, for example to feed a dashboard panel.

```python title="channel_utilization.py"
import asyncio
from datetime import datetime, timedelta, timezone

from eero import EeroClient, EeroValidationException
from eero.api.events import CHANNEL_UTILIZATION_BANDS


def iso(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


async def main() -> None:
    end = datetime.now(timezone.utc).replace(microsecond=0)
    start = end - timedelta(days=1)

    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network
        for band in CHANNEL_UTILIZATION_BANDS:
            try:
                series = await client.get_channel_utilization(
                    start=iso(start),
                    end=iso(end),
                    band=band,
                    granularity=15,  # minutes per sample, as an integer
                )
            except EeroValidationException as err:
                print(f"{band}: rejected: {err}")
                continue
            print(band, series.get("data"))


asyncio.run(main())
```

How it works:

- `CHANNEL_UTILIZATION_BANDS` lists the band names that the API accepts: `band_2_4GHz`, `band_5GHz_low`, `band_5GHz_high`, `band_5GHz_full`, and `band_6GHz`. The script catches `EeroValidationException` so that one rejected band doesn't stop the others.
- `granularity` must be a positive integer. The API rejects a string such as `"15"`.
- To read one eero only, pass its numeric ID as `eero_id=`. For every parameter, see [`get_channel_utilization()`](/reference/client/events/#get_channel_utilization).

## Inspect entitlements and model capabilities

Print what the network is entitled to, which paid features the Eero app would offer, what your eero models can do, and the account's subscription record. Use this script to find out why a premium feature raises an error.

```python title="entitlements.py"
import asyncio
import json

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network
        responses = {
            "entitled features": await client.get_entitlement_features(),
            "upsell features": await client.get_upsell_features(),
            "model capabilities": await client.get_model_capabilities(),
            "premium customer": await client.get_premium_customer(),
        }
        for label, response in responses.items():
            print(f"== {label}")
            print(json.dumps(response.get("data"), indent=2)[:2000])


asyncio.run(main())
```

How it works:

- The first three methods act on a network. [`get_premium_customer()`](/reference/client/entitlements/#get_premium_customer) acts on the account and takes no `network_id`.
- The SDK returns each response unchanged. Deciding whether a feature is available, from the fields in `data`, is up to your code.
- The script truncates each printout to 2,000 characters. Remove `[:2000]` to see everything.

## Read recent app events and the network scan

Print the most recent page of the network's activity feed, which the Eero app shows as events, and the latest network scan.

```python title="events.py"
import asyncio
import json

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network

        page = await client.get_app_events(page_size=25)
        print(json.dumps(page.get("data"), indent=2)[:4000])

        scan = await client.get_network_scan()
        print("Network scan:", scan.get("data"))


asyncio.run(main())
```

How it works:

- [`get_app_events()`](/reference/client/events/#get_app_events) takes two optional parameters: `page_size`, and `timestamp`, a pagination cursor.
- To read the next page, pass the cursor value from the current page as `timestamp=`. Inspect a page from your own network to find the field that holds it.
- [`get_network_scan()`](/reference/client/events/#get_network_scan) returns the result of the most recent scan as the API reports it.

## Check your permissions and list members

Print your role on the network and what it lets you do, then list the network's members and pending invitations. Run this check before you automate writes with an account that was invited as an admin.

```python title="permissions.py"
import asyncio

from eero import EeroAccessDeniedException, EeroClient


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network

        permissions = (await client.get_permissions()).get("data") or {}
        print("Role:", permissions.get("role"))
        for capability, allowed in (permissions.get("permissions") or {}).items():
            print(f"  {capability}: {allowed}")

        members = (await client.get_members()).get("data") or {}
        for member in members.get("members") or []:
            print("Member:", member)

        try:
            invites = await client.get_invites()
            print("Invitations:", invites.get("data"))
        except EeroAccessDeniedException:
            print("This account can't read invitations.")


asyncio.run(main())
```

How it works:

- [`get_permissions()`](/reference/client/permissions/#get_permissions) returns your role in `data.role` and a map of capabilities in `data.permissions`.
- [`get_members()`](/reference/client/members/#get_members) returns the members in `data.members`.
- [`get_invites()`](/reference/client/members/#get_invites) can fail with HTTP 403 for some accounts. The SDK raises that as `EeroAccessDeniedException`, which doesn't affect your stored session.

## Turn off a notification type only if it's on

Turn off one kind of push notification, here the alert for a new device joining the network, and mark unread notifications as read. The script writes only when the current value differs.

```python title="notifications.py"
import asyncio

from eero import EeroClient

SETTING = "device.new"


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network

        settings = (await client.get_notification_settings()).get("data") or {}
        if settings.get(SETTING) is True:
            await client.set_notification_settings({SETTING: False})
            after = (await client.get_notification_settings()).get("data") or {}
            print(f"{SETTING} is now {after.get(SETTING)}")
        else:
            print(f"{SETTING} is already {settings.get(SETTING)}; nothing to do.")

        unread = (await client.has_unread_notifications()).get("data") or {}
        if unread.get("has_unread"):
            history = await client.get_notification_history()
            print("Unread:", history.get("data"))
            await client.mark_notifications_read()


asyncio.run(main())
```

How it works:

1. The script reads the current settings. Each key, such as `device.new`, keeps its dots, and each value is a boolean.
2. It writes only the one key that changes, and only when that key is on.
3. It reads the settings again to confirm the change, because an HTTP 200 response means only that the API accepted the request.
4. It marks notifications read only when `data.has_unread` is true.

[`set_notification_settings()`](/reference/client/notifications/#set_notification_settings) and [`mark_notifications_read()`](/reference/client/notifications/#mark_notifications_read) are unverified writes, so each logs a `WARNING` before the SDK sends it. Never call them in a loop.

## Reserve an IP address and forward a port

Give a device a fixed IP address on your network, then forward an external port to it, for example to reach a home server. The script creates each rule only if it doesn't exist yet.

Before you start, replace the placeholder MAC address, IP address, and ports. Choose an IP address inside your network's address range.

:::caution[Unverified writes]
Reservation and port-forward writes aren't verified against a live network, and each one logs a `WARNING` before the SDK sends it. Their side effects aren't fully known. Run this script once, by hand, and never in a loop or a scheduled job.
:::

```python title="reserve_and_forward.py"
import asyncio

from eero import EeroClient, EeroException

MAC = "00:00:5e:00:53:10"  # the device's MAC address, from get_devices()
IP = "192.0.2.50"          # the address to reserve
PORT = 8080                # the external and internal port


async def main() -> None:
    reservation = {"mac": MAC, "ip": IP, "description": "Home server"}
    forward = {
        "ip": IP,
        "gateway_port": PORT,
        "client_port": PORT,
        "protocol": "tcp",
        "enabled": True,
        "description": "Home server web",
    }

    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network

        reservations = (await client.get_reservations()).get("data") or []
        if any(r.get("ip") == IP for r in reservations):
            print(f"{IP} is already reserved; skipping.")
        else:
            try:
                await client.create_reservation(reservation)
            except EeroException as err:
                raise SystemExit(f"Reservation rejected: {err.error_code or err}")

        forwards = (await client.get_forwards()).get("data") or []
        if any(f.get("gateway_port") == PORT for f in forwards):
            print(f"Port {PORT} is already forwarded; skipping.")
        else:
            try:
                await client.create_forward(forward)
            except EeroException as err:
                raise SystemExit(f"Forward rejected: {err.error_code or err}")

        # Read back: an HTTP 200 means the API accepted the request, not that it applied it.
        reserved = any(r.get("ip") == IP for r in (await client.get_reservations()).get("data") or [])
        forwarded = any(f.get("gateway_port") == PORT for f in (await client.get_forwards()).get("data") or [])
        print(f"Reservation present: {reserved}. Forward present: {forwarded}.")


asyncio.run(main())
```

How it works:

1. The script reads the existing reservations and forwards, and skips each write whose rule already exists.
2. It creates each missing rule once. The SDK sends the body unchanged. A reservation takes `description`, `ip`, `mac`, and `public_static_ip`. A forward takes `client_port`, `description`, `enabled`, `gateway_port`, `ip`, and `protocol`.
3. It reads both lists again to confirm that the rules exist.

To remove the rules later, pass each rule's ID, taken with `id_from_url()` from its `url`, to [`delete_forward()`](/reference/client/forwards/#delete_forward) and [`delete_reservation()`](/reference/client/reservations/#delete_reservation). `delete_reservation(..., delete_forwards=True)` also asks the API to delete the forwards that use the reservation's IP address.

## Rotate the guest network password

Turn on the guest network if it's off, set a new random password, and print the password so that you can share it.

:::caution[Guests are disconnected]
Changing the guest password disconnects every device on the guest network while the change takes effect. Run the rotation when nobody depends on guest access.
:::

```python title="rotate_guest_password.py"
import asyncio
import secrets

from eero import EeroClient, EeroException


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network

        guest = (await client.get_guest_network()).get("data") or {}
        new_password = secrets.token_urlsafe(12)

        try:
            if not guest.get("enabled"):
                await client.set_guest_network(True)
            await client.set_guest_password(new_password)
        except EeroException as err:
            raise SystemExit(f"Rotation failed: {err.error_code or err}")

        after = (await client.get_guest_network()).get("data") or {}
        print(f"Guest network {after.get('name') or '(unnamed)'} enabled={after.get('enabled')}")
        print(f"New guest password: {new_password}")


asyncio.run(main())
```

How it works:

1. [`get_guest_network()`](/reference/client/networks/#get_guest_network) reads the current state. The script turns the guest network on only when it's off.
2. [`set_guest_password()`](/reference/client/networks/#set_guest_password) sets the password. The password is a separate resource from the on and off switch, which [`set_guest_network()`](/reference/client/networks/#set_guest_network) controls.
3. The script reads the guest network again to confirm that it's on. Keep the printed password somewhere safe; the script doesn't store it.

Both writes are verified and log no warning. Still, never call them in a loop or retry them automatically.

## Related

- [Network settings](/guides/network-settings/): the read-compare-write pattern for settings that can restart the mesh.
- [Error handling](/guides/error-handling/): which exceptions to catch, and how to retry reads safely.
- [Raw response format](/reference/raw-responses/): the shape of every response that these scripts read.
