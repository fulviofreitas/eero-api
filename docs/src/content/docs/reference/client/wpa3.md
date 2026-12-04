---
title: "WPA3"
description: "EeroClient methods that read and set per-band WPA3 settings, with signatures, parameters, return values, and side effects."
sidebar:
  order: 37
---

These are `EeroClient` methods that wrap [`api.wpa3`](/reference/domains/wpa3/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_wpa3_per_band`](#get_wpa3_per_band) | Get WPA3 mode per band (verified read). |
| [`set_wpa3_per_band`](#set_wpa3_per_band) | Set WPA3 mode per band. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_wpa3_per_band

Get WPA3 mode per band (verified read).

```python
async def get_wpa3_per_band(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.wpa3.get_wpa3_per_band`](/reference/domains/wpa3/#get_wpa3_per_band).

### set_wpa3_per_band

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set WPA3 mode per band.

```python
async def set_wpa3_per_band(
    network_id: Optional[str] = None,
    *,
    band_2_4_ghz: Optional[str] = None,
    band_5_ghz: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `band_2_4_ghz` | `Optional[str]` | `None` | The 2.4GHz band's WPA3 mode. Omitted from the request when `None`. Keyword-only. |
| `band_5_ghz` | `Optional[str]` | `None` | The 5GHz band's WPA3 mode. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.wpa3.set_wpa3_per_band`](/reference/domains/wpa3/#set_wpa3_per_band).
