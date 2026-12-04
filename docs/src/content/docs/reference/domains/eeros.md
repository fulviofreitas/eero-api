---
title: "eeros — EerosAPI"
description: "EerosAPI (api.eeros) methods that list and read eero nodes, reboot them, and control LEDs, nightlights, ports, and node actions, with signatures, parameters, return values, and side effects."
sidebar:
  label: "eeros"
  order: 14
---

Access `EerosAPI` as `api.eeros` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/eeros/).

## Methods

| Method | Description |
|---|---|
| [`get_connections`](#get_connections) | Get an Eero device's client connections. |
| [`get_eero`](#get_eero) | Get information about a specific Eero device. |
| [`get_eero_support`](#get_eero_support) | Get support diagnostics for an Eero device. |
| [`get_eeros`](#get_eeros) | Get list of Eero devices. |
| [`get_led_status`](#get_led_status) | Get LED status for an Eero device. |
| [`get_nightlight`](#get_nightlight) | Get nightlight settings for an Eero Beacon device. |
| [`led_cycle`](#led_cycle) | Cycle an Eero device's LED through a sequence of colors. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`nightlight_override`](#nightlight_override) | Preview a nightlight brightness override on an Eero Beacon. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`node_action`](#node_action) | Perform a node-level power action on an Eero device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart the eero">may restart eero</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`port_action`](#port_action) | Perform a port-level action on an Eero device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`reboot_eero`](#reboot_eero) | Reboot an Eero device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot-node" title="Restarts the targeted eero">restarts eero</span> |
| [`set_led`](#set_led) | Set LED on/off for an Eero device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`set_led_brightness`](#set_led_brightness) | Set LED brightness for an Eero device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`set_location`](#set_location) | Set the descriptive location label for an Eero device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_nightlight`](#set_nightlight) | Set nightlight settings for an Eero Beacon device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_nightlight_brightness`](#set_nightlight_brightness) | Set nightlight brightness for an Eero Beacon device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_nightlight_schedule`](#set_nightlight_schedule) | Set nightlight schedule for an Eero Beacon device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_connections

Get an Eero device's client connections.

```python
async def get_connections(
    network_id: str,
    eero_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the Eero belongs to (unused, kept for API compatibility). |
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The eero's own cached envelope, if the caller has one; when supplied, its published `connections` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs the eero's `connections` link.

Called by [`EeroClient.get_connections`](/reference/client/eeros/#get_connections).

### get_eero

Get information about a specific Eero device.

```python
async def get_eero(
    network_id: str,
    eero_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the Eero belongs to (unused, kept for API compatibility). |
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The eero's own cached envelope, if the caller has one; when supplied, its own `url` is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.get_eero`](/reference/client/eeros/#get_eero).

### get_eero_support

Get support diagnostics for an Eero device.

```python
async def get_eero_support(eero_serial: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_serial` | `str` | Required | A bare eero serial/ID, API-returned path, or absolute URL. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroNotFoundException`: If this eero has no support diagnostics
- `EeroAPIException`: If the API returns an error

GETs the eero's `support` sub-resource.

Note: this endpoint has been observed to return HTTP 404 on at least one live node, so its availability may be model- or state-dependent.

Called by [`EeroClient.get_eero_support`](/reference/client/eeros/#get_eero_support).

### get_eeros

Get list of Eero devices.

```python
async def get_eeros(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, the network's published `eeros` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.get_eeros`](/reference/client/eeros/#get_eeros).

### get_led_status

Get LED status for an Eero device.

```python
async def get_led_status(
    network_id: str,
    eero_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the Eero belongs to (unused, kept for API compatibility). |
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The eero's own cached envelope, if the caller has one. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

The raw response includes led_on and led_brightness in the data field.

Called by [`EeroClient.get_led_status`](/reference/client/eeros/#get_led_status).

### get_nightlight

Get nightlight settings for an Eero Beacon device.

```python
async def get_nightlight(
    network_id: str,
    eero_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the Eero belongs to (unused, kept for API compatibility). |
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The eero's own cached envelope, if the caller has one. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroFeatureUnavailableException`: If this eero has no nightlight
- `EeroAPIException`: If the API returns an error

Note: Nightlight is only available on Eero Beacon devices. The nightlight is a sub-resource whose URL lives at `data.nightlight.url` on the eero envelope; when `parent` carries that URL it is used directly, otherwise the eero is read once to discover it.

Called by [`EeroClient.get_nightlight`](/reference/client/eeros/#get_nightlight).

### led_cycle

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Cycle an Eero device's LED through a sequence of colors.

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

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a form-encoded POST (`colors[]=...`, `duration=...`, `time_per_color=...`) to the eero's `led_cycle` sub-resource.

**Warning:** This write has not been confirmed against a live network to change the node's light. Never retry a failed write in a loop.

Called by [`EeroClient.led_cycle`](/reference/client/eeros/#led_cycle).

### nightlight_override

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Preview a nightlight brightness override on an Eero Beacon.

```python
async def nightlight_override(
    eero_id: str,
    *,
    brightness_percentage: int,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `brightness_percentage` | `int` | Required | Brightness level, an integer in [0, 100]. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `brightness_percentage` is not an integer in [0, 100]
- `EeroAPIException`: If the API returns an error

Issues a form-encoded POST (`brightness_percentage=<decimal string>`) to the eero's `nightlight/override` sub-resource.

**Warning:** This write has not been confirmed against a live network to change the node's light. Never retry a failed write in a loop.

Called by [`EeroClient.nightlight_override`](/reference/client/eeros/#nightlight_override).

### node_action

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart the eero">may restart eero</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Perform a node-level power action on an Eero device.

```python
async def node_action(
    eero_id: str,
    action: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `action` | `str` | Required | `"POWER_CYCLE_ALL_PORTS"` or `"POWER_CYCLE_ALL_PORTS_AND_REBOOT"`. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The eero's own cached envelope, if the caller has one; when supplied, its published `action` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `action` is not a declared node action
- `EeroAPIException`: If the API returns an error

Issues a JSON POST to the eero's `action` sub-resource with `{"action": ...}`.

**Warning:** `POWER_CYCLE_ALL_PORTS_AND_REBOOT` reboots the eero; both actions power-cycle its ports, dropping wired clients while they renegotiate. Neither action's full effects have been confirmed against a live network. Never retry a failed write in a loop.

Called by [`EeroClient.node_action`](/reference/client/eeros/#node_action).

### port_action

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Perform a port-level action on an Eero device.

```python
async def port_action(
    eero_id: str,
    interface_number: str,
    action: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `interface_number` | `str` | Required | The port's interface number, as returned by the eero's own port listing. |
| `action` | `str` | Required | One of `"ENABLE_DATA"`, `"DISABLE_DATA"`, `"ENABLE_POE"`, `"DISABLE_POE"`, `"ENABLE_PORT"`, `"DISABLE_PORT"`, `"RESTART_POWER"`, `"ENABLE_PORT_SECURITY"`, `"DISABLE_PORT_SECURITY"`. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `action` is not a declared port action
- `EeroAPIException`: If the API returns an error

Issues a JSON POST to the eero's `ports/{interface_number}/action` sub-resource with `{"action": ...}`.

**Warning:** This write has not been confirmed against a live network, and several of the declared actions (disabling data/PoE/the port itself, or `RESTART_POWER`) are inherently disruptive to whatever is connected to that port. Never retry a failed write in a loop.

Called by [`EeroClient.port_action`](/reference/client/eeros/#port_action).

### reboot_eero

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot-node" title="Restarts the targeted eero">restarts eero</span>

Reboot an Eero device.

```python
async def reboot_eero(
    network_id: str,
    eero_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the Eero belongs to (unused, kept for API compatibility). |
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The eero's own cached envelope, if the caller has one; when supplied, its published `reboot` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a POST with the two-character body `""` — the shape the API accepts for this parameterless operation — to the eero's `reboot` link.

Live-verified on 2026-09-20: this write returned HTTP 201, and only the targeted eero's reboot marker (`last_reboot` / `uptime.since_last_reboot_s` via `get_eeros`) moved — the network's other eeros did not reboot.

Called by [`EeroClient.reboot_eero`](/reference/client/eeros/#reboot_eero).

### set_led

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Set LED on/off for an Eero device.

```python
async def set_led(
    network_id: str,
    eero_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the Eero belongs to (unused, kept for API compatibility). |
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | True to turn LED on, False to turn off. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The eero's own cached envelope, if the caller has one; when supplied, its published `led_action` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a form-encoded PUT (`led_on=true`/`led_on=false`) to the eero's `led_action` link.

Live-verified on 2026-09-20: this write turned a node's light off and back on, the read-back (`get_led_status`) and the app agreed, and no node rebooted. The pre-v8.0.0 JSON write to the eero's own URL (`{"led_on": bool}`) was live-verified to change nothing.

Read `get_led_status` first and skip the write when `led_on` already matches; never retry it in a loop.

Called by [`EeroClient.set_led`](/reference/client/eeros/#set_led).

### set_led_brightness

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Set LED brightness for an Eero device.

```python
async def set_led_brightness(
    network_id: str,
    eero_id: str,
    brightness: int,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the Eero belongs to (unused, kept for API compatibility). |
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `brightness` | `int` | Required | Brightness level, an integer in [0, 100]. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The eero's own cached envelope, if the caller has one; when supplied, its published `led_action` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `brightness` is not an integer in [0, 100]
- `EeroAPIException`: If the API returns an error

Issues a form-encoded PUT (`led_brightness=<decimal string>`) to the eero's `led_action` link.

Live-verified on 2026-09-20: this write changed a node's LED brightness and the read-back (`get_led_status`) matched; no node rebooted. Read `get_led_status` first and skip the write when the stored value already matches; never retry it in a loop.

Called by [`EeroClient.set_led_brightness`](/reference/client/eeros/#set_led_brightness).

### set_location

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the descriptive location label for an Eero device.

```python
async def set_location(
    network_id: str,
    eero_id: str,
    location: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the Eero belongs to (unused, kept for API compatibility). |
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `location` | `str` | Required | The new location label, e.g. `"Living Room"`. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The eero's own cached envelope, if the caller has one; when supplied, its own `url` is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a form-encoded PUT (`location=<value>`) to the eero's own URL.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read `get_eero` first, and only issue this write when the stored location differs from the desired one.

Called by [`EeroClient.set_location`](/reference/client/eeros/#set_location).

### set_nightlight

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set nightlight settings for an Eero Beacon device.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the Eero belongs to (unused, kept for API compatibility). |
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `enabled` | `Optional[bool]` | `None` | True to enable the nightlight, False to disable. Omitted from the request when `None`. Keyword-only. |
| `brightness_percentage` | `Optional[int]` | `None` | Brightness level, an integer in [0, 100]. Omitted from the request when `None`. Keyword-only. |
| `schedule` | `Optional[Mapping[str, Any]]` | `None` | The nightlight schedule object, forwarded to the API unchanged. Omitted from the request when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The eero's own cached envelope, if the caller has one; used to discover the nightlight URL without an extra read. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If no field is supplied, or `brightness_percentage` is not an integer in [0, 100]
- `EeroFeatureUnavailableException`: If this eero has no nightlight
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the nightlight sub-resource with exactly the fields supplied among `enabled`, `brightness_percentage`, and `schedule` — the only fields the API's nightlight object accepts. `schedule` is forwarded exactly as given, with no interpretation of its shape.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read `get_nightlight` first, and only issue this write when the stored settings differ from the desired ones.

Called by [`EeroClient.set_nightlight`](/reference/client/eeros/#set_nightlight).

### set_nightlight_brightness

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set nightlight brightness for an Eero Beacon device.

```python
async def set_nightlight_brightness(
    network_id: str,
    eero_id: str,
    brightness_percentage: int,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the Eero belongs to. |
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `brightness_percentage` | `int` | Required | Brightness level, an integer in [0, 100]. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The eero's own cached envelope, if the caller has one. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

Convenience wrapper around `set_nightlight` for just the brightness field.

### set_nightlight_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set nightlight schedule for an Eero Beacon device.

```python
async def set_nightlight_schedule(
    network_id: str,
    eero_id: str,
    schedule: Mapping[str, Any],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the Eero belongs to. |
| `eero_id` | `str` | Required | A bare eero ID, API-returned path, or absolute URL. |
| `schedule` | `Mapping[str, Any]` | Required | The nightlight schedule object, forwarded unchanged. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The eero's own cached envelope, if the caller has one. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

Convenience wrapper around `set_nightlight` for just the schedule field. `schedule` is forwarded to the API unchanged.
