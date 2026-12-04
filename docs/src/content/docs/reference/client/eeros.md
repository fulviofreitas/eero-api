---
title: "Eero nodes"
description: "EeroClient methods for Eero nodes (api.eeros): signatures, parameters, return values and side effects."
sidebar:
  order: 14
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.eeros`](/reference/domains/eeros/).

## Methods

| Method | Summary | `network_id` | `refresh_cache` |
|---|---|---|---|
| [`get_connections`](#get_connections) | Get an Eero device's client connections | explicit or preferred |  |
| [`get_eero`](#get_eero) | Get information about a specific Eero device | auto-discover | yes |
| [`get_eero_support`](#get_eero_support) | Get an eero's support record (404 on some nodes) | — |  |
| [`get_eeros`](#get_eeros) | Get list of Eero devices | auto-discover | yes |
| [`get_led_status`](#get_led_status) | Get LED status | explicit or preferred |  |
| [`get_nightlight`](#get_nightlight) | Get nightlight settings | explicit or preferred |  |
| [`led_cycle`](#led_cycle) | Cycle an eero's LED colours (unverified write) | — |  |
| [`nightlight_override`](#nightlight_override) | Override the nightlight brightness (unverified write) | explicit or preferred |  |
| [`node_action`](#node_action) | Run a node action (port power cycle, optionally with reboot) | explicit or preferred |  |
| [`port_action`](#port_action) | Run a port action on an eero (unverified write) | explicit or preferred |  |
| [`reboot_eero`](#reboot_eero) | Reboot an Eero device | auto-discover |  |
| [`set_led`](#set_led) | Set LED on/off | explicit or preferred |  |
| [`set_led_brightness`](#set_led_brightness) | Set LED brightness | explicit or preferred |  |
| [`set_location`](#set_location) | Set the descriptive location label for an Eero device | explicit or preferred |  |
| [`set_nightlight`](#set_nightlight) | Set nightlight settings | explicit or preferred |  |
| [`set_nightlight_brightness`](#set_nightlight_brightness) | Set nightlight brightness | explicit or preferred |  |
| [`set_nightlight_schedule`](#set_nightlight_schedule) | Set nightlight schedule | explicit or preferred |  |

## Reference

### get_connections

```python
async def get_connections(
    eero_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get an Eero device's client connections - returns raw Eero API response.

**Wraps:** [`api.eeros.get_connections`](/reference/domains/eeros/#get_connections)

### get_eero

```python
async def get_eero(
    eero_id: str,
    network_id: Optional[str] = None,
    refresh_cache: bool = False,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Served from the in-memory cache when fresh; pass `refresh_cache=True` to bypass it.
:::

Get information about a specific Eero device - returns raw Eero API response.

**Parameters**

- `eero_id`: ID of the Eero device to get
- `network_id`: ID of the network (uses preferred if None)
- `refresh_cache`: Whether to refresh the cache

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.eeros.get_eero`](/reference/domains/eeros/#get_eero)

### get_eero_support

```python
async def get_eero_support(eero_serial: str) -> Dict[str, Any]: ...
```

Get an eero's support record - returns raw Eero API response (404 on some nodes).

**Wraps:** [`api.eeros.get_eero_support`](/reference/domains/eeros/#get_eero_support)

### get_eeros

```python
async def get_eeros(
    network_id: Optional[str] = None,
    refresh_cache: bool = False,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Served from the in-memory cache when fresh; pass `refresh_cache=True` to bypass it.
:::

Get list of Eero devices - returns raw Eero API response.

**Parameters**

- `network_id`: ID of the network to get Eeros from (uses preferred if None)
- `refresh_cache`: Whether to refresh the cache

**Returns:** Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.eeros.get_eeros`](/reference/domains/eeros/#get_eeros)

### get_led_status

```python
async def get_led_status(
    eero_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get LED status - returns raw Eero API response.

**Wraps:** [`api.eeros.get_led_status`](/reference/domains/eeros/#get_led_status)

### get_nightlight

```python
async def get_nightlight(
    eero_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get nightlight settings - returns raw Eero API response.

**Wraps:** [`api.eeros.get_nightlight`](/reference/domains/eeros/#get_nightlight)

### led_cycle

```python
async def led_cycle(
    eero_serial: str,
    *,
    colors: Any,
    duration: str,
    time_per_color: str,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.eeros.led_cycle` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Cycle an eero's LED colours - returns raw Eero API response (unverified write).

**Wraps:** [`api.eeros.led_cycle`](/reference/domains/eeros/#led_cycle)

### nightlight_override

```python
async def nightlight_override(
    eero_id: str,
    *,
    brightness_percentage: int,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.eeros.nightlight_override` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Override the nightlight brightness - returns raw Eero API response (unverified write).

**Wraps:** [`api.eeros.nightlight_override`](/reference/domains/eeros/#nightlight_override)

### node_action

```python
async def node_action(
    eero_id: str,
    action: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot this eero]
Power-cycles the eero's ports and, for `POWER_CYCLE_ALL_PORTS_AND_REBOOT`, reboots the eero.
:::

:::note[Logs a WARNING]
The wrapped `api.eeros.node_action` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Run a node action (port power cycle, optionally with reboot) - raw response.

Unverified write; the reboot variant restarts the node.

**Wraps:** [`api.eeros.node_action`](/reference/domains/eeros/#node_action)

### port_action

```python
async def port_action(
    eero_id: str,
    interface_number: str,
    action: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.eeros.port_action` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Run a port action on an eero - returns raw Eero API response (unverified write).

**Wraps:** [`api.eeros.port_action`](/reference/domains/eeros/#port_action)

### reboot_eero

```python
async def reboot_eero(
    eero_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::caution[Reboots this eero]
Restarts the targeted eero only; the rest of the mesh stays up.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Invalidates the related cached sections after the call.
:::

Reboot an Eero device - returns raw Eero API response.

**Parameters**

- `eero_id`: ID of the Eero device to reboot
- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.eeros.reboot_eero`](/reference/domains/eeros/#reboot_eero)

### set_led

```python
async def set_led(
    eero_id: str,
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set LED on/off - returns raw Eero API response.

**Wraps:** [`api.eeros.set_led`](/reference/domains/eeros/#set_led)

### set_led_brightness

```python
async def set_led_brightness(
    eero_id: str,
    brightness: int,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set LED brightness - returns raw Eero API response.

**Wraps:** [`api.eeros.set_led_brightness`](/reference/domains/eeros/#set_led_brightness)

### set_location

```python
async def set_location(
    eero_id: str,
    location: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.eeros.set_location` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set the descriptive location label for an Eero device - returns raw Eero API response.

:::caution
This write has not been confirmed against a live network. Follow
the read-compare-skip discipline: read `get_eero` first, and
only issue this write when the stored location differs from the
desired one.
:::

**Wraps:** [`api.eeros.set_location`](/reference/domains/eeros/#set_location)

### set_nightlight

```python
async def set_nightlight(
    eero_id: str,
    enabled: Optional[bool] = None,
    brightness_percentage: Optional[int] = None,
    schedule: Optional[Dict[str, Any]] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.eeros.set_nightlight` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set nightlight settings - returns raw Eero API response.

:::caution
This write has not been confirmed against a live network.
Follow the read-compare-skip discipline: read `get_nightlight`
first, and only issue this write when the stored settings
differ from the desired ones.
:::

**Wraps:** [`api.eeros.set_nightlight`](/reference/domains/eeros/#set_nightlight)

### set_nightlight_brightness

```python
async def set_nightlight_brightness(
    eero_id: str,
    brightness_percentage: int,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.eeros.set_nightlight` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Set nightlight brightness - returns raw Eero API response.

Convenience wrapper around `set_nightlight` for just the brightness
field.

**Wraps:** [`set_nightlight`](#set_nightlight), which calls [`api.eeros.set_nightlight`](/reference/domains/eeros/#set_nightlight)

### set_nightlight_schedule

```python
async def set_nightlight_schedule(
    eero_id: str,
    schedule: Dict[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.eeros.set_nightlight` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Set nightlight schedule - returns raw Eero API response.

Convenience wrapper around `set_nightlight` for just the schedule
field.

**Wraps:** [`set_nightlight`](#set_nightlight), which calls [`api.eeros.set_nightlight`](/reference/domains/eeros/#set_nightlight)
