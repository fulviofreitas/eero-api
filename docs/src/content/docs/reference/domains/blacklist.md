---
title: "blacklist — BlacklistAPI"
description: "BlacklistAPI (api.blacklist) methods that read the network's blocked-device list and add or remove devices, with signatures, parameters, return values, and side effects."
sidebar:
  label: "blacklist"
  order: 5
---

Access `BlacklistAPI` as `api.blacklist` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/blacklist/).

## Methods

| Method | Description |
|---|---|
| [`add_to_blacklist`](#add_to_blacklist) | Add a device to the blacklist. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`get_blacklist`](#get_blacklist) | Get blacklisted devices. |
| [`remove_from_blacklist`](#remove_from_blacklist) | Remove a device from the blacklist. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |

## Reference

### add_to_blacklist

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Add a device to the blacklist.

```python
async def add_to_blacklist(
    network: str,
    mac: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | The network's bare ID, path, or absolute URL. |
| `mac` | `str` | Required | MAC address of the device to blacklist (colon-separated, e.g. `"00:00:5e:00:53:01"`). |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network` to resolve the URL when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Sends a form-encoded `mac` field, the API's declared request shape for this operation.

**Note:** Live-verified 2026-10-06 against API 2.2 with the form-encoded `mac` shape (device blocked, then unblocked via `remove_from_blacklist`; no mesh reboot). Follow the read-compare-skip discipline: call `get_blacklist` after the write to confirm the device was added, and do not retry on failure.

Called by [`EeroClient.add_to_blacklist`](/reference/client/blacklist/#add_to_blacklist).

### get_blacklist

Get blacklisted devices.

```python
async def get_blacklist(
    network: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | The network's bare ID, path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope (full or `data`), if the caller has one. Preferred over `network` to resolve the URL when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.get_blacklist`](/reference/client/blacklist/#get_blacklist).

### remove_from_blacklist

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Remove a device from the blacklist.

```python
async def remove_from_blacklist(
    network: str,
    mac_or_device_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | The network's bare ID, path, or absolute URL. |
| `mac_or_device_id` | `str` | Required | MAC address or device ID to remove from the blacklist. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network` to resolve the URL when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Live-verified (issue [#109](https://github.com/fulviofreitas/eero-api/issues/109)): a blacklisted entry's `device_id` is the MAC address with colons stripped, so both the raw MAC and the colon-stripped form are accepted as the URL segment.

Called by [`EeroClient.remove_from_blacklist`](/reference/client/blacklist/#remove_from_blacklist).
