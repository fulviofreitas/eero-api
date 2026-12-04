---
title: "Subnets"
description: "EeroClient methods for Subnets (api.subnets): signatures, parameters, return values and side effects."
sidebar:
  order: 31
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.subnets`](/reference/domains/subnets/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`delete_subnet`](#delete_subnet) | Delete a subnet (unverified; may reboot the mesh) | explicit or preferred |
| [`get_subnet_content_filters`](#get_subnet_content_filters) | Get a subnet's content filters | explicit or preferred |
| [`get_subnets_config`](#get_subnets_config) | Get the subnets configuration (verified read) | explicit or preferred |
| [`set_subnet_content_filters`](#set_subnet_content_filters) | Set subnet content filters (unverified write) | explicit or preferred |
| [`set_subnets_config`](#set_subnets_config) | Set the subnets configuration (unverified; may reboot the mesh) | explicit or preferred |

## Reference

### delete_subnet

```python
async def delete_subnet(
    subnet_type: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.subnets.delete_subnet` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Delete a subnet - raw response (unverified; may reboot the mesh).

**Wraps:** [`api.subnets.delete_subnet`](/reference/domains/subnets/#delete_subnet)

### get_subnet_content_filters

```python
async def get_subnet_content_filters(
    subnet_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get a subnet's content filters - returns raw Eero API response.

**Wraps:** [`api.subnets.get_content_filters`](/reference/domains/subnets/#get_content_filters)

### get_subnets_config

```python
async def get_subnets_config(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get the subnets configuration - returns raw Eero API response (verified read).

**Wraps:** [`api.subnets.get_config`](/reference/domains/subnets/#get_config)

### set_subnet_content_filters

```python
async def set_subnet_content_filters(
    filters: Mapping[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.subnets.set_content_filters` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Set subnet content filters - returns raw Eero API response (unverified write).

**Wraps:** [`api.subnets.set_content_filters`](/reference/domains/subnets/#set_content_filters)

### set_subnets_config

```python
async def set_subnets_config(
    config: Mapping[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.subnets.set_config` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set the subnets configuration - raw response (unverified; may reboot the mesh).

**Wraps:** [`api.subnets.set_config`](/reference/domains/subnets/#set_config)
