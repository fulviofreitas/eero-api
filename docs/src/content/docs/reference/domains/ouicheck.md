---
title: "ouicheck — OUICheckAPI"
description: "OUI Check API for Eero: the 1 public members of OUICheckAPI (api.ouicheck)."
sidebar:
  label: "ouicheck"
  order: 22
---

`OUICheckAPI` is reached as `api.ouicheck` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `OUICheckAPI` |
| Module | `eero.api.ouicheck` |
| Access | `api.ouicheck` |

## Class docstring

OUI Check API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_ouicheck`](#get_ouicheck) | async | Get OUI check results |

## Reference

### get_ouicheck

```python
async def get_ouicheck(
    network_id: str,
    *,
    serial: str,
    version: str,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get OUI check results - returns raw Eero API response.

**Parameters**

- `network_id`: The network's bare ID, path, or absolute URL.
- `serial`: Serial number of the eero hardware being checked, as found in an eero envelope returned by the API (e.g. from `EerosAPI.get_eeros`).
- `version`: Firmware/hardware version string of the eero hardware being checked, as found in the same eero envelope.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `serial` or `version` is empty or non-string.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_ouicheck`](/reference/client/ouicheck/#get_ouicheck)
