---
title: "Backup access points"
description: "EeroClient methods that list, add, update, reorder, and delete backup access points, and discover SSIDs, with signatures, parameters, return values, and side effects."
sidebar:
  order: 4
---

These are `EeroClient` methods that wrap [`api.backup_access_points`](/reference/domains/backup-access-points/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`add_backup_access_point`](#add_backup_access_point) | Add a backup access point. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`backup_connectivity_check`](#backup_connectivity_check) | Run a backup connectivity check. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`delete_backup_access_point`](#delete_backup_access_point) | Delete a backup access point. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`discover_backup_ssids`](#discover_backup_ssids) | Get discovered backup SSIDs. |
| [`list_backup_access_points`](#list_backup_access_points) | List Wi-Fi backup access points (verified read). |
| [`rearrange_backup_access_points`](#rearrange_backup_access_points) | Reorder backup access points. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`start_backup_ssid_discovery`](#start_backup_ssid_discovery) | Start backup SSID discovery. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`update_backup_access_point`](#update_backup_access_point) | Update a backup access point. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### add_backup_access_point

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Add a backup access point.

```python
async def add_backup_access_point(
    network_id: Optional[str] = None,
    *,
    ssid: str,
    password: str,
    uuid: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `ssid` | `str` | Required | The backup network's SSID, e.g. `"example-ssid"`. Keyword-only. |
| `password` | `str` | Required | The backup network's password. Never logged. Keyword-only. |
| `uuid` | `Optional[str]` | `None` | An optional client-supplied identifier for the backup network. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.backup_access_points.add`](/reference/domains/backup-access-points/#add).

### backup_connectivity_check

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Run a backup connectivity check.

```python
async def backup_connectivity_check(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.backup_access_points.connectivity_check`](/reference/domains/backup-access-points/#connectivity_check).

### delete_backup_access_point

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Delete a backup access point.

```python
async def delete_backup_access_point(
    backup_network_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `backup_network_id` | `str` | Required | The backup access point's bare ID. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.backup_access_points.delete_backup_access_point`](/reference/domains/backup-access-points/#delete_backup_access_point).

### discover_backup_ssids

Get discovered backup SSIDs.

```python
async def discover_backup_ssids(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.backup_access_points.discover_ssids`](/reference/domains/backup-access-points/#discover_ssids).

### list_backup_access_points

List Wi-Fi backup access points (verified read).

```python
async def list_backup_access_points(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.backup_access_points.list`](/reference/domains/backup-access-points/#list).

### rearrange_backup_access_points

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Reorder backup access points.

```python
async def rearrange_backup_access_points(
    order: List[str],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `order` | `List[str]` | Required | The backup access point IDs in the desired order. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.backup_access_points.rearrange`](/reference/domains/backup-access-points/#rearrange).

### start_backup_ssid_discovery

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Start backup SSID discovery.

```python
async def start_backup_ssid_discovery(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.backup_access_points.start_ssid_discovery`](/reference/domains/backup-access-points/#start_ssid_discovery).

### update_backup_access_point

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Update a backup access point.

```python
async def update_backup_access_point(
    backup_network_id: str,
    network_id: Optional[str] = None,
    *,
    ssid: Optional[str] = None,
    password: Optional[str] = None,
    enabled: Optional[bool] = None,
    uuid: Optional[str] = None,
    connectivity: Optional[Mapping[str, Any]] = None,
    created: Optional[str] = None,
    last_updated_at: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `backup_network_id` | `str` | Required | The backup access point's bare ID. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `ssid` | `Optional[str]` | `None` | The backup network's SSID. Omitted from the request when `None`. Keyword-only. |
| `password` | `Optional[str]` | `None` | The backup network's password. Never logged. Omitted from the request when `None`. Keyword-only. |
| `enabled` | `Optional[bool]` | `None` | Whether the backup network is enabled. Omitted from the request when `None`. Keyword-only. |
| `uuid` | `Optional[str]` | `None` | The backup network's identifier. Omitted from the request when `None`. Keyword-only. |
| `connectivity` | `Optional[Mapping[str, Any]]` | `None` | The backup network's connectivity status, forwarded to the API unchanged. Omitted from the request when `None`. Keyword-only. |
| `created` | `Optional[str]` | `None` | The backup network's creation timestamp. Omitted from the request when `None`. Keyword-only. |
| `last_updated_at` | `Optional[str]` | `None` | The backup network's last-updated timestamp. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.backup_access_points.update`](/reference/domains/backup-access-points/#update).
