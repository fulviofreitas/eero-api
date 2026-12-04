---
title: "ouicheck — OUICheckAPI"
description: "OUICheckAPI (api.ouicheck) methods that look up a network's OUI check data, with signatures, parameters, return values, and side effects."
sidebar:
  label: "ouicheck"
  order: 22
---

Access `OUICheckAPI` as `api.ouicheck` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/ouicheck/).

## Methods

| Method | Description |
|---|---|
| [`get_ouicheck`](#get_ouicheck) | Get OUI check results. |

## Reference

### get_ouicheck

Get OUI check results.

```python
async def get_ouicheck(
    network_id: str,
    *,
    serial: str,
    version: str,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | The network's bare ID, path, or absolute URL. |
| `serial` | `str` | Required | Serial number of the eero hardware being checked, as found in an eero envelope returned by the API (e.g. from `EerosAPI.get_eeros`). Keyword-only. |
| `version` | `str` | Required | Firmware/hardware version string of the eero hardware being checked, as found in the same eero envelope. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `serial` or `version` is empty or non-string.
- `EeroAPIException`: If the API returns an error.

Called by [`EeroClient.get_ouicheck`](/reference/client/ouicheck/#get_ouicheck).
