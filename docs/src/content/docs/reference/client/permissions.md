---
title: "Permissions"
description: "EeroClient methods for Permissions (api.permissions): signatures, parameters, return values and side effects."
sidebar:
  order: 23
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.permissions`](/reference/domains/permissions/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_permissions`](#get_permissions) | Get the current user's permissions on the network (verified read) | explicit or preferred |

## Reference

### get_permissions

```python
async def get_permissions(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get the current user's permissions on the network - raw response (verified read).

**Wraps:** [`api.permissions.get_permissions`](/reference/domains/permissions/#get_permissions)
