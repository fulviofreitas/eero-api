---
title: "Routing"
description: "EeroClient methods for Routing (api.routing): signatures, parameters, return values and side effects."
sidebar:
  order: 27
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.routing`](/reference/domains/routing/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_routing`](#get_routing) | Get network routing | explicit or preferred |

## Reference

### get_routing

```python
async def get_routing(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get network routing - returns raw Eero API response.

**Wraps:** [`api.routing.get_routing`](/reference/domains/routing/#get_routing)
