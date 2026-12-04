---
title: "schedule — ScheduleAPI"
description: "ScheduleAPI (api.schedule) methods that read and manage profile schedules, including bedtime schedules, with signatures, parameters, return values, and side effects."
sidebar:
  label: "schedule"
  order: 28
---

Access `ScheduleAPI` as `api.schedule` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/schedule/).

## Methods

| Method | Description |
|---|---|
| [`clear_profile_schedule`](#clear_profile_schedule) | Delete every scheduled pause currently set on a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`create_schedule`](#create_schedule) | Create a scheduled pause for a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`delete_schedule`](#delete_schedule) | Delete a scheduled pause via its own URL. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`enable_bedtime`](#enable_bedtime) | Create a single bedtime scheduled pause for a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`get_schedules`](#get_schedules) | Get the scheduled pauses for a profile. |
| [`set_weekday_bedtime`](#set_weekday_bedtime) | Set bedtime for weekdays only (Monday-Friday). <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`set_weekend_bedtime`](#set_weekend_bedtime) | Set bedtime for weekends only (Saturday-Sunday). <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`update_schedule`](#update_schedule) | Update a scheduled pause by read, merge, write. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |

## Reference

### clear_profile_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Delete every scheduled pause currently set on a profile.

```python
async def clear_profile_schedule(
    network: str,
    profile: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> List[Dict[str, Any]]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the profile belongs to. |
| `profile` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The profile's own cached envelope, if the caller has one. Keyword-only. |

**Returns:** `List[Dict[str, Any]]`: A list of the raw API responses from each DELETE, in the order the pauses were read.

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `parent` is not the profile's own envelope (its `url` is not a profile path)
- `EeroAPIException`: If the API returns an error for the read, or for any individual delete (raised immediately, aborting any remaining deletes).

Issues one read (`get_schedules`, i.e. a GET of the profile) followed by one DELETE per existing pause — N deletes for N pauses. Each DELETE is live-verified (see `delete_schedule`). This is never retried; a pause that fails to delete is left in place and its response (or the raised exception) is not swallowed.

Called by [`EeroClient.clear_profile_schedule`](/reference/client/schedule/#clear_profile_schedule).

### create_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Create a scheduled pause for a profile.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the profile belongs to. |
| `profile` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `name` | `str` | Required | Name of the schedule. Keyword-only. |
| `days` | `List[str]` | Required | Days the pause applies to, e.g. `["Monday", "Tuesday"]`. Any case is accepted; the capitalized form is sent. Keyword-only. |
| `start` | `str` | Required | Start time (`HH:MM`). Keyword-only. |
| `end` | `str` | Required | End time (`HH:MM`). Keyword-only. |
| `enabled` | `bool` | `True` | Whether the schedule is active. Defaults to `True`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The profile's own cached envelope, if the caller has one. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: the full PROFILE envelope (`{"meta": {...}, "data": {...}}`), not the new pause. Read the pause from `data["schedule"]`.

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `days` is empty or holds anything other than the seven day names
- `EeroAPIException`: If the API returns an error

**Note:** Live-verified 2026-12-01 on a throwaway profile: a POST with capitalized days and `enabled: false` created a disabled pause, confirmed by read-back of the profile's `schedule` array. The response is the full profile envelope. Lowercase day names are refused with 400, which is why days are normalized here.

Called by [`EeroClient.create_schedule`](/reference/client/schedule/#create_schedule).

### delete_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Delete a scheduled pause via its own URL.

```python
async def delete_schedule(schedule: Any) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `schedule` | `Any` | Required | The pause's own path or absolute URL, or its cached envelope. A bare id is rejected: this method is not given the network and profile the pause lives under. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, ...}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `schedule` is a bare id, or cannot be resolved to a scheduled pause's URL
- `EeroAPIException`: If the API returns an error

**Note:** Live-verified 2026-12-01: a DELETE on a pause's own URL returned 2xx and the profile's `schedule` array was empty on read-back.

Called by [`EeroClient.delete_schedule`](/reference/client/schedule/#delete_schedule).

### enable_bedtime

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Create a single bedtime scheduled pause for a profile.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the profile belongs to. |
| `profile` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `start_time` | `str` | Required | Time to start blocking (`HH:MM`, e.g. `"21:00"`). |
| `end_time` | `str` | Required | Time to end blocking (`HH:MM`, e.g. `"07:00"`). |
| `days` | `Optional[List[str]]` | `None` | Days to apply (any case). Defaults to all seven days. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The profile's own cached envelope, if the caller has one. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Built on `create_schedule` (one pause), rather than writing a `schedule` array onto the profile.

Called by [`EeroClient.enable_bedtime`](/reference/client/schedule/#enable_bedtime).

### get_schedules

Get the scheduled pauses for a profile.

```python
async def get_schedules(
    network: str,
    profile: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the profile belongs to. |
| `profile` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The profile's own cached envelope, if the caller has one. Its own `url` is used when present. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: `{"meta": {...}, "data": [...]}` where `data` is the profile's `schedule` list (empty when the profile has none).

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `parent` is not the profile's own envelope (its `url` is not a profile path)
- `EeroAPIException`: If the API returns an error

**Note:** Unlike the other reads in this SDK, this is derived from the profile resource: the schedules collection GET returns 404 whether or not pauses exist (live-verified 2026-12-01), so this GETs the profile itself and returns its `schedule` array. This is the one place the module reshapes a response; the `meta` is the profile response's, and each element is passed through unmodified (`url`, `name`, `enabled`, `days`, `start`, `end`; no `id`).

Called by [`EeroClient.get_schedules`](/reference/client/schedule/#get_schedules).

### set_weekday_bedtime

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Set bedtime for weekdays only (Monday-Friday).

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the profile belongs to. |
| `profile` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `start_time` | `str` | Required | Time to start blocking (`HH:MM`). |
| `end_time` | `str` | Required | Time to end blocking (`HH:MM`). |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The profile's own cached envelope, if the caller has one. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

Called by [`EeroClient.set_weekday_bedtime`](/reference/client/schedule/#set_weekday_bedtime).

### set_weekend_bedtime

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Set bedtime for weekends only (Saturday-Sunday).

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the profile belongs to. |
| `profile` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `start_time` | `str` | Required | Time to start blocking (`HH:MM`). |
| `end_time` | `str` | Required | Time to end blocking (`HH:MM`). |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The profile's own cached envelope, if the caller has one. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

Called by [`EeroClient.set_weekend_bedtime`](/reference/client/schedule/#set_weekend_bedtime).

### update_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Update a scheduled pause by read, merge, write.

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
| `schedule` | `Any` | Required | The pause's own path or absolute URL (as found in `get_schedules`), or an element/envelope carrying its `url`. A bare id is rejected: this method is not given the network and profile the pause lives under. |
| `name` | `Optional[str]` | `None` | New name, or `None` to keep the current one. Keyword-only. |
| `days` | `Optional[List[str]]` | `None` | New days (any case), or `None` to keep the current ones. Keyword-only. |
| `start` | `Optional[str]` | `None` | New start time (`HH:MM`), or `None` to keep it. Keyword-only. |
| `end` | `Optional[str]` | `None` | New end time (`HH:MM`), or `None` to keep it. Keyword-only. |
| `enabled` | `Optional[bool]` | `None` | New enabled state, or `None` to keep it. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: the full PROFILE envelope (`{"meta": {...}, "data": {...}}`), not the pause.

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If no field is supplied, `days` is invalid, `schedule` is a bare id, or it cannot be resolved to a scheduled pause's URL
- `EeroNotFoundException`: If the profile has no pause at that URL
- `EeroAPIException`: If the API returns an error, or the current pause lacks a field (name, days, start, end, enabled) that the caller did not supply; raised before any PUT is sent

The API's PUT is a full replace: `start` and `end` are required (400 otherwise) and an omitted `enabled` resets a disabled pause to enabled. So this reads the owning profile, takes the pause's current `name`, `days`, `start`, `end` and `enabled`, overlays the fields supplied, and PUTs all five. A pause is always read fresh; a cached envelope passed as `schedule` is used only to locate it.

**Warning:** Live-verified 2026-12-01: a PUT with `name`, `days`, `start` and `end` and no `enabled` renamed the pause and reset `enabled` to true; a PUT with only `name` was refused with

400. Live-verified 2026-12-03: the all-five-field PUT this method

sends read back correctly, and a disabled pause stayed disabled when `enabled` was not supplied.

The read-modify-write is not atomic: a change made by someone else between the read and the write is overwritten. Never retry a failed write in a loop.

Called by [`EeroClient.update_schedule`](/reference/client/schedule/#update_schedule).
