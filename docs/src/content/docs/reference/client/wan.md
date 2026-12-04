---
title: "WAN"
description: "EeroClient methods for WAN (api.wan): signatures, parameters, return values and side effects."
sidebar:
  order: 36
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.wan`](/reference/domains/wan/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_multistaticip`](#get_multistaticip) | Get the multi-static-IP configuration | explicit or preferred |
| [`set_device_secondary_wan_access`](#set_device_secondary_wan_access) | Allow or deny a device's secondary WAN access (unverified write) | explicit or preferred |
| [`set_multistaticip`](#set_multistaticip) | Set the multi-static-IP configuration (unverified; may reboot the mesh) | explicit or preferred |
| [`set_secondary_wan_config`](#set_secondary_wan_config) | Set the secondary WAN configuration (unverified; may reboot the mesh) | explicit or preferred |

## Reference

### get_multistaticip

```python
async def get_multistaticip(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get the multi-static-IP configuration - returns raw Eero API response.

The API answers 404 with `error.network.multistaticip_not_found` on
a network without the feature.

**Wraps:** [`api.wan.get_multistaticip`](/reference/domains/wan/#get_multistaticip)

### set_device_secondary_wan_access

```python
async def set_device_secondary_wan_access(
    mac: str,
    *,
    deny: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
The wrapped `api.wan.set_device_secondary_wan_access` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Allow or deny a device's secondary WAN access - raw response (unverified write).

**Wraps:** [`api.wan.set_device_secondary_wan_access`](/reference/domains/wan/#set_device_secondary_wan_access)

### set_multistaticip

```python
async def set_multistaticip(
    config: Mapping[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.wan.set_multistaticip` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set the multi-static-IP configuration - raw response (unverified; may reboot the mesh).

**Wraps:** [`api.wan.set_multistaticip`](/reference/domains/wan/#set_multistaticip)

### set_secondary_wan_config

```python
async def set_secondary_wan_config(
    config: Mapping[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
The wrapped `api.wan.set_secondary_wan_config` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set the secondary WAN configuration - raw response (unverified; may reboot the mesh).

**Wraps:** [`api.wan.set_secondary_wan_config`](/reference/domains/wan/#set_secondary_wan_config)
