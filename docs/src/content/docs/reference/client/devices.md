---
title: "Devices"
description: "EeroClient methods for Devices (api.devices): signatures, parameters, return values and side effects."
sidebar:
  order: 9
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.devices`](/reference/domains/devices/).

## Methods

| Method | Summary | `network_id` | `refresh_cache` |
|---|---|---|---|
| [`block_device`](#block_device) | Add a device to the network's block list | auto-discover |  |
| [`get_device`](#get_device) | Get information about a specific device | auto-discover | yes |
| [`get_device_labels`](#get_device_labels) | Get the hardware/manufacturer labels for a device | auto-discover |  |
| [`get_device_priority`](#get_device_priority) | Get device priority | explicit or preferred |  |
| [`get_devices`](#get_devices) | Get list of connected devices | auto-discover | yes |
| [`pause_device`](#pause_device) | Pause or unpause internet access for a device | auto-discover |  |
| [`set_device_labels`](#set_device_labels) | Set the hardware/manufacturer labels for a device | auto-discover |  |
| [`set_device_nickname`](#set_device_nickname) | Set a nickname for a device | auto-discover |  |
| [`set_device_type`](#set_device_type) | Set a device's type | auto-discover |  |
| [`unblock_device`](#unblock_device) | Remove a device from the network's block list | auto-discover |  |
| [`update_device_via_link`](#update_device_via_link) | Update a device via its own URL | auto-discover |  |

## Reference

### block_device

```python
async def block_device(
    device_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Invalidates the related cached sections after the call.
:::

Add a device to the network's block list - returns raw Eero API response.

**Parameters**

- `device_id`: MAC address of the device to block.
- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Wraps:** [`api.devices.block_device`](/reference/domains/devices/#block_device)

### get_device

```python
async def get_device(
    device_id: str,
    network_id: Optional[str] = None,
    refresh_cache: bool = False,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Served from the in-memory cache when fresh; pass `refresh_cache=True` to bypass it.
:::

Get information about a specific device - returns raw Eero API response.

**Parameters**

- `device_id`: ID of the device to get
- `network_id`: ID of the network (uses preferred if None)
- `refresh_cache`: Whether to refresh the cache

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.devices.get_device`](/reference/domains/devices/#get_device)

### get_device_labels

```python
async def get_device_labels(
    device_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
:::

Get the hardware/manufacturer labels for a device - returns raw Eero API response.

**Wraps:** [`api.devices.get_device_labels`](/reference/domains/devices/#get_device_labels)

### get_device_priority

```python
async def get_device_priority(
    device_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get device priority - returns raw Eero API response.

**Wraps:** [`api.devices.get_device`](/reference/domains/devices/#get_device)

### get_devices

```python
async def get_devices(
    network_id: Optional[str] = None,
    refresh_cache: bool = False,
    *,
    thread: Optional[bool] = None,
    proxied_node: Optional[bool] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Served from the in-memory cache when fresh; pass `refresh_cache=True` to bypass it.
:::

Get list of connected devices - returns raw Eero API response.

**Parameters**

- `network_id`: ID of the network to get devices from (uses preferred if None)
- `refresh_cache`: Whether to refresh the cache
- `thread`: When supplied, filters devices by Thread membership. Bypasses the cache, since the cached list is unfiltered.
- `proxied_node`: When supplied, filters devices by whether they are a proxied node. Bypasses the cache, like `thread`.

**Returns:** Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.devices.get_devices`](/reference/domains/devices/#get_devices)

### pause_device

```python
async def pause_device(
    device_id: str,
    paused: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Invalidates the related cached sections after the call.
:::

Pause or unpause internet access for a device - returns raw Eero API response.

**Parameters**

- `device_id`: ID of the device
- `paused`: True to pause internet access, False to resume
- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Wraps:** [`api.devices.pause_device`](/reference/domains/devices/#pause_device)

### set_device_labels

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

:::note[Logs a WARNING]
The wrapped `api.devices.set_device_labels` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Invalidates the related cached sections after the call.
:::

Set the hardware/manufacturer labels for a device - returns raw Eero API response.

:::caution
Verified NO-OP as of 2026-09-20: the PUT returns HTTP 200 with
all four label keys echoed back in the response envelope, but
the read-back (`get_device_labels`) never shows the new value.
Do not rely on this method to change a device's labels.
:::

**Wraps:** [`api.devices.set_device_labels`](/reference/domains/devices/#set_device_labels)

### set_device_nickname

```python
async def set_device_nickname(
    device_id: str,
    nickname: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Invalidates the related cached sections after the call.
:::

Set a nickname for a device - returns raw Eero API response.

**Parameters**

- `device_id`: ID of the device
- `nickname`: New nickname for the device
- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Wraps:** [`api.devices.set_device_nickname`](/reference/domains/devices/#set_device_nickname)

### set_device_type

```python
async def set_device_type(
    device_id: str,
    device_type: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Invalidates the related cached sections after the call.
:::

Set a device's type - returns raw Eero API response.

Live-verified on 2026-09-20: this write's value persisted and read
back correctly, and the response echoes the new type.

**Wraps:** [`api.devices.set_device_type`](/reference/domains/devices/#set_device_type)

### unblock_device

```python
async def unblock_device(
    device_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Invalidates the related cached sections after the call.
:::

Remove a device from the network's block list - returns raw Eero API response.

**Parameters**

- `device_id`: MAC address (or blacklist device ID) to unblock.
- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Wraps:** [`api.devices.unblock_device`](/reference/domains/devices/#unblock_device)

### update_device_via_link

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

:::note[Logs a WARNING]
The wrapped `api.devices.update_device_via_link` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Invalidates the related cached sections after the call.
:::

Update a device via its own URL - returns raw Eero API response.

:::caution
Unlike `set_device_nickname`/`pause_device`, this path has not
been live-verified. Prefer `set_device_nickname` and
`pause_device` for those two fields. Follow the
read-compare-skip discipline for any write through this method:
read the device back afterwards and do not retry on failure.
:::

**Wraps:** [`api.devices.update_device_via_link`](/reference/domains/devices/#update_device_via_link)
