---
title: Eero nodes
description: Read the eero nodes in a mesh network, check uptime and status, control status LEDs and Beacon nightlights, and reboot a single node or power-cycle its ports with eero-api.
---

An **eero** is one node of the mesh: the gateway connected to your modem, and every extender. The SDK calls them eeros to distinguish them from the devices that connect to them. Each eero has its own ID, taken from the `url` in its record.

## List the eeros

[`get_eeros()`](/reference/client/eeros/#get_eeros) returns the nodes of a network. Here `data` is a **list**. It auto-discovers a network when none is given, and is cached for `cache_timeout` seconds.

```python title="list_eeros.py"
import asyncio

from eero import EeroClient, id_from_url


async def main() -> None:
    async with EeroClient() as client:
        response = await client.get_eeros()
        for eero in response.get("data") or []:
            role = "gateway" if eero.get("gateway") else "extender"
            print(
                f"{id_from_url(eero['url']):<12} {eero.get('location') or '?':<16} "
                f"{eero.get('model') or '?':<16} {role:<9} {eero.get('status')}"
            )


asyncio.run(main())
```

To see every field a node reports, print one record with `json.dumps(record, indent=2)`.

[`get_eero(eero_id)`](/reference/client/eeros/#get_eero) reads a single node. It accepts `refresh_cache`, but it is never served from the cache: every call goes to the API.

## Uptime and last reboot

Each eero record carries reboot markers: `last_reboot` and `uptime.since_last_reboot_s`. They are the reliable way to see whether a node actually restarted, because a reboot happens some time after the API accepts the request.

```python title="uptime.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        eeros = (await client.get_eeros(refresh_cache=True)).get("data") or []
        for eero in eeros:
            uptime = (eero.get("uptime") or {}).get("since_last_reboot_s")
            hours = f"{uptime / 3600:.1f} h" if isinstance(uptime, (int, float)) else "unknown"
            print(f"{eero.get('location') or '?':<16} up {hours:<10} last reboot: {eero.get('last_reboot')}")


asyncio.run(main())
```

## Rebooting a node

[`reboot_eero(eero_id)`](/reference/client/eeros/#reboot_eero) restarts one eero. Only that node reboots. Devices attached to it drop off or roam to another node until it comes back.

```python title="reboot_one.py"
import asyncio

from eero import EeroClient, id_from_url

LOCATION = "Office"   # the location label shown in the Eero app


async def main() -> None:
    async with EeroClient() as client:
        eeros = (await client.get_eeros(refresh_cache=True)).get("data") or []
        target = next((e for e in eeros if e.get("location") == LOCATION), None)
        if target is None:
            print(f"No eero at {LOCATION!r}")
            return
        if target.get("gateway"):
            print("That is the gateway; rebooting it takes the whole network offline.")
            return

        await client.reboot_eero(id_from_url(target["url"]))
        print("Reboot accepted. Check last_reboot in a few minutes to confirm.")


asyncio.run(main())
```

:::caution
Reboot one node at a time and wait for it to come back. Never retry a reboot in a loop: the API answers before the node restarts, so a quick retry only queues another restart. To restart every node, see `reboot_network()` on the [Networks](/guides/networks/#changing-the-network) page.
:::

### Port power actions

[`node_action(eero_id, action)`](/reference/client/eeros/#node_action) runs a node-level power action. `action` is `"POWER_CYCLE_ALL_PORTS"` or `"POWER_CYCLE_ALL_PORTS_AND_REBOOT"`; the second one also reboots the eero. [`port_action(eero_id, interface_number, action)`](/reference/client/eeros/#port_action) acts on a single port. Both log a `WARNING` because their side effects are not fully characterised, and both need an explicit or preferred network.

## Status LED

| Method | What it does |
|---|---|
| [`get_led_status(eero_id)`](/reference/client/eeros/#get_led_status) | Read the LED state. The response reports whether it is on as `led_on` |
| [`set_led(eero_id, enabled)`](/reference/client/eeros/#set_led) | Turn the LED on or off |
| [`set_led_brightness(eero_id, brightness)`](/reference/client/eeros/#set_led_brightness) | Set the brightness, an integer from 0 to 100 |

These need an explicit or preferred network. Calling `get_networks()` once sets a preferred network.

```python title="leds_off.py"
import asyncio

from eero import EeroClient, id_from_url


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()   # sets the preferred network
        for eero in (await client.get_eeros()).get("data") or []:
            eero_id = id_from_url(eero["url"])
            status = (await client.get_led_status(eero_id)).get("data") or {}
            if status.get("led_on") is False:
                continue   # already off: skip the write
            await client.set_led(eero_id, False)
            print(f"LED off: {eero.get('location')}")


asyncio.run(main())
```

## Location label

[`set_location(eero_id, location)`](/reference/client/eeros/#set_location) sets the descriptive label shown in the app, such as `"Office"`. It logs a `WARNING` because it is not verified against a live network.

## Beacon nightlight

Eero Beacon nodes have a nightlight. Read it with [`get_nightlight(eero_id)`](/reference/client/eeros/#get_nightlight) and change it with [`set_nightlight()`](/reference/client/eeros/#set_nightlight), which takes `enabled`, `brightness_percentage` (0 to 100) and `schedule` as optional arguments. Only the fields you pass are sent. `schedule` is passed to the API unchanged, so take its shape from a `get_nightlight()` response.

`set_nightlight_brightness()` and `set_nightlight_schedule()` are shortcuts that set one field.

## Support record

[`get_eero_support(eero_serial)`](/reference/client/eeros/#get_eero_support) takes the node's **serial number**, not its ID. It returns 404 (`EeroNotFoundException`) for some nodes.
