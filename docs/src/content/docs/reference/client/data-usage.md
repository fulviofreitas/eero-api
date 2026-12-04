---
title: "Data usage"
description: "EeroClient methods for Data usage (api.data_usage): signatures, parameters, return values and side effects."
sidebar:
  order: 7
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.data_usage`](/reference/domains/data-usage/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_data_usage`](#get_data_usage) | Get network-level data usage | explicit or preferred |
| [`get_data_usage_breakdown`](#get_data_usage_breakdown) | Get a data usage breakdown | explicit or preferred |
| [`get_data_usage_report_settings`](#get_data_usage_report_settings) | Get the data usage report settings for a network | explicit or preferred |
| [`get_device_data_usage`](#get_device_data_usage) | Get data usage for a single device | explicit or preferred |
| [`get_devices_data_usage`](#get_devices_data_usage) | Get per-device data usage | explicit or preferred |
| [`get_eero_data_usage`](#get_eero_data_usage) | Get data usage for a single Eero device | explicit or preferred |
| [`get_eeros_data_usage`](#get_eeros_data_usage) | Get data usage for every Eero device | explicit or preferred |
| [`get_eeros_data_usage_summary`](#get_eeros_data_usage_summary) | Get a summary of data usage across all Eero devices | explicit or preferred |
| [`get_profile_data_usage`](#get_profile_data_usage) | Get data usage for a single profile | explicit or preferred |
| [`get_unprofiled_data_usage_summary`](#get_unprofiled_data_usage_summary) | Get a summary of data usage for unprofiled devices | explicit or preferred |
| [`get_unprofiled_devices_data_usage`](#get_unprofiled_devices_data_usage) | Get data usage for devices not assigned to a profile | explicit or preferred |
| [`set_data_usage_report_settings`](#set_data_usage_report_settings) | Set the data usage report settings for a network | explicit or preferred |

## Reference

### get_data_usage

```python
async def get_data_usage(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get network-level data usage - returns raw Eero API response.

Thin wrapper over `DataUsageAPI.get_data_usage`. The reads in
this family are time-windowed, so they are never cached.

**Parameters**

- `network_id`: ID of the network (uses preferred if None).
- `start`: Window start, ISO 8601 timestamp.
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Bucket size for the returned series, `"daily"` or `"hourly"`.
- `timezone`: Optional IANA timezone name.
- `timeout`: Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. All nine time-windowed data-usage reads accept it; `get_data_usage_report_settings` does not.

**Wraps:** [`api.data_usage.get_data_usage`](/reference/domains/data-usage/#get_data_usage)

### get_data_usage_breakdown

```python
async def get_data_usage_breakdown(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: Optional[str] = None,
    timezone: Optional[str] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get a data usage breakdown - returns raw Eero API response.

Thin wrapper over `DataUsageAPI.get_breakdown`. Not cached; the
read is time-windowed.

**Wraps:** [`api.data_usage.get_breakdown`](/reference/domains/data-usage/#get_breakdown)

### get_data_usage_report_settings

```python
async def get_data_usage_report_settings(
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get the data usage report settings for a network - returns raw Eero API response.

Thin wrapper over `DataUsageAPI.get_report_settings`.

**Wraps:** [`api.data_usage.get_report_settings`](/reference/domains/data-usage/#get_report_settings)

### get_device_data_usage

```python
async def get_device_data_usage(
    device_mac: str,
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get data usage for a single device - returns raw Eero API response.

Thin wrapper over `DataUsageAPI.get_device_usage`. Not cached;
the read is time-windowed.

**Wraps:** [`api.data_usage.get_device_usage`](/reference/domains/data-usage/#get_device_usage)

### get_devices_data_usage

```python
async def get_devices_data_usage(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: Optional[str] = None,
    timezone: Optional[str] = None,
    profile_id: Optional[str] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get per-device data usage - returns raw Eero API response.

Thin wrapper over `DataUsageAPI.get_devices_usage`. Not cached;
the read is time-windowed.

**Wraps:** [`api.data_usage.get_devices_usage`](/reference/domains/data-usage/#get_devices_usage)

### get_eero_data_usage

```python
async def get_eero_data_usage(
    eero_id: str,
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get data usage for a single Eero device - returns raw Eero API response.

Thin wrapper over `DataUsageAPI.get_eero_usage`. Not cached;
the read is time-windowed.

**Wraps:** [`api.data_usage.get_eero_usage`](/reference/domains/data-usage/#get_eero_usage)

### get_eeros_data_usage

```python
async def get_eeros_data_usage(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get data usage for every Eero device - returns raw Eero API response.

Thin wrapper over `DataUsageAPI.get_eeros_usage`. Not cached;
the read is time-windowed.

**Wraps:** [`api.data_usage.get_eeros_usage`](/reference/domains/data-usage/#get_eeros_usage)

### get_eeros_data_usage_summary

```python
async def get_eeros_data_usage_summary(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get a summary of data usage across all Eero devices - returns raw Eero API response.

Thin wrapper over `DataUsageAPI.get_eeros_summary`. Not cached;
the read is time-windowed.

**Wraps:** [`api.data_usage.get_eeros_summary`](/reference/domains/data-usage/#get_eeros_summary)

### get_profile_data_usage

```python
async def get_profile_data_usage(
    profile_id: str,
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get data usage for a single profile - returns raw Eero API response.

Thin wrapper over `DataUsageAPI.get_profile_usage`. Not cached;
the read is time-windowed.

**Wraps:** [`api.data_usage.get_profile_usage`](/reference/domains/data-usage/#get_profile_usage)

### get_unprofiled_data_usage_summary

```python
async def get_unprofiled_data_usage_summary(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get a summary of data usage for unprofiled devices - returns raw Eero API response.

Thin wrapper over `DataUsageAPI.get_unprofiled_summary`. Not
cached; the read is time-windowed.

**Wraps:** [`api.data_usage.get_unprofiled_summary`](/reference/domains/data-usage/#get_unprofiled_summary)

### get_unprofiled_devices_data_usage

```python
async def get_unprofiled_devices_data_usage(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: Optional[str] = None,
    timezone: Optional[str] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get data usage for devices not assigned to a profile - returns raw Eero API response.

Thin wrapper over `DataUsageAPI.get_unprofiled_devices`. Not
cached; the read is time-windowed.

**Wraps:** [`api.data_usage.get_unprofiled_devices`](/reference/domains/data-usage/#get_unprofiled_devices)

### set_data_usage_report_settings

```python
async def set_data_usage_report_settings(
    *,
    cadence: str,
    notification_day: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.data_usage.set_report_settings` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set the data usage report settings for a network - returns raw Eero API response.

Thin wrapper over `DataUsageAPI.set_report_settings`. See that
method's docstring — this write is not live-verified and must be
issued conditionally (read via `get_data_usage_report_settings`
first, skip if unchanged) rather than unconditionally or in a retry
loop.

**Wraps:** [`api.data_usage.set_report_settings`](/reference/domains/data-usage/#set_report_settings)
