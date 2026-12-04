---
title: "Events"
description: "EeroClient methods for Events (api.events): signatures, parameters, return values and side effects."
sidebar:
  order: 16
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.events`](/reference/domains/events/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_app_events`](#get_app_events) | Get the network's app events (verified read) | explicit or preferred |
| [`get_channel_utilization`](#get_channel_utilization) | Get Wi-Fi channel utilisation series | explicit or preferred |
| [`get_network_scan`](#get_network_scan) | Get the network scan result (verified read) | explicit or preferred |

## Reference

### get_app_events

```python
async def get_app_events(
    network_id: Optional[str] = None,
    *,
    page_size: Optional[int] = None,
    timestamp: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get the network's app events - returns raw Eero API response (verified read).

**Wraps:** [`api.events.get_app_events`](/reference/domains/events/#get_app_events)

### get_channel_utilization

```python
async def get_channel_utilization(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    busy_threshold: Optional[int] = None,
    eero_id: Optional[int] = None,
    band: Optional[str] = None,
    granularity: Optional[int] = None,
    gap_data_placeholder: Optional[int] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get Wi-Fi channel utilisation series - returns raw Eero API response.

Verified read with `start` and `end`; the optional parameters
follow the API's declared shape. Not cached (time-windowed).

**Wraps:** [`api.events.get_channel_utilization`](/reference/domains/events/#get_channel_utilization)

### get_network_scan

```python
async def get_network_scan(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get the network scan result - returns raw Eero API response (verified read).

**Wraps:** [`api.events.get_network_scan`](/reference/domains/events/#get_network_scan)
