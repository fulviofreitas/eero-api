---
title: "wpa3 — Wpa3API"
description: "Wpa3API (api.wpa3) methods that read and set per-band WPA3 settings, with signatures, parameters, return values, and side effects."
sidebar:
  label: "wpa3"
  order: 37
---

Access `Wpa3API` as `api.wpa3` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/wpa3/).

## Methods

| Method | Description |
|---|---|
| [`get_wpa3_per_band`](#get_wpa3_per_band) | Get the per-band WPA3 mode. |
| [`set_wpa3_per_band`](#set_wpa3_per_band) | Set the per-band WPA3 mode. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_wpa3_per_band

Get the per-band WPA3 mode.

```python
async def get_wpa3_per_band(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `wpa3_per_band` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs the network's `wpa3_per_band` sub-resource. This is a verified read.

Called by [`EeroClient.get_wpa3_per_band`](/reference/client/wpa3/#get_wpa3_per_band).

### set_wpa3_per_band

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the per-band WPA3 mode.

```python
async def set_wpa3_per_band(
    network_id: str,
    *,
    band_2_4_ghz: Optional[str] = None,
    band_5_ghz: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `band_2_4_ghz` | `Optional[str]` | `None` | The 2.4GHz band's WPA3 mode. Omitted from the request when `None`. Keyword-only. |
| `band_5_ghz` | `Optional[str]` | `None` | The 5GHz band's WPA3 mode. Omitted from the request when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `wpa3_per_band` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If no band is supplied, or a supplied value is not a declared WPA3 mode
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `wpa3_per_band` sub-resource with exactly the bands supplied. Each value must be one of `"WPA2"`, `"WPA2_WPA3"`, `"WPA3"`.

**Warning:** This write has not been confirmed against a live network. May require devices to reconnect if their negotiated security mode is no longer offered. Follow the read-compare-skip discipline: read `get_wpa3_per_band` first, and only issue this write when the stored mode differs from the desired one. Never retry a failed write in a loop.

Called by [`EeroClient.set_wpa3_per_band`](/reference/client/wpa3/#set_wpa3_per_band).
