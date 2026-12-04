---
title: "Diagnostics"
description: "EeroClient methods that read and run network diagnostics, with signatures, parameters, return values, and side effects."
sidebar:
  order: 11
---

These are `EeroClient` methods that wrap [`api.diagnostics`](/reference/domains/diagnostics/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_diagnostics`](#get_diagnostics) | Get network diagnostics. |
| [`run_diagnostics`](#run_diagnostics) | Run network diagnostics. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_diagnostics

Get network diagnostics.

```python
async def get_diagnostics(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.diagnostics.get_diagnostics`](/reference/domains/diagnostics/#get_diagnostics).

### run_diagnostics

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Run network diagnostics.

```python
async def run_diagnostics(
    network_id: Optional[str] = None,
    *,
    device: Optional[str] = None,
    symptom: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `device` | `Optional[str]` | `None` | Optional device identifier to scope the diagnostics run to. Omitted from the request body when `None`. Keyword-only. |
| `symptom` | `Optional[str]` | `None` | Optional symptom identifier describing the issue being diagnosed. Omitted from the request body when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Warning:** The request body shape has not been confirmed against a live network. Follow the read-compare-skip discipline where applicable, and do not retry on failure.

Wraps [`api.diagnostics.run_diagnostics`](/reference/domains/diagnostics/#run_diagnostics).
