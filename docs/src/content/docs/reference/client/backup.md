---
title: "Backup internet"
description: "EeroClient methods for Backup internet (api.backup): signatures, parameters, return values and side effects."
sidebar:
  order: 3
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.backup`](/reference/domains/backup/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_backup_internet`](#get_backup_internet) | Get backup internet configuration | explicit or preferred |
| [`get_cellular_backup_events`](#get_cellular_backup_events) | Get cellular backup events | explicit or preferred |
| [`get_cellular_backup_usage`](#get_cellular_backup_usage) | Get cellular backup data usage | explicit or preferred |
| [`set_backup_internet`](#set_backup_internet) | Enable or disable backup internet | explicit or preferred |

## Reference

### get_backup_internet

```python
async def get_backup_internet(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get backup internet configuration - returns raw Eero API response.

**Wraps:** [`api.backup.get_backup_internet`](/reference/domains/backup/#get_backup_internet)

### get_cellular_backup_events

```python
async def get_cellular_backup_events(
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get cellular backup events - returns raw Eero API response.

**Wraps:** [`api.backup.get_cellular_backup_events`](/reference/domains/backup/#get_cellular_backup_events)

### get_cellular_backup_usage

```python
async def get_cellular_backup_usage(
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get cellular backup data usage - returns raw Eero API response.

**Wraps:** [`api.backup.get_cellular_backup_usage`](/reference/domains/backup/#get_cellular_backup_usage)

### set_backup_internet

```python
async def set_backup_internet(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.backup.set_backup_internet` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Enable or disable backup internet - returns raw Eero API response.

:::caution
This write has not been confirmed against a live network. Follow
the read-compare-skip discipline: read `get_backup_internet`
first, and only issue this write when the stored value differs
from the desired one.
:::

**Wraps:** [`api.backup.set_backup_internet`](/reference/domains/backup/#set_backup_internet)
