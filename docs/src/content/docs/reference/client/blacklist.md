---
title: "Blocked devices"
description: "EeroClient methods for Blocked devices (api.blacklist): signatures, parameters, return values and side effects."
sidebar:
  order: 5
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.blacklist`](/reference/domains/blacklist/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`add_to_blacklist`](#add_to_blacklist) | Add a MAC address to the network's block list | explicit or preferred |
| [`get_blacklist`](#get_blacklist) | Get device blacklist | explicit or preferred |
| [`remove_from_blacklist`](#remove_from_blacklist) | Remove a device from the network's block list | explicit or preferred |

## Reference

### add_to_blacklist

```python
async def add_to_blacklist(
    mac: str,
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Add a MAC address to the network's block list - returns raw Eero API response.

`block_device` is the device-centric alias that delegates to the
same operation; this is the direct form for a caller that holds a MAC
but no device record. Live-verified ([#140](https://github.com/fulviofreitas/eero-api/issues/140)). Both remain.

**Parameters**

- `mac`: MAC address to block, colon-separated (`"00:00:5e:00:53:01"`).
- `network_id`: ID of the network (uses preferred if None)
- `parent`: The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.blacklist.add_to_blacklist`](/reference/domains/blacklist/#add_to_blacklist)

### get_blacklist

```python
async def get_blacklist(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get device blacklist - returns raw Eero API response.

**Wraps:** [`api.blacklist.get_blacklist`](/reference/domains/blacklist/#get_blacklist)

### remove_from_blacklist

```python
async def remove_from_blacklist(
    mac_or_device_id: str,
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Remove a device from the network's block list - returns raw Eero API response.

Live-verified ([#109](https://github.com/fulviofreitas/eero-api/issues/109)). Accepts a raw MAC or the colon-stripped id the
block list reports. `unblock_device` is the device-centric alias.

**Parameters**

- `mac_or_device_id`: MAC address, or the block list's device id.
- `network_id`: ID of the network (uses preferred if None)
- `parent`: The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.blacklist.remove_from_blacklist`](/reference/domains/blacklist/#remove_from_blacklist)
