---
title: "diagnostics — DiagnosticsAPI"
description: "DiagnosticsAPI (api.diagnostics) methods that read and run network diagnostics, with signatures, parameters, return values, and side effects."
sidebar:
  label: "diagnostics"
  order: 11
---

Access `DiagnosticsAPI` as `api.diagnostics` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/diagnostics/).

## Methods

| Method | Description |
|---|---|
| [`get_diagnostics`](#get_diagnostics) | Get network diagnostics results. |
| [`run_diagnostics`](#run_diagnostics) | Run network diagnostics. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_diagnostics

Get network diagnostics results.

```python
async def get_diagnostics(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `diagnostics` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs the network's `diagnostics` link.

Called by [`EeroClient.get_diagnostics`](/reference/client/diagnostics/#get_diagnostics).

### run_diagnostics

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Run network diagnostics.

```python
async def run_diagnostics(
    network_id: str,
    *,
    device: Optional[str] = None,
    symptom: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `device` | `Optional[str]` | `None` | Optional device identifier to scope the diagnostics run to. Omitted from the request body when `None`. Keyword-only. |
| `symptom` | `Optional[str]` | `None` | Optional symptom identifier describing the issue being diagnosed. Omitted from the request body when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `diagnostics` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a JSON POST to the network's `diagnostics` link with exactly the keys given among `device` and `symptom` (an empty JSON object when neither is supplied). Results are read back via `get_diagnostics` on the same link.

**Warning:** The request body shape has not been confirmed against a live network. Follow the read-compare-skip discipline where applicable, and do not retry on failure.

Called by [`EeroClient.run_diagnostics`](/reference/client/diagnostics/#run_diagnostics).
