---
title: "permissions — PermissionsAPI"
description: "PermissionsAPI (api.permissions) methods that read the caller's permissions on a network, with signatures, parameters, return values, and side effects."
sidebar:
  label: "permissions"
  order: 23
---

Access `PermissionsAPI` as `api.permissions` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/permissions/).

## Methods

| Method | Description |
|---|---|
| [`get_permissions`](#get_permissions) | Get the caller's permissions on a network. |

## Reference

### get_permissions

Get the caller's permissions on a network.

```python
async def get_permissions(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

Operation: GET `networks/{id}/permissions`. Returns `permissions` (a per-capability mapping) and `role`.

Called by [`EeroClient.get_permissions`](/reference/client/permissions/#get_permissions).
