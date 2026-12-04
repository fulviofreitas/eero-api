---
title: "Backup internet"
description: "EeroClient methods that read and set backup internet, and read cellular backup usage and events, with signatures, parameters, return values, and side effects."
sidebar:
  order: 3
---

These are `EeroClient` methods that wrap [`api.backup`](/reference/domains/backup/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_backup_internet`](#get_backup_internet) | Get backup internet configuration. |
| [`get_cellular_backup_events`](#get_cellular_backup_events) | Get cellular backup events. |
| [`get_cellular_backup_usage`](#get_cellular_backup_usage) | Get cellular backup data usage. |
| [`set_backup_internet`](#set_backup_internet) | Enable or disable backup internet. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_backup_internet

Get backup internet configuration.

```python
async def get_backup_internet(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.backup.get_backup_internet`](/reference/domains/backup/#get_backup_internet).

### get_cellular_backup_events

Get cellular backup events.

```python
async def get_cellular_backup_events(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.backup.get_cellular_backup_events`](/reference/domains/backup/#get_cellular_backup_events).

### get_cellular_backup_usage

Get cellular backup data usage.

```python
async def get_cellular_backup_usage(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.backup.get_cellular_backup_usage`](/reference/domains/backup/#get_cellular_backup_usage).

### set_backup_internet

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable or disable backup internet.

```python
async def set_backup_internet(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | True to enable, False to disable. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read `get_backup_internet` first, and only issue this write when the stored value differs from the desired one.

Wraps [`api.backup.set_backup_internet`](/reference/domains/backup/#set_backup_internet).
