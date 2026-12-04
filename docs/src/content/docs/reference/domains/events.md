---
title: "events — EventsAPI"
description: "EventsAPI (api.events) methods that read app events, channel utilization, and network scan results, with signatures, parameters, return values, and side effects."
sidebar:
  label: "events"
  order: 16
---

Access `EventsAPI` as `api.events` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/events/).

## Methods

| Method | Description |
|---|---|
| [`get_app_events`](#get_app_events) | Get the network's app events. |
| [`get_channel_utilization`](#get_channel_utilization) | Get channel utilization data. |
| [`get_network_scan`](#get_network_scan) | Get the network's channel/neighbor scan. |

## Reference

### get_app_events

Get the network's app events.

```python
async def get_app_events(
    network_id: str,
    *,
    page_size: Optional[int] = None,
    timestamp: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `page_size` | `Optional[int]` | `None` | Optional page size, sent as the `page_size` query parameter. Omitted from the request when `None`. Keyword-only. |
| `timestamp` | `Optional[str]` | `None` | Optional pagination cursor, sent as the `timestamp` query parameter. Omitted from the request when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

Operation: GET `networks/{id}/app_events` with the optional query parameters `page_size` and `timestamp`.

Called by [`EeroClient.get_app_events`](/reference/client/events/#get_app_events).

### get_channel_utilization

Get channel utilization data.

```python
async def get_channel_utilization(
    network_id: str,
    *,
    start: str,
    end: str,
    busy_threshold: Optional[int] = None,
    eero_id: Optional[int] = None,
    band: Optional[str] = None,
    granularity: Optional[int] = None,
    gap_data_placeholder: Optional[int] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `start` | `str` | Required | Window start, sent as the `start` query parameter. Keyword-only. |
| `end` | `str` | Required | Window end, sent as the `end` query parameter. Keyword-only. |
| `busy_threshold` | `Optional[int]` | `None` | Optional integer threshold, sent as the `busy_threshold` query parameter. Omitted when `None`. Keyword-only. |
| `eero_id` | `Optional[int]` | `None` | Optional integer eero node ID, sent as the `eero_id` query parameter. Omitted when `None`. Keyword-only. |
| `band` | `Optional[str]` | `None` | Optional band, one of `CHANNEL_UTILIZATION_BANDS`, sent as the `band` query parameter. Omitted when `None`. Keyword-only. |
| `granularity` | `Optional[int]` | `None` | Optional integer minutes-per-sample, sent as the `granularity` query parameter. Must be a positive integer — the API rejects strings. Omitted when `None`. Keyword-only. |
| `gap_data_placeholder` | `Optional[int]` | `None` | Optional integer, sent as the `gap_data_placeholder` query parameter. The reference client always sends `-1`. Omitted when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `band` is not a valid value, or `granularity`/`busy_threshold` is not a positive integer.
- `EeroAPIException`: If the API returns an error.

Operation: GET `networks/{id}/channel_utilization`. `start` and `end` are required; the remaining parameters follow the API's declared shape and were live-verified with only `start`/`end` supplied.

Called by [`EeroClient.get_channel_utilization`](/reference/client/events/#get_channel_utilization).

### get_network_scan

Get the network's channel/neighbor scan.

```python
async def get_network_scan(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

Operation: GET `networks/{id}/network_scan`.

Called by [`EeroClient.get_network_scan`](/reference/client/events/#get_network_scan).
