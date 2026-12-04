---
title: "OUI check"
description: "EeroClient methods that look up a network's OUI check data, with signatures, parameters, return values, and side effects."
sidebar:
  order: 22
---

These are `EeroClient` methods that wrap [`api.ouicheck`](/reference/domains/ouicheck/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_ouicheck`](#get_ouicheck) | Get OUI check. |

## Reference

### get_ouicheck

Get OUI check.

```python
async def get_ouicheck(
    network_id: Optional[str] = None,
    *,
    serial: str,
    version: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `serial` | `str` | Required | Serial number of the eero hardware being checked. Keyword-only. |
| `version` | `str` | Required | Firmware/hardware version string of the eero hardware being checked. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.ouicheck.get_ouicheck`](/reference/domains/ouicheck/#get_ouicheck).
