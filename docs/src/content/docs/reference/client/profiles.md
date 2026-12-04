---
title: "Profiles"
description: "EeroClient methods that list, create, rename, pause, and delete profiles, and set their devices, with signatures, parameters, return values, and side effects."
sidebar:
  order: 25
---

These are `EeroClient` methods that wrap [`api.profiles`](/reference/domains/profiles/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`create_profile`](#create_profile) | Create a new profile on the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`delete_profile`](#delete_profile) | Delete a profile from the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`get_profile`](#get_profile) | Get information about a specific profile. <span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`get_profile_devices`](#get_profile_devices) | Get profile devices. <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`get_profiles`](#get_profiles) | Get list of profiles. <span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`pause_profile`](#pause_profile) | Pause or unpause internet access for a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`rename_profile`](#rename_profile) | Rename an existing profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`set_profile_devices`](#set_profile_devices) | Set profile devices. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |

## Reference

### create_profile

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Create a new profile on the network.

```python
async def create_profile(
    name: str,
    *,
    devices: Optional[List[str]] = None,
    paused: Optional[bool] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` | Required | Name for the new profile. |
| `devices` | `Optional[List[str]]` | `None` | Optional list of device URLs to assign at creation time. Keyword-only. |
| `paused` | `Optional[bool]` | `None` | Optional initial paused state. Keyword-only. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

Live-verified 2026-12-03 (read-back, no node reboot).

Wraps [`api.profiles.create_profile`](/reference/domains/profiles/#create_profile).

### delete_profile

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Delete a profile from the network.

```python
async def delete_profile(
    profile_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | ID of the profile to delete. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {"code": 200, ...}}`

Devices previously assigned to this profile will become unassigned. Live-verified 2026-12-03 on a throwaway profile (read-back, no node reboot).

Wraps [`api.profiles.delete_profile`](/reference/domains/profiles/#delete_profile).

### get_profile

<span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Get information about a specific profile.

```python
async def get_profile(
    profile_id: str,
    network_id: Optional[str] = None,
    refresh_cache: bool = False,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | ID of the profile to get. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `refresh_cache` | `bool` | `False` | Whether to refresh the cache. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

Wraps [`api.profiles.get_profile`](/reference/domains/profiles/#get_profile).

### get_profile_devices

<span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Get profile devices.

```python
async def get_profile_devices(
    profile_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | ID of the profile. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network, then the account's first network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.profiles.get_profile_devices`](/reference/domains/profiles/#get_profile_devices).

### get_profiles

<span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Get list of profiles.

```python
async def get_profiles(
    network_id: Optional[str] = None,
    refresh_cache: bool = False,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network to get profiles from (uses preferred if None). |
| `refresh_cache` | `bool` | `False` | Whether to refresh the cache. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroException`: If no network ID is available

Wraps [`api.profiles.get_profiles`](/reference/domains/profiles/#get_profiles).

### pause_profile

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Pause or unpause internet access for a profile.

```python
async def pause_profile(
    profile_id: str,
    paused: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | ID of the profile. |
| `paused` | `bool` | Required | Whether to pause or unpause the profile. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

Wraps [`api.profiles.pause_profile`](/reference/domains/profiles/#pause_profile).

### rename_profile

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Rename an existing profile.

```python
async def rename_profile(
    profile_id: str,
    name: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | ID of the profile to rename. |
| `name` | `str` | Required | New name for the profile. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

Wraps [`api.profiles.rename_profile`](/reference/domains/profiles/#rename_profile).

### set_profile_devices

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Set profile devices.

```python
async def set_profile_devices(
    profile_id: str,
    device_urls: List[str],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `device_urls` | `List[str]` | Required | Device URLs (or ids) that replace the profile's devices. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

Besides the profile's own entries, drops the cached entry of every device named in `device_urls` and the network's device list, which report the profile a device belongs to.

Wraps [`api.profiles.set_profile_devices`](/reference/domains/profiles/#set_profile_devices).
