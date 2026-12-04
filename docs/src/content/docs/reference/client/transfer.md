---
title: "Transfer"
description: "EeroClient methods that read network transfer statistics, with signatures, parameters, return values, and side effects."
sidebar:
  order: 34
---

These are `EeroClient` methods that wrap [`api.transfer`](/reference/domains/transfer/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_transfer_stats`](#get_transfer_stats) | Get transfer statistics. |

## Reference

### get_transfer_stats

Get transfer statistics.

```python
async def get_transfer_stats(
    network_id: Optional[str] = None,
    device_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `device_id` | `Optional[str]` | `None` | Optional device ID to get stats for. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.transfer.get_transfer_stats`](/reference/domains/transfer/#get_transfer_stats).
