---
title: "power_saving — PowerSavingAPI"
description: "PowerSavingAPI (api.power_saving) methods that turn power saving on or off and manage power-saving schedules, with signatures, parameters, return values, and side effects."
sidebar:
  label: "power_saving"
  order: 24
---

Access `PowerSavingAPI` as `api.power_saving` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/power-saving/).

## Methods

| Method | Description |
|---|---|
| [`create_schedule`](#create_schedule) | Create a power-saving schedule. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`delete_schedule`](#delete_schedule) | Delete a power-saving schedule. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`get_schedules`](#get_schedules) | Get power-saving schedules for a network. |
| [`set_power_saving`](#set_power_saving) | Set power-saving settings for a network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`update_schedule`](#update_schedule) | Update a power-saving schedule. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |

## Reference

### create_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Create a power-saving schedule.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `name` | `str` | Required | The schedule's name. Keyword-only. |
| `days` | `List[str]` | Required | A non-empty list of full English day names in any case; sent capitalized (`"Monday"`). Keyword-only. |
| `start_time` | `str` | Required | The schedule's start time. Keyword-only. |
| `end_time` | `str` | Required | The schedule's end time. Keyword-only. |
| `enabled` | `bool` | `True` | Whether the schedule is enabled. Defaults to True. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `days` is not a non-empty list of full day names; raised before any request is sent
- `EeroAPIException`: If the API returns an error

Issues a JSON POST to the network's `power_saving/schedules` sub-resource with `name`, `days`, `start_time`, `end_time`, and `enabled`.

Live-verified 2026-12-03 by read-back, with no node reboot. The API refuses `"mon"` and `"monday"` and accepts `"Monday"`, so `days` is normalized to capitalized full names before sending. Never retry a failed write in a loop.

Called by [`EeroClient.create_power_saving_schedule`](/reference/client/power-saving/#create_power_saving_schedule).

### delete_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Delete a power-saving schedule.

```python
async def delete_schedule(
    network_id: str,
    schedule_id: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `schedule_id` | `str` | Required | The schedule's bare ID. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a DELETE to the network's `power_saving/schedules/{schedule_id}` sub-resource.

Live-verified 2026-12-03 by read-back, with no node reboot. Never retry a failed write in a loop.

Called by [`EeroClient.delete_power_saving_schedule`](/reference/client/power-saving/#delete_power_saving_schedule).

### get_schedules

Get power-saving schedules for a network.

```python
async def get_schedules(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs the network's `power_saving/schedules` sub-resource. This is a verified read.

Called by [`EeroClient.get_power_saving_schedules`](/reference/client/power-saving/#get_power_saving_schedules).

### set_power_saving

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set power-saving settings for a network.

```python
async def set_power_saving(
    network_id: str,
    *,
    enable: Optional[bool] = None,
    power_saving_schedule_enabled: Optional[bool] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enable` | `Optional[bool]` | `None` | Whether to enable power saving. Omitted from the request when `None`. Keyword-only. |
| `power_saving_schedule_enabled` | `Optional[bool]` | `None` | Whether the power-saving schedule is enabled. Omitted from the request when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `power_saving` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If neither field is supplied
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `power_saving` sub-resource with exactly the fields supplied among `enable` and `power_saving_schedule_enabled`.

**Note:** `enable` is live-verified 2026-12-30 by read-back on one network: true and false both matched. No restart was seen in that test, which watched for about ten minutes with power saving on and five minutes after the restore. That isn't a guarantee for other networks.

**Warning:** The "unverified write" tag covers `power_saving_schedule_enabled`, which hasn't been confirmed against a live network. A call that supplies it logs a warning before the request; a call with only `enable` doesn't. For either field, follow the read-compare-skip discipline: read `get_schedules` (or the network envelope's `power_saving` fields) first, and only issue this write when the stored settings differ from the desired ones. Never retry a failed write in a loop.

Called by [`EeroClient.set_power_saving`](/reference/client/power-saving/#set_power_saving).

### update_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Update a power-saving schedule.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `schedule_id` | `str` | Required | The schedule's bare ID. |
| `name` | `Optional[str]` | `None` | The schedule's name. Omitted from the request when `None`. Keyword-only. |
| `days` | `Optional[List[str]]` | `None` | Full English day names in any case, sent capitalized. Omitted from the request when `None`. Keyword-only. |
| `start_time` | `Optional[str]` | `None` | The schedule's start time. Omitted from the request when `None`. Keyword-only. |
| `end_time` | `Optional[str]` | `None` | The schedule's end time. Omitted from the request when `None`. Keyword-only. |
| `enabled` | `Optional[bool]` | `None` | Whether the schedule is enabled. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If no field is supplied or `days` is not a non-empty list of full day names; raised before any request is sent
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `power_saving/schedules/{schedule_id}` sub-resource with exactly the fields supplied among `name`, `days`, `start_time`, `end_time`, and `enabled`.

Live-verified 2026-12-03 by read-back: a partial update changed the supplied fields and kept the rest, including `enabled`. `days` is normalized to capitalized full names (`"mon"` is refused by the API). Follow the read-compare-skip discipline: read `get_schedules` first, and only write when the stored schedule differs. Never retry a failed write in a loop.

Called by [`EeroClient.update_power_saving_schedule`](/reference/client/power-saving/#update_power_saving_schedule).
