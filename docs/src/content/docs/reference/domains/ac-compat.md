---
title: "ac_compat — ACCompatAPI"
description: "AC Compatibility API for Eero: the 1 public members of ACCompatAPI (api.ac_compat)."
sidebar:
  label: "ac_compat"
  order: 1
---

`ACCompatAPI` is reached as `api.ac_compat` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `ACCompatAPI` |
| Module | `eero.api.ac_compat` |
| Access | `api.ac_compat` |

## Class docstring

AC Compatibility API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_ac_compat`](#get_ac_compat) | async | Get AC compatibility information |

## Reference

### get_ac_compat

```python
async def get_ac_compat(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get AC compatibility information - returns raw Eero API response.

GETs the network's `ac_compat` link.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `ac_compat` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_ac_compat`](/reference/client/ac-compat/#get_ac_compat)
