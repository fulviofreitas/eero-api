---
title: "Insights"
description: "EeroClient methods for Insights (api.insights): signatures, parameters, return values and side effects."
sidebar:
  order: 18
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.insights`](/reference/domains/insights/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_device_insights`](#get_device_insights) | Query the insights series for a single device | explicit or preferred |
| [`get_devices_insights`](#get_devices_insights) | Query insights series for every device on a network | explicit or preferred |
| [`get_insights`](#get_insights) | Query insights time-series data | explicit or preferred |
| [`get_profile_devices_insights`](#get_profile_devices_insights) | Query insights series for the devices assigned to a profile | explicit or preferred |
| [`get_profile_insights`](#get_profile_insights) | Query the insights series for a single profile | explicit or preferred |
| [`get_profiles_insights`](#get_profiles_insights) | Query insights series for every profile on a network | explicit or preferred |

## Reference

### get_device_insights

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

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Query the insights series for a single device - raw response.

**Wraps:** [`api.insights.get_device_insights`](/reference/domains/insights/#get_device_insights)

### get_devices_insights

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

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Query insights series for every device on a network - raw response.

**Wraps:** [`api.insights.get_devices_insights`](/reference/domains/insights/#get_devices_insights)

### get_insights

```python
async def get_insights(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    insight_type: str,
    cadence: str = 'daily',
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Query insights time-series data - returns raw Eero API response.

Thin wrapper over `InsightsAPI.get_insights`. See that method's
docstring for parameter semantics and response shape. The Eero cloud
API requires `start`, `end`, `insight_type`, and `cadence`
as query parameters; only `cadence` has an SDK-supplied default
(`"daily"`) since it controls display bucketing rather than data
scope.

**Parameters**

- `network_id`: ID of the network (uses preferred if None).
- `start`: Window start, ISO 8601 timestamp (e.g. `"2026-07-21T00:00:00Z"`).
- `end`: Window end, ISO 8601 timestamp.
- `insight_type`: One of `"adblock"`, `"blocked"`, `"inspected"`.
- `cadence`: One of `"hourly"`, `"daily"`, `"weekly"`. Defaults to `"daily"`.

**Wraps:** [`api.insights.get_insights`](/reference/domains/insights/#get_insights)

### get_profile_devices_insights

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

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Query insights series for the devices assigned to a profile - raw response.

**Wraps:** [`api.insights.get_profile_devices_insights`](/reference/domains/insights/#get_profile_devices_insights)

### get_profile_insights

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

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Query the insights series for a single profile - raw response.

**Wraps:** [`api.insights.get_profile_insights`](/reference/domains/insights/#get_profile_insights)

### get_profiles_insights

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

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Query insights series for every profile on a network - raw response.

**Wraps:** [`api.insights.get_profiles_insights`](/reference/domains/insights/#get_profiles_insights)
