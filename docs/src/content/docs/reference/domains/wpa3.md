---
title: "wpa3 — Wpa3API"
description: "Per-band WPA3 settings API for Eero: the 2 public members of Wpa3API (api.wpa3)."
sidebar:
  label: "wpa3"
  order: 37
---

`Wpa3API` is reached as `api.wpa3` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `Wpa3API` |
| Module | `eero.api.wpa3` |
| Access | `api.wpa3` |

## Class docstring

Per-band WPA3 settings API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud
API. Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_wpa3_per_band`](#get_wpa3_per_band) | async | Get the per-band WPA3 mode |
| [`set_wpa3_per_band`](#set_wpa3_per_band) | async | Set the per-band WPA3 mode |

## Reference

### get_wpa3_per_band

```python
async def get_wpa3_per_band(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get the per-band WPA3 mode - returns raw Eero API response.

GETs the network's `wpa3_per_band` sub-resource. This is a
verified read.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `wpa3_per_band` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_wpa3_per_band`](/reference/client/wpa3/#get_wpa3_per_band)

### set_wpa3_per_band

```python
async def set_wpa3_per_band(
    network_id: str,
    *,
    band_2_4_ghz: Optional[str] = None,
    band_5_ghz: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the per-band WPA3 mode - returns raw Eero API response.

Issues a JSON PUT to the network's `wpa3_per_band` sub-resource
with exactly the bands supplied. Each value must be one of
`"WPA2"`, `"WPA2_WPA3"`, `"WPA3"`.

:::caution
This write has not been confirmed against a live network. May
require devices to reconnect if their negotiated security mode
is no longer offered. Follow the read-compare-skip discipline:
read `get_wpa3_per_band` first, and only issue this write when
the stored mode differs from the desired one. Never retry a
failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `band_2_4_ghz`: The 2.4GHz band's WPA3 mode. Omitted from the request when `None`.
- `band_5_ghz`: The 5GHz band's WPA3 mode. Omitted from the request when `None`.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `wpa3_per_band` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If no band is supplied, or a supplied value is not a declared WPA3 mode
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_wpa3_per_band`](/reference/client/wpa3/#set_wpa3_per_band)
