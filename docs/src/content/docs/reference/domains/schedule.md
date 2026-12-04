---
title: "schedule — ScheduleAPI"
description: "Schedule API for Eero: the 8 public members of ScheduleAPI (api.schedule)."
sidebar:
  label: "schedule"
  order: 28
---

`ScheduleAPI` is reached as `api.schedule` on an [`EeroAPI`](/reference/eero-api/) instance. Methods annotated `-> Dict[str, Any]` return the raw JSON envelope from the Eero Cloud API, unmodified; the others return what their signature states. The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `ScheduleAPI` |
| Module | `eero.api.schedule` |
| Access | `api.schedule` |

## Class docstring

Schedule API for Eero.

Manages internet access schedules (scheduled pauses) for profiles,
including bedtime restrictions and custom time blocks.

Every method returns the raw JSON response from the Eero Cloud API,
`{"meta": {...}, "data": {...}}`, except `get_schedules`, whose `data`
is derived: the `schedule` array of the profile response (the elements
themselves are unmodified).

## Members

| Member | Kind | Summary |
|---|---|---|
| [`clear_profile_schedule`](#clear_profile_schedule) | async | Delete every scheduled pause currently set on a profile |
| [`create_schedule`](#create_schedule) | async | Create a scheduled pause for a profile |
| [`delete_schedule`](#delete_schedule) | async | Delete a scheduled pause via its own URL |
| [`enable_bedtime`](#enable_bedtime) | async | Create a single bedtime scheduled pause for a profile |
| [`get_schedules`](#get_schedules) | async | Get the scheduled pauses for a profile |
| [`set_weekday_bedtime`](#set_weekday_bedtime) | async | Set bedtime for weekdays only (Monday-Friday) |
| [`set_weekend_bedtime`](#set_weekend_bedtime) | async | Set bedtime for weekends only (Saturday-Sunday) |
| [`update_schedule`](#update_schedule) | async | Update a scheduled pause by read, merge, write |

## Reference

### clear_profile_schedule

```python
async def clear_profile_schedule(
    network: str,
    profile: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> List[Dict[str, Any]]: ...
```

Delete every scheduled pause currently set on a profile.

Issues one read (`get_schedules`, i.e. a GET of the profile)
followed by one DELETE per existing pause -- N deletes for N pauses.
Each DELETE is live-verified (see `delete_schedule`). This is never retried;
a pause that fails to delete is left in place and its response
(or the raised exception) is not swallowed.

**Parameters**

- `network`: ID of the network the profile belongs to.
- `profile`: The profile's bare ID, path, or absolute URL.
- `parent`: The profile's own cached envelope, if the caller has one.

**Returns:** A list of the raw API responses from each DELETE, in the order the pauses were read.

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `parent` is not the profile's own envelope (its `url` is not a profile path)
- `EeroAPIException`: If the API returns an error for the read, or for any individual delete (raised immediately, aborting any remaining deletes).

**Client wrapper:** [`EeroClient.clear_profile_schedule`](/reference/client/schedule/#clear_profile_schedule)

### create_schedule

```python
async def create_schedule(
    network: str,
    profile: str,
    *,
    name: str,
    days: List[str],
    start: str,
    end: str,
    enabled: bool = True,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Create a scheduled pause for a profile - returns raw Eero API response.

**Parameters**

- `network`: ID of the network the profile belongs to.
- `profile`: The profile's bare ID, path, or absolute URL.
- `name`: Name of the schedule.
- `days`: Days the pause applies to, e.g. `["Monday", "Tuesday"]`. Any case is accepted; the capitalised form is sent.
- `start`: Start time (`HH:MM`).
- `end`: End time (`HH:MM`).
- `enabled`: Whether the schedule is active. Defaults to `True`.
- `parent`: The profile's own cached envelope, if the caller has one.

**Returns:** Raw API response: the full PROFILE envelope ({"meta": {...}, "data": {...}}), not the new pause. Read the pause from `data["schedule"]`.

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `days` is empty or holds anything other than the seven day names
- `EeroAPIException`: If the API returns an error

:::note
Live-verified 2026-12-01 on a throwaway profile: a POST with
capitalised days and `enabled: false` created a disabled pause,
confirmed by read-back of the profile's `schedule` array. The
response is the full profile envelope. Lowercase day names are
refused with 400, which is why days are normalised here.
:::

**Client wrapper:** [`EeroClient.create_schedule`](/reference/client/schedule/#create_schedule)

### delete_schedule

```python
async def delete_schedule(schedule: Any) -> Dict[str, Any]: ...
```

Delete a scheduled pause via its own URL - returns raw Eero API response.

**Parameters**

- `schedule`: The pause's own path or absolute URL, or its cached envelope. A bare id is rejected: this method is not given the network and profile the pause lives under.

**Returns:** Raw API response: `{"meta": {...}, ...}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `schedule` is a bare id, or cannot be resolved to a scheduled pause's URL
- `EeroAPIException`: If the API returns an error

:::note
Live-verified 2026-12-01: a DELETE on a pause's own URL returned
2xx and the profile's `schedule` array was empty on read-back.
:::

**Client wrapper:** [`EeroClient.delete_schedule`](/reference/client/schedule/#delete_schedule)

### enable_bedtime

```python
async def enable_bedtime(
    network: str,
    profile: str,
    start_time: str,
    end_time: str,
    days: Optional[List[str]] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Create a single bedtime scheduled pause for a profile.

Built on `create_schedule` (one pause), rather than writing a
`schedule` array onto the profile.

**Parameters**

- `network`: ID of the network the profile belongs to.
- `profile`: The profile's bare ID, path, or absolute URL.
- `start_time`: Time to start blocking (`HH:MM`, e.g. `"21:00"`).
- `end_time`: Time to end blocking (`HH:MM`, e.g. `"07:00"`).
- `days`: Days to apply (any case). Defaults to all seven days.
- `parent`: The profile's own cached envelope, if the caller has one.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.enable_bedtime`](/reference/client/schedule/#enable_bedtime)

### get_schedules

```python
async def get_schedules(
    network: str,
    profile: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get the scheduled pauses for a profile.

:::note
Unlike the other reads in this SDK, this is derived from the
profile resource: the schedules collection GET returns 404
whether or not pauses exist (live-verified 2026-12-01), so this
GETs the profile itself and returns its `schedule` array. This
is the one place the module reshapes a response; the `meta` is
the profile response's, and each element is passed through
unmodified (`url`, `name`, `enabled`, `days`, `start`,
`end`; no `id`).
:::

**Parameters**

- `network`: ID of the network the profile belongs to.
- `profile`: The profile's bare ID, path, or absolute URL.
- `parent`: The profile's own cached envelope, if the caller has one. Its own `url` is used when present. Never mutated.

**Returns:** `{"meta": {...}, "data": [...]}` where `data` is the profile's `schedule` list (empty when the profile has none).

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `parent` is not the profile's own envelope (its `url` is not a profile path)
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_schedules`](/reference/client/schedule/#get_schedules)

### set_weekday_bedtime

```python
async def set_weekday_bedtime(
    network: str,
    profile: str,
    start_time: str,
    end_time: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Set bedtime for weekdays only (Monday-Friday).

**Parameters**

- `network`: ID of the network the profile belongs to.
- `profile`: The profile's bare ID, path, or absolute URL.
- `start_time`: Time to start blocking (`HH:MM`).
- `end_time`: Time to end blocking (`HH:MM`).
- `parent`: The profile's own cached envelope, if the caller has one.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Client wrapper:** [`EeroClient.set_weekday_bedtime`](/reference/client/schedule/#set_weekday_bedtime)

### set_weekend_bedtime

```python
async def set_weekend_bedtime(
    network: str,
    profile: str,
    start_time: str,
    end_time: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Set bedtime for weekends only (Saturday-Sunday).

**Parameters**

- `network`: ID of the network the profile belongs to.
- `profile`: The profile's bare ID, path, or absolute URL.
- `start_time`: Time to start blocking (`HH:MM`).
- `end_time`: Time to end blocking (`HH:MM`).
- `parent`: The profile's own cached envelope, if the caller has one.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Client wrapper:** [`EeroClient.set_weekend_bedtime`](/reference/client/schedule/#set_weekend_bedtime)

### update_schedule

```python
async def update_schedule(
    schedule: Any,
    *,
    name: Optional[str] = None,
    days: Optional[List[str]] = None,
    start: Optional[str] = None,
    end: Optional[str] = None,
    enabled: Optional[bool] = None,
) -> Dict[str, Any]: ...
```

Update a scheduled pause by read, merge, write.

The API's PUT is a full replace: `start` and `end` are required
(400 otherwise) and an omitted `enabled` resets a disabled pause to
enabled. So this reads the owning profile, takes the pause's current
`name`, `days`, `start`, `end` and `enabled`, overlays the
fields supplied, and PUTs all five. A pause is always read fresh; a
cached envelope passed as `schedule` is used only to locate it.

**Parameters**

- `schedule`: The pause's own path or absolute URL (as found in `get_schedules`), or an element/envelope carrying its `url`. A bare id is rejected: this method is not given the network and profile the pause lives under.
- `name`: New name, or `None` to keep the current one.
- `days`: New days (any case), or `None` to keep the current ones.
- `start`: New start time (`HH:MM`), or `None` to keep it.
- `end`: New end time (`HH:MM`), or `None` to keep it.
- `enabled`: New enabled state, or `None` to keep it.

**Returns:** Raw API response: the full PROFILE envelope (`{"meta": {...}, "data": {...}}`), not the pause.

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If no field is supplied, `days` is invalid, `schedule` is a bare id, or it cannot be resolved to a scheduled pause's URL
- `EeroNotFoundException`: If the profile has no pause at that URL
- `EeroAPIException`: If the API returns an error, or the current pause lacks a field (name, days, start, end, enabled) that the caller did not supply; raised before any PUT is sent

:::caution
Live-verified 2026-12-01: a PUT with `name`, `days`, `start`
and `end` and no `enabled` renamed the pause and reset
`enabled` to true; a PUT with only `name` was refused with

400. Live-verified 2026-12-03: the all-five-field PUT this method
sends read back correctly, and a disabled pause stayed disabled
when `enabled` was not supplied.

The read-modify-write is not atomic: a change made by someone
else between the read and the write is overwritten. Never retry
a failed write in a loop.
:::

**Client wrapper:** [`EeroClient.update_schedule`](/reference/client/schedule/#update_schedule)
