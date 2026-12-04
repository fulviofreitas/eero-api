---
title: "transfer — TransferAPI"
description: "Transfer Stats API for Eero: the 1 public members of TransferAPI (api.transfer)."
sidebar:
  label: "transfer"
  order: 34
---

`TransferAPI` is reached as `api.transfer` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `TransferAPI` |
| Module | `eero.api.transfer` |
| Access | `api.transfer` |

## Class docstring

Transfer Stats API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_transfer_stats`](#get_transfer_stats) | async | Get transfer statistics |

## Reference

### get_transfer_stats

```python
async def get_transfer_stats(
    network_id: str,
    device_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get transfer statistics - returns raw Eero API response.

With no `device_id`, GETs the network's `transfer` link. With a
`device_id`, GETs the literal per-device transfer path (not a
published link).

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `device_id`: Optional device ID to get stats for.
- `parent`: The network's own cached envelope, if the caller has one; used only when `device_id` is omitted, to prefer the network's published `transfer` link. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_transfer_stats`](/reference/client/transfer/#get_transfer_stats)
