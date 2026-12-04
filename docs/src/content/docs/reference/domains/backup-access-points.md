---
title: "backup_access_points — BackupAccessPointsAPI"
description: "BackupAccessPointsAPI (api.backup_access_points) methods that list, add, update, reorder, and delete backup access points, and discover SSIDs, with signatures, parameters, return values, and side effects."
sidebar:
  label: "backup_access_points"
  order: 4
---

Access `BackupAccessPointsAPI` as `api.backup_access_points` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/backup-access-points/).

## Methods

| Method | Description |
|---|---|
| [`add`](#add) | Add a backup access point. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`connectivity_check`](#connectivity_check) | Start a backup-network connectivity check. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`delete_backup_access_point`](#delete_backup_access_point) | Delete a backup access point. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`discover_ssids`](#discover_ssids) | Get the status of a backup-network SSID discovery scan. |
| [`list`](#list) | List backup access points for a network. |
| [`rearrange`](#rearrange) | Reorder backup access points. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`start_ssid_discovery`](#start_ssid_discovery) | Start a backup-network SSID discovery scan. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`update`](#update) | Update a backup access point. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### add

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Add a backup access point.

```python
async def add(
    network_id: str,
    *,
    ssid: str,
    password: str,
    uuid: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `ssid` | `str` | Required | The backup network's SSID, e.g. `"example-ssid"`. Keyword-only. |
| `password` | `str` | Required | The backup network's password. Never logged. Keyword-only. |
| `uuid` | `Optional[str]` | `None` | An optional client-supplied identifier for the backup network. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a JSON POST to the network's `backup_access_points` sub-resource with `ssid`, `password`, and, when supplied, `uuid`. The password value is never logged; the field name `password` is redacted by the secure logger by convention.

Called by [`EeroClient.add_backup_access_point`](/reference/client/backup-access-points/#add_backup_access_point).

### connectivity_check

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Start a backup-network connectivity check.

```python
async def connectivity_check(network_id: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a POST with the two-character body `""` — the API declares no request fields for this parameterless operation — to the network's `backup_access_points/connectivity_check` sub-resource.

Called by [`EeroClient.backup_connectivity_check`](/reference/client/backup-access-points/#backup_connectivity_check).

### delete_backup_access_point

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Delete a backup access point.

```python
async def delete_backup_access_point(
    network_id: str,
    backup_network_id: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `backup_network_id` | `str` | Required | The backup access point's bare ID. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a DELETE to the network's `backup_access_points/{backup_network_id}` sub-resource.

Called by [`EeroClient.delete_backup_access_point`](/reference/client/backup-access-points/#delete_backup_access_point).

### discover_ssids

Get the status of a backup-network SSID discovery scan.

```python
async def discover_ssids(network_id: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs the network's `backup_access_points/ssid_discovery` sub-resource. This is a verified read.

Called by [`EeroClient.discover_backup_ssids`](/reference/client/backup-access-points/#discover_backup_ssids).

### list

List backup access points for a network.

```python
async def list(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `backup_access_points` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs the network's `backup_access_points` sub-resource. This is a verified read.

Called by [`EeroClient.list_backup_access_points`](/reference/client/backup-access-points/#list_backup_access_points).

### rearrange

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Reorder backup access points.

```python
async def rearrange(
    network_id: str,
    order: List[str],
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `order` | `List[str]` | Required | The backup access point IDs in the desired order. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a JSON POST to the network's `backup_access_points/rearrange` sub-resource with `{"rearranged_ids": order}`.

Called by [`EeroClient.rearrange_backup_access_points`](/reference/client/backup-access-points/#rearrange_backup_access_points).

### start_ssid_discovery

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Start a backup-network SSID discovery scan.

```python
async def start_ssid_discovery(network_id: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a POST with the two-character body `""` — the API declares no request fields for this parameterless operation — to the network's `backup_access_points/ssid_discovery` sub-resource.

Called by [`EeroClient.start_backup_ssid_discovery`](/reference/client/backup-access-points/#start_backup_ssid_discovery).

### update

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Update a backup access point.

```python
async def update(
    network_id: str,
    backup_network_id: str,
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
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `backup_network_id` | `str` | Required | The backup access point's bare ID. |
| `ssid` | `Optional[str]` | `None` | The backup network's SSID. Omitted from the request when `None`. Keyword-only. |
| `password` | `Optional[str]` | `None` | The backup network's password. Never logged. Omitted from the request when `None`. Keyword-only. |
| `enabled` | `Optional[bool]` | `None` | Whether the backup network is enabled. Omitted from the request when `None`. Keyword-only. |
| `uuid` | `Optional[str]` | `None` | The backup network's identifier. Omitted from the request when `None`. Keyword-only. |
| `connectivity` | `Optional[Mapping[str, Any]]` | `None` | The backup network's connectivity status, forwarded to the API unchanged. Omitted from the request when `None`. Keyword-only. |
| `created` | `Optional[str]` | `None` | The backup network's creation timestamp. Omitted from the request when `None`. Keyword-only. |
| `last_updated_at` | `Optional[str]` | `None` | The backup network's last-updated timestamp. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `backup_access_points/{backup_network_id}` sub-resource with exactly the fields supplied. The password value is never logged.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read `list` first, and only issue this write when the stored entry differs from the desired one. Never retry a failed write in a loop.

Called by [`EeroClient.update_backup_access_point`](/reference/client/backup-access-points/#update_backup_access_point).
