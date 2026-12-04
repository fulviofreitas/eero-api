---
title: "power_saving — PowerSavingAPI"
description: "Power-saving settings and schedules API for Eero: the 5 public members of PowerSavingAPI (api.power_saving)."
sidebar:
  label: "power_saving"
  order: 24
---

`PowerSavingAPI` is reached as `api.power_saving` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `PowerSavingAPI` |
| Module | `eero.api.power_saving` |
| Access | `api.power_saving` |

## Class docstring

Power-saving settings and schedules API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud
API. Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`create_schedule`](#create_schedule) | async | Create a power-saving schedule |
| [`delete_schedule`](#delete_schedule) | async | Delete a power-saving schedule |
| [`get_schedules`](#get_schedules) | async | Get power-saving schedules for a network |
| [`set_power_saving`](#set_power_saving) | async | Set power-saving settings for a network |
| [`update_schedule`](#update_schedule) | async | Update a power-saving schedule |

## Reference

### create_schedule

```python
async def create_schedule(
    network_id: str,
    *,
    name: str,
    days: List[str],
    start_time: str,
    end_time: str,
    enabled: bool = True,
) -> Dict[str, Any]: ...
```

Create a power-saving schedule - returns raw Eero API response.

Issues a JSON POST to the network's `power_saving/schedules`
sub-resource with `name`, `days`, `start_time`, `end_time`,
and `enabled`.

Live-verified 2026-12-03 by read-back, with no node reboot. The API
refuses `"mon"` and `"monday"` and accepts `"Monday"`, so
`days` is normalised to capitalised full names before sending.
Never retry a failed write in a loop.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `name`: The schedule's name.
- `days`: A non-empty list of full English day names in any case; sent capitalised (`"Monday"`).
- `start_time`: The schedule's start time.
- `end_time`: The schedule's end time.
- `enabled`: Whether the schedule is enabled. Defaults to True.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `days` is not a non-empty list of full day names; raised before any request is sent
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.create_power_saving_schedule`](/reference/client/power-saving/#create_power_saving_schedule)

### delete_schedule

```python
async def delete_schedule(network_id: str, schedule_id: str) -> Dict[str, Any]: ...
```

Delete a power-saving schedule - returns raw Eero API response.

Issues a DELETE to the network's
`power_saving/schedules/{schedule_id}` sub-resource.

Live-verified 2026-12-03 by read-back, with no node reboot. Never
retry a failed write in a loop.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `schedule_id`: The schedule's bare ID.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.delete_power_saving_schedule`](/reference/client/power-saving/#delete_power_saving_schedule)

### get_schedules

```python
async def get_schedules(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get power-saving schedules for a network - returns raw Eero API response.

GETs the network's `power_saving/schedules` sub-resource. This is
a verified read.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_power_saving_schedules`](/reference/client/power-saving/#get_power_saving_schedules)

### set_power_saving

```python
async def set_power_saving(
    network_id: str,
    *,
    enable: Optional[bool] = None,
    power_saving_schedule_enabled: Optional[bool] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set power-saving settings for a network - returns raw Eero API response.

Issues a JSON PUT to the network's `power_saving` sub-resource
with exactly the fields supplied among `enable` and
`power_saving_schedule_enabled`.

:::caution
This write has not been confirmed against a live network.
Follow the read-compare-skip discipline: read `get_schedules`
(or the network envelope's `power_saving` fields) first, and
only issue this write when the stored settings differ from the
desired ones. Never retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `enable`: Whether to enable power saving. Omitted from the request when `None`.
- `power_saving_schedule_enabled`: Whether the power-saving schedule is enabled. Omitted from the request when `None`.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `power_saving` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If neither field is supplied
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_power_saving`](/reference/client/power-saving/#set_power_saving)

### update_schedule

```python
async def update_schedule(
    network_id: str,
    schedule_id: str,
    *,
    name: Optional[str] = None,
    days: Optional[List[str]] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    enabled: Optional[bool] = None,
) -> Dict[str, Any]: ...
```

Update a power-saving schedule - returns raw Eero API response.

Issues a JSON PUT to the network's
`power_saving/schedules/{schedule_id}` sub-resource with exactly
the fields supplied among `name`, `days`, `start_time`,
`end_time`, and `enabled`.

Live-verified 2026-12-03 by read-back: a partial update changed the
supplied fields and kept the rest, including `enabled`. `days`
is normalised to capitalised full names (`"mon"` is refused by the
API). Follow the read-compare-skip discipline: read `get_schedules`
first, and only write when the stored schedule differs. Never retry a
failed write in a loop.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `schedule_id`: The schedule's bare ID.
- `name`: The schedule's name. Omitted from the request when `None`.
- `days`: Full English day names in any case, sent capitalised. Omitted from the request when `None`.
- `start_time`: The schedule's start time. Omitted from the request when `None`.
- `end_time`: The schedule's end time. Omitted from the request when `None`.
- `enabled`: Whether the schedule is enabled. Omitted from the request when `None`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If no field is supplied or `days` is not a non-empty list of full day names; raised before any request is sent
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.update_power_saving_schedule`](/reference/client/power-saving/#update_power_saving_schedule)
