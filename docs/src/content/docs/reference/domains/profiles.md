---
title: "profiles — ProfilesAPI"
description: "ProfilesAPI (api.profiles) methods that list, create, rename, pause, and delete profiles, and set their devices, with signatures, parameters, return values, and side effects."
sidebar:
  label: "profiles"
  order: 25
---

Access `ProfilesAPI` as `api.profiles` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/profiles/).

## Methods

| Method | Description |
|---|---|
| [`create_profile`](#create_profile) | Create a new profile on the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`delete_profile`](#delete_profile) | Delete a profile from the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`get_profile`](#get_profile) | Get information about a specific profile. |
| [`get_profile_devices`](#get_profile_devices) | Get profile data including devices. |
| [`get_profiles`](#get_profiles) | Get list of profiles. |
| [`pause_profile`](#pause_profile) | Pause or unpause internet access for a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`rename_profile`](#rename_profile) | Rename an existing profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_profile_devices`](#set_profile_devices) | Set the devices assigned to a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### create_profile

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Create a new profile on the network.

```python
async def create_profile(
    network: str,
    name: str,
    *,
    devices: Optional[List[str]] = None,
    paused: Optional[bool] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network to create the profile on. |
| `name` | `str` | Required | Name for the new profile. |
| `devices` | `Optional[List[str]]` | `None` | Optional list of device URLs to assign at creation time, in the `[{"url": ...}, ...]` request shape. Omitted from the request when `None`. Keyword-only. |
| `paused` | `Optional[bool]` | `None` | Optional initial paused state. Omitted from the request when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network` to resolve the `profiles` link when supplied. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}` The data field contains the full profile object including the assigned URL/ID.

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

POSTs a `ProfileUpdateRequest`-shaped body (`devices`, `name`, `paused`) to the network's `profiles` link. Live-verified 2026-12-03: a POST of `{"name": ...}` created the profile (read back with no devices and an empty `schedule`) and no node rebooted.

Called by [`EeroClient.create_profile`](/reference/client/profiles/#create_profile).

### delete_profile

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Delete a profile from the network.

```python
async def delete_profile(
    network: str,
    profile: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the profile belongs to. |
| `profile` | `str` | Required | The profile's bare ID, path, or absolute URL. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {"code": 200, ...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Devices previously assigned to this profile will become unassigned. Live-verified 2026-12-03 on a throwaway profile with no devices: the profile was gone on read-back and no node rebooted.

Called by [`EeroClient.delete_profile`](/reference/client/profiles/#delete_profile).

### get_profile

Get information about a specific profile.

```python
async def get_profile(
    network: str,
    profile: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the profile belongs to. |
| `profile` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The profile's own cached envelope, if the caller has one. When supplied, its own `url` is used and `network`/`profile` are ignored for URL resolution. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.get_profile`](/reference/client/profiles/#get_profile).

### get_profile_devices

Get profile data including devices.

```python
async def get_profile_devices(
    network: str,
    profile: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the profile belongs to. |
| `profile` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The profile's own cached envelope, if the caller has one. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

The devices are in the 'devices' field of the response data.

Called by [`EeroClient.get_profile_devices`](/reference/client/profiles/#get_profile_devices).

### get_profiles

Get list of profiles.

```python
async def get_profiles(
    network: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network to get profiles from. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network` to resolve the `profiles` link when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.get_profiles`](/reference/client/profiles/#get_profiles).

### pause_profile

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Pause or unpause internet access for a profile.

```python
async def pause_profile(
    network: str,
    profile: str,
    paused: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the profile belongs to. |
| `profile` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `paused` | `bool` | Required | Whether to pause or unpause the profile. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The profile's own cached envelope, if the caller has one. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.pause_profile`](/reference/client/profiles/#pause_profile).

### rename_profile

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Rename an existing profile.

```python
async def rename_profile(
    network: str,
    profile: str,
    name: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the profile belongs to. |
| `profile` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `name` | `str` | Required | New name for the profile. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The profile's own cached envelope, if the caller has one. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.rename_profile`](/reference/client/profiles/#rename_profile).

### set_profile_devices

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the devices assigned to a profile.

```python
async def set_profile_devices(
    network: str,
    profile: str,
    device_urls: List[str],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network the profile belongs to. |
| `profile` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `device_urls` | `List[str]` | Required | List of device URLs to assign to the profile. URLs should be in format: "/2.2/networks/{net_id}/devices/{dev_id}". |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The profile's own cached envelope, if the caller has one. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

This replaces all existing device assignments with the provided list.

**Example**

```python
device_urls = [
    "/2.2/networks/network-id-placeholder/devices/device-id-placeholder",
]
await api.set_profile_devices(network, profile, device_urls)
```

Called by [`EeroClient.set_profile_devices`](/reference/client/profiles/#set_profile_devices).
