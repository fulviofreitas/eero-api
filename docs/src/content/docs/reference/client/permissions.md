---
title: "Permissions"
description: "EeroClient methods that read the caller's permissions on a network, with signatures, parameters, return values, and side effects."
sidebar:
  order: 23
---

These are `EeroClient` methods that wrap [`api.permissions`](/reference/domains/permissions/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_permissions`](#get_permissions) | Get the current user's permissions on the network (verified read). |

## Reference

### get_permissions

Get the current user's permissions on the network (verified read).

```python
async def get_permissions(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.permissions.get_permissions`](/reference/domains/permissions/#get_permissions).
