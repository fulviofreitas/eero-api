---
title: "Eero nodes"
description: "EeroClient methods that list and read eero nodes, reboot them, and control LEDs, nightlights, ports, and node actions, with signatures, parameters, return values, and side effects."
sidebar:
  order: 14
---

These are `EeroClient` methods that wrap [`api.eeros`](/reference/domains/eeros/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_connections`](#get_connections) | Get an Eero device's client connections. |
| [`get_eero`](#get_eero) | Get information about a specific Eero device. <span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`get_eero_support`](#get_eero_support) | Get an eero's support record (404 on some nodes). |
| [`get_eeros`](#get_eeros) | Get list of Eero devices. <span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`get_led_status`](#get_led_status) | Get LED status. |
| [`get_nightlight`](#get_nightlight) | Get nightlight settings. |
| [`led_cycle`](#led_cycle) | Cycle an eero's LED colors. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`nightlight_override`](#nightlight_override) | Override the nightlight brightness. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`node_action`](#node_action) | Run a node action (port power cycle, optionally with reboot). <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart the eero">may restart eero</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`port_action`](#port_action) | Run a port action on an eero. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`reboot_eero`](#reboot_eero) | Reboot an Eero device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot-node" title="Restarts the targeted eero">restarts eero</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`set_led`](#set_led) | Set LED on/off. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`set_led_brightness`](#set_led_brightness) | Set LED brightness. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`set_location`](#set_location) | Set the descriptive location label for an Eero device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_nightlight`](#set_nightlight) | Set nightlight settings. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_nightlight_brightness`](#set_nightlight_brightness) | Set nightlight brightness. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_nightlight_schedule`](#set_nightlight_schedule) | Set nightlight schedule. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_connections

Get an Eero device's client connections.

```python
async def get_connections(
    eero_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.eeros.get_connections`](/reference/domains/eeros/#get_connections).

### get_eero

<span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Get information about a specific Eero device.

```python
async def get_eero(
    eero_id: str,
    network_id: Optional[str] = None,
    refresh_cache: bool = False,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | ID of the Eero device to get. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `refresh_cache` | `bool` | `False` | Whether to refresh the cache. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

Wraps [`api.eeros.get_eero`](/reference/domains/eeros/#get_eero).

### get_eero_support

Get an eero's support record (404 on some nodes).

```python
async def get_eero_support(eero_serial: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_serial` | `str` | Required | A bare eero serial/ID, API-returned path, or absolute URL. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.eeros.get_eero_support`](/reference/domains/eeros/#get_eero_support).

### get_eeros

<span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Get list of Eero devices.

```python
async def get_eeros(
    network_id: Optional[str] = None,
    refresh_cache: bool = False,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network to get Eeros from (uses preferred if None). |
| `refresh_cache` | `bool` | `False` | Whether to refresh the cache. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroException`: If no network ID is available

Wraps [`api.eeros.get_eeros`](/reference/domains/eeros/#get_eeros).

### get_led_status

Get LED status.

```python
async def get_led_status(
    eero_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.eeros.get_led_status`](/reference/domains/eeros/#get_led_status).

### get_nightlight

Get nightlight settings.

```python
async def get_nightlight(
    eero_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.eeros.get_nightlight`](/reference/domains/eeros/#get_nightlight).

### led_cycle

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Cycle an eero's LED colors.

```python
async def led_cycle(
    eero_serial: str,
    *,
    colors: Any,
    duration: str,
    time_per_color: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_serial` | `str` | Required | A bare eero serial/ID, API-returned path, or absolute URL. |
| `colors` | `Any` | Required | The color sequence to cycle through, sent as repeated `colors[]` form fields. Keyword-only. |
| `duration` | `str` | Required | The total cycle duration, forwarded to the API unchanged. Keyword-only. |
| `time_per_color` | `str` | Required | The time spent on each color, forwarded to the API unchanged. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.eeros.led_cycle`](/reference/domains/eeros/#led_cycle).

### nightlight_override

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Override the nightlight brightness.

```python
async def nightlight_override(
    eero_id: str,
    *,
    brightness_percentage: int,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `brightness_percentage` | `int` | Required | Brightness level, an integer in [0, 100]. Keyword-only. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.eeros.nightlight_override`](/reference/domains/eeros/#nightlight_override).

### node_action

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart the eero">may restart eero</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Run a node action (port power cycle, optionally with reboot).

```python
async def node_action(
    eero_id: str,
    action: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `action` | `str` | Required | `"POWER_CYCLE_ALL_PORTS"` or `"POWER_CYCLE_ALL_PORTS_AND_REBOOT"`. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Unverified write; the reboot variant restarts the node.

Wraps [`api.eeros.node_action`](/reference/domains/eeros/#node_action).

### port_action

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Run a port action on an eero.

```python
async def port_action(
    eero_id: str,
    interface_number: str,
    action: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `interface_number` | `str` | Required | The port's interface number, as returned by the eero's own port listing. |
| `action` | `str` | Required | One of `"ENABLE_DATA"`, `"DISABLE_DATA"`, `"ENABLE_POE"`, `"DISABLE_POE"`, `"ENABLE_PORT"`, `"DISABLE_PORT"`, `"RESTART_POWER"`, `"ENABLE_PORT_SECURITY"`, `"DISABLE_PORT_SECURITY"`. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.eeros.port_action`](/reference/domains/eeros/#port_action).

### reboot_eero

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot-node" title="Restarts the targeted eero">restarts eero</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Reboot an Eero device.

```python
async def reboot_eero(
    eero_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | ID of the Eero device to reboot. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

Wraps [`api.eeros.reboot_eero`](/reference/domains/eeros/#reboot_eero).

### set_led

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Set LED on/off.

```python
async def set_led(
    eero_id: str,
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | True to turn LED on, False to turn off. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.eeros.set_led`](/reference/domains/eeros/#set_led).

### set_led_brightness

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Set LED brightness.

```python
async def set_led_brightness(
    eero_id: str,
    brightness: int,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `brightness` | `int` | Required | Brightness level, an integer in [0, 100]. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.eeros.set_led_brightness`](/reference/domains/eeros/#set_led_brightness).

### set_location

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the descriptive location label for an Eero device.

```python
async def set_location(
    eero_id: str,
    location: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `location` | `str` | Required | The new location label, e.g. `"Living Room"`. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read `get_eero` first, and only issue this write when the stored location differs from the desired one.

Wraps [`api.eeros.set_location`](/reference/domains/eeros/#set_location).

### set_nightlight

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set nightlight settings.

```python
async def set_nightlight(
    eero_id: str,
    enabled: Optional[bool] = None,
    brightness_percentage: Optional[int] = None,
    schedule: Optional[Dict[str, Any]] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `enabled` | `Optional[bool]` | `None` | True to enable the nightlight, False to disable. Omitted from the request when `None`. |
| `brightness_percentage` | `Optional[int]` | `None` | Brightness level, an integer in [0, 100]. Omitted from the request when `None`. |
| `schedule` | `Optional[Dict[str, Any]]` | `None` | — |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read `get_nightlight` first, and only issue this write when the stored settings differ from the desired ones.

Wraps [`api.eeros.set_nightlight`](/reference/domains/eeros/#set_nightlight).

### set_nightlight_brightness

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set nightlight brightness.

```python
async def set_nightlight_brightness(
    eero_id: str,
    brightness_percentage: int,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `brightness_percentage` | `int` | Required | — |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Convenience wrapper around `set_nightlight` for just the brightness field.

Wraps [`api.eeros.set_nightlight`](/reference/domains/eeros/#set_nightlight) through [`set_nightlight`](#set_nightlight).

### set_nightlight_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set nightlight schedule.

```python
async def set_nightlight_schedule(
    eero_id: str,
    schedule: Dict[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `schedule` | `Dict[str, Any]` | Required | — |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Convenience wrapper around `set_nightlight` for just the schedule field.

Wraps [`api.eeros.set_nightlight`](/reference/domains/eeros/#set_nightlight) through [`set_nightlight`](#set_nightlight).
