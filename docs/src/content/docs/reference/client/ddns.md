---
title: "Dynamic DNS"
description: "EeroClient methods for Dynamic DNS (api.ddns): signatures, parameters, return values and side effects."
sidebar:
  order: 8
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.ddns`](/reference/domains/ddns/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`disable_ddns`](#disable_ddns) | Disable dynamic DNS (unverified write) | explicit or preferred |
| [`enable_ddns`](#enable_ddns) | Enable dynamic DNS (unverified write) | explicit or preferred |

## Reference

### disable_ddns

```python
async def disable_ddns(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.ddns.disable` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Disable dynamic DNS - returns raw Eero API response (unverified write).

**Wraps:** [`api.ddns.disable`](/reference/domains/ddns/#disable)

### enable_ddns

```python
async def enable_ddns(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.ddns.enable` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Enable dynamic DNS - returns raw Eero API response (unverified write).

**Wraps:** [`api.ddns.enable`](/reference/domains/ddns/#enable)
