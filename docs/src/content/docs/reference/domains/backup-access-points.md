---
title: "backup_access_points — BackupAccessPointsAPI"
description: "Backup access points (backup Wi-Fi networks) API for Eero: the 8 public members of BackupAccessPointsAPI (api.backup_access_points)."
sidebar:
  label: "backup_access_points"
  order: 4
---

`BackupAccessPointsAPI` is reached as `api.backup_access_points` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `BackupAccessPointsAPI` |
| Module | `eero.api.backup_access_points` |
| Access | `api.backup_access_points` |

## Class docstring

Backup access points (backup Wi-Fi networks) API for Eero.

Backup access points are alternate Wi-Fi networks an eero falls back to
when its primary uplink is unavailable. All methods return raw,
unmodified JSON responses from the Eero Cloud API. Response format:
{"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`add`](#add) | async | Add a backup access point |
| [`connectivity_check`](#connectivity_check) | async | Start a backup-network connectivity check |
| [`delete_backup_access_point`](#delete_backup_access_point) | async | Delete a backup access point |
| [`discover_ssids`](#discover_ssids) | async | Get the status of a backup-network SSID discovery scan |
| [`list`](#list) | async | List backup access points for a network |
| [`rearrange`](#rearrange) | async | Reorder backup access points |
| [`start_ssid_discovery`](#start_ssid_discovery) | async | Start a backup-network SSID discovery scan |
| [`update`](#update) | async | Update a backup access point |

## Reference

### add

```python
async def add(
    network_id: str,
    *,
    ssid: str,
    password: str,
    uuid: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Add a backup access point - returns raw Eero API response.

Issues a JSON POST to the network's `backup_access_points`
sub-resource with `ssid`, `password`, and, when supplied,
`uuid`. The password value is never logged; the field name
`password` is redacted by the secure logger by convention.

:::caution
This write has not been confirmed against a live network. Never
retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `ssid`: The backup network's SSID, e.g. `"example-ssid"`.
- `password`: The backup network's password. Never logged.
- `uuid`: An optional client-supplied identifier for the backup network. Omitted from the request when `None`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.add_backup_access_point`](/reference/client/backup-access-points/#add_backup_access_point)

### connectivity_check

```python
async def connectivity_check(network_id: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Start a backup-network connectivity check - returns raw Eero API response.

Issues a POST with the two-character body `""` -- the API
declares no request fields for this parameterless operation -- to
the network's `backup_access_points/connectivity_check`
sub-resource.

:::caution
This write has not been confirmed against a live network. Never
retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.backup_connectivity_check`](/reference/client/backup-access-points/#backup_connectivity_check)

### delete_backup_access_point

```python
async def delete_backup_access_point(
    network_id: str,
    backup_network_id: str,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Delete a backup access point - returns raw Eero API response.

Issues a DELETE to the network's
`backup_access_points/{backup_network_id}` sub-resource.

:::caution
This write has not been confirmed against a live network. Never
retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `backup_network_id`: The backup access point's bare ID.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.delete_backup_access_point`](/reference/client/backup-access-points/#delete_backup_access_point)

### discover_ssids

```python
async def discover_ssids(network_id: str) -> Dict[str, Any]: ...
```

Get the status of a backup-network SSID discovery scan - returns raw Eero API response.

GETs the network's `backup_access_points/ssid_discovery`
sub-resource. This is a verified read.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.discover_backup_ssids`](/reference/client/backup-access-points/#discover_backup_ssids)

### list

```python
async def list(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

List backup access points for a network - returns raw Eero API response.

GETs the network's `backup_access_points` sub-resource. This is a
verified read.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `backup_access_points` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.list_backup_access_points`](/reference/client/backup-access-points/#list_backup_access_points)

### rearrange

```python
async def rearrange(network_id: str, order: List[str]) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Reorder backup access points - returns raw Eero API response.

Issues a JSON POST to the network's
`backup_access_points/rearrange` sub-resource with
`{"rearranged_ids": order}`.

:::caution
This write has not been confirmed against a live network. Never
retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `order`: The backup access point IDs in the desired order.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.rearrange_backup_access_points`](/reference/client/backup-access-points/#rearrange_backup_access_points)

### start_ssid_discovery

```python
async def start_ssid_discovery(network_id: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Start a backup-network SSID discovery scan - returns raw Eero API response.

Issues a POST with the two-character body `""` -- the API
declares no request fields for this parameterless operation -- to
the network's `backup_access_points/ssid_discovery` sub-resource.

:::caution
This write has not been confirmed against a live network. Never
retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.start_backup_ssid_discovery`](/reference/client/backup-access-points/#start_backup_ssid_discovery)

### update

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

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Update a backup access point - returns raw Eero API response.

Issues a JSON PUT to the network's
`backup_access_points/{backup_network_id}` sub-resource with
exactly the fields supplied. The password value is never logged.

:::caution
This write has not been confirmed against a live network. Follow
the read-compare-skip discipline: read `list` first, and only
issue this write when the stored entry differs from the desired
one. Never retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `backup_network_id`: The backup access point's bare ID.
- `ssid`: The backup network's SSID. Omitted from the request when `None`.
- `password`: The backup network's password. Never logged. Omitted from the request when `None`.
- `enabled`: Whether the backup network is enabled. Omitted from the request when `None`.
- `uuid`: The backup network's identifier. Omitted from the request when `None`.
- `connectivity`: The backup network's connectivity status, forwarded to the API unchanged. Omitted from the request when `None`.
- `created`: The backup network's creation timestamp. Omitted from the request when `None`.
- `last_updated_at`: The backup network's last-updated timestamp. Omitted from the request when `None`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.update_backup_access_point`](/reference/client/backup-access-points/#update_backup_access_point)
