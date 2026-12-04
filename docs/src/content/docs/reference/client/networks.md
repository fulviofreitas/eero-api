---
title: "Networks"
description: "EeroClient methods for Networks (api.networks): signatures, parameters, return values and side effects."
sidebar:
  order: 20
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.networks`](/reference/domains/networks/).

## Methods

| Method | Summary | `network_id` | `refresh_cache` |
|---|---|---|---|
| [`clear_guest_password`](#clear_guest_password) | Clear the guest network's password | explicit or preferred |  |
| [`clear_network_password`](#clear_network_password) | Clear the network's Wi-Fi password | explicit or preferred |  |
| [`get_guest_network`](#get_guest_network) | Get guest network configuration | explicit or preferred |  |
| [`get_network`](#get_network) | Get network information | auto-discover | yes |
| [`get_networks`](#get_networks) | Get list of networks | — | yes |
| [`get_premium_status`](#get_premium_status) | Get premium status | explicit or preferred |  |
| [`get_speed_tests`](#get_speed_tests) | Get past speed test results | explicit or preferred |  |
| [`reboot_network`](#reboot_network) | Reboot the entire network | explicit or preferred |  |
| [`run_speed_test`](#run_speed_test) | Run a speed test on the network | auto-discover |  |
| [`set_guest_network`](#set_guest_network) | Enable or disable the guest network | auto-discover |  |
| [`set_guest_password`](#set_guest_password) | Set the guest network's password | explicit or preferred |  |
| [`set_hide_5g`](#set_hide_5g) | Temporarily hide (or un-hide) the network's 5 GHz band | explicit or preferred |  |
| [`set_network_name`](#set_network_name) | Set network name | explicit or preferred |  |
| [`set_network_password`](#set_network_password) | Set the network's Wi-Fi password | explicit or preferred |  |

## Reference

### clear_guest_password

```python
async def clear_guest_password(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Clear the guest network's password - returns raw Eero API response.

Live-verified on 2026-09-20: clearing and restoring the guest
password both read back correctly. This write disconnects guest
clients while it takes effect -- never retry a failed write in a
loop.

**Wraps:** [`api.networks.clear_guest_password`](/reference/domains/networks/#clear_guest_password)

### clear_network_password

```python
async def clear_network_password(
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.networks.clear_network_password` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Clear the network's Wi-Fi password - returns raw Eero API response.

:::caution
This write disconnects clients while it takes effect, and has
not been confirmed against a live network. Follow the
read-compare-skip discipline and do not retry on failure.
:::

**Wraps:** [`api.networks.clear_network_password`](/reference/domains/networks/#clear_network_password)

### get_guest_network

```python
async def get_guest_network(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get guest network configuration - returns raw Eero API response.

**Wraps:** [`api.networks.get_guest_network`](/reference/domains/networks/#get_guest_network)

### get_network

```python
async def get_network(
    network_id: Optional[str] = None,
    refresh_cache: bool = False,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Served from the in-memory cache when fresh; pass `refresh_cache=True` to bypass it.
:::

Get network information - returns raw Eero API response.

**Parameters**

- `network_id`: ID of the network to get (uses preferred network if None)
- `refresh_cache`: Whether to refresh the cache

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.networks.get_network`](/reference/domains/networks/#get_network)

### get_networks

```python
async def get_networks(refresh_cache: bool = False) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- Served from the in-memory cache when fresh; pass `refresh_cache=True` to bypass it.
:::

Get list of networks - returns raw Eero API response.

**Parameters**

- `refresh_cache`: Whether to refresh the cache

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

:::note
The Eero API may return an empty list from the /networks endpoint.
In this case, we fall back to extracting networks from the /account endpoint.
A failure of that fallback (authentication, rate limit, timeout,
transport or API error) propagates and nothing is cached: it
means the account could not be consulted, which is not the same
as the account having no networks. Only a successful fallback
that finds no networks yields a cacheable empty result.

/networks lists only the networks the account owns. When it is
not empty, networks the account administers through eero
Multi-Admin (listed only on /account) are appended after the
owned networks, de-duplicated by network id. A fresh cached
/account response is reused rather than refetched, even when
`refresh_cache` is set. If /account cannot be read in this
path, the owned networks are returned but not cached, and any
older cached list is dropped, so the next call tries again.
When the listing is the nested `{"count": N, "data": [...]}`
container (under `data.networks` or `data.data`), admin
networks are added to its inner list and, when the container has
a `count` key, `count` is recomputed to match the merged list.

A listing counts as empty when it is falsy (absent, `[]`,
`{}`, `None`) or is a nested container whose `data` is an
empty list. A malformed listing (a string, a number, a dict
without a list `data`) is returned unchanged without reading
`/account`; a non-empty list or container gets the admin merge
described above. When
the fallback finds networks for an empty nested container, the
result keeps the container shape under its original key
(`data.networks` or `data.data`), with `count` set to the
number of networks only if the container had a `count` key;
otherwise the result is `{"meta": ..., "data": {"networks": [...]}}`.
:::

**Raises**

- `EeroException`: If the account fallback fails, e.g. `EeroAuthenticationException` or `EeroRateLimitException`.

**Wraps:** [`api.networks.get_networks`](/reference/domains/networks/#get_networks)

### get_premium_status

```python
async def get_premium_status(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get premium status - returns raw Eero API response.

**Wraps:** [`api.networks.get_premium_status`](/reference/domains/networks/#get_premium_status)

### get_speed_tests

```python
async def get_speed_tests(
    network_id: Optional[str] = None,
    *,
    limit: Optional[int] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get past speed test results - returns raw Eero API response.

**Wraps:** [`api.networks.get_speed_tests`](/reference/domains/networks/#get_speed_tests)

### reboot_network

```python
async def reboot_network(
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Every eero on the network restarts and all clients lose connectivity for minutes. A 200 means the request was accepted, not that the network has settled. Never wrap this in a retry loop.
:::

:::note[Logs a WARNING]
The wrapped `api.networks.reboot_network` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Reboot the entire network - returns raw Eero API response.

:::caution
Every eero on the network restarts and all clients lose
connectivity for minutes. A 200 means the request was accepted,
not that the network has settled: the reboot lands later. Check
before calling, and never wrap this in a retry loop.
:::

Invalidates the cached network, eeros and devices.

**Parameters**

- `network_id`: ID of the network (uses preferred if None)
- `parent`: The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.networks.reboot_network`](/reference/domains/networks/#reboot_network)

### run_speed_test

```python
async def run_speed_test(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Invalidates the related cached sections after the call.
:::

Run a speed test on the network - returns raw Eero API response.

**Parameters**

- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Wraps:** [`api.networks.run_speed_test`](/reference/domains/networks/#run_speed_test)

### set_guest_network

```python
async def set_guest_network(
    enabled: bool,
    name: Optional[str] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network, else **auto-discovers** the first network via `get_networks()`.
- Invalidates the related cached sections after the call.
:::

Enable or disable the guest network - returns raw Eero API response.

Use `set_guest_password` to set the guest network's password.

**Parameters**

- `enabled`: Whether to enable or disable the guest network
- `name`: Optional new name for the guest network
- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If enabled is not a bool, or name is supplied but is not a non-empty string

**Wraps:** [`api.networks.set_guest_network`](/reference/domains/networks/#set_guest_network)

### set_guest_password

```python
async def set_guest_password(
    password: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set the guest network's password - returns raw Eero API response.

Live-verified on 2026-09-20: the new password read back correctly.
This write disconnects guest clients while it takes effect -- never
retry a failed write in a loop.

**Wraps:** [`api.networks.set_guest_password`](/reference/domains/networks/#set_guest_password)

### set_hide_5g

```python
async def set_hide_5g(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.networks.set_hide_5g` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Temporarily hide (or un-hide) the network's 5 GHz band.

Returns the raw API response. The flag is reported in the network
envelope's `temporary_flags`, so the cached network entry is
dropped after a successful write.

:::caution
Hiding 5 GHz disconnects 5 GHz clients while it takes effect,
and this write has not been confirmed against a live network.
Read the current flag first and skip the write if it is
unchanged, and never retry a failed write in a loop.
:::

**Parameters**

- `enabled`: `True` to hide 5 GHz, `False` to clear the flag.
- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If enabled is not a bool

**Wraps:** [`api.networks.set_hide_5g`](/reference/domains/networks/#set_hide_5g)

### set_network_name

```python
async def set_network_name(
    name: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.networks.set_network_name` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set network name - returns raw Eero API response.

**Parameters**

- `name`: The new network name.
- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If name is not a non-empty string

**Wraps:** [`api.networks.set_network_name`](/reference/domains/networks/#set_network_name)

### set_network_password

```python
async def set_network_password(
    password: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.networks.set_network_password` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set the network's Wi-Fi password - returns raw Eero API response.

:::caution
This write disconnects clients while it takes effect, and has
not been confirmed against a live network. Follow the
read-compare-skip discipline and do not retry on failure.
:::

**Wraps:** [`api.networks.set_network_password`](/reference/domains/networks/#set_network_password)
