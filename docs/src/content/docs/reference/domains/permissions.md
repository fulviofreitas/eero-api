---
title: "permissions — PermissionsAPI"
description: "Permissions API for Eero: the 1 public members of PermissionsAPI (api.permissions)."
sidebar:
  label: "permissions"
  order: 23
---

`PermissionsAPI` is reached as `api.permissions` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `PermissionsAPI` |
| Module | `eero.api.permissions` |
| Access | `api.permissions` |

## Class docstring

Permissions API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud
API. Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_permissions`](#get_permissions) | async | Get the caller's permissions on a network |

## Reference

### get_permissions

```python
async def get_permissions(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get the caller's permissions on a network -- returns raw Eero API response.

Operation: GET `networks/{id}/permissions`. Returns
`permissions` (a per-capability mapping) and `role`.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_permissions`](/reference/client/permissions/#get_permissions)
