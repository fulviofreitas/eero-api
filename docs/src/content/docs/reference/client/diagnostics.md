---
title: "Diagnostics"
description: "EeroClient methods for Diagnostics (api.diagnostics): signatures, parameters, return values and side effects."
sidebar:
  order: 11
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.diagnostics`](/reference/domains/diagnostics/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_diagnostics`](#get_diagnostics) | Get network diagnostics | explicit or preferred |
| [`run_diagnostics`](#run_diagnostics) | Run network diagnostics | explicit or preferred |

## Reference

### get_diagnostics

```python
async def get_diagnostics(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get network diagnostics - returns raw Eero API response.

**Wraps:** [`api.diagnostics.get_diagnostics`](/reference/domains/diagnostics/#get_diagnostics)

### run_diagnostics

```python
async def run_diagnostics(
    network_id: Optional[str] = None,
    *,
    device: Optional[str] = None,
    symptom: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.diagnostics.run_diagnostics` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Run network diagnostics - returns raw Eero API response.

:::caution
The request body shape has not been confirmed against a live
network. Follow the read-compare-skip discipline where
applicable, and do not retry on failure.
:::

**Wraps:** [`api.diagnostics.run_diagnostics`](/reference/domains/diagnostics/#run_diagnostics)
