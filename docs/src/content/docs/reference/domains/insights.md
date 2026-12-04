---
title: "insights — InsightsAPI"
description: "InsightsAPI (api.insights) methods that read activity insights for the network, devices, and profiles, with signatures, parameters, return values, and side effects."
sidebar:
  label: "insights"
  order: 18
---

Access `InsightsAPI` as `api.insights` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/insights/).

## Methods

| Method | Description |
|---|---|
| [`get_device_insights`](#get_device_insights) | Query the insights series for a single device. |
| [`get_devices_insights`](#get_devices_insights) | Query insights series for every device on a network. |
| [`get_insights`](#get_insights) | Query insights time-series data. |
| [`get_profile_devices_insights`](#get_profile_devices_insights) | Query insights series for the devices assigned to a profile. |
| [`get_profile_insights`](#get_profile_insights) | Query the insights series for a single profile. |
| [`get_profiles_insights`](#get_profiles_insights) | Query insights series for every profile on a network. |

## Reference

### get_device_insights

Query the insights series for a single device.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the device belongs to. |
| `mac` | `str` | Required | The device's bare MAC, path, or absolute URL. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size, `"daily"` or `"hourly"`. Keyword-only. |
| `insight_type` | `str` | Required | Category to query, forwarded unchanged. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

Called by [`EeroClient.get_device_insights`](/reference/client/insights/#get_device_insights).

### get_devices_insights

Query insights series for every device on a network.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network to query. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size, `"daily"` or `"hourly"`. Keyword-only. |
| `insight_type` | `str` | Required | Category to query, forwarded unchanged. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

Called by [`EeroClient.get_devices_insights`](/reference/client/insights/#get_devices_insights).

### get_insights

Query insights time-series data.

```python
async def get_insights(
    network_id: str,
    *,
    start: str,
    end: str,
    insight_type: str,
    cadence: str = "daily",
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network to query. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp (e.g. `"2026-07-21T00:00:00Z"`). Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `insight_type` | `str` | Required | Category to query. Live-observed valid inputs: `"adblock"`, `"blocked"`, `"inspected"`. The server may emit additional types (e.g. `"malware"`, `"botnet"`) inside the response `series` array when `insight_type="blocked"`. Keyword-only. |
| `cadence` | `str` | `"daily"` | Bucket size for the returned series. One of `"hourly"` or `"daily"` (the API requires it). Defaults to `"daily"`. This is the only parameter with an SDK-supplied default; it controls display bucketing, not data scope. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`.

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not one of `INSIGHTS_CADENCES`.
- `EeroAPIException`: If the API returns an error (400 on invalid params, 403 on insufficient subscription, etc.).

The Eero cloud API requires four query parameters on this endpoint; omitting any of `start`, `end`, `insight_type`, or `cadence` yields a 400 "error.form.errors" response. The SDK forwards the values as-is and returns the raw JSON envelope unchanged.

Response shape (envelope):

```json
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

Called by [`EeroClient.get_insights`](/reference/client/insights/#get_insights).

### get_profile_devices_insights

Query insights series for the devices assigned to a profile.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the profile belongs to. |
| `profile` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size, `"daily"` or `"hourly"`. Keyword-only. |
| `insight_type` | `str` | Required | Category to query, forwarded unchanged. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

Called by [`EeroClient.get_profile_devices_insights`](/reference/client/insights/#get_profile_devices_insights).

### get_profile_insights

Query the insights series for a single profile.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the profile belongs to. |
| `profile` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size, `"daily"` or `"hourly"`. Keyword-only. |
| `insight_type` | `str` | Required | Category to query, forwarded unchanged. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

Called by [`EeroClient.get_profile_insights`](/reference/client/insights/#get_profile_insights).

### get_profiles_insights

Query insights series for every profile on a network.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network to query. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size, `"daily"` or `"hourly"`. Keyword-only. |
| `insight_type` | `str` | Required | Category to query, forwarded unchanged. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

Called by [`EeroClient.get_profiles_insights`](/reference/client/insights/#get_profiles_insights).
