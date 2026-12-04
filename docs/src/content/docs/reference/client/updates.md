---
title: "Updates"
description: "EeroClient methods that read firmware update status, apply updates, and set the preferred update hour, with signatures, parameters, return values, and side effects."
sidebar:
  order: 35
---

These are `EeroClient` methods that wrap [`api.updates`](/reference/domains/updates/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`apply_update`](#apply_update) | Apply a pending update. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_updates`](#get_updates) | Get update info. |
| [`set_preferred_update_hour`](#set_preferred_update_hour) | Set the hour of day the network applies firmware updates. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### apply_update

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Apply a pending update.

```python
async def apply_update(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::danger[Restarts the mesh]
Every eero on the network restarts and connected clients disconnect. Make the write conditional on the current state and never retry it in a loop; see [Network settings](/guides/network-settings/).
:::

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Warning:** This is a reboot-class write: applying an update reboots every node on the network, and its request/response shape has not been confirmed against a live network. Follow the read-compare-skip discipline: read `get_updates` first, and only issue this write when an update is actually pending. Never retry on failure.

Wraps [`api.updates.apply_update`](/reference/domains/updates/#apply_update).

### get_updates

Get update info.

```python
async def get_updates(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.updates.get_updates`](/reference/domains/updates/#get_updates).

### set_preferred_update_hour

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the hour of day the network applies firmware updates.

```python
async def set_preferred_update_hour(
    hour: int,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `hour` | `int` | Required | Hour of day in the network's timezone, `0` (midnight to 1am) through `23` (11pm to midnight). |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If hour is not an int from 0 to 23

Returns the raw API response. The current value is readable from the network envelope's `updates.preferred_update_hour`, so the cached network entry is dropped after a successful write.

**Warning:** This write has not been confirmed against a live network. Read the current value first and skip the write if it is unchanged, and never retry a failed write in a loop.

Wraps [`api.updates.set_preferred_update_hour`](/reference/domains/updates/#set_preferred_update_hour).
