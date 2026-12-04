---
title: "Updates"
description: "EeroClient methods for Updates (api.updates): signatures, parameters, return values and side effects."
sidebar:
  order: 35
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.updates`](/reference/domains/updates/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`apply_update`](#apply_update) | Apply a pending update | explicit or preferred |
| [`get_updates`](#get_updates) | Get update info | explicit or preferred |
| [`set_preferred_update_hour`](#set_preferred_update_hour) | Set the hour of day the network applies firmware updates | explicit or preferred |

## Reference

### apply_update

```python
async def apply_update(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Applying an update reboots every node on the network. Read `get_updates` first and only call this when an update is actually pending. Never retry on failure.
:::

:::note[Logs a WARNING]
The wrapped `api.updates.apply_update` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Apply a pending update - returns raw Eero API response.

:::caution
This is a reboot-class write: applying an update reboots every
node on the network, and its request/response shape has not
been confirmed against a live network. Follow the
read-compare-skip discipline: read `get_updates` first, and only
issue this write when an update is actually pending. Never
retry on failure.
:::

**Wraps:** [`api.updates.apply_update`](/reference/domains/updates/#apply_update)

### get_updates

```python
async def get_updates(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get update info - returns raw Eero API response.

**Wraps:** [`api.updates.get_updates`](/reference/domains/updates/#get_updates)

### set_preferred_update_hour

```python
async def set_preferred_update_hour(
    hour: int,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.updates.set_preferred_update_hour` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set the hour of day the network applies firmware updates.

Returns the raw API response. The current value is readable from the
network envelope's `updates.preferred_update_hour`, so the cached
network entry is dropped after a successful write.

:::caution
This write has not been confirmed against a live network. Read
the current value first and skip the write if it is unchanged,
and never retry a failed write in a loop.
:::

**Parameters**

- `hour`: Hour of day in the network's timezone, `0` (midnight to 1am) through `23` (11pm to midnight).
- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If hour is not an int from 0 to 23

**Wraps:** [`api.updates.set_preferred_update_hour`](/reference/domains/updates/#set_preferred_update_hour)
