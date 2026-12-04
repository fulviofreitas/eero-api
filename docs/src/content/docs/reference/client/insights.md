---
title: "Insights"
description: "EeroClient methods that read activity insights for the network, devices, and profiles, with signatures, parameters, return values, and side effects."
sidebar:
  order: 18
---

These are `EeroClient` methods that wrap [`api.insights`](/reference/domains/insights/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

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
    device_id: str,
    network_id: Optional[str] = None,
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
| `device_id` | `str` | Required | ID of the device. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size, `"daily"` or `"hourly"`. Keyword-only. |
| `insight_type` | `str` | Required | Category to query, forwarded unchanged. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.insights.get_device_insights`](/reference/domains/insights/#get_device_insights).

### get_devices_insights

Query insights series for every device on a network.

```python
async def get_devices_insights(
    network_id: Optional[str] = None,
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
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size, `"daily"` or `"hourly"`. Keyword-only. |
| `insight_type` | `str` | Required | Category to query, forwarded unchanged. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.insights.get_devices_insights`](/reference/domains/insights/#get_devices_insights).

### get_insights

Query insights time-series data.

```python
async def get_insights(
    network_id: Optional[str] = None,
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
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `start` | `str` | Required | Window start, ISO 8601 timestamp (e.g. `"2026-07-21T00:00:00Z"`). Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `insight_type` | `str` | Required | One of `"adblock"`, `"blocked"`, `"inspected"`. Keyword-only. |
| `cadence` | `str` | `"daily"` | One of `"hourly"`, `"daily"`, `"weekly"`. Defaults to `"daily"`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Thin wrapper over `InsightsAPI.get_insights`. See that method's docstring for parameter semantics and response shape. The Eero cloud API requires `start`, `end`, `insight_type`, and `cadence` as query parameters; only `cadence` has an SDK-supplied default (`"daily"`) since it controls display bucketing rather than data scope.

Wraps [`api.insights.get_insights`](/reference/domains/insights/#get_insights).

### get_profile_devices_insights

Query insights series for the devices assigned to a profile.

```python
async def get_profile_devices_insights(
    profile_id: str,
    network_id: Optional[str] = None,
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
| `profile_id` | `str` | Required | ID of the profile. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size, `"daily"` or `"hourly"`. Keyword-only. |
| `insight_type` | `str` | Required | Category to query, forwarded unchanged. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.insights.get_profile_devices_insights`](/reference/domains/insights/#get_profile_devices_insights).

### get_profile_insights

Query the insights series for a single profile.

```python
async def get_profile_insights(
    profile_id: str,
    network_id: Optional[str] = None,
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
| `profile_id` | `str` | Required | ID of the profile. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size, `"daily"` or `"hourly"`. Keyword-only. |
| `insight_type` | `str` | Required | Category to query, forwarded unchanged. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.insights.get_profile_insights`](/reference/domains/insights/#get_profile_insights).

### get_profiles_insights

Query insights series for every profile on a network.

```python
async def get_profiles_insights(
    network_id: Optional[str] = None,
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
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size, `"daily"` or `"hourly"`. Keyword-only. |
| `insight_type` | `str` | Required | Category to query, forwarded unchanged. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.insights.get_profiles_insights`](/reference/domains/insights/#get_profiles_insights).
