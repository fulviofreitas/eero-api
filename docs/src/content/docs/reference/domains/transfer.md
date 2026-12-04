---
title: "transfer — TransferAPI"
description: "TransferAPI (api.transfer) methods that read network transfer statistics, with signatures, parameters, return values, and side effects."
sidebar:
  label: "transfer"
  order: 34
---

Access `TransferAPI` as `api.transfer` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/transfer/).

## Methods

| Method | Description |
|---|---|
| [`get_transfer_stats`](#get_transfer_stats) | Get transfer statistics. |

## Reference

### get_transfer_stats

Get transfer statistics.

```python
async def get_transfer_stats(
    network_id: str,
    device_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `device_id` | `Optional[str]` | `None` | Optional device ID to get stats for. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; used only when `device_id` is omitted, to prefer the network's published `transfer` link. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

With no `device_id`, GETs the network's `transfer` link. With a `device_id`, GETs the literal per-device transfer path (not a published link).

Called by [`EeroClient.get_transfer_stats`](/reference/client/transfer/#get_transfer_stats).
