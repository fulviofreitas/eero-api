---
title: "devices — DevicesAPI"
description: "Devices API for Eero: the 10 public members of DevicesAPI (api.devices)."
sidebar:
  label: "devices"
  order: 9
---

`DevicesAPI` is reached as `api.devices` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `DevicesAPI` |
| Module | `eero.api.devices` |
| Access | `api.devices` |

## Class docstring

Devices API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`block_device`](#block_device) | async | Add a device to the network's block list |
| [`get_device`](#get_device) | async | Get information about a specific device |
| [`get_device_labels`](#get_device_labels) | async | Get the hardware/manufacturer labels for a device |
| [`get_devices`](#get_devices) | async | Get list of connected devices |
| [`pause_device`](#pause_device) | async | Pause or unpause internet access for a device |
| [`set_device_labels`](#set_device_labels) | async | Set the hardware/manufacturer labels for a device |
| [`set_device_nickname`](#set_device_nickname) | async | Set a nickname for a device |
| [`set_device_type`](#set_device_type) | async | Set a device's type |
| [`unblock_device`](#unblock_device) | async | Remove a device from the network's block list |
| [`update_device_via_link`](#update_device_via_link) | async | Update a device via its own URL |

## Reference

### block_device

```python
async def block_device(network: str, mac: str) -> Dict[str, Any]: ...
```

Add a device to the network's block list - returns raw Eero API response.

Delegates to `eero.api.blacklist.BlacklistAPI.add_to_blacklist`,
which owns the block-list request building for the whole SDK.

**Parameters**

- `network`: ID of the network the device belongs to.
- `mac`: MAC address of the device to block.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.block_device`](/reference/client/devices/#block_device)

### get_device

```python
async def get_device(
    network: str,
    mac: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get information about a specific device - returns raw Eero API response.

**Parameters**

- `network`: ID of the network the device belongs to.
- `mac`: The device's bare MAC, path, or absolute URL.
- `parent`: The device's own cached envelope, if the caller has one. When supplied, its own `url` is used and `network`/`mac` are ignored for URL resolution. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_device`](/reference/client/devices/#get_device), [`EeroClient.get_device_priority`](/reference/client/devices/#get_device_priority)

### get_device_labels

```python
async def get_device_labels(network: str, mac: str) -> Dict[str, Any]: ...
```

Get the hardware/manufacturer labels for a device - returns raw Eero API response.

**Parameters**

- `network`: ID of the network the device belongs to.
- `mac`: The device's bare MAC, path, or absolute URL.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_device_labels`](/reference/client/devices/#get_device_labels)

### get_devices

```python
async def get_devices(
    network: str,
    *,
    thread: Optional[bool] = None,
    proxied_node: Optional[bool] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get list of connected devices - returns raw Eero API response.

**Parameters**

- `network`: ID of the network to get devices from.
- `thread`: When supplied, filters devices by Thread membership (sent as the query parameter `thread=true`/`false`). Omitted from the request when `None`.
- `proxied_node`: When supplied, filters devices by whether they are a proxied node (sent as `proxied_node=true`/`false`). Omitted from the request when `None`.
- `parent`: The cached network envelope (full or `data`), if the caller has one. Preferred over `network` to resolve the `devices` link when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_devices`](/reference/client/devices/#get_devices)

### pause_device

```python
async def pause_device(network_id: str, mac: str, paused: bool) -> Dict[str, Any]: ...
```

Pause or unpause internet access for a device - returns raw Eero API response.

This is the live-verified write (issue [#102](https://github.com/fulviofreitas/eero-api/issues/102)): it targets the 2.3
endpoint, where the mutation persists. The device remains connected
but cannot access the internet while paused.

**Parameters**

- `network_id`: ID of the network the device belongs to
- `mac`: The device's bare MAC, path, or absolute URL
- `paused`: True to pause internet access, False to resume

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

:::note
This is different from blocking a device:

- Paused: Device stays connected but has no internet access
- Blocked: Device is completely removed from the network
:::

**Client wrapper:** [`EeroClient.pause_device`](/reference/client/devices/#pause_device)

### set_device_labels

```python
async def set_device_labels(
    network: str,
    mac: str,
    *,
    make_label: Optional[str] = None,
    model_label: Optional[str] = None,
    version_label: Optional[str] = None,
    type_label: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the hardware/manufacturer labels for a device - returns raw Eero API response.

The labels are sent as query parameters on the PUT, not a JSON or
form body.

:::caution
Verified NO-OP as of 2026-09-20: the PUT with these query
parameters returns HTTP 200 with all four label keys echoed
back in the response envelope, but the read-back
(`get_device_labels`) never shows the new value -- the 200
proves nothing about whether the write applied. Do not rely on
this method to change a device's labels.
:::

**Parameters**

- `network`: ID of the network the device belongs to.
- `mac`: The device's bare MAC, path, or absolute URL.
- `make_label`: New manufacturer label, or `None` to omit.
- `model_label`: New model label, or `None` to omit.
- `version_label`: New hardware version label, or `None` to omit.
- `type_label`: New device type label, or `None` to omit.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_device_labels`](/reference/client/devices/#set_device_labels)

### set_device_nickname

```python
async def set_device_nickname(
    network_id: str,
    mac: str,
    nickname: str,
) -> Dict[str, Any]: ...
```

Set a nickname for a device - returns raw Eero API response.

This is the live-verified write (issue [#102](https://github.com/fulviofreitas/eero-api/issues/102)): it targets the 2.3
endpoint, where the mutation persists.

**Parameters**

- `network_id`: ID of the network the device belongs to
- `mac`: The device's bare MAC, path, or absolute URL
- `nickname`: New nickname for the device

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_device_nickname`](/reference/client/devices/#set_device_nickname)

### set_device_type

```python
async def set_device_type(
    network: str,
    mac: str,
    device_type: str,
) -> Dict[str, Any]: ...
```

Set a device's type - returns raw Eero API response.

Live-verified on 2026-09-20: this write's value persisted and read
back correctly, and the response echoes the new type. Read the
device back first and skip the write when the stored type already
matches; never retry it in a loop.

**Parameters**

- `network`: ID of the network the device belongs to.
- `mac`: The device's bare MAC, path, or absolute URL.
- `device_type`: The device type to set, forwarded unchanged.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_device_type`](/reference/client/devices/#set_device_type)

### unblock_device

```python
async def unblock_device(network: str, mac: str) -> Dict[str, Any]: ...
```

Remove a device from the network's block list - returns raw Eero API response.

Delegates to `eero.api.blacklist.BlacklistAPI.remove_from_blacklist`,
which owns the block-list request building for the whole SDK.

**Parameters**

- `network`: ID of the network the device belongs to.
- `mac`: MAC address (or blacklist device ID) to unblock.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.unblock_device`](/reference/client/devices/#unblock_device)

### update_device_via_link

```python
async def update_device_via_link(
    network: str,
    mac: str,
    *,
    nickname: Optional[str] = None,
    paused: Optional[bool] = None,
    profile: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Update a device via its own URL - returns raw Eero API response.

This is the API's declared request shape for updating a device: a PUT
of a subset of `mac`, `nickname`, `paused`, `profile` to the
device's own URL. It is issued on the default API version.

:::caution
Unlike `set_device_nickname`/`pause_device`, this path has not
been live-verified -- only the 2.3-pinned write is confirmed to
persist (issue [#102](https://github.com/fulviofreitas/eero-api/issues/102)). Prefer `set_device_nickname` and
`pause_device` for those two fields. Follow the read-compare-skip
discipline for any write through this method: read the device
back afterwards and do not retry on failure.
:::

**Parameters**

- `network`: ID of the network the device belongs to.
- `mac`: The device's bare MAC, path, or absolute URL. Ignored when `parent` resolves to a URL.
- `nickname`: New nickname, or `None` to omit.
- `paused`: New paused state, or `None` to omit.
- `profile`: New profile URL to assign the device to, or `None` to omit.
- `parent`: The device's own cached envelope, if the caller has one. Its own `url` is preferred over building one from `network`/`mac`. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If none of `nickname`, `paused`, `profile` is supplied
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.update_device_via_link`](/reference/client/devices/#update_device_via_link)
