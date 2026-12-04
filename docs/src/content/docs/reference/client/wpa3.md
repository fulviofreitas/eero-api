---
title: "WPA3"
description: "EeroClient methods for WPA3 (api.wpa3): signatures, parameters, return values and side effects."
sidebar:
  order: 37
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.wpa3`](/reference/domains/wpa3/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_wpa3_per_band`](#get_wpa3_per_band) | Get WPA3 mode per band (verified read) | explicit or preferred |
| [`set_wpa3_per_band`](#set_wpa3_per_band) | Set WPA3 mode per band (unverified; may reboot the mesh) | explicit or preferred |

## Reference

### get_wpa3_per_band

```python
async def get_wpa3_per_band(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get WPA3 mode per band - returns raw Eero API response (verified read).

**Wraps:** [`api.wpa3.get_wpa3_per_band`](/reference/domains/wpa3/#get_wpa3_per_band)

### set_wpa3_per_band

```python
async def set_wpa3_per_band(
    network_id: Optional[str] = None,
    *,
    band_2_4_ghz: Optional[str] = None,
    band_5_ghz: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.wpa3.set_wpa3_per_band` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set WPA3 mode per band - raw response (unverified; may reboot the mesh).

**Wraps:** [`api.wpa3.set_wpa3_per_band`](/reference/domains/wpa3/#set_wpa3_per_band)
