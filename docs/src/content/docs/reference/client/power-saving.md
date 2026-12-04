---
title: "Power saving"
description: "EeroClient methods for Power saving (api.power_saving): signatures, parameters, return values and side effects."
sidebar:
  order: 24
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.power_saving`](/reference/domains/power-saving/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`create_power_saving_schedule`](#create_power_saving_schedule) | Create a power-saving schedule | explicit or preferred |
| [`delete_power_saving_schedule`](#delete_power_saving_schedule) | Delete a power-saving schedule | explicit or preferred |
| [`get_power_saving_schedules`](#get_power_saving_schedules) | Get power-saving schedules (verified read) | explicit or preferred |
| [`set_power_saving`](#set_power_saving) | Set power saving (unverified; may reboot the mesh) | explicit or preferred |
| [`update_power_saving_schedule`](#update_power_saving_schedule) | Update a power-saving schedule | explicit or preferred |

## Reference

### create_power_saving_schedule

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

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Create a power-saving schedule - returns raw Eero API response.

Live-verified 2026-12-03 (read-back, no node reboot). `days` must be
full day names; any case is accepted and sent capitalised (the API
refuses `"mon"` and `"monday"`). Anything else raises
`EeroValidationException` before any request.

**Wraps:** [`api.power_saving.create_schedule`](/reference/domains/power-saving/#create_schedule)

### delete_power_saving_schedule

```python
async def delete_power_saving_schedule(
    schedule_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Delete a power-saving schedule - returns raw Eero API response.

Live-verified 2026-12-03 (read-back, no node reboot).

**Wraps:** [`api.power_saving.delete_schedule`](/reference/domains/power-saving/#delete_schedule)

### get_power_saving_schedules

```python
async def get_power_saving_schedules(
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get power-saving schedules - returns raw Eero API response (verified read).

**Wraps:** [`api.power_saving.get_schedules`](/reference/domains/power-saving/#get_schedules)

### set_power_saving

```python
async def set_power_saving(
    network_id: Optional[str] = None,
    *,
    enable: Optional[bool] = None,
    power_saving_schedule_enabled: Optional[bool] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.power_saving.set_power_saving` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set power saving - raw response (unverified; may reboot the mesh).

**Wraps:** [`api.power_saving.set_power_saving`](/reference/domains/power-saving/#set_power_saving)

### update_power_saving_schedule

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

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Update a power-saving schedule - returns raw Eero API response.

Live-verified 2026-12-03: a partial update changes only the supplied
fields. `days` (when supplied) is normalised like
`create_power_saving_schedule`.

**Wraps:** [`api.power_saving.update_schedule`](/reference/domains/power-saving/#update_schedule)
