---
title: "Backup access points"
description: "EeroClient methods for Backup access points (api.backup_access_points): signatures, parameters, return values and side effects."
sidebar:
  order: 4
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.backup_access_points`](/reference/domains/backup-access-points/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`add_backup_access_point`](#add_backup_access_point) | Add a backup access point (unverified write) | explicit or preferred |
| [`backup_connectivity_check`](#backup_connectivity_check) | Run a backup connectivity check (unverified write) | explicit or preferred |
| [`delete_backup_access_point`](#delete_backup_access_point) | Delete a backup access point (unverified write) | explicit or preferred |
| [`discover_backup_ssids`](#discover_backup_ssids) | Get discovered backup SSIDs | explicit or preferred |
| [`list_backup_access_points`](#list_backup_access_points) | List Wi-Fi backup access points (verified read) | explicit or preferred |
| [`rearrange_backup_access_points`](#rearrange_backup_access_points) | Reorder backup access points (unverified write) | explicit or preferred |
| [`start_backup_ssid_discovery`](#start_backup_ssid_discovery) | Start backup SSID discovery (unverified write) | explicit or preferred |
| [`update_backup_access_point`](#update_backup_access_point) | Update a backup access point (unverified write) | explicit or preferred |

## Reference

### add_backup_access_point

```python
async def add_backup_access_point(
    network_id: Optional[str] = None,
    *,
    ssid: str,
    password: str,
    uuid: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.backup_access_points.add` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Add a backup access point - returns raw Eero API response (unverified write).

**Wraps:** [`api.backup_access_points.add`](/reference/domains/backup-access-points/#add)

### backup_connectivity_check

```python
async def backup_connectivity_check(
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.backup_access_points.connectivity_check` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Run a backup connectivity check - returns raw Eero API response (unverified write).

**Wraps:** [`api.backup_access_points.connectivity_check`](/reference/domains/backup-access-points/#connectivity_check)

### delete_backup_access_point

```python
async def delete_backup_access_point(
    backup_network_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.backup_access_points.delete_backup_access_point` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Delete a backup access point - returns raw Eero API response (unverified write).

**Wraps:** [`api.backup_access_points.delete_backup_access_point`](/reference/domains/backup-access-points/#delete_backup_access_point)

### discover_backup_ssids

```python
async def discover_backup_ssids(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get discovered backup SSIDs - returns raw Eero API response.

**Wraps:** [`api.backup_access_points.discover_ssids`](/reference/domains/backup-access-points/#discover_ssids)

### list_backup_access_points

```python
async def list_backup_access_points(
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

List Wi-Fi backup access points - returns raw Eero API response (verified read).

**Wraps:** [`api.backup_access_points.list`](/reference/domains/backup-access-points/#list)

### rearrange_backup_access_points

```python
async def rearrange_backup_access_points(
    order: List[str],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.backup_access_points.rearrange` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Reorder backup access points - returns raw Eero API response (unverified write).

**Wraps:** [`api.backup_access_points.rearrange`](/reference/domains/backup-access-points/#rearrange)

### start_backup_ssid_discovery

```python
async def start_backup_ssid_discovery(
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.backup_access_points.start_ssid_discovery` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Start backup SSID discovery - returns raw Eero API response (unverified write).

**Wraps:** [`api.backup_access_points.start_ssid_discovery`](/reference/domains/backup-access-points/#start_ssid_discovery)

### update_backup_access_point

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

:::note[Logs a WARNING]
The wrapped `api.backup_access_points.update` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Update a backup access point - returns raw Eero API response (unverified write).

**Wraps:** [`api.backup_access_points.update`](/reference/domains/backup-access-points/#update)
