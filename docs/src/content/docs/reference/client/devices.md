---
title: "Devices"
description: "EeroClient methods that list and read connected devices and rename, block, pause, label, or retype them, with signatures, parameters, return values, and side effects."
sidebar:
  order: 9
---

These are `EeroClient` methods that wrap [`api.devices`](/reference/domains/devices/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`block_device`](#block_device) | Add a device to the network's block list. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`get_device`](#get_device) | Get information about a specific device. <span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`get_device_labels`](#get_device_labels) | Get the hardware/manufacturer labels for a device. <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`get_device_priority`](#get_device_priority) | Get device priority. |
| [`get_devices`](#get_devices) | Get list of connected devices. <span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`pause_device`](#pause_device) | Pause or unpause internet access for a device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`set_device_labels`](#set_device_labels) | Set the hardware/manufacturer labels for a device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`set_device_nickname`](#set_device_nickname) | Set a nickname for a device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`set_device_type`](#set_device_type) | Set a device's type. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`unblock_device`](#unblock_device) | Remove a device from the network's block list. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`update_device_via_link`](#update_device_via_link) | Update a device via its own URL. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |

## Reference

### block_device

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Add a device to the network's block list.

```python
async def block_device(
    device_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `device_id` | `str` | Required | MAC address of the device to block. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

Wraps [`api.devices.block_device`](/reference/domains/devices/#block_device).

### get_device

<span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Get information about a specific device.

```python
async def get_device(
    device_id: str,
    network_id: Optional[str] = None,
    refresh_cache: bool = False,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `device_id` | `str` | Required | ID of the device to get. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `refresh_cache` | `bool` | `False` | Whether to refresh the cache. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

Wraps [`api.devices.get_device`](/reference/domains/devices/#get_device).

### get_device_labels

<span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Get the hardware/manufacturer labels for a device.

```python
async def get_device_labels(
    device_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `device_id` | `str` | Required | ID of the device. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network, then the account's first network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.devices.get_device_labels`](/reference/domains/devices/#get_device_labels).

### get_device_priority

Get device priority.

```python
async def get_device_priority(
    device_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `device_id` | `str` | Required | ID of the device. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.devices.get_device`](/reference/domains/devices/#get_device).

### get_devices

<span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Get list of connected devices.

```python
async def get_devices(
    network_id: Optional[str] = None,
    refresh_cache: bool = False,
    *,
    thread: Optional[bool] = None,
    proxied_node: Optional[bool] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network to get devices from (uses preferred if None). |
| `refresh_cache` | `bool` | `False` | Whether to refresh the cache. |
| `thread` | `Optional[bool]` | `None` | When supplied, filters devices by Thread membership. Bypasses the cache, since the cached list is unfiltered. Keyword-only. |
| `proxied_node` | `Optional[bool]` | `None` | When supplied, filters devices by whether they are a proxied node. Bypasses the cache, like `thread`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroException`: If no network ID is available

Wraps [`api.devices.get_devices`](/reference/domains/devices/#get_devices).

### pause_device

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Pause or unpause internet access for a device.

```python
async def pause_device(
    device_id: str,
    paused: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `device_id` | `str` | Required | ID of the device. |
| `paused` | `bool` | Required | True to pause internet access, False to resume. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

Wraps [`api.devices.pause_device`](/reference/domains/devices/#pause_device).

### set_device_labels

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Set the hardware/manufacturer labels for a device.

```python
async def set_device_labels(
    device_id: str,
    *,
    make_label: Optional[str] = None,
    model_label: Optional[str] = None,
    version_label: Optional[str] = None,
    type_label: Optional[str] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `device_id` | `str` | Required | ID of the device. |
| `make_label` | `Optional[str]` | `None` | New manufacturer label, or `None` to omit. Keyword-only. |
| `model_label` | `Optional[str]` | `None` | New model label, or `None` to omit. Keyword-only. |
| `version_label` | `Optional[str]` | `None` | New hardware version label, or `None` to omit. Keyword-only. |
| `type_label` | `Optional[str]` | `None` | New device type label, or `None` to omit. Keyword-only. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network, then the account's first network. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Warning:** Verified NO-OP as of 2026-09-20: the PUT returns HTTP 200 with all four label keys echoed back in the response envelope, but the read-back (`get_device_labels`) never shows the new value. Do not rely on this method to change a device's labels.

Wraps [`api.devices.set_device_labels`](/reference/domains/devices/#set_device_labels).

### set_device_nickname

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Set a nickname for a device.

```python
async def set_device_nickname(
    device_id: str,
    nickname: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `device_id` | `str` | Required | ID of the device. |
| `nickname` | `str` | Required | New nickname for the device. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

Wraps [`api.devices.set_device_nickname`](/reference/domains/devices/#set_device_nickname).

### set_device_type

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Set a device's type.

```python
async def set_device_type(
    device_id: str,
    device_type: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `device_id` | `str` | Required | ID of the device. |
| `device_type` | `str` | Required | The device type to set, forwarded unchanged. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network, then the account's first network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Live-verified on 2026-09-20: this write's value persisted and read back correctly, and the response echoes the new type.

Wraps [`api.devices.set_device_type`](/reference/domains/devices/#set_device_type).

### unblock_device

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Remove a device from the network's block list.

```python
async def unblock_device(
    device_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `device_id` | `str` | Required | MAC address (or blacklist device ID) to unblock. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

Wraps [`api.devices.unblock_device`](/reference/domains/devices/#unblock_device).

### update_device_via_link

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Update a device via its own URL.

```python
async def update_device_via_link(
    device_id: str,
    *,
    nickname: Optional[str] = None,
    paused: Optional[bool] = None,
    profile: Optional[str] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `device_id` | `str` | Required | ID of the device. |
| `nickname` | `Optional[str]` | `None` | New nickname, or `None` to omit. Keyword-only. |
| `paused` | `Optional[bool]` | `None` | New paused state, or `None` to omit. Keyword-only. |
| `profile` | `Optional[str]` | `None` | New profile URL to assign the device to, or `None` to omit. Keyword-only. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network, then the account's first network. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Warning:** Unlike `set_device_nickname`/`pause_device`, this path has not been live-verified. Prefer `set_device_nickname` and `pause_device` for those two fields. Follow the read-compare-skip discipline for any write through this method: read the device back afterwards and do not retry on failure.

Wraps [`api.devices.update_device_via_link`](/reference/domains/devices/#update_device_via_link).
