---
title: "Power saving"
description: "EeroClient methods that turn power saving on or off and manage power-saving schedules, with signatures, parameters, return values, and side effects."
sidebar:
  order: 24
---

These are `EeroClient` methods that wrap [`api.power_saving`](/reference/domains/power-saving/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`create_power_saving_schedule`](#create_power_saving_schedule) | Create a power-saving schedule. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`delete_power_saving_schedule`](#delete_power_saving_schedule) | Delete a power-saving schedule. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`get_power_saving_schedules`](#get_power_saving_schedules) | Get power-saving schedules (verified read). |
| [`set_power_saving`](#set_power_saving) | Set power saving. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`update_power_saving_schedule`](#update_power_saving_schedule) | Update a power-saving schedule. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |

## Reference

### create_power_saving_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Create a power-saving schedule.

```python
async def create_power_saving_schedule(
    network_id: Optional[str] = None,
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
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `name` | `str` | Required | The schedule's name. Keyword-only. |
| `days` | `List[str]` | Required | A non-empty list of full English day names in any case; sent capitalized (`"Monday"`). Keyword-only. |
| `start_time` | `str` | Required | The schedule's start time. Keyword-only. |
| `end_time` | `str` | Required | The schedule's end time. Keyword-only. |
| `enabled` | `bool` | `True` | Whether the schedule is enabled. Defaults to True. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Live-verified 2026-12-03 (read-back, no node reboot). `days` must be full day names; any case is accepted and sent capitalized (the API refuses `"mon"` and `"monday"`). Anything else raises `EeroValidationException` before any request.

Wraps [`api.power_saving.create_schedule`](/reference/domains/power-saving/#create_schedule).

### delete_power_saving_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Delete a power-saving schedule.

```python
async def delete_power_saving_schedule(
    schedule_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `schedule_id` | `str` | Required | The schedule's bare ID. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Live-verified 2026-12-03 (read-back, no node reboot).

Wraps [`api.power_saving.delete_schedule`](/reference/domains/power-saving/#delete_schedule).

### get_power_saving_schedules

Get power-saving schedules (verified read).

```python
async def get_power_saving_schedules(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.power_saving.get_schedules`](/reference/domains/power-saving/#get_schedules).

### set_power_saving

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set power saving.

```python
async def set_power_saving(
    network_id: Optional[str] = None,
    *,
    enable: Optional[bool] = None,
    power_saving_schedule_enabled: Optional[bool] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `enable` | `Optional[bool]` | `None` | Whether to enable power saving. Omitted from the request when `None`. Keyword-only. |
| `power_saving_schedule_enabled` | `Optional[bool]` | `None` | Whether the power-saving schedule is enabled. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Note:** `enable` is live-verified 2026-12-30 by read-back on one network: true and false both matched. No restart was seen in that test, which watched for about ten minutes with power saving on and five minutes after the restore. That isn't a guarantee for other networks.

**Warning:** The "unverified write" tag covers `power_saving_schedule_enabled`, which hasn't been confirmed against a live network. A call that supplies it logs a warning before the request; a call with only `enable` doesn't. For either field, follow the read-compare-skip discipline: read `get_power_saving_schedules` (or the network envelope's `power_saving` fields) first, and only issue this write when the stored settings differ from the desired ones. Never retry a failed write in a loop.

Wraps [`api.power_saving.set_power_saving`](/reference/domains/power-saving/#set_power_saving).

### update_power_saving_schedule

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Update a power-saving schedule.

```python
async def update_power_saving_schedule(
    schedule_id: str,
    network_id: Optional[str] = None,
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
| `schedule_id` | `str` | Required | The schedule's bare ID. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `name` | `Optional[str]` | `None` | The schedule's name. Omitted from the request when `None`. Keyword-only. |
| `days` | `Optional[List[str]]` | `None` | Full English day names in any case, sent capitalized. Omitted from the request when `None`. Keyword-only. |
| `start_time` | `Optional[str]` | `None` | The schedule's start time. Omitted from the request when `None`. Keyword-only. |
| `end_time` | `Optional[str]` | `None` | The schedule's end time. Omitted from the request when `None`. Keyword-only. |
| `enabled` | `Optional[bool]` | `None` | Whether the schedule is enabled. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Live-verified 2026-12-03: a partial update changes only the supplied fields. `days` (when supplied) is normalized like `create_power_saving_schedule`.

Wraps [`api.power_saving.update_schedule`](/reference/domains/power-saving/#update_schedule).
