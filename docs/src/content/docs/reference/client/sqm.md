---
title: "SQM"
description: "EeroClient methods that read and set Smart Queue Management (SQM), with signatures, parameters, return values, and side effects."
sidebar:
  order: 30
---

These are `EeroClient` methods that wrap [`api.sqm`](/reference/domains/sqm/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_sqm_settings`](#get_sqm_settings) | Get SQM settings. |
| [`set_sqm`](#set_sqm) | Enable or disable SQM (Smart Queue Management). <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |

## Reference

### get_sqm_settings

Get SQM settings.

```python
async def get_sqm_settings(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.sqm.get_sqm_settings`](/reference/domains/sqm/#get_sqm_settings).

### set_sqm

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Enable or disable SQM (Smart Queue Management).

```python
async def set_sqm(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | True to enable SQM, False to disable. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Sends a flat JSON body `{"sqm": <bool>}` to the network's `settings` link; live-verified 2026-12-01 by read-back of the network's `sqm` field (the query-parameter form returned 200 without applying). No node rebooted in that verification (one network, not a guarantee), but settings-class writes elsewhere in this API have restarted the mesh: read `get_sqm_settings` first, only write when the stored value differs from the desired one, and never retry in a loop.

Wraps [`api.sqm.set_sqm`](/reference/domains/sqm/#set_sqm).
