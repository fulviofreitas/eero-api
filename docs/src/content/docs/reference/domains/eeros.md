---
title: "eeros — EerosAPI"
description: "Eero devices API for Eero: the 17 public members of EerosAPI (api.eeros)."
sidebar:
  label: "eeros"
  order: 14
---

`EerosAPI` is reached as `api.eeros` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `EerosAPI` |
| Module | `eero.api.eeros` |
| Access | `api.eeros` |

## Class docstring

Eero devices API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_connections`](#get_connections) | async | Get an Eero device's client connections |
| [`get_eero`](#get_eero) | async | Get information about a specific Eero device |
| [`get_eero_support`](#get_eero_support) | async | Get support diagnostics for an Eero device |
| [`get_eeros`](#get_eeros) | async | Get list of Eero devices |
| [`get_led_status`](#get_led_status) | async | Get LED status for an Eero device |
| [`get_nightlight`](#get_nightlight) | async | Get nightlight settings for an Eero Beacon device |
| [`led_cycle`](#led_cycle) | async | Cycle an Eero device's LED through a sequence of colors |
| [`nightlight_override`](#nightlight_override) | async | Preview a nightlight brightness override on an Eero Beacon |
| [`node_action`](#node_action) | async | Perform a node-level power action on an Eero device |
| [`port_action`](#port_action) | async | Perform a port-level action on an Eero device |
| [`reboot_eero`](#reboot_eero) | async | Reboot an Eero device |
| [`set_led`](#set_led) | async | Set LED on/off for an Eero device |
| [`set_led_brightness`](#set_led_brightness) | async | Set LED brightness for an Eero device |
| [`set_location`](#set_location) | async | Set the descriptive location label for an Eero device |
| [`set_nightlight`](#set_nightlight) | async | Set nightlight settings for an Eero Beacon device |
| [`set_nightlight_brightness`](#set_nightlight_brightness) | async | Set nightlight brightness for an Eero Beacon device |
| [`set_nightlight_schedule`](#set_nightlight_schedule) | async | Set nightlight schedule for an Eero Beacon device |

## Reference

### get_connections

```python
async def get_connections(
    network_id: str,
    eero_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get an Eero device's client connections - returns raw Eero API response.

GETs the eero's `connections` link.

**Parameters**

- `network_id`: ID of the network the Eero belongs to (unused, kept for API compatibility)
- `eero_id`: A bare eero ID, API-returned path, or absolute URL.
- `parent`: The eero's own cached envelope, if the caller has one; when supplied, its published `connections` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_connections`](/reference/client/eeros/#get_connections)

### get_eero

```python
async def get_eero(
    network_id: str,
    eero_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get information about a specific Eero device - returns raw Eero API response.

**Parameters**

- `network_id`: ID of the network the Eero belongs to (unused, kept for API compatibility)
- `eero_id`: A bare eero ID, API-returned path, or absolute URL.
- `parent`: The eero's own cached envelope, if the caller has one; when supplied, its own `url` is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_eero`](/reference/client/eeros/#get_eero)

### get_eero_support

```python
async def get_eero_support(eero_serial: str) -> Dict[str, Any]: ...
```

Get support diagnostics for an Eero device - returns raw Eero API response.

GETs the eero's `support` sub-resource.

**Note:** this endpoint has been observed to return HTTP 404 on at
least one live node, so its availability may be model- or
state-dependent.

**Parameters**

- `eero_serial`: A bare eero serial/ID, API-returned path, or absolute URL.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroNotFoundException`: If this eero has no support diagnostics
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_eero_support`](/reference/client/eeros/#get_eero_support)

### get_eeros

```python
async def get_eeros(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get list of Eero devices - returns raw Eero API response.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, the network's published `eeros` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_eeros`](/reference/client/eeros/#get_eeros)

### get_led_status

```python
async def get_led_status(
    network_id: str,
    eero_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get LED status for an Eero device - returns raw Eero API response.

The raw response includes led_on and led_brightness in the data field.

**Parameters**

- `network_id`: ID of the network the Eero belongs to (unused, kept for API compatibility)
- `eero_id`: A bare eero ID, API-returned path, or absolute URL.
- `parent`: The eero's own cached envelope, if the caller has one. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_led_status`](/reference/client/eeros/#get_led_status)

### get_nightlight

```python
async def get_nightlight(
    network_id: str,
    eero_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get nightlight settings for an Eero Beacon device - returns raw Eero API response.

**Note:** Nightlight is only available on Eero Beacon devices. The
nightlight is a sub-resource whose URL lives at
`data.nightlight.url` on the eero envelope; when `parent`
carries that URL it is used directly, otherwise the eero is read
once to discover it.

**Parameters**

- `network_id`: ID of the network the Eero belongs to (unused, kept for API compatibility)
- `eero_id`: A bare eero ID, API-returned path, or absolute URL.
- `parent`: The eero's own cached envelope, if the caller has one. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroFeatureUnavailableException`: If this eero has no nightlight
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_nightlight`](/reference/client/eeros/#get_nightlight)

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
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Cycle an Eero device's LED through a sequence of colors - returns raw Eero API response.

Issues a form-encoded POST (`colors[]=...`, `duration=...`,
`time_per_color=...`) to the eero's `led_cycle` sub-resource.

:::caution
This write has not been confirmed against a live network to
change the node's light. Never retry a failed write in a loop.
:::

**Parameters**

- `eero_serial`: A bare eero serial/ID, API-returned path, or absolute URL.
- `colors`: The color sequence to cycle through, sent as repeated `colors[]` form fields.
- `duration`: The total cycle duration, forwarded to the API unchanged.
- `time_per_color`: The time spent on each color, forwarded to the API unchanged.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.led_cycle`](/reference/client/eeros/#led_cycle)

### nightlight_override

```python
async def nightlight_override(
    eero_id: str,
    *,
    brightness_percentage: int,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Preview a nightlight brightness override on an Eero Beacon - returns raw Eero API response.

Issues a form-encoded POST (`brightness_percentage=<decimal string>`) to the eero's `nightlight/override` sub-resource.

:::caution
This write has not been confirmed against a live network to
change the node's light. Never retry a failed write in a loop.
:::

**Parameters**

- `eero_id`: A bare eero ID, API-returned path, or absolute URL.
- `brightness_percentage`: Brightness level, an integer in [0, 100].

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `brightness_percentage` is not an integer in [0, 100]
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.nightlight_override`](/reference/client/eeros/#nightlight_override)

### node_action

```python
async def node_action(
    eero_id: str,
    action: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot this eero]
Power-cycles the eero's ports and, for `POWER_CYCLE_ALL_PORTS_AND_REBOOT`, reboots the eero.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Perform a node-level power action on an Eero device - returns raw Eero API response.

Issues a JSON POST to the eero's `action` sub-resource with
`{"action": ...}`.

:::caution
`POWER_CYCLE_ALL_PORTS_AND_REBOOT` reboots the eero; both
actions power-cycle its ports, dropping wired clients while they
renegotiate. Neither action's full effects have been confirmed
against a live network. Never retry a failed write in a loop.
:::

**Parameters**

- `eero_id`: A bare eero ID, API-returned path, or absolute URL.
- `action`: `"POWER_CYCLE_ALL_PORTS"` or `"POWER_CYCLE_ALL_PORTS_AND_REBOOT"`.
- `parent`: The eero's own cached envelope, if the caller has one; when supplied, its published `action` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `action` is not a declared node action
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.node_action`](/reference/client/eeros/#node_action)

### port_action

```python
async def port_action(
    eero_id: str,
    interface_number: str,
    action: str,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Perform a port-level action on an Eero device - returns raw Eero API response.

Issues a JSON POST to the eero's `ports/{interface_number}/action`
sub-resource with `{"action": ...}`.

:::caution
This write has not been confirmed against a live network, and
several of the declared actions (disabling data/PoE/the port
itself, or `RESTART_POWER`) are inherently disruptive to
whatever is connected to that port. Never retry a failed write
in a loop.
:::

**Parameters**

- `eero_id`: A bare eero ID, API-returned path, or absolute URL.
- `interface_number`: The port's interface number, as returned by the eero's own port listing.
- `action`: One of `"ENABLE_DATA"`, `"DISABLE_DATA"`, `"ENABLE_POE"`, `"DISABLE_POE"`, `"ENABLE_PORT"`, `"DISABLE_PORT"`, `"RESTART_POWER"`, `"ENABLE_PORT_SECURITY"`, `"DISABLE_PORT_SECURITY"`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `action` is not a declared port action
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.port_action`](/reference/client/eeros/#port_action)

### reboot_eero

```python
async def reboot_eero(
    network_id: str,
    eero_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::caution[Reboots this eero]
Restarts the targeted eero only; the rest of the mesh stays up.
:::

Reboot an Eero device - returns raw Eero API response.

Issues a POST with the two-character body `""` -- the shape the
API accepts for this parameterless operation -- to the eero's
`reboot` link.

Live-verified on 2026-09-20: this write returned HTTP 201, and only
the targeted eero's reboot marker (`last_reboot` /
`uptime.since_last_reboot_s` via `get_eeros`) moved -- the
network's other eeros did not reboot.

**Parameters**

- `network_id`: ID of the network the Eero belongs to (unused, kept for API compatibility)
- `eero_id`: A bare eero ID, API-returned path, or absolute URL.
- `parent`: The eero's own cached envelope, if the caller has one; when supplied, its published `reboot` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.reboot_eero`](/reference/client/eeros/#reboot_eero)

### set_led

```python
async def set_led(
    network_id: str,
    eero_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Set LED on/off for an Eero device - returns raw Eero API response.

Issues a form-encoded PUT (`led_on=true`/`led_on=false`) to the
eero's `led_action` link.

Live-verified on 2026-09-20: this write turned a node's light off
and back on, the read-back (`get_led_status`) and the app agreed,
and no node rebooted. The pre-v8.0.0 JSON write to the eero's own
URL (`{"led_on": bool}`) was live-verified to change nothing.

Read `get_led_status` first and skip the write when `led_on`
already matches; never retry it in a loop.

**Parameters**

- `network_id`: ID of the network the Eero belongs to (unused, kept for API compatibility)
- `eero_id`: A bare eero ID, API-returned path, or absolute URL.
- `enabled`: True to turn LED on, False to turn off.
- `parent`: The eero's own cached envelope, if the caller has one; when supplied, its published `led_action` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_led`](/reference/client/eeros/#set_led)

### set_led_brightness

```python
async def set_led_brightness(
    network_id: str,
    eero_id: str,
    brightness: int,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Set LED brightness for an Eero device - returns raw Eero API response.

Issues a form-encoded PUT (`led_brightness=<decimal string>`) to
the eero's `led_action` link.

Live-verified on 2026-09-20: this write changed a node's LED
brightness and the read-back (`get_led_status`) matched; no node
rebooted. Read `get_led_status` first and skip the write when the
stored value already matches; never retry it in a loop.

**Parameters**

- `network_id`: ID of the network the Eero belongs to (unused, kept for API compatibility)
- `eero_id`: A bare eero ID, API-returned path, or absolute URL.
- `brightness`: Brightness level, an integer in [0, 100].
- `parent`: The eero's own cached envelope, if the caller has one; when supplied, its published `led_action` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `brightness` is not an integer in [0, 100]
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_led_brightness`](/reference/client/eeros/#set_led_brightness)

### set_location

```python
async def set_location(
    network_id: str,
    eero_id: str,
    location: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the descriptive location label for an Eero device - returns raw Eero API response.

Issues a form-encoded PUT (`location=<value>`) to the eero's own
URL.

:::caution
This write has not been confirmed against a live network.
Follow the read-compare-skip discipline: read `get_eero` first,
and only issue this write when the stored location differs from
the desired one.
:::

**Parameters**

- `network_id`: ID of the network the Eero belongs to (unused, kept for API compatibility)
- `eero_id`: A bare eero ID, API-returned path, or absolute URL.
- `location`: The new location label, e.g. `"Living Room"`.
- `parent`: The eero's own cached envelope, if the caller has one; when supplied, its own `url` is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_location`](/reference/client/eeros/#set_location)

### set_nightlight

```python
async def set_nightlight(
    network_id: str,
    eero_id: str,
    *,
    enabled: Optional[bool] = None,
    brightness_percentage: Optional[int] = None,
    schedule: Optional[Mapping[str, Any]] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set nightlight settings for an Eero Beacon device - returns raw Eero API response.

Issues a JSON PUT to the nightlight sub-resource with exactly the
fields supplied among `enabled`, `brightness_percentage`, and
`schedule` -- the only fields the API's nightlight object accepts.
`schedule` is forwarded exactly as given, with no interpretation
of its shape.

:::caution
This write has not been confirmed against a live network.
Follow the read-compare-skip discipline: read `get_nightlight`
first, and only issue this write when the stored settings
differ from the desired ones.
:::

**Parameters**

- `network_id`: ID of the network the Eero belongs to (unused, kept for API compatibility)
- `eero_id`: A bare eero ID, API-returned path, or absolute URL.
- `enabled`: True to enable the nightlight, False to disable. Omitted from the request when `None`.
- `brightness_percentage`: Brightness level, an integer in [0, 100]. Omitted from the request when `None`.
- `schedule`: The nightlight schedule object, forwarded to the API unchanged. Omitted from the request when `None`.
- `parent`: The eero's own cached envelope, if the caller has one; used to discover the nightlight URL without an extra read. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If no field is supplied, or `brightness_percentage` is not an integer in [0, 100]
- `EeroFeatureUnavailableException`: If this eero has no nightlight
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_nightlight`](/reference/client/eeros/#set_nightlight)

### set_nightlight_brightness

```python
async def set_nightlight_brightness(
    network_id: str,
    eero_id: str,
    brightness_percentage: int,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Set nightlight brightness for an Eero Beacon device - returns raw Eero API response.

Convenience wrapper around `set_nightlight` for just the brightness
field.

**Parameters**

- `network_id`: ID of the network the Eero belongs to
- `eero_id`: A bare eero ID, API-returned path, or absolute URL.
- `brightness_percentage`: Brightness level, an integer in [0, 100].
- `parent`: The eero's own cached envelope, if the caller has one. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

### set_nightlight_schedule

```python
async def set_nightlight_schedule(
    network_id: str,
    eero_id: str,
    schedule: Mapping[str, Any],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Set nightlight schedule for an Eero Beacon device - returns raw Eero API response.

Convenience wrapper around `set_nightlight` for just the schedule
field. `schedule` is forwarded to the API unchanged.

**Parameters**

- `network_id`: ID of the network the Eero belongs to
- `eero_id`: A bare eero ID, API-returned path, or absolute URL.
- `schedule`: The nightlight schedule object, forwarded unchanged.
- `parent`: The eero's own cached envelope, if the caller has one. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`
