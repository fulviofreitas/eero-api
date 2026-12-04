---
title: "Schedules"
description: "EeroClient methods that read and manage profile schedules, including bedtime schedules, with signatures, parameters, return values, and side effects."
sidebar:
  order: 28
---

These are `EeroClient` methods that wrap [`api.schedule`](/reference/domains/schedule/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`clear_profile_schedule`](#clear_profile_schedule) | Delete every scheduled pause currently set on a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`create_schedule`](#create_schedule) | Create a scheduled pause for a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`delete_schedule`](#delete_schedule) | Delete a scheduled pause via its own URL. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`enable_bedtime`](#enable_bedtime) | Enable bedtime. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`get_schedules`](#get_schedules) | Get the scheduled pauses for a profile. |
| [`set_weekday_bedtime`](#set_weekday_bedtime) | Create a weekday (Monday-Friday) bedtime for a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`set_weekend_bedtime`](#set_weekend_bedtime) | Create a weekend (Saturday-Sunday) bedtime for a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`update_schedule`](#update_schedule) | Update a scheduled pause. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |

## Reference

### clear_profile_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Delete every scheduled pause currently set on a profile.

```python
async def clear_profile_schedule(
    profile_id: str,
    network_id: Optional[str] = None,
) -> List[Dict[str, Any]]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | ID of the profile. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `List[Dict[str, Any]]`: A list of the raw API responses from each individual DELETE.

Wraps [`api.schedule.clear_profile_schedule`](/reference/domains/schedule/#clear_profile_schedule).

### create_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Create a scheduled pause for a profile.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | ID of the profile. |
| `name` | `str` | Required | Name of the schedule. Keyword-only. |
| `days` | `List[str]` | Required | Days the pause applies to, e.g. `["Monday", "Tuesday"]`. Any case is accepted; the capitalized form is sent. Keyword-only. |
| `start` | `str` | Required | Start time (`HH:MM`). Keyword-only. |
| `end` | `str` | Required | End time (`HH:MM`). Keyword-only. |
| `enabled` | `bool` | `True` | Whether the schedule is active. Defaults to `True`. Keyword-only. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Day names may be given in any case; the capitalized form the API requires is sent. The response is the full PROFILE envelope, not the new pause. Live-verified 2026-12-01 (capitalized days; lowercase is refused with 400). Do not retry a failed write in a loop.

Wraps [`api.schedule.create_schedule`](/reference/domains/schedule/#create_schedule).

### delete_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Delete a scheduled pause via its own URL.

```python
async def delete_schedule(schedule: Any) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `schedule` | `Any` | Required | The pause's own path/absolute URL, or an element carrying it. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Raises**

- `EeroValidationException`: If `schedule` is not a pause's own path/URL (raised before any request).

Live-verified 2026-12-01. Only a pause's own URL is accepted; the envelope returned by `create_schedule` / `update_schedule` is the PROFILE and is refused. Invalidates the owning profile's cache.

Wraps [`api.schedule.delete_schedule`](/reference/domains/schedule/#delete_schedule).

### enable_bedtime

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Enable bedtime.

```python
async def enable_bedtime(
    profile_id: str,
    start_time: str,
    end_time: str,
    days: Optional[List[str]] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | ID of the profile. |
| `start_time` | `str` | Required | Time to start blocking (`HH:MM`, e.g. `"21:00"`). |
| `end_time` | `str` | Required | Time to end blocking (`HH:MM`, e.g. `"07:00"`). |
| `days` | `Optional[List[str]]` | `None` | Days to apply (any case). Defaults to all seven days. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.schedule.enable_bedtime`](/reference/domains/schedule/#enable_bedtime).

### get_schedules

Get the scheduled pauses for a profile.

```python
async def get_schedules(
    profile_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | ID of the profile. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`

Derived from the profile resource: the schedules collection GET returns 404 (live-verified 2026-12-01), so this returns `{"meta": ..., "data": <the profile's "schedule" list>}`. Each element has `url`, `name`, `enabled`, `days`, `start` and `end` and no `id`.

Wraps [`api.schedule.get_schedules`](/reference/domains/schedule/#get_schedules).

### set_weekday_bedtime

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Create a weekday (Monday-Friday) bedtime for a profile.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | ID of the profile. |
| `start_time` | `str` | Required | Time to start blocking (`HH:MM`). |
| `end_time` | `str` | Required | Time to end blocking (`HH:MM`). |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The PROFILE's own envelope, if the caller has one. When omitted, no envelope is passed and the profile URL is built from the id. Read only. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

This CREATES a new schedule on every call; it does not update an existing one. The day set is `eero.api.schedule.WEEKDAYS` (capitalized names, as the API requires; the create call is live-verified 2026-12-01). To change an existing bedtime use `update_schedule`, which merges over the current values; note that it is still an uncharacterized write (a non-atomic read-merge-write that logs a warning). Never retry a failed write in a loop.

Wraps [`api.schedule.set_weekday_bedtime`](/reference/domains/schedule/#set_weekday_bedtime).

### set_weekend_bedtime

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Create a weekend (Saturday-Sunday) bedtime for a profile.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | ID of the profile. |
| `start_time` | `str` | Required | Time to start blocking (`HH:MM`). |
| `end_time` | `str` | Required | Time to end blocking (`HH:MM`). |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The PROFILE's own envelope, if the caller has one. When omitted, no envelope is passed and the profile URL is built from the id. Read only. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

This CREATES a new schedule on every call; it does not update an existing one. The day set is `eero.api.schedule.WEEKEND` (capitalized names, as the API requires; the create call is live-verified 2026-12-01). To change an existing bedtime use `update_schedule`, which merges over the current values; note that it is still an uncharacterized write (a non-atomic read-merge-write that logs a warning). Never retry a failed write in a loop.

Wraps [`api.schedule.set_weekend_bedtime`](/reference/domains/schedule/#set_weekend_bedtime).

### update_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Update a scheduled pause.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `schedule` | `Any` | Required | The pause's own path/absolute URL (the `url` of an element from `get_schedules`), or an element carrying it. The pause is always re-read; cached values are not merged. |
| `name` | `Optional[str]` | `None` | New name, or `None` to keep the current one. Keyword-only. |
| `days` | `Optional[List[str]]` | `None` | New days (any case), or `None` to keep the current ones. Keyword-only. |
| `start` | `Optional[str]` | `None` | New start time, or `None` to keep it. Keyword-only. |
| `end` | `Optional[str]` | `None` | New end time, or `None` to keep it. Keyword-only. |
| `enabled` | `Optional[bool]` | `None` | New enabled state, or `None` to keep it. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Raises**

- `EeroValidationException`: If `schedule` is not a pause's own path/URL (raised before any request).
- `EeroNotFoundException`: If the profile has no pause at that URL.

The API's PUT is a full replace (`start`/`end` required; an omitted `enabled` resets the pause to enabled), so this reads the profile, merges the supplied fields over the pause's current `name`, `days`, `start`, `end` and `enabled`, and PUTs all five. The response is the full PROFILE envelope. Live-verified 2026-12-03 by read-back, including `enabled` being preserved when not supplied.

**Warning:** The read-modify-write is not atomic: a concurrent edit made between the read and the write is overwritten. Do not retry on failure.

Wraps [`api.schedule.update_schedule`](/reference/domains/schedule/#update_schedule).
