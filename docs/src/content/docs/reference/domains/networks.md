---
title: "networks — NetworksAPI"
description: "Networks API for Eero: the 14 public members of NetworksAPI (api.networks)."
sidebar:
  label: "networks"
  order: 20
---

`NetworksAPI` is reached as `api.networks` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `NetworksAPI` |
| Module | `eero.api.networks` |
| Access | `api.networks` |

## Class docstring

Networks API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`clear_guest_password`](#clear_guest_password) | async | Clear the guest network's password |
| [`clear_network_password`](#clear_network_password) | async | Clear the network's Wi-Fi password |
| [`get_guest_network`](#get_guest_network) | async | Get guest network configuration |
| [`get_network`](#get_network) | async | Get network information |
| [`get_networks`](#get_networks) | async | Get list of networks |
| [`get_premium_status`](#get_premium_status) | async | Get Eero Plus/Eero Secure subscription status |
| [`get_speed_tests`](#get_speed_tests) | async | Get past speed test results |
| [`reboot_network`](#reboot_network) | async | Reboot the entire network |
| [`run_speed_test`](#run_speed_test) | async | Run a speed test on the network |
| [`set_guest_network`](#set_guest_network) | async | Enable or disable the guest network |
| [`set_guest_password`](#set_guest_password) | async | Set the guest network's password |
| [`set_hide_5g`](#set_hide_5g) | async | Temporarily hide (pause) the network's 5 GHz band |
| [`set_network_name`](#set_network_name) | async | Rename the network (SSID) |
| [`set_network_password`](#set_network_password) | async | Set the network's Wi-Fi password |

## Reference

### clear_guest_password

```python
async def clear_guest_password(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Clear the guest network's password - returns raw Eero API response.

Issues a DELETE to the guest network's own `password` link.

Live-verified on 2026-09-20: clearing and restoring the guest
password both read back correctly. This write disconnects guest
clients while it takes effect -- never retry a failed write in a
loop.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The guest network's own cached envelope (as returned by `get_guest_network`), if the caller has one; when supplied and it carries a published `password` link, that link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.clear_guest_password`](/reference/client/networks/#clear_guest_password)

### clear_network_password

```python
async def clear_network_password(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Clear the network's Wi-Fi password - returns raw Eero API response.

Issues a DELETE to the network's `password` link.

:::caution
This write disconnects clients while it takes effect, and has
not been confirmed against a live network. Follow the
read-compare-skip discipline and do not retry on failure.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `password` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.clear_network_password`](/reference/client/networks/#clear_network_password)

### get_guest_network

```python
async def get_guest_network(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get guest network configuration - returns raw Eero API response.

GETs the network's `guestnetwork` link.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `guestnetwork` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_guest_network`](/reference/client/networks/#get_guest_network)

### get_network

```python
async def get_network(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get network information - returns raw Eero API response.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_network`](/reference/client/networks/#get_network)

### get_networks

```python
async def get_networks() -> Dict[str, Any]: ...
```

Get list of networks - returns raw Eero API response.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}` The data field may contain "networks" list or other formats.

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_networks`](/reference/client/networks/#get_networks)

### get_premium_status

```python
async def get_premium_status(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get Eero Plus/Eero Secure subscription status - returns raw Eero API response.

This returns the full network data which includes premium status information.
Downstream clients should extract premium_status, eero_plus, or premium_dns fields.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_premium_status`](/reference/client/networks/#get_premium_status)

### get_speed_tests

```python
async def get_speed_tests(
    network_id: str,
    *,
    limit: Optional[int] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get past speed test results - returns raw Eero API response.

GETs the network's `speedtest` link with the optional query
parameters the API accepts on this endpoint.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `limit`: Optional maximum number of results, sent as the `limit` query parameter. Omitted from the request when `None`.
- `start_time`: Optional window start, sent as the `startTime` query parameter. Omitted from the request when `None`.
- `end_time`: Optional window end, sent as the `endTime` query parameter. Omitted from the request when `None`.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `speedtest` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_speed_tests`](/reference/client/networks/#get_speed_tests)

### reboot_network

```python
async def reboot_network(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Every eero on the network restarts and all clients lose connectivity for minutes. A 200 means the request was accepted, not that the network has settled. Never wrap this in a retry loop.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Reboot the entire network - returns raw Eero API response.

Issues a POST with the two-character body `""` -- the shape the
API accepts for this parameterless operation -- to the network's
`reboot` link.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `reboot` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.reboot_network`](/reference/client/networks/#reboot_network)

### run_speed_test

```python
async def run_speed_test(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Run a speed test on the network - returns raw Eero API response.

Issues a POST with the two-character body `""` to the network's
`speedtest` link.

Live-verified on 2026-09-20: this write returned HTTP 202 with
`data: null`, and a new result appeared in `get_speed_tests`
about a minute later.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `speedtest` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.run_speed_test`](/reference/client/networks/#run_speed_test)

### set_guest_network

```python
async def set_guest_network(
    network_id: str,
    *,
    enabled: bool,
    name: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Enable or disable the guest network - returns raw Eero API response.

Issues a form-encoded PUT to the network's `guestnetwork` link
with the `enabled` field and, when supplied, the `name` field.
Use `set_guest_password` to set the guest network's password.

Live-verified on 2026-09-20: enabling and disabling the guest
network read back correctly and the guest name was unchanged. This
write disconnects guest clients while it takes effect -- read
`get_guest_network` first and skip the write when the stored state
already matches; never retry a failed write in a loop.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `enabled`: Whether to enable or disable the guest network.
- `name`: Optional new name for the guest network. Omitted from the request when `None`.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `guestnetwork` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If enabled is not a bool, or name is supplied but is not a non-empty string
- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_guest_network`](/reference/client/networks/#set_guest_network)

### set_guest_password

```python
async def set_guest_password(
    network_id: str,
    password: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Set the guest network's password - returns raw Eero API response.

Issues a form-encoded PUT (`password=<value>`) to the guest
network's own `password` link. The password value is never
logged.

Live-verified on 2026-09-20: the new password read back correctly.
This write disconnects guest clients while it takes effect -- never
retry a failed write in a loop.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `password`: The new guest network password.
- `parent`: The guest network's own cached envelope (as returned by `get_guest_network`), if the caller has one; when supplied and it carries a published `password` link, that link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If password is not a non-empty string
- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_guest_password`](/reference/client/networks/#set_guest_password)

### set_hide_5g

```python
async def set_hide_5g(network_id: str, enabled: bool) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Temporarily hide (pause) the network's 5 GHz band.

Enabling PUTs JSON `{"value": true}` to
`networks/{id}/temporary_flags/hide_5g`; disabling DELETEs that
resource. The flag is temporary: the API expires it on its own, and
the network envelope's `temporary_flags.hide_5g` carries the
current `value` and its expiration. The network envelope publishes
no link to this resource, so the path is built from the template.

This write disconnects 5 GHz clients while it takes effect -- never
retry a failed write in a loop.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `enabled`: `True` to hide 5 GHz, `False` to clear the flag.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If `enabled` is not a bool
- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_hide_5g`](/reference/client/networks/#set_hide_5g)

### set_network_name

```python
async def set_network_name(
    network_id: str,
    name: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Rename the network (SSID) - returns raw Eero API response.

Issues a form-encoded PUT (`name=<value>`) to the network's
`settings` link.

:::caution
This write disconnects clients while it takes effect. A JSON
write to the same path (`{"name": ...}`) was live-verified in
the past (issue [#43](https://github.com/fulviofreitas/eero-api/issues/43)); this form-encoded shape is adopted as the
API's declared form for the `settings` endpoint, but has not
itself been re-verified live.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `name`: The new network name.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If name is not a non-empty string
- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_network_name`](/reference/client/networks/#set_network_name)

### set_network_password

```python
async def set_network_password(
    network_id: str,
    password: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the network's Wi-Fi password - returns raw Eero API response.

Issues a form-encoded PUT (`password=<value>`) to the network's
`password` link. The password value is never logged; the field
name `password` is redacted by the secure logger by convention.

:::caution
This write disconnects clients while it takes effect, and has
not been confirmed against a live network. Follow the
read-compare-skip discipline and do not retry on failure.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `password`: The new Wi-Fi password.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `password` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If password is not a non-empty string
- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_network_password`](/reference/client/networks/#set_network_password)
