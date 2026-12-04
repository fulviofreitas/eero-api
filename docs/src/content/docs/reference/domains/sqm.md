---
title: "sqm — SqmAPI"
description: "SqmAPI (api.sqm) methods that read and set Smart Queue Management (SQM), with signatures, parameters, return values, and side effects."
sidebar:
  label: "sqm"
  order: 30
---

Access `SqmAPI` as `api.sqm` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/sqm/).

## Methods

| Method | Description |
|---|---|
| [`get_sqm_settings`](#get_sqm_settings) | Get SQM/QoS settings for a network. |
| [`set_sqm`](#set_sqm) | Enable or disable SQM (Smart Queue Management). <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |

## Reference

### get_sqm_settings

Get SQM/QoS settings for a network.

```python
async def get_sqm_settings(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

SQM settings are included in the network data, under the `sqm` field.

Called by [`EeroClient.get_sqm_settings`](/reference/client/sqm/#get_sqm_settings).

### set_sqm

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Enable or disable SQM (Smart Queue Management).

```python
async def set_sqm(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | True to enable SQM, False to disable. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a PUT to the network's `settings` link with a flat JSON body, `{"sqm": <bool>}`. The response is the full network envelope, with the new value under `data.sqm`.

**Note:** Live-verified 2026-12-01 by read-back of the network's `sqm` field: `{"sqm": true}` flipped it to true and `{"sqm": false}` restored it, each confirmed seconds and minutes after the write. The earlier query-parameter form (`?sqm=true` with no body) returned 200 without applying anything, which is why it was replaced. No node rebooted in that verification (one network, so not a guarantee): settings-class writes elsewhere in this API have restarted the mesh, so read `get_sqm_settings` first, only write when the stored value differs from the desired one, and never retry in a loop.

Called by [`EeroClient.set_sqm`](/reference/client/sqm/#set_sqm).
