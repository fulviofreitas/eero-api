---
title: "Events"
description: "EeroClient methods that read app events, channel utilization, and network scan results, with signatures, parameters, return values, and side effects."
sidebar:
  order: 16
---

These are `EeroClient` methods that wrap [`api.events`](/reference/domains/events/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_app_events`](#get_app_events) | Get the network's app events (verified read). |
| [`get_channel_utilization`](#get_channel_utilization) | Get Wi-Fi channel utilization series. |
| [`get_network_scan`](#get_network_scan) | Get the network scan result (verified read). |

## Reference

### get_app_events

Get the network's app events (verified read).

```python
async def get_app_events(
    network_id: Optional[str] = None,
    *,
    page_size: Optional[int] = None,
    timestamp: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `page_size` | `Optional[int]` | `None` | Optional page size, sent as the `page_size` query parameter. Omitted from the request when `None`. Keyword-only. |
| `timestamp` | `Optional[str]` | `None` | Optional pagination cursor, sent as the `timestamp` query parameter. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.events.get_app_events`](/reference/domains/events/#get_app_events).

### get_channel_utilization

Get Wi-Fi channel utilization series.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `start` | `str` | Required | Window start, sent as the `start` query parameter. Keyword-only. |
| `end` | `str` | Required | Window end, sent as the `end` query parameter. Keyword-only. |
| `busy_threshold` | `Optional[int]` | `None` | Optional integer threshold, sent as the `busy_threshold` query parameter. Omitted when `None`. Keyword-only. |
| `eero_id` | `Optional[int]` | `None` | Optional integer eero node ID, sent as the `eero_id` query parameter. Omitted when `None`. Keyword-only. |
| `band` | `Optional[str]` | `None` | Optional band, one of `CHANNEL_UTILIZATION_BANDS`, sent as the `band` query parameter. Omitted when `None`. Keyword-only. |
| `granularity` | `Optional[int]` | `None` | Optional integer minutes-per-sample, sent as the `granularity` query parameter. Must be a positive integer — the API rejects strings. Omitted when `None`. Keyword-only. |
| `gap_data_placeholder` | `Optional[int]` | `None` | Optional integer, sent as the `gap_data_placeholder` query parameter. The reference client always sends `-1`. Omitted when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Verified read with `start` and `end`; the optional parameters follow the API's declared shape. Not cached (time-windowed).

Wraps [`api.events.get_channel_utilization`](/reference/domains/events/#get_channel_utilization).

### get_network_scan

Get the network scan result (verified read).

```python
async def get_network_scan(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.events.get_network_scan`](/reference/domains/events/#get_network_scan).
