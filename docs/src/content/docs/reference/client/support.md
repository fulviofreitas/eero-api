---
title: "Support"
description: "EeroClient methods for Support (api.support): signatures, parameters, return values and side effects."
sidebar:
  order: 32
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.support`](/reference/domains/support/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_support`](#get_support) | Get support info | explicit or preferred |
| [`request_support`](#request_support) | Request support for the network | explicit or preferred |

## Reference

### get_support

```python
async def get_support(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get support info - returns raw Eero API response.

**Wraps:** [`api.support.get_support`](/reference/domains/support/#get_support)

### request_support

```python
async def request_support(
    request_data: Dict[str, Any],
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.support.request_support` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Request support for the network - returns raw Eero API response.

`request_data` is forwarded unchanged. Its fields are not documented
by the observed spec, so the caller owns validation.

:::caution
This write has not been confirmed against a live network. Never
retry it in a loop.
:::

**Parameters**

- `request_data`: The support request body, sent as given.
- `network_id`: ID of the network (uses preferred if None)
- `parent`: The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.support.request_support`](/reference/domains/support/#request_support)
