---
title: "Data usage"
description: "EeroClient methods that read data usage for the network, devices, eeros, and profiles, and set usage report settings, with signatures, parameters, return values, and side effects."
sidebar:
  order: 7
---

These are `EeroClient` methods that wrap [`api.data_usage`](/reference/domains/data-usage/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_data_usage`](#get_data_usage) | Get network-level data usage. |
| [`get_data_usage_breakdown`](#get_data_usage_breakdown) | Get a data usage breakdown. |
| [`get_data_usage_report_settings`](#get_data_usage_report_settings) | Get the data usage report settings for a network. |
| [`get_device_data_usage`](#get_device_data_usage) | Get data usage for a single device. |
| [`get_devices_data_usage`](#get_devices_data_usage) | Get per-device data usage. |
| [`get_eero_data_usage`](#get_eero_data_usage) | Get data usage for a single Eero device. |
| [`get_eeros_data_usage`](#get_eeros_data_usage) | Get data usage for every Eero device. |
| [`get_eeros_data_usage_summary`](#get_eeros_data_usage_summary) | Get a summary of data usage across all Eero devices. |
| [`get_profile_data_usage`](#get_profile_data_usage) | Get data usage for a single profile. |
| [`get_unprofiled_data_usage_summary`](#get_unprofiled_data_usage_summary) | Get a summary of data usage for unprofiled devices. |
| [`get_unprofiled_devices_data_usage`](#get_unprofiled_devices_data_usage) | Get data usage for devices not assigned to a profile. |
| [`set_data_usage_report_settings`](#set_data_usage_report_settings) | Set the data usage report settings for a network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_data_usage

Get network-level data usage.

```python
async def get_data_usage(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size for the returned series, `"daily"` or `"hourly"`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. All nine time-windowed data-usage reads accept it; `get_data_usage_report_settings` does not. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Thin wrapper over `DataUsageAPI.get_data_usage`. The reads in this family are time-windowed, so they are never cached.

Wraps [`api.data_usage.get_data_usage`](/reference/domains/data-usage/#get_data_usage).

### get_data_usage_breakdown

Get a data usage breakdown.

```python
async def get_data_usage_breakdown(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: Optional[str] = None,
    timezone: Optional[str] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `Optional[str]` | `None` | Optional bucket size, `"daily"` or `"hourly"`. Omitted from the request when `None`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Thin wrapper over `DataUsageAPI.get_breakdown`. Not cached; the read is time-windowed.

Wraps [`api.data_usage.get_breakdown`](/reference/domains/data-usage/#get_breakdown).

### get_data_usage_report_settings

Get the data usage report settings for a network.

```python
async def get_data_usage_report_settings(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Thin wrapper over `DataUsageAPI.get_report_settings`.

Wraps [`api.data_usage.get_report_settings`](/reference/domains/data-usage/#get_report_settings).

### get_device_data_usage

Get data usage for a single device.

```python
async def get_device_data_usage(
    device_mac: str,
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `device_mac` | `str` | Required | MAC address of the device to query. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size for the returned series, `"daily"` or `"hourly"`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Thin wrapper over `DataUsageAPI.get_device_usage`. Not cached; the read is time-windowed.

Wraps [`api.data_usage.get_device_usage`](/reference/domains/data-usage/#get_device_usage).

### get_devices_data_usage

Get per-device data usage.

```python
async def get_devices_data_usage(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: Optional[str] = None,
    timezone: Optional[str] = None,
    profile_id: Optional[str] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `Optional[str]` | `None` | Optional bucket size, `"daily"` or `"hourly"`. Omitted from the request when `None`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `profile_id` | `Optional[str]` | `None` | Optional profile ID to scope the results to devices on a single profile. Omitted from the request when `None`. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Thin wrapper over `DataUsageAPI.get_devices_usage`. Not cached; the read is time-windowed.

Wraps [`api.data_usage.get_devices_usage`](/reference/domains/data-usage/#get_devices_usage).

### get_eero_data_usage

Get data usage for a single Eero device.

```python
async def get_eero_data_usage(
    eero_id: str,
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_id` | `str` | Required | ID of the Eero device to query. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size for the returned series, `"daily"` or `"hourly"`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Thin wrapper over `DataUsageAPI.get_eero_usage`. Not cached; the read is time-windowed.

Wraps [`api.data_usage.get_eero_usage`](/reference/domains/data-usage/#get_eero_usage).

### get_eeros_data_usage

Get data usage for every Eero device.

```python
async def get_eeros_data_usage(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size for the returned series, `"daily"` or `"hourly"`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Thin wrapper over `DataUsageAPI.get_eeros_usage`. Not cached; the read is time-windowed.

Wraps [`api.data_usage.get_eeros_usage`](/reference/domains/data-usage/#get_eeros_usage).

### get_eeros_data_usage_summary

Get a summary of data usage across all Eero devices.

```python
async def get_eeros_data_usage_summary(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size for the returned series, `"daily"` or `"hourly"`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Thin wrapper over `DataUsageAPI.get_eeros_summary`. Not cached; the read is time-windowed.

Wraps [`api.data_usage.get_eeros_summary`](/reference/domains/data-usage/#get_eeros_summary).

### get_profile_data_usage

Get data usage for a single profile.

```python
async def get_profile_data_usage(
    profile_id: str,
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | ID of the profile to query. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size for the returned series, `"daily"` or `"hourly"`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Thin wrapper over `DataUsageAPI.get_profile_usage`. Not cached; the read is time-windowed.

Wraps [`api.data_usage.get_profile_usage`](/reference/domains/data-usage/#get_profile_usage).

### get_unprofiled_data_usage_summary

Get a summary of data usage for unprofiled devices.

```python
async def get_unprofiled_data_usage_summary(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size for the returned series, `"daily"` or `"hourly"`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Thin wrapper over `DataUsageAPI.get_unprofiled_summary`. Not cached; the read is time-windowed.

Wraps [`api.data_usage.get_unprofiled_summary`](/reference/domains/data-usage/#get_unprofiled_summary).

### get_unprofiled_devices_data_usage

Get data usage for devices not assigned to a profile.

```python
async def get_unprofiled_devices_data_usage(
    network_id: Optional[str] = None,
    *,
    start: str,
    end: str,
    cadence: Optional[str] = None,
    timezone: Optional[str] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `Optional[str]` | `None` | Optional bucket size, `"daily"` or `"hourly"`. Omitted from the request when `None`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Thin wrapper over `DataUsageAPI.get_unprofiled_devices`. Not cached; the read is time-windowed.

Wraps [`api.data_usage.get_unprofiled_devices`](/reference/domains/data-usage/#get_unprofiled_devices).

### set_data_usage_report_settings

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the data usage report settings for a network.

```python
async def set_data_usage_report_settings(
    *,
    cadence: str,
    notification_day: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `cadence` | `str` | Required | Report cadence, `"daily"` or `"hourly"`. Keyword-only. |
| `notification_day` | `str` | Required | Day value for the report notification, as accepted by the API (forwarded unchanged; the SDK does not interpret or validate its format). Keyword-only. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Thin wrapper over `DataUsageAPI.set_report_settings`. See that method's docstring — this write is not live-verified and must be issued conditionally (read via `get_data_usage_report_settings` first, skip if unchanged) rather than unconditionally or in a retry loop.

Wraps [`api.data_usage.set_report_settings`](/reference/domains/data-usage/#set_report_settings).
