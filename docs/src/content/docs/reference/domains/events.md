---
title: "events — EventsAPI"
description: "Events API for Eero: the 3 public members of EventsAPI (api.events)."
sidebar:
  label: "events"
  order: 16
---

`EventsAPI` is reached as `api.events` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `EventsAPI` |
| Module | `eero.api.events` |
| Access | `api.events` |

## Class docstring

Events API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud
API. Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_app_events`](#get_app_events) | async | Get the network's app events |
| [`get_channel_utilization`](#get_channel_utilization) | async | Get channel utilization data |
| [`get_network_scan`](#get_network_scan) | async | Get the network's channel/neighbour scan |

## Reference

### get_app_events

```python
async def get_app_events(
    network_id: str,
    *,
    page_size: Optional[int] = None,
    timestamp: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get the network's app events -- returns raw Eero API response.

Operation: GET `networks/{id}/app_events` with the optional query
parameters `page_size` and `timestamp`.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `page_size`: Optional page size, sent as the `page_size` query parameter. Omitted from the request when `None`.
- `timestamp`: Optional pagination cursor, sent as the `timestamp` query parameter. Omitted from the request when `None`.
- `parent`: The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_app_events`](/reference/client/events/#get_app_events)

### get_channel_utilization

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

Get channel utilization data -- returns raw Eero API response.

Operation: GET `networks/{id}/channel_utilization`. `start` and
`end` are required; the remaining parameters follow the API's
declared shape and were live-verified with only `start`/`end`
supplied.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `start`: Window start, sent as the `start` query parameter.
- `end`: Window end, sent as the `end` query parameter.
- `busy_threshold`: Optional integer threshold, sent as the `busy_threshold` query parameter. Omitted when `None`.
- `eero_id`: Optional integer eero node ID, sent as the `eero_id` query parameter. Omitted when `None`.
- `band`: Optional band, one of `CHANNEL_UTILIZATION_BANDS`, sent as the `band` query parameter. Omitted when `None`.
- `granularity`: Optional integer minutes-per-sample, sent as the `granularity` query parameter. Must be a positive integer -- the API rejects strings. Omitted when `None`.
- `gap_data_placeholder`: Optional integer, sent as the `gap_data_placeholder` query parameter. The reference client always sends `-1`. Omitted when `None`.
- `parent`: The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `band` is not a valid value, or `granularity`/`busy_threshold` is not a positive integer.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_channel_utilization`](/reference/client/events/#get_channel_utilization)

### get_network_scan

```python
async def get_network_scan(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get the network's channel/neighbour scan -- returns raw Eero API response.

Operation: GET `networks/{id}/network_scan`.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_network_scan`](/reference/client/events/#get_network_scan)
