---
title: "backup — BackupAPI"
description: "BackupAPI (api.backup) methods that read and set backup internet, and read cellular backup usage and events, with signatures, parameters, return values, and side effects."
sidebar:
  label: "backup"
  order: 3
---

Access `BackupAPI` as `api.backup` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/backup/).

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
async def get_backup_internet(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | Unused; accepted for signature consistency with the rest of this family. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.get_backup_internet`](/reference/client/backup/#get_backup_internet).

### get_cellular_backup_events

Get cellular backup events.

```python
async def get_cellular_backup_events(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | Unused; accepted for signature consistency with the rest of this family. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.get_cellular_backup_events`](/reference/client/backup/#get_cellular_backup_events).

### get_cellular_backup_usage

Get cellular backup data usage.

```python
async def get_cellular_backup_usage(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | Unused; accepted for signature consistency with the rest of this family. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.get_cellular_backup_usage`](/reference/client/backup/#get_cellular_backup_usage).

### set_backup_internet

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable or disable backup internet.

```python
async def set_backup_internet(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | True to enable, False to disable. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | Unused; accepted for signature consistency with the rest of this family. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT (`{"backup_internet_enabled": bool}`) to the literal backup internet path.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read `get_backup_internet` first, and only issue this write when the stored value differs from the desired one.

Called by [`EeroClient.set_backup_internet`](/reference/client/backup/#set_backup_internet).
