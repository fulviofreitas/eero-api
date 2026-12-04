---
title: "SQM"
description: "EeroClient methods for SQM (api.sqm): signatures, parameters, return values and side effects."
sidebar:
  order: 30
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.sqm`](/reference/domains/sqm/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_sqm_settings`](#get_sqm_settings) | Get SQM settings | explicit or preferred |
| [`set_sqm`](#set_sqm) | Enable or disable SQM (Smart Queue Management) | explicit or preferred |

## Reference

### get_sqm_settings

```python
async def get_sqm_settings(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get SQM settings - returns raw Eero API response.

**Wraps:** [`api.sqm.get_sqm_settings`](/reference/domains/sqm/#get_sqm_settings)

### set_sqm

```python
async def set_sqm(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Enable or disable SQM (Smart Queue Management) - returns raw Eero API response.

Sends a flat JSON body `{"sqm": <bool>}` to the network's
`settings` link; live-verified 2026-12-01 by read-back of the
network's `sqm` field (the query-parameter form returned 200
without applying). No node rebooted in that verification (one
network, not a guarantee), but settings-class writes elsewhere in
this API have restarted the mesh: read `get_sqm_settings` first,
only write when the stored value differs from the desired one, and
never retry in a loop.

**Wraps:** [`api.sqm.set_sqm`](/reference/domains/sqm/#set_sqm)
