---
title: "ac_compat — ACCompatAPI"
description: "ACCompatAPI (api.ac_compat) methods that read AC compatibility information for a network, with signatures, parameters, return values, and side effects."
sidebar:
  label: "ac_compat"
  order: 1
---

Access `ACCompatAPI` as `api.ac_compat` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/ac-compat/).

## Methods

| Method | Description |
|---|---|
| [`get_ac_compat`](#get_ac_compat) | Get AC compatibility information. |

## Reference

### get_ac_compat

Get AC compatibility information.

```python
async def get_ac_compat(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `ac_compat` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs the network's `ac_compat` link.

Called by [`EeroClient.get_ac_compat`](/reference/client/ac-compat/#get_ac_compat).
