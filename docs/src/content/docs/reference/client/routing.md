---
title: "Routing"
description: "EeroClient methods that read a network's routing configuration, with signatures, parameters, return values, and side effects."
sidebar:
  order: 27
---

These are `EeroClient` methods that wrap [`api.routing`](/reference/domains/routing/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_routing`](#get_routing) | Get network routing. |

## Reference

### get_routing

Get network routing.

```python
async def get_routing(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.routing.get_routing`](/reference/domains/routing/#get_routing).
