---
title: Eero nodes
description: List the eeros (access points) in an Eero mesh network, check their uptime and last reboot, reboot one eero, power-cycle its ports, and control status LEDs and Beacon nightlights with eero-api.
---

List the eeros in your network, check when each one last restarted, reboot a single eero, and control status lights.

An _eero_ is one access point in an Eero _mesh_, the set of access points that work together as one Wi-Fi network. One eero is the gateway, which connects to your modem; the others extend the network. These docs say "eero" for an access point and "device" for a client that connects to it. Each eero has its own ID: the last segment of the `url` in its record.

## List the eeros

[`get_eeros()`](/reference/client/eeros/#get_eeros) returns the eeros in a network. In this response, `data` is a **list**. `get_eeros()` discovers a network automatically when you pass none, and it is cached for `cache_timeout` seconds.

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

To see every field that an eero reports, print one record with `json.dumps(record, indent=2)`.

[`get_eero(eero_id)`](/reference/client/eeros/#get_eero) reads one eero. It accepts `refresh_cache`, but the client never serves it from the cache: every call goes to the API.

## Check uptime and the last reboot

Each eero record includes two reboot markers: `last_reboot` and `uptime.since_last_reboot_s`. Use them to confirm that an eero actually restarted, because the restart happens some time after the API accepts a reboot request.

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

## Reboot one eero

[`reboot_eero(eero_id)`](/reference/client/eeros/#reboot_eero) restarts one eero. Only that eero restarts. Devices connected to it disconnect or move to another eero until it comes back.

The following example reboots the eero at one location, and refuses to reboot the gateway:

```python title="reboot_one.py"
import asyncio

from eero import EeroClient, id_from_url

LOCATION = "Office"  # the location label that the Eero app shows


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

:::caution[Reboot one eero at a time]
Wait for each eero to come back before you reboot the next one. Never retry a reboot in a loop: the API answers before the eero restarts, so a fast retry only queues another restart. To restart every eero, see `reboot_network()` in [Change network-wide values](/guides/networks/#change-network-wide-values).
:::

### Power-cycle ports

[`node_action(eero_id, action)`](/reference/client/eeros/#node_action) runs a power action on one eero. Set `action` to one of these values:

- `"POWER_CYCLE_ALL_PORTS"` power-cycles every port on the eero.
- `"POWER_CYCLE_ALL_PORTS_AND_REBOOT"` power-cycles every port and also reboots the eero.

[`port_action(eero_id, interface_number, action)`](/reference/client/eeros/#port_action) acts on one port.

Both methods log a `WARNING` because their side effects aren't fully characterized. Both need an explicit `network_id` or a preferred network.

## Control the status LED

- [`get_led_status(eero_id)`](/reference/client/eeros/#get_led_status) reads the LED state. The response reports whether the LED is on in `led_on`.
- [`set_led(eero_id, enabled)`](/reference/client/eeros/#set_led) turns the LED on or off.
- [`set_led_brightness(eero_id, brightness)`](/reference/client/eeros/#set_led_brightness) sets the brightness to an integer from 0 to 100.

These methods need an explicit `network_id` or a preferred network. Calling `get_networks()` once sets a preferred network.

The following example turns off every LED that is on, and skips the write for LEDs that are already off:

```python title="leds_off.py"
import asyncio

from eero import EeroClient, id_from_url


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network
        for eero in (await client.get_eeros()).get("data") or []:
            eero_id = id_from_url(eero["url"])
            status = (await client.get_led_status(eero_id)).get("data") or {}
            if status.get("led_on") is False:
                continue  # already off: skip the write
            await client.set_led(eero_id, False)
            print(f"LED off: {eero.get('location')}")


asyncio.run(main())
```

## Set the location label

[`set_location(eero_id, location)`](/reference/client/eeros/#set_location) sets the label that the Eero app shows for an eero, such as `"Office"`. It logs a `WARNING` because it isn't verified against a live network.

## Control the Beacon nightlight

Eero Beacon access points have a nightlight.

- To read it, call [`get_nightlight(eero_id)`](/reference/client/eeros/#get_nightlight).
- To change it, call [`set_nightlight()`](/reference/client/eeros/#set_nightlight). Its optional arguments are `enabled`, `brightness_percentage` (0 to 100), and `schedule`. The SDK sends only the arguments that you pass. It sends `schedule` to the API unchanged, so copy its shape from a `get_nightlight()` response.
- To set one field, call [`set_nightlight_brightness()`](/reference/client/eeros/#set_nightlight_brightness) or [`set_nightlight_schedule()`](/reference/client/eeros/#set_nightlight_schedule).

## Read the support record

[`get_eero_support(eero_serial)`](/reference/client/eeros/#get_eero_support) takes the eero's **serial number**, not its ID. For some eeros it returns HTTP 404, which raises `EeroNotFoundException`.

## Related

- [Networks](/guides/networks/): restart every eero with `reboot_network()`.
- [Devices](/guides/devices/): the clients that connect to your eeros.
- [Error handling](/guides/error-handling/#never-retry-writes): why you never retry a reboot or other write.
