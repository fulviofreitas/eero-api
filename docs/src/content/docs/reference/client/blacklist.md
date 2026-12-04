---
title: "Blocked devices"
description: "EeroClient methods that read the network's blocked-device list and add or remove devices, with signatures, parameters, return values, and side effects."
sidebar:
  order: 5
---

These are `EeroClient` methods that wrap [`api.blacklist`](/reference/domains/blacklist/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`add_to_blacklist`](#add_to_blacklist) | Add a MAC address to the network's block list. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`get_blacklist`](#get_blacklist) | Get device blacklist. |
| [`remove_from_blacklist`](#remove_from_blacklist) | Remove a device from the network's block list. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |

## Reference

### add_to_blacklist

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Add a MAC address to the network's block list.

```python
async def add_to_blacklist(
    mac: str,
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `mac` | `str` | Required | MAC address to block, colon-separated (`"00:00:5e:00:53:01"`). |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

`block_device` is the device-centric alias that delegates to the same operation; this is the direct form for a caller that holds a MAC but no device record. Live-verified ([#140](https://github.com/fulviofreitas/eero-api/issues/140)). Both remain.

Wraps [`api.blacklist.add_to_blacklist`](/reference/domains/blacklist/#add_to_blacklist).

### get_blacklist

Get device blacklist.

```python
async def get_blacklist(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.blacklist.get_blacklist`](/reference/domains/blacklist/#get_blacklist).

### remove_from_blacklist

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Remove a device from the network's block list.

```python
async def remove_from_blacklist(
    mac_or_device_id: str,
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `mac_or_device_id` | `str` | Required | MAC address, or the block list's device id. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

Live-verified ([#109](https://github.com/fulviofreitas/eero-api/issues/109)). Accepts a raw MAC or the colon-stripped id the block list reports. `unblock_device` is the device-centric alias.

Wraps [`api.blacklist.remove_from_blacklist`](/reference/domains/blacklist/#remove_from_blacklist).
