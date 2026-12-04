---
title: "Profiles"
description: "EeroClient methods for Profiles (api.profiles): signatures, parameters, return values and side effects."
sidebar:
  order: 25
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.profiles`](/reference/domains/profiles/).

## Methods

| Method | Summary | `network_id` | `refresh_cache` |
|---|---|---|---|
| [`create_profile`](#create_profile) | Create a new profile on the network | auto-discover |  |
| [`delete_profile`](#delete_profile) | Delete a profile from the network | auto-discover |  |
| [`get_profile`](#get_profile) | Get information about a specific profile | auto-discover | yes |
| [`get_profile_devices`](#get_profile_devices) | Get profile devices | auto-discover |  |
| [`get_profiles`](#get_profiles) | Get list of profiles | auto-discover | yes |
| [`pause_profile`](#pause_profile) | Pause or unpause internet access for a profile | auto-discover |  |
| [`rename_profile`](#rename_profile) | Rename an existing profile | auto-discover |  |
| [`set_profile_devices`](#set_profile_devices) | Set profile devices | auto-discover |  |

## Reference

### create_profile

```python
async def create_profile(
    name: str,
    *,
    devices: Optional[List[str]] = None,
    paused: Optional[bool] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Invalidates the related cached sections after the call.
:::

Create a new profile on the network - returns raw Eero API response.

Live-verified 2026-12-03 (read-back, no node reboot).

**Parameters**

- `name`: Name for the new profile
- `devices`: Optional list of device URLs to assign at creation time.
- `paused`: Optional initial paused state.
- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Wraps:** [`api.profiles.create_profile`](/reference/domains/profiles/#create_profile)

### delete_profile

```python
async def delete_profile(
    profile_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Invalidates the related cached sections after the call.
:::

Delete a profile from the network - returns raw Eero API response.

Devices previously assigned to this profile will become unassigned.
Live-verified 2026-12-03 on a throwaway profile (read-back, no node
reboot).

**Parameters**

- `profile_id`: ID of the profile to delete
- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {"code": 200, ...}}`

**Wraps:** [`api.profiles.delete_profile`](/reference/domains/profiles/#delete_profile)

### get_profile

```python
async def get_profile(
    profile_id: str,
    network_id: Optional[str] = None,
    refresh_cache: bool = False,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Served from the in-memory cache when fresh; pass `refresh_cache=True` to bypass it.
:::

Get information about a specific profile - returns raw Eero API response.

**Parameters**

- `profile_id`: ID of the profile to get
- `network_id`: ID of the network (uses preferred if None)
- `refresh_cache`: Whether to refresh the cache

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.profiles.get_profile`](/reference/domains/profiles/#get_profile)

### get_profile_devices

```python
async def get_profile_devices(
    profile_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
:::

Get profile devices - returns raw Eero API response.

**Wraps:** [`api.profiles.get_profile_devices`](/reference/domains/profiles/#get_profile_devices)

### get_profiles

```python
async def get_profiles(
    network_id: Optional[str] = None,
    refresh_cache: bool = False,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Served from the in-memory cache when fresh; pass `refresh_cache=True` to bypass it.
:::

Get list of profiles - returns raw Eero API response.

**Parameters**

- `network_id`: ID of the network to get profiles from (uses preferred if None)
- `refresh_cache`: Whether to refresh the cache

**Returns:** Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.profiles.get_profiles`](/reference/domains/profiles/#get_profiles)

### pause_profile

```python
async def pause_profile(
    profile_id: str,
    paused: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.profiles.pause_profile` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Invalidates the related cached sections after the call.
:::

Pause or unpause internet access for a profile - returns raw Eero API response.

**Parameters**

- `profile_id`: ID of the profile
- `paused`: Whether to pause or unpause the profile
- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Wraps:** [`api.profiles.pause_profile`](/reference/domains/profiles/#pause_profile)

### rename_profile

```python
async def rename_profile(
    profile_id: str,
    name: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.profiles.rename_profile` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Invalidates the related cached sections after the call.
:::

Rename an existing profile - returns raw Eero API response.

**Parameters**

- `profile_id`: ID of the profile to rename
- `name`: New name for the profile
- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Wraps:** [`api.profiles.rename_profile`](/reference/domains/profiles/#rename_profile)

### set_profile_devices

```python
async def set_profile_devices(
    profile_id: str,
    device_urls: List[str],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.profiles.set_profile_devices` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Invalidates the related cached sections after the call.
:::

Set profile devices - returns raw Eero API response.

Besides the profile's own entries, drops the cached entry of every
device named in `device_urls` and the network's device list, which
report the profile a device belongs to.

**Parameters**

- `profile_id`: The profile's bare ID, path, or absolute URL.
- `device_urls`: Device URLs (or ids) that replace the profile's devices.
- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Wraps:** [`api.profiles.set_profile_devices`](/reference/domains/profiles/#set_profile_devices)
