---
title: "diagnostics — DiagnosticsAPI"
description: "Diagnostics API for Eero: the 2 public members of DiagnosticsAPI (api.diagnostics)."
sidebar:
  label: "diagnostics"
  order: 11
---

`DiagnosticsAPI` is reached as `api.diagnostics` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `DiagnosticsAPI` |
| Module | `eero.api.diagnostics` |
| Access | `api.diagnostics` |

## Class docstring

Diagnostics API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_diagnostics`](#get_diagnostics) | async | Get network diagnostics results |
| [`run_diagnostics`](#run_diagnostics) | async | Run network diagnostics |

## Reference

### get_diagnostics

```python
async def get_diagnostics(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get network diagnostics results - returns raw Eero API response.

GETs the network's `diagnostics` link.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `diagnostics` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_diagnostics`](/reference/client/diagnostics/#get_diagnostics)

### run_diagnostics

```python
async def run_diagnostics(
    network_id: str,
    *,
    device: Optional[str] = None,
    symptom: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Run network diagnostics - returns raw Eero API response.

Issues a JSON POST to the network's `diagnostics` link with
exactly the keys given among `device` and `symptom` (an empty
JSON object when neither is supplied). Results are read back via
`get_diagnostics` on the same link.

:::caution
The request body shape has not been confirmed against a live
network. Follow the read-compare-skip discipline where
applicable, and do not retry on failure.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `device`: Optional device identifier to scope the diagnostics run to. Omitted from the request body when `None`.
- `symptom`: Optional symptom identifier describing the issue being diagnosed. Omitted from the request body when `None`.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `diagnostics` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.run_diagnostics`](/reference/client/diagnostics/#run_diagnostics)
