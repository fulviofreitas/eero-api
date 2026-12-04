---
title: "sqm — SqmAPI"
description: "SQM/QoS API for Eero: the 2 public members of SqmAPI (api.sqm)."
sidebar:
  label: "sqm"
  order: 30
---

`SqmAPI` is reached as `api.sqm` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `SqmAPI` |
| Module | `eero.api.sqm` |
| Access | `api.sqm` |

## Class docstring

SQM/QoS API for Eero.

Manages the Smart Queue Management (SQM) on/off toggle.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_sqm_settings`](#get_sqm_settings) | async | Get SQM/QoS settings for a network |
| [`set_sqm`](#set_sqm) | async | Enable or disable SQM (Smart Queue Management) |

## Reference

### get_sqm_settings

```python
async def get_sqm_settings(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get SQM/QoS settings for a network - returns raw Eero API response.

SQM settings are included in the network data, under the `sqm`
field.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_sqm_settings`](/reference/client/sqm/#get_sqm_settings)

### set_sqm

```python
async def set_sqm(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Enable or disable SQM (Smart Queue Management) - returns raw Eero API response.

Issues a PUT to the network's `settings` link with a flat JSON
body, `{"sqm": <bool>}`. The response is the full network
envelope, with the new value under `data.sqm`.

:::note
Live-verified 2026-12-01 by read-back of the network's `sqm`
field: `{"sqm": true}` flipped it to true and `{"sqm": false}`
restored it, each confirmed seconds and minutes after the write.
The earlier query-parameter form (`?sqm=true` with no body)
returned 200 without applying anything, which is why it was
replaced. No node rebooted in that verification (one network, so
not a guarantee): settings-class writes elsewhere in this API
have restarted the mesh, so read `get_sqm_settings` first, only
write when the stored value differs from the desired one, and
never retry in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `enabled`: True to enable SQM, False to disable.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_sqm`](/reference/client/sqm/#set_sqm)
