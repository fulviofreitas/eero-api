---
title: "data_usage — DataUsageAPI"
description: "DataUsageAPI (api.data_usage) methods that read data usage for the network, devices, eeros, and profiles, and set usage report settings, with signatures, parameters, return values, and side effects."
sidebar:
  label: "data_usage"
  order: 7
---

Access `DataUsageAPI` as `api.data_usage` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/data-usage/).

## Methods

| Method | Description |
|---|---|
| [`get_breakdown`](#get_breakdown) | Get a data usage breakdown. |
| [`get_data_usage`](#get_data_usage) | Get network-level data usage. |
| [`get_device_usage`](#get_device_usage) | Get data usage for a single device. |
| [`get_devices_usage`](#get_devices_usage) | Get per-device data usage. |
| [`get_eero_usage`](#get_eero_usage) | Get data usage for a single Eero device. |
| [`get_eeros_summary`](#get_eeros_summary) | Get a summary of data usage across all Eero devices. |
| [`get_eeros_usage`](#get_eeros_usage) | Get data usage for every Eero device on a network. |
| [`get_profile_usage`](#get_profile_usage) | Get data usage for a single profile. |
| [`get_report_settings`](#get_report_settings) | Get the data usage report settings for a network. |
| [`get_unprofiled_devices`](#get_unprofiled_devices) | Get data usage for devices not assigned to a profile. |
| [`get_unprofiled_summary`](#get_unprofiled_summary) | Get a summary of data usage for unprofiled devices. |
| [`set_report_settings`](#set_report_settings) | Set the data usage report settings for a network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_breakdown

Get a data usage breakdown.

```python
async def get_breakdown(
    network_id: str,
    *,
    start: str,
    end: str,
    cadence: Optional[str] = None,
    timezone: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network to get usage from. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `Optional[str]` | `None` | Optional bucket size, `"daily"` or `"hourly"`. Omitted from the request when `None`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is supplied and invalid.
- `EeroAPIException`: If the API returns an error.

Called by [`EeroClient.get_data_usage_breakdown`](/reference/client/data-usage/#get_data_usage_breakdown).

### get_data_usage

Get network-level data usage.

```python
async def get_data_usage(
    network_id: str,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network to get usage from. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp (e.g. `"2026-07-21T00:00:00Z"`). Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size for the returned series, `"daily"` or `"hourly"`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name applied to the bucketing. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

The API requires `start`, `end`, and `cadence` as query parameters on this endpoint; omitting any of them yields an error response. `timezone` is optional.

Called by [`EeroClient.get_data_usage`](/reference/client/data-usage/#get_data_usage).

### get_device_usage

Get data usage for a single device.

```python
async def get_device_usage(
    network_id: str,
    device_mac: str,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network to get usage from. |
| `device_mac` | `str` | Required | MAC address of the device to query. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size for the returned series, `"daily"` or `"hourly"`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

The API requires `start`, `end`, and `cadence` as query parameters on this endpoint.

Called by [`EeroClient.get_device_data_usage`](/reference/client/data-usage/#get_device_data_usage).

### get_devices_usage

Get per-device data usage.

```python
async def get_devices_usage(
    network_id: str,
    *,
    start: str,
    end: str,
    cadence: Optional[str] = None,
    timezone: Optional[str] = None,
    profile_id: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network to get usage from. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `Optional[str]` | `None` | Optional bucket size, `"daily"` or `"hourly"`. Omitted from the request when `None`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `profile_id` | `Optional[str]` | `None` | Optional profile ID to scope the results to devices on a single profile. Omitted from the request when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is supplied and invalid.
- `EeroAPIException`: If the API returns an error.

Called by [`EeroClient.get_devices_data_usage`](/reference/client/data-usage/#get_devices_data_usage).

### get_eero_usage

Get data usage for a single Eero device.

```python
async def get_eero_usage(
    network_id: str,
    eero_id: str,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network to get usage from. |
| `eero_id` | `str` | Required | ID of the Eero device to query. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size for the returned series, `"daily"` or `"hourly"`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

The API requires `start`, `end`, and `cadence` as query parameters on this endpoint.

Called by [`EeroClient.get_eero_data_usage`](/reference/client/data-usage/#get_eero_data_usage).

### get_eeros_summary

Get a summary of data usage across all Eero devices.

```python
async def get_eeros_summary(
    network_id: str,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network to get usage from. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size for the returned series, `"daily"` or `"hourly"`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

The API requires `start`, `end`, and `cadence` as query parameters on this endpoint.

Called by [`EeroClient.get_eeros_data_usage_summary`](/reference/client/data-usage/#get_eeros_data_usage_summary).

### get_eeros_usage

Get data usage for every Eero device on a network.

```python
async def get_eeros_usage(
    network_id: str,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network to get usage from. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size for the returned series, `"daily"` or `"hourly"`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

The API requires `start`, `end`, and `cadence` as query parameters on this endpoint. No response publishes this path as a link. The SDK exposes it because a downstream integration uses it.

Called by [`EeroClient.get_eeros_data_usage`](/reference/client/data-usage/#get_eeros_data_usage).

### get_profile_usage

Get data usage for a single profile.

```python
async def get_profile_usage(
    network_id: str,
    profile_id: str,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network to get usage from. |
| `profile_id` | `str` | Required | ID of the profile to query. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size for the returned series, `"daily"` or `"hourly"`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

The API requires `start`, `end`, and `cadence` as query parameters on this endpoint.

Called by [`EeroClient.get_profile_data_usage`](/reference/client/data-usage/#get_profile_data_usage).

### get_report_settings

Get the data usage report settings for a network.

```python
async def get_report_settings(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | The network's bare ID, path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

Called by [`EeroClient.get_data_usage_report_settings`](/reference/client/data-usage/#get_data_usage_report_settings).

### get_unprofiled_devices

Get data usage for devices not assigned to a profile.

```python
async def get_unprofiled_devices(
    network_id: str,
    *,
    start: str,
    end: str,
    cadence: Optional[str] = None,
    timezone: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network to get usage from. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `Optional[str]` | `None` | Optional bucket size, `"daily"` or `"hourly"`. Omitted from the request when `None`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is supplied and invalid.
- `EeroAPIException`: If the API returns an error.

Called by [`EeroClient.get_unprofiled_devices_data_usage`](/reference/client/data-usage/#get_unprofiled_devices_data_usage).

### get_unprofiled_summary

Get a summary of data usage for unprofiled devices.

```python
async def get_unprofiled_summary(
    network_id: str,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network to get usage from. |
| `start` | `str` | Required | Window start, ISO 8601 timestamp. Keyword-only. |
| `end` | `str` | Required | Window end, ISO 8601 timestamp. Keyword-only. |
| `cadence` | `str` | Required | Bucket size for the returned series, `"daily"` or `"hourly"`. Keyword-only. |
| `timezone` | `Optional[str]` | `None` | Optional IANA timezone name. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |
| `timeout` | `Optional[ClientTimeout]` | `None` | Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

The API requires `start`, `end`, and `cadence` as query parameters on this endpoint.

Called by [`EeroClient.get_unprofiled_data_usage_summary`](/reference/client/data-usage/#get_unprofiled_data_usage_summary).

### set_report_settings

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the data usage report settings for a network.

```python
async def set_report_settings(
    network_id: str,
    *,
    cadence: str,
    notification_day: str,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | The network's bare ID, path, or absolute URL. |
| `cadence` | `str` | Required | Report cadence, `"daily"` or `"hourly"`. Keyword-only. |
| `notification_day` | `str` | Required | Day value for the report notification, as accepted by the API (forwarded unchanged; the SDK does not interpret or validate its format). Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

**Warning:** This write has not been verified against a live network: its side effects beyond the documented request/response shape are uncharacterized. Follow the read-compare-skip discipline used for every other write in this SDK — call `get_report_settings` first and only issue this write when the stored configuration differs from the desired one. Do not retry on failure; a retry of an unverified write compounds the uncertainty rather than resolving it.

Called by [`EeroClient.set_data_usage_report_settings`](/reference/client/data-usage/#set_data_usage_report_settings).
