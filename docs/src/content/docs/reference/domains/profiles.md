---
title: "profiles — ProfilesAPI"
description: "Profiles API for Eero: the 8 public members of ProfilesAPI (api.profiles)."
sidebar:
  label: "profiles"
  order: 25
---

`ProfilesAPI` is reached as `api.profiles` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `ProfilesAPI` |
| Module | `eero.api.profiles` |
| Access | `api.profiles` |

## Class docstring

Profiles API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`create_profile`](#create_profile) | async | Create a new profile on the network |
| [`delete_profile`](#delete_profile) | async | Delete a profile from the network |
| [`get_profile`](#get_profile) | async | Get information about a specific profile |
| [`get_profile_devices`](#get_profile_devices) | async | Get profile data including devices |
| [`get_profiles`](#get_profiles) | async | Get list of profiles |
| [`pause_profile`](#pause_profile) | async | Pause or unpause internet access for a profile |
| [`rename_profile`](#rename_profile) | async | Rename an existing profile |
| [`set_profile_devices`](#set_profile_devices) | async | Set the devices assigned to a profile |

## Reference

### create_profile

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

Create a new profile on the network - returns raw Eero API response.

POSTs a `ProfileUpdateRequest`-shaped body (`devices`, `name`,
`paused`) to the network's `profiles` link. Live-verified
2026-12-03: a POST of `{"name": ...}` created the profile (read back
with no devices and an empty `schedule`) and no node rebooted.

**Parameters**

- `network`: ID of the network to create the profile on.
- `name`: Name for the new profile.
- `devices`: Optional list of device URLs to assign at creation time, in the `[{"url": ...}, ...]` request shape. Omitted from the request when `None`.
- `paused`: Optional initial paused state. Omitted from the request when `None`.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network` to resolve the `profiles` link when supplied.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}` The data field contains the full profile object including the assigned URL/ID.

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.create_profile`](/reference/client/profiles/#create_profile)

### delete_profile

```python
async def delete_profile(network: str, profile: str) -> Dict[str, Any]: ...
```

Delete a profile from the network - returns raw Eero API response.

Devices previously assigned to this profile will become unassigned.
Live-verified 2026-12-03 on a throwaway profile with no devices: the
profile was gone on read-back and no node rebooted.

**Parameters**

- `network`: ID of the network the profile belongs to.
- `profile`: The profile's bare ID, path, or absolute URL.

**Returns:** Raw API response: `{"meta": {"code": 200, ...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.delete_profile`](/reference/client/profiles/#delete_profile)

### get_profile

```python
async def get_profile(
    network: str,
    profile: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get information about a specific profile - returns raw Eero API response.

**Parameters**

- `network`: ID of the network the profile belongs to.
- `profile`: The profile's bare ID, path, or absolute URL.
- `parent`: The profile's own cached envelope, if the caller has one. When supplied, its own `url` is used and `network`/`profile` are ignored for URL resolution. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_profile`](/reference/client/profiles/#get_profile)

### get_profile_devices

```python
async def get_profile_devices(
    network: str,
    profile: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get profile data including devices - returns raw Eero API response.

The devices are in the 'devices' field of the response data.

**Parameters**

- `network`: ID of the network the profile belongs to.
- `profile`: The profile's bare ID, path, or absolute URL.
- `parent`: The profile's own cached envelope, if the caller has one.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_profile_devices`](/reference/client/profiles/#get_profile_devices)

### get_profiles

```python
async def get_profiles(
    network: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get list of profiles - returns raw Eero API response.

**Parameters**

- `network`: ID of the network to get profiles from.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network` to resolve the `profiles` link when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_profiles`](/reference/client/profiles/#get_profiles)

### pause_profile

```python
async def pause_profile(
    network: str,
    profile: str,
    paused: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Pause or unpause internet access for a profile - returns raw Eero API response.

**Parameters**

- `network`: ID of the network the profile belongs to.
- `profile`: The profile's bare ID, path, or absolute URL.
- `paused`: Whether to pause or unpause the profile.
- `parent`: The profile's own cached envelope, if the caller has one.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.pause_profile`](/reference/client/profiles/#pause_profile)

### rename_profile

```python
async def rename_profile(
    network: str,
    profile: str,
    name: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Rename an existing profile - returns raw Eero API response.

**Parameters**

- `network`: ID of the network the profile belongs to.
- `profile`: The profile's bare ID, path, or absolute URL.
- `name`: New name for the profile.
- `parent`: The profile's own cached envelope, if the caller has one.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.rename_profile`](/reference/client/profiles/#rename_profile)

### set_profile_devices

```python
async def set_profile_devices(
    network: str,
    profile: str,
    device_urls: List[str],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the devices assigned to a profile - returns raw Eero API response.

This replaces all existing device assignments with the provided list.

**Parameters**

- `network`: ID of the network the profile belongs to.
- `profile`: The profile's bare ID, path, or absolute URL.
- `device_urls`: List of device URLs to assign to the profile. URLs should be in format: "/2.2/networks/{net_id}/devices/{dev_id}"
- `parent`: The profile's own cached envelope, if the caller has one.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Example**

<!-- check-docs: ignore -->

```python
device_urls = [
    "/2.2/networks/network-id-placeholder/devices/device-id-placeholder",
]
await api.set_profile_devices(network, profile, device_urls)
```

**Client wrapper:** [`EeroClient.set_profile_devices`](/reference/client/profiles/#set_profile_devices)
