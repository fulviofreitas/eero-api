---
title: "insights — InsightsAPI"
description: "Insights API for Eero: the 6 public members of InsightsAPI (api.insights)."
sidebar:
  label: "insights"
  order: 18
---

`InsightsAPI` is reached as `api.insights` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `InsightsAPI` |
| Module | `eero.api.insights` |
| Access | `api.insights` |

## Class docstring

Insights API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_device_insights`](#get_device_insights) | async | Query the insights series for a single device |
| [`get_devices_insights`](#get_devices_insights) | async | Query insights series for every device on a network |
| [`get_insights`](#get_insights) | async | Query insights time-series data |
| [`get_profile_devices_insights`](#get_profile_devices_insights) | async | Query insights series for the devices assigned to a profile |
| [`get_profile_insights`](#get_profile_insights) | async | Query the insights series for a single profile |
| [`get_profiles_insights`](#get_profiles_insights) | async | Query insights series for every profile on a network |

## Reference

### get_device_insights

```python
async def get_device_insights(
    network: str,
    mac: str,
    *,
    start: str,
    end: str,
    cadence: str,
    insight_type: str,
) -> Dict[str, Any]: ...
```

Query the insights series for a single device — raw response.

**Parameters**

- `network`: ID of the network the device belongs to.
- `mac`: The device's bare MAC, path, or absolute URL.
- `start`: Window start, ISO 8601 timestamp.
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Bucket size, `"daily"` or `"hourly"`.
- `insight_type`: Category to query, forwarded unchanged.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_device_insights`](/reference/client/insights/#get_device_insights)

### get_devices_insights

```python
async def get_devices_insights(
    network: str,
    *,
    start: str,
    end: str,
    cadence: str,
    insight_type: str,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Query insights series for every device on a network — raw response.

**Parameters**

- `network`: ID of the network to query.
- `start`: Window start, ISO 8601 timestamp.
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Bucket size, `"daily"` or `"hourly"`.
- `insight_type`: Category to query, forwarded unchanged.
- `parent`: The cached network envelope, if the caller has one.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_devices_insights`](/reference/client/insights/#get_devices_insights)

### get_insights

```python
async def get_insights(
    network_id: str,
    *,
    start: str,
    end: str,
    insight_type: str,
    cadence: str = 'daily',
) -> Dict[str, Any]: ...
```

Query insights time-series data — returns raw Eero API response.

The Eero cloud API requires four query parameters on this endpoint;
omitting any of `start`, `end`, `insight_type`, or `cadence`
yields a 400 "error.form.errors" response. The SDK forwards the values
as-is and returns the raw JSON envelope unchanged.

Response shape (envelope):

::

```text
{
  "meta": {...},
  "data": {
    "network_id": <int>,
    "start": <iso8601>,
    "end": <iso8601>,
    "limit": <iso8601>,
    "series": [
      {"insight_type": <str>, "sum": <int>, "values": [{"time": ..., "value": ...}, ...]},
      ...
    ]
  }
}
```

**Parameters**

- `network_id`: ID of the network to query.
- `start`: Window start, ISO 8601 timestamp (e.g. `"2026-07-21T00:00:00Z"`).
- `end`: Window end, ISO 8601 timestamp.
- `insight_type`: Category to query. Live-observed valid inputs: `"adblock"`, `"blocked"`, `"inspected"`. The server may emit additional types (e.g. `"malware"`, `"botnet"`) inside the response `series` array when `insight_type="blocked"`.
- `cadence`: Bucket size for the returned series. One of `"hourly"` or `"daily"` (the API requires it). Defaults to `"daily"`. This is the only parameter with an SDK-supplied default; it controls display bucketing, not data scope.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`.

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not one of `INSIGHTS_CADENCES`.
- `EeroAPIException`: If the API returns an error (400 on invalid params, 403 on insufficient subscription, etc.).

**Client wrapper:** [`EeroClient.get_insights`](/reference/client/insights/#get_insights)

### get_profile_devices_insights

```python
async def get_profile_devices_insights(
    network: str,
    profile: str,
    *,
    start: str,
    end: str,
    cadence: str,
    insight_type: str,
) -> Dict[str, Any]: ...
```

Query insights series for the devices assigned to a profile — raw response.

**Parameters**

- `network`: ID of the network the profile belongs to.
- `profile`: The profile's bare ID, path, or absolute URL.
- `start`: Window start, ISO 8601 timestamp.
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Bucket size, `"daily"` or `"hourly"`.
- `insight_type`: Category to query, forwarded unchanged.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_profile_devices_insights`](/reference/client/insights/#get_profile_devices_insights)

### get_profile_insights

```python
async def get_profile_insights(
    network: str,
    profile: str,
    *,
    start: str,
    end: str,
    cadence: str,
    insight_type: str,
) -> Dict[str, Any]: ...
```

Query the insights series for a single profile — raw response.

**Parameters**

- `network`: ID of the network the profile belongs to.
- `profile`: The profile's bare ID, path, or absolute URL.
- `start`: Window start, ISO 8601 timestamp.
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Bucket size, `"daily"` or `"hourly"`.
- `insight_type`: Category to query, forwarded unchanged.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_profile_insights`](/reference/client/insights/#get_profile_insights)

### get_profiles_insights

```python
async def get_profiles_insights(
    network: str,
    *,
    start: str,
    end: str,
    cadence: str,
    insight_type: str,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Query insights series for every profile on a network — raw response.

**Parameters**

- `network`: ID of the network to query.
- `start`: Window start, ISO 8601 timestamp.
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Bucket size, `"daily"` or `"hourly"`.
- `insight_type`: Category to query, forwarded unchanged.
- `parent`: The cached network envelope, if the caller has one.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_profiles_insights`](/reference/client/insights/#get_profiles_insights)
