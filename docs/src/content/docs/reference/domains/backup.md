---
title: "backup — BackupAPI"
description: "Backup Internet API for Eero: the 4 public members of BackupAPI (api.backup)."
sidebar:
  label: "backup"
  order: 3
---

`BackupAPI` is reached as `api.backup` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `BackupAPI` |
| Module | `eero.api.backup` |
| Access | `api.backup` |

## Class docstring

Backup Internet API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_backup_internet`](#get_backup_internet) | async | Get backup internet configuration |
| [`get_cellular_backup_events`](#get_cellular_backup_events) | async | Get cellular backup events |
| [`get_cellular_backup_usage`](#get_cellular_backup_usage) | async | Get cellular backup data usage |
| [`set_backup_internet`](#set_backup_internet) | async | Enable or disable backup internet |

## Reference

### get_backup_internet

```python
async def get_backup_internet(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get backup internet configuration - returns raw Eero API response.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: Unused; accepted for signature consistency with the rest of this family. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_backup_internet`](/reference/client/backup/#get_backup_internet)

### get_cellular_backup_events

```python
async def get_cellular_backup_events(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get cellular backup events - returns raw Eero API response.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: Unused; accepted for signature consistency with the rest of this family. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_cellular_backup_events`](/reference/client/backup/#get_cellular_backup_events)

### get_cellular_backup_usage

```python
async def get_cellular_backup_usage(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get cellular backup data usage - returns raw Eero API response.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: Unused; accepted for signature consistency with the rest of this family. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_cellular_backup_usage`](/reference/client/backup/#get_cellular_backup_usage)

### set_backup_internet

```python
async def set_backup_internet(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Enable or disable backup internet - returns raw Eero API response.

Issues a JSON PUT (`{"backup_internet_enabled": bool}`) to the
literal backup internet path.

:::caution
This write has not been confirmed against a live network. Follow
the read-compare-skip discipline: read `get_backup_internet`
first, and only issue this write when the stored value differs
from the desired one.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `enabled`: True to enable, False to disable.
- `parent`: Unused; accepted for signature consistency with the rest of this family. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_backup_internet`](/reference/client/backup/#set_backup_internet)
