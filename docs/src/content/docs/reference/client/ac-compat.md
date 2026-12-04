---
title: "AC compatibility"
description: "EeroClient methods that read AC compatibility information for a network, with signatures, parameters, return values, and side effects."
sidebar:
  order: 1
---

These are `EeroClient` methods that wrap [`api.ac_compat`](/reference/domains/ac-compat/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_ac_compat`](#get_ac_compat) | Get AC compatibility. |

## Reference

### get_ac_compat

Get AC compatibility.

```python
async def get_ac_compat(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.ac_compat.get_ac_compat`](/reference/domains/ac-compat/#get_ac_compat).
