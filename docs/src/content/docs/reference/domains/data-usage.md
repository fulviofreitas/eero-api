---
title: "data_usage — DataUsageAPI"
description: "Data Usage API for Eero: the 12 public members of DataUsageAPI (api.data_usage)."
sidebar:
  label: "data_usage"
  order: 7
---

`DataUsageAPI` is reached as `api.data_usage` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `DataUsageAPI` |
| Module | `eero.api.data_usage` |
| Access | `api.data_usage` |

## Class docstring

Data Usage API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_breakdown`](#get_breakdown) | async | Get a data usage breakdown |
| [`get_data_usage`](#get_data_usage) | async | Get network-level data usage |
| [`get_device_usage`](#get_device_usage) | async | Get data usage for a single device |
| [`get_devices_usage`](#get_devices_usage) | async | Get per-device data usage |
| [`get_eero_usage`](#get_eero_usage) | async | Get data usage for a single Eero device |
| [`get_eeros_summary`](#get_eeros_summary) | async | Get a summary of data usage across all Eero devices |
| [`get_eeros_usage`](#get_eeros_usage) | async | Get data usage for every Eero device on a network |
| [`get_profile_usage`](#get_profile_usage) | async | Get data usage for a single profile |
| [`get_report_settings`](#get_report_settings) | async | Get the data usage report settings for a network |
| [`get_unprofiled_devices`](#get_unprofiled_devices) | async | Get data usage for devices not assigned to a profile |
| [`get_unprofiled_summary`](#get_unprofiled_summary) | async | Get a summary of data usage for unprofiled devices |
| [`set_report_settings`](#set_report_settings) | async | Set the data usage report settings for a network |

## Reference

### get_breakdown

```python
async def get_breakdown(
    network_id: str,
    *,
    start: str,
    end: str,
    cadence: Optional[str] = None,
    timezone: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

Get a data usage breakdown - returns raw Eero API response.

**Parameters**

- `network_id`: ID of the network to get usage from.
- `start`: Window start, ISO 8601 timestamp.
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Optional bucket size, `"daily"` or `"hourly"`. Omitted from the request when `None`.
- `timezone`: Optional IANA timezone name.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.
- `timeout`: Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is supplied and invalid.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_data_usage_breakdown`](/reference/client/data-usage/#get_data_usage_breakdown)

### get_data_usage

```python
async def get_data_usage(
    network_id: str,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

Get network-level data usage - returns raw Eero API response.

The API requires `start`, `end`, and `cadence` as query
parameters on this endpoint; omitting any of them yields an error
response. `timezone` is optional.

**Parameters**

- `network_id`: ID of the network to get usage from.
- `start`: Window start, ISO 8601 timestamp (e.g. `"2026-07-21T00:00:00Z"`).
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Bucket size for the returned series, `"daily"` or `"hourly"`.
- `timezone`: Optional IANA timezone name applied to the bucketing.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.
- `timeout`: Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_data_usage`](/reference/client/data-usage/#get_data_usage)

### get_device_usage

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
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

Get data usage for a single device - returns raw Eero API response.

The API requires `start`, `end`, and `cadence` as query
parameters on this endpoint.

**Parameters**

- `network_id`: ID of the network to get usage from.
- `device_mac`: MAC address of the device to query.
- `start`: Window start, ISO 8601 timestamp.
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Bucket size for the returned series, `"daily"` or `"hourly"`.
- `timezone`: Optional IANA timezone name.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.
- `timeout`: Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_device_data_usage`](/reference/client/data-usage/#get_device_data_usage)

### get_devices_usage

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
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

Get per-device data usage - returns raw Eero API response.

**Parameters**

- `network_id`: ID of the network to get usage from.
- `start`: Window start, ISO 8601 timestamp.
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Optional bucket size, `"daily"` or `"hourly"`. Omitted from the request when `None`.
- `timezone`: Optional IANA timezone name.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.
- `timeout`: Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`.
- `profile_id`: Optional profile ID to scope the results to devices on a single profile. Omitted from the request when `None`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is supplied and invalid.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_devices_data_usage`](/reference/client/data-usage/#get_devices_data_usage)

### get_eero_usage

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
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

Get data usage for a single Eero device - returns raw Eero API response.

The API requires `start`, `end`, and `cadence` as query
parameters on this endpoint.

**Parameters**

- `network_id`: ID of the network to get usage from.
- `eero_id`: ID of the Eero device to query.
- `start`: Window start, ISO 8601 timestamp.
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Bucket size for the returned series, `"daily"` or `"hourly"`.
- `timezone`: Optional IANA timezone name.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.
- `timeout`: Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_eero_data_usage`](/reference/client/data-usage/#get_eero_data_usage)

### get_eeros_summary

```python
async def get_eeros_summary(
    network_id: str,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

Get a summary of data usage across all Eero devices - returns raw Eero API response.

The API requires `start`, `end`, and `cadence` as query
parameters on this endpoint.

**Parameters**

- `network_id`: ID of the network to get usage from.
- `start`: Window start, ISO 8601 timestamp.
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Bucket size for the returned series, `"daily"` or `"hourly"`.
- `timezone`: Optional IANA timezone name.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.
- `timeout`: Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_eeros_data_usage_summary`](/reference/client/data-usage/#get_eeros_data_usage_summary)

### get_eeros_usage

```python
async def get_eeros_usage(
    network_id: str,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

Get data usage for every Eero device on a network - returns raw Eero API response.

The API requires `start`, `end`, and `cadence` as query
parameters on this endpoint. This path is not in the observed spec;
it is used by a downstream integration and exposed here on that
basis.

**Parameters**

- `network_id`: ID of the network to get usage from.
- `start`: Window start, ISO 8601 timestamp.
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Bucket size for the returned series, `"daily"` or `"hourly"`.
- `timezone`: Optional IANA timezone name.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.
- `timeout`: Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_eeros_data_usage`](/reference/client/data-usage/#get_eeros_data_usage)

### get_profile_usage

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
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

Get data usage for a single profile - returns raw Eero API response.

The API requires `start`, `end`, and `cadence` as query
parameters on this endpoint.

**Parameters**

- `network_id`: ID of the network to get usage from.
- `profile_id`: ID of the profile to query.
- `start`: Window start, ISO 8601 timestamp.
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Bucket size for the returned series, `"daily"` or `"hourly"`.
- `timezone`: Optional IANA timezone name.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.
- `timeout`: Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_profile_data_usage`](/reference/client/data-usage/#get_profile_data_usage)

### get_report_settings

```python
async def get_report_settings(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get the data usage report settings for a network - returns raw Eero API response.

**Parameters**

- `network_id`: The network's bare ID, path, or absolute URL.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_data_usage_report_settings`](/reference/client/data-usage/#get_data_usage_report_settings)

### get_unprofiled_devices

```python
async def get_unprofiled_devices(
    network_id: str,
    *,
    start: str,
    end: str,
    cadence: Optional[str] = None,
    timezone: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

Get data usage for devices not assigned to a profile - returns raw Eero API response.

**Parameters**

- `network_id`: ID of the network to get usage from.
- `start`: Window start, ISO 8601 timestamp.
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Optional bucket size, `"daily"` or `"hourly"`. Omitted from the request when `None`.
- `timezone`: Optional IANA timezone name.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.
- `timeout`: Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is supplied and invalid.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_unprofiled_devices_data_usage`](/reference/client/data-usage/#get_unprofiled_devices_data_usage)

### get_unprofiled_summary

```python
async def get_unprofiled_summary(
    network_id: str,
    *,
    start: str,
    end: str,
    cadence: str,
    timezone: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
    timeout: Optional[aiohttp.client.ClientTimeout] = None,
) -> Dict[str, Any]: ...
```

Get a summary of data usage for unprofiled devices - returns raw Eero API response.

The API requires `start`, `end`, and `cadence` as query
parameters on this endpoint.

**Parameters**

- `network_id`: ID of the network to get usage from.
- `start`: Window start, ISO 8601 timestamp.
- `end`: Window end, ISO 8601 timestamp.
- `cadence`: Bucket size for the returned series, `"daily"` or `"hourly"`.
- `timezone`: Optional IANA timezone name.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.
- `timeout`: Optional per-call `aiohttp.ClientTimeout` replacing the transport default (total 30 s, 10 s socket read) for this request only. Omitted from the request when `None`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_unprofiled_data_usage_summary`](/reference/client/data-usage/#get_unprofiled_data_usage_summary)

### set_report_settings

```python
async def set_report_settings(
    network_id: str,
    *,
    cadence: str,
    notification_day: str,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the data usage report settings for a network - returns raw Eero API response.

:::caution
This write has not been verified against a live network: its
side effects beyond the documented request/response shape are
uncharacterised. Follow the read-compare-skip discipline used
for every other write in this SDK -- call `get_report_settings`
first and only issue this write when the stored configuration
differs from the desired one. Do not retry on failure; a retry
of an unverified write compounds the uncertainty rather than
resolving it.
:::

**Parameters**

- `network_id`: The network's bare ID, path, or absolute URL.
- `cadence`: Report cadence, `"daily"` or `"hourly"`.
- `notification_day`: Day value for the report notification, as accepted by the API (forwarded unchanged; the SDK does not interpret or validate its format).
- `parent`: The cached network envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroValidationException`: If `cadence` is not a valid value.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.set_data_usage_report_settings`](/reference/client/data-usage/#set_data_usage_report_settings)
