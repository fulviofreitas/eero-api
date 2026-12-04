---
title: "Networks"
description: "EeroClient methods that list and read networks, and change names, passwords, the guest network, speed tests, and reboots, with signatures, parameters, return values, and side effects."
sidebar:
  order: 20
---

These are `EeroClient` methods that wrap [`api.networks`](/reference/domains/networks/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`clear_guest_password`](#clear_guest_password) | Clear the guest network's password. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`clear_network_password`](#clear_network_password) | Clear the network's Wi-Fi password. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_guest_network`](#get_guest_network) | Get guest network configuration. |
| [`get_network`](#get_network) | Get network information. <span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`get_networks`](#get_networks) | Get list of networks. <span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> |
| [`get_premium_status`](#get_premium_status) | Get premium status. |
| [`get_speed_tests`](#get_speed_tests) | Get past speed test results. |
| [`reboot_network`](#reboot_network) | Reboot the entire network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`run_speed_test`](#run_speed_test) | Run a speed test on the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`set_guest_network`](#set_guest_network) | Enable or disable the guest network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> |
| [`set_guest_password`](#set_guest_password) | Set the guest network's password. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`set_hide_5g`](#set_hide_5g) | Temporarily hide (or un-hide) the network's 5 GHz band. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_network_name`](#set_network_name) | Set network name. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_network_password`](#set_network_password) | Set the network's Wi-Fi password. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### clear_guest_password

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Clear the guest network's password.

```python
async def clear_guest_password(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Live-verified on 2026-09-20: clearing and restoring the guest password both read back correctly. This write disconnects guest clients while it takes effect — never retry a failed write in a loop.

Wraps [`api.networks.clear_guest_password`](/reference/domains/networks/#clear_guest_password).

### clear_network_password

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Clear the network's Wi-Fi password.

```python
async def clear_network_password(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Warning:** This write disconnects clients while it takes effect, and has not been confirmed against a live network. Follow the read-compare-skip discipline and do not retry on failure.

Wraps [`api.networks.clear_network_password`](/reference/domains/networks/#clear_network_password).

### get_guest_network

Get guest network configuration.

```python
async def get_guest_network(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.networks.get_guest_network`](/reference/domains/networks/#get_guest_network).

### get_network

<span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Get network information.

```python
async def get_network(
    network_id: Optional[str] = None,
    refresh_cache: bool = False,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network to get (uses preferred network if None). |
| `refresh_cache` | `bool` | `False` | Whether to refresh the cache. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

Wraps [`api.networks.get_network`](/reference/domains/networks/#get_network).

### get_networks

<span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span>

Get list of networks.

```python
async def get_networks(refresh_cache: bool = False) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `refresh_cache` | `bool` | `False` | Whether to refresh the cache. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If the account fallback fails, e.g. `EeroAuthenticationException` or `EeroRateLimitException`.

**Note:** The Eero API may return an empty list from the /networks endpoint. In this case, we fall back to extracting networks from the /account endpoint. A failure of that fallback (authentication, rate limit, timeout, transport or API error) propagates and nothing is cached: it means the account could not be consulted, which is not the same as the account having no networks. Only a successful fallback that finds no networks yields a cacheable empty result.

/networks lists only the networks the account owns. When it is not empty, networks the account administers through eero Multi-Admin (listed only on /account) are appended after the owned networks, de-duplicated by network id. A fresh cached /account response is reused rather than refetched, even when `refresh_cache` is set. If /account cannot be read in this path, the owned networks are returned but not cached, and any older cached list is dropped, so the next call tries again. When the listing is the nested `{"count": N, "data": [...]}` container (under `data.networks` or `data.data`), admin networks are added to its inner list and, when the container has a `count` key, `count` is recomputed to match the merged list.

A listing counts as empty when it is falsy (absent, `[]`, `{}`, `None`) or is a nested container whose `data` is an empty list. A malformed listing (a string, a number, a dict without a list `data`) is returned unchanged without reading `/account`; a non-empty list or container gets the admin merge described above. When the fallback finds networks for an empty nested container, the result keeps the container shape under its original key (`data.networks` or `data.data`), with `count` set to the number of networks only if the container had a `count` key; otherwise the result is `{"meta": ..., "data": {"networks": [...]}}`.

Wraps [`api.networks.get_networks`](/reference/domains/networks/#get_networks).

### get_premium_status

Get premium status.

```python
async def get_premium_status(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.networks.get_premium_status`](/reference/domains/networks/#get_premium_status).

### get_speed_tests

Get past speed test results.

```python
async def get_speed_tests(
    network_id: Optional[str] = None,
    *,
    limit: Optional[int] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `limit` | `Optional[int]` | `None` | Optional maximum number of results, sent as the `limit` query parameter. Omitted from the request when `None`. Keyword-only. |
| `start_time` | `Optional[str]` | `None` | Optional window start, sent as the `startTime` query parameter. Omitted from the request when `None`. Keyword-only. |
| `end_time` | `Optional[str]` | `None` | Optional window end, sent as the `endTime` query parameter. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.networks.get_speed_tests`](/reference/domains/networks/#get_speed_tests).

### reboot_network

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Reboot the entire network.

```python
async def reboot_network(
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::danger[Restarts the mesh]
Every eero on the network restarts and connected clients disconnect. Make the write conditional on the current state and never retry it in a loop; see [Network settings](/guides/network-settings/).
:::

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

**Warning:** Every eero on the network restarts and all clients lose connectivity for minutes. A 200 means the request was accepted, not that the network has settled: the reboot lands later. Check before calling, and never wrap this in a retry loop.

Invalidates the cached network, eeros and devices.

Wraps [`api.networks.reboot_network`](/reference/domains/networks/#reboot_network).

### run_speed_test

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Run a speed test on the network.

```python
async def run_speed_test(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

Wraps [`api.networks.run_speed_test`](/reference/domains/networks/#run_speed_test).

### set_guest_network

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span>

Enable or disable the guest network.

```python
async def set_guest_network(
    enabled: bool,
    name: Optional[str] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | Whether to enable or disable the guest network. |
| `name` | `Optional[str]` | `None` | Optional new name for the guest network. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If enabled is not a bool, or name is supplied but is not a non-empty string

Use `set_guest_password` to set the guest network's password.

Wraps [`api.networks.set_guest_network`](/reference/domains/networks/#set_guest_network).

### set_guest_password

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Set the guest network's password.

```python
async def set_guest_password(
    password: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `password` | `str` | Required | The new guest network password. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Live-verified on 2026-09-20: the new password read back correctly. This write disconnects guest clients while it takes effect — never retry a failed write in a loop.

Wraps [`api.networks.set_guest_password`](/reference/domains/networks/#set_guest_password).

### set_hide_5g

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Temporarily hide (or un-hide) the network's 5 GHz band.

```python
async def set_hide_5g(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | `True` to hide 5 GHz, `False` to clear the flag. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If enabled is not a bool

Returns the raw API response. The flag is reported in the network envelope's `temporary_flags`, so the cached network entry is dropped after a successful write.

**Warning:** Hiding 5 GHz disconnects 5 GHz clients while it takes effect, and this write has not been confirmed against a live network. Read the current flag first and skip the write if it is unchanged, and never retry a failed write in a loop.

Wraps [`api.networks.set_hide_5g`](/reference/domains/networks/#set_hide_5g).

### set_network_name

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set network name.

```python
async def set_network_name(
    name: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` | Required | The new network name. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If name is not a non-empty string

Wraps [`api.networks.set_network_name`](/reference/domains/networks/#set_network_name).

### set_network_password

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the network's Wi-Fi password.

```python
async def set_network_password(
    password: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `password` | `str` | Required | The new Wi-Fi password. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Warning:** This write disconnects clients while it takes effect, and has not been confirmed against a live network. Follow the read-compare-skip discipline and do not retry on failure.

Wraps [`api.networks.set_network_password`](/reference/domains/networks/#set_network_password).
