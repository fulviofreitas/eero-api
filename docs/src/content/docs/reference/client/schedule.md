---
title: "Schedules"
description: "EeroClient methods for Schedules (api.schedule): signatures, parameters, return values and side effects."
sidebar:
  order: 28
---

These are `EeroClient` methods. Methods annotated `-> Dict[str, Any]` return the raw JSON envelope from the Eero Cloud API, unmodified; the others return what their signature states. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.schedule`](/reference/domains/schedule/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`clear_profile_schedule`](#clear_profile_schedule) | Delete every scheduled pause currently set on a profile | explicit or preferred |
| [`create_schedule`](#create_schedule) | Create a scheduled pause for a profile | explicit or preferred |
| [`delete_schedule`](#delete_schedule) | Delete a scheduled pause via its own URL | — |
| [`enable_bedtime`](#enable_bedtime) | Enable bedtime | explicit or preferred |
| [`get_schedules`](#get_schedules) | Get the scheduled pauses for a profile | explicit or preferred |
| [`set_weekday_bedtime`](#set_weekday_bedtime) | Create a weekday (Monday-Friday) bedtime for a profile | explicit or preferred |
| [`set_weekend_bedtime`](#set_weekend_bedtime) | Create a weekend (Saturday-Sunday) bedtime for a profile | explicit or preferred |
| [`update_schedule`](#update_schedule) | Update a scheduled pause | — |

## Reference

### clear_profile_schedule

```python
async def clear_profile_schedule(
    profile_id: str,
    network_id: Optional[str] = None,
) -> List[Dict[str, Any]]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Delete every scheduled pause currently set on a profile.

**Returns:** A list of the raw API responses from each individual DELETE.

**Wraps:** [`api.schedule.clear_profile_schedule`](/reference/domains/schedule/#clear_profile_schedule)

### create_schedule

```python
async def create_schedule(
    profile_id: str,
    *,
    name: str,
    days: List[str],
    start: str,
    end: str,
    enabled: bool = True,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Create a scheduled pause for a profile - returns raw Eero API response.

Day names may be given in any case; the capitalised form the API
requires is sent. The response is the full PROFILE envelope, not the
new pause. Live-verified 2026-12-01 (capitalised days; lowercase is
refused with 400). Do not retry a failed write in a loop.

**Wraps:** [`api.schedule.create_schedule`](/reference/domains/schedule/#create_schedule)

### delete_schedule

```python
async def delete_schedule(schedule: Any) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- Invalidates the related cached sections after the call.
:::

Delete a scheduled pause via its own URL - returns raw Eero API response.

Live-verified 2026-12-01. Only a pause's own URL is accepted; the
envelope returned by `create_schedule` / `update_schedule` is the
PROFILE and is refused. Invalidates the owning profile's cache.

**Parameters**

- `schedule`: The pause's own path/absolute URL, or an element carrying it.

**Raises**

- `EeroValidationException`: If `schedule` is not a pause's own path/URL (raised before any request).

**Wraps:** [`api.schedule.delete_schedule`](/reference/domains/schedule/#delete_schedule)

### enable_bedtime

```python
async def enable_bedtime(
    profile_id: str,
    start_time: str,
    end_time: str,
    days: Optional[List[str]] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Enable bedtime - returns raw Eero API response.

**Wraps:** [`api.schedule.enable_bedtime`](/reference/domains/schedule/#enable_bedtime)

### get_schedules

```python
async def get_schedules(
    profile_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get the scheduled pauses for a profile.

Derived from the profile resource: the schedules collection GET
returns 404 (live-verified 2026-12-01), so this returns
`{"meta": ..., "data": <the profile's "schedule" list>}`. Each
element has `url`, `name`, `enabled`, `days`, `start` and
`end` and no `id`.

**Wraps:** [`api.schedule.get_schedules`](/reference/domains/schedule/#get_schedules)

### set_weekday_bedtime

```python
async def set_weekday_bedtime(
    profile_id: str,
    start_time: str,
    end_time: str,
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Create a weekday (Monday-Friday) bedtime for a profile - returns raw Eero API response.

This CREATES a new schedule on every call; it does not update an
existing one. The day set is `eero.api.schedule.WEEKDAYS`
(capitalised names, as the API requires; the create call is
live-verified 2026-12-01). To change an existing bedtime use
`update_schedule`, which merges over the current values; note
that it is still an uncharacterised write (a non-atomic
read-merge-write that logs a warning). Never retry a failed write in
a loop.

**Parameters**

- `profile_id`: ID of the profile
- `start_time`: Time to start blocking (`HH:MM`)
- `end_time`: Time to end blocking (`HH:MM`)
- `network_id`: ID of the network (uses preferred if None)
- `parent`: The PROFILE's own envelope, if the caller has one. When omitted, no envelope is passed and the profile URL is built from the id. Read only.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.schedule.set_weekday_bedtime`](/reference/domains/schedule/#set_weekday_bedtime)

### set_weekend_bedtime

```python
async def set_weekend_bedtime(
    profile_id: str,
    start_time: str,
    end_time: str,
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Create a weekend (Saturday-Sunday) bedtime for a profile - returns raw Eero API response.

This CREATES a new schedule on every call; it does not update an
existing one. The day set is `eero.api.schedule.WEEKEND`
(capitalised names, as the API requires; the create call is
live-verified 2026-12-01). To change an existing bedtime use
`update_schedule`, which merges over the current values; note
that it is still an uncharacterised write (a non-atomic
read-merge-write that logs a warning). Never retry a failed write in
a loop.

**Parameters**

- `profile_id`: ID of the profile
- `start_time`: Time to start blocking (`HH:MM`)
- `end_time`: Time to end blocking (`HH:MM`)
- `network_id`: ID of the network (uses preferred if None)
- `parent`: The PROFILE's own envelope, if the caller has one. When omitted, no envelope is passed and the profile URL is built from the id. Read only.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.schedule.set_weekend_bedtime`](/reference/domains/schedule/#set_weekend_bedtime)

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

:::note[Network and cache]
- Invalidates the related cached sections after the call.
:::

Update a scheduled pause - returns raw Eero API response.

The API's PUT is a full replace (`start`/`end` required; an
omitted `enabled` resets the pause to enabled), so this reads the
profile, merges the supplied fields over the pause's current
`name`, `days`, `start`, `end` and `enabled`, and PUTs all
five. The response is the full PROFILE envelope. Live-verified
2026-12-03 by read-back, including `enabled` being preserved when
not supplied.

:::caution
The read-modify-write is not atomic: a concurrent edit made
between the read and the write is overwritten. Do not retry on
failure.
:::

**Parameters**

- `schedule`: The pause's own path/absolute URL (the `url` of an element from `get_schedules`), or an element carrying it. The pause is always re-read; cached values are not merged.
- `name`: New name, or `None` to keep the current one.
- `days`: New days (any case), or `None` to keep the current ones.
- `start`: New start time, or `None` to keep it.
- `end`: New end time, or `None` to keep it.
- `enabled`: New enabled state, or `None` to keep it.

**Raises**

- `EeroValidationException`: If `schedule` is not a pause's own path/URL (raised before any request).
- `EeroNotFoundException`: If the profile has no pause at that URL.

**Wraps:** [`api.schedule.update_schedule`](/reference/domains/schedule/#update_schedule)
