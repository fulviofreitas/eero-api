---
title: "devices — DevicesAPI"
description: "DevicesAPI (api.devices) methods that list and read connected devices and rename, block, pause, label, or retype them, with signatures, parameters, return values, and side effects."
sidebar:
  label: "devices"
  order: 9
---

Access `DevicesAPI` as `api.devices` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/devices/).

## Methods

| Method | Description |
|---|---|
| [`block_device`](#block_device) | Add a device to the network's block list. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`get_device`](#get_device) | Get information about a specific device. |
| [`get_device_labels`](#get_device_labels) | Get the hardware/manufacturer labels for a device. |
| [`get_devices`](#get_devices) | Get list of connected devices. |
| [`pause_device`](#pause_device) | Pause or unpause internet access for a device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`set_device_labels`](#set_device_labels) | Set the hardware/manufacturer labels for a device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_device_nickname`](#set_device_nickname) | Set a nickname for a device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`set_device_type`](#set_device_type) | Set a device's type. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`unblock_device`](#unblock_device) | Remove a device from the network's block list. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`update_device_via_link`](#update_device_via_link) | Update a device via its own URL. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### block_device

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Add a device to the network's block list.

```python
async def block_device(
    network: str,
    mac: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the device belongs to. |
| `mac` | `str` | Required | MAC address of the device to block. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Delegates to `eero.api.blacklist.BlacklistAPI.add_to_blacklist`, which owns the block-list request building for the whole SDK.

Called by [`EeroClient.block_device`](/reference/client/devices/#block_device).

### get_device

Get information about a specific device.

```python
async def get_device(
    network: str,
    mac: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the device belongs to. |
| `mac` | `str` | Required | The device's bare MAC, path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The device's own cached envelope, if the caller has one. When supplied, its own `url` is used and `network`/`mac` are ignored for URL resolution. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.get_device`](/reference/client/devices/#get_device), [`EeroClient.get_device_priority`](/reference/client/devices/#get_device_priority).

### get_device_labels

Get the hardware/manufacturer labels for a device.

```python
async def get_device_labels(
    network: str,
    mac: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the device belongs to. |
| `mac` | `str` | Required | The device's bare MAC, path, or absolute URL. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.get_device_labels`](/reference/client/devices/#get_device_labels).

### get_devices

Get list of connected devices.

```python
async def get_devices(
    network: str,
    *,
    thread: Optional[bool] = None,
    proxied_node: Optional[bool] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network to get devices from. |
| `thread` | `Optional[bool]` | `None` | When supplied, filters devices by Thread membership (sent as the query parameter `thread=true`/`false`). Omitted from the request when `None`. Keyword-only. |
| `proxied_node` | `Optional[bool]` | `None` | When supplied, filters devices by whether they are a proxied node (sent as `proxied_node=true`/`false`). Omitted from the request when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope (full or `data`), if the caller has one. Preferred over `network` to resolve the `devices` link when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.get_devices`](/reference/client/devices/#get_devices).

### pause_device

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Pause or unpause internet access for a device.

```python
async def pause_device(
    network_id: str,
    mac: str,
    paused: bool,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the device belongs to. |
| `mac` | `str` | Required | The device's bare MAC, path, or absolute URL. |
| `paused` | `bool` | Required | True to pause internet access, False to resume. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

This is the live-verified write (issue [#102](https://github.com/fulviofreitas/eero-api/issues/102)): it targets the 2.3 endpoint, where the mutation persists. The device remains connected but cannot access the internet while paused.

**Note:** This is different from blocking a device:

- Paused: Device stays connected but has no internet access
- Blocked: Device is completely removed from the network

Called by [`EeroClient.pause_device`](/reference/client/devices/#pause_device).

### set_device_labels

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the hardware/manufacturer labels for a device.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the device belongs to. |
| `mac` | `str` | Required | The device's bare MAC, path, or absolute URL. |
| `make_label` | `Optional[str]` | `None` | New manufacturer label, or `None` to omit. Keyword-only. |
| `model_label` | `Optional[str]` | `None` | New model label, or `None` to omit. Keyword-only. |
| `version_label` | `Optional[str]` | `None` | New hardware version label, or `None` to omit. Keyword-only. |
| `type_label` | `Optional[str]` | `None` | New device type label, or `None` to omit. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

The labels are sent as query parameters on the PUT, not a JSON or form body.

**Warning:** Verified NO-OP as of 2026-09-20: the PUT with these query parameters returns HTTP 200 with all four label keys echoed back in the response envelope, but the read-back (`get_device_labels`) never shows the new value — the 200 proves nothing about whether the write applied. Do not rely on this method to change a device's labels.

Called by [`EeroClient.set_device_labels`](/reference/client/devices/#set_device_labels).

### set_device_nickname

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Set a nickname for a device.

```python
async def set_device_nickname(
    network_id: str,
    mac: str,
    nickname: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the device belongs to. |
| `mac` | `str` | Required | The device's bare MAC, path, or absolute URL. |
| `nickname` | `str` | Required | New nickname for the device. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

This is the live-verified write (issue [#102](https://github.com/fulviofreitas/eero-api/issues/102)): it targets the 2.3 endpoint, where the mutation persists.

Called by [`EeroClient.set_device_nickname`](/reference/client/devices/#set_device_nickname).

### set_device_type

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Set a device's type.

```python
async def set_device_type(
    network: str,
    mac: str,
    device_type: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the device belongs to. |
| `mac` | `str` | Required | The device's bare MAC, path, or absolute URL. |
| `device_type` | `str` | Required | The device type to set, forwarded unchanged. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Live-verified on 2026-09-20: this write's value persisted and read back correctly, and the response echoes the new type. Read the device back first and skip the write when the stored type already matches; never retry it in a loop.

Called by [`EeroClient.set_device_type`](/reference/client/devices/#set_device_type).

### unblock_device

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Remove a device from the network's block list.

```python
async def unblock_device(
    network: str,
    mac: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the device belongs to. |
| `mac` | `str` | Required | MAC address (or blacklist device ID) to unblock. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Delegates to `eero.api.blacklist.BlacklistAPI.remove_from_blacklist`, which owns the block-list request building for the whole SDK.

Called by [`EeroClient.unblock_device`](/reference/client/devices/#unblock_device).

### update_device_via_link

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Update a device via its own URL.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the device belongs to. |
| `mac` | `str` | Required | The device's bare MAC, path, or absolute URL. Ignored when `parent` resolves to a URL. |
| `nickname` | `Optional[str]` | `None` | New nickname, or `None` to omit. Keyword-only. |
| `paused` | `Optional[bool]` | `None` | New paused state, or `None` to omit. Keyword-only. |
| `profile` | `Optional[str]` | `None` | New profile URL to assign the device to, or `None` to omit. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The device's own cached envelope, if the caller has one. Its own `url` is preferred over building one from `network`/`mac`. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If none of `nickname`, `paused`, `profile` is supplied
- `EeroAPIException`: If the API returns an error

This is the API's declared request shape for updating a device: a PUT of a subset of `mac`, `nickname`, `paused`, `profile` to the device's own URL. It is issued on the default API version.

**Warning:** Unlike `set_device_nickname`/`pause_device`, this path has not been live-verified — only the 2.3-pinned write is confirmed to persist (issue [#102](https://github.com/fulviofreitas/eero-api/issues/102)). Prefer `set_device_nickname` and `pause_device` for those two fields. Follow the read-compare-skip discipline for any write through this method: read the device back afterwards and do not retry on failure.

Called by [`EeroClient.update_device_via_link`](/reference/client/devices/#update_device_via_link).
