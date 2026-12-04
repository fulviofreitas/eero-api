---
title: "networks — NetworksAPI"
description: "NetworksAPI (api.networks) methods that list and read networks, and change names, passwords, the guest network, speed tests, and reboots, with signatures, parameters, return values, and side effects."
sidebar:
  label: "networks"
  order: 20
---

Access `NetworksAPI` as `api.networks` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/networks/).

## Methods

| Method | Description |
|---|---|
| [`clear_guest_password`](#clear_guest_password) | Clear the guest network's password. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`clear_network_password`](#clear_network_password) | Clear the network's Wi-Fi password. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_guest_network`](#get_guest_network) | Get guest network configuration. |
| [`get_network`](#get_network) | Get network information. |
| [`get_networks`](#get_networks) | Get list of networks. |
| [`get_premium_status`](#get_premium_status) | Get Eero Plus/Eero Secure subscription status. |
| [`get_speed_tests`](#get_speed_tests) | Get past speed test results. |
| [`reboot_network`](#reboot_network) | Reboot the entire network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`run_speed_test`](#run_speed_test) | Run a speed test on the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`set_guest_network`](#set_guest_network) | Enable or disable the guest network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`set_guest_password`](#set_guest_password) | Set the guest network's password. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`set_hide_5g`](#set_hide_5g) | Temporarily hide (pause) the network's 5 GHz band. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_network_name`](#set_network_name) | Rename the network (SSID). <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_network_password`](#set_network_password) | Set the network's Wi-Fi password. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### clear_guest_password

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Clear the guest network's password.

```python
async def clear_guest_password(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The guest network's own cached envelope (as returned by `get_guest_network`), if the caller has one; when supplied and it carries a published `password` link, that link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a DELETE to the guest network's own `password` link.

Live-verified on 2026-09-20: clearing and restoring the guest password both read back correctly. This write disconnects guest clients while it takes effect — never retry a failed write in a loop.

Called by [`EeroClient.clear_guest_password`](/reference/client/networks/#clear_guest_password).

### clear_network_password

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Clear the network's Wi-Fi password.

```python
async def clear_network_password(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `password` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a DELETE to the network's `password` link.

**Warning:** This write disconnects clients while it takes effect, and has not been confirmed against a live network. Follow the read-compare-skip discipline and do not retry on failure.

Called by [`EeroClient.clear_network_password`](/reference/client/networks/#clear_network_password).

### get_guest_network

Get guest network configuration.

```python
async def get_guest_network(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `guestnetwork` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs the network's `guestnetwork` link.

Called by [`EeroClient.get_guest_network`](/reference/client/networks/#get_guest_network).

### get_network

Get network information.

```python
async def get_network(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.get_network`](/reference/client/networks/#get_network).

### get_networks

Get list of networks.

```python
async def get_networks() -> Dict[str, Any]: ...
```

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}` The data field may contain "networks" list or other formats.

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.get_networks`](/reference/client/networks/#get_networks).

### get_premium_status

Get Eero Plus/Eero Secure subscription status.

```python
async def get_premium_status(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

This returns the full network data which includes premium status information. Downstream clients should extract premium_status, eero_plus, or premium_dns fields.

Called by [`EeroClient.get_premium_status`](/reference/client/networks/#get_premium_status).

### get_speed_tests

Get past speed test results.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `limit` | `Optional[int]` | `None` | Optional maximum number of results, sent as the `limit` query parameter. Omitted from the request when `None`. Keyword-only. |
| `start_time` | `Optional[str]` | `None` | Optional window start, sent as the `startTime` query parameter. Omitted from the request when `None`. Keyword-only. |
| `end_time` | `Optional[str]` | `None` | Optional window end, sent as the `endTime` query parameter. Omitted from the request when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `speedtest` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs the network's `speedtest` link with the optional query parameters the API accepts on this endpoint.

Called by [`EeroClient.get_speed_tests`](/reference/client/networks/#get_speed_tests).

### reboot_network

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Reboot the entire network.

```python
async def reboot_network(
    network_id: str,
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
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `reboot` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a POST with the two-character body `""` — the shape the API accepts for this parameterless operation — to the network's `reboot` link.

Called by [`EeroClient.reboot_network`](/reference/client/networks/#reboot_network).

### run_speed_test

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Run a speed test on the network.

```python
async def run_speed_test(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `speedtest` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a POST with the two-character body `""` to the network's `speedtest` link.

Live-verified on 2026-09-20: this write returned HTTP 202 with `data: null`, and a new result appeared in `get_speed_tests` about a minute later.

Called by [`EeroClient.run_speed_test`](/reference/client/networks/#run_speed_test).

### set_guest_network

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Enable or disable the guest network.

```python
async def set_guest_network(
    network_id: str,
    *,
    enabled: bool,
    name: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | Whether to enable or disable the guest network. Keyword-only. |
| `name` | `Optional[str]` | `None` | Optional new name for the guest network. Omitted from the request when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `guestnetwork` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If enabled is not a bool, or name is supplied but is not a non-empty string
- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a form-encoded PUT to the network's `guestnetwork` link with the `enabled` field and, when supplied, the `name` field. Use `set_guest_password` to set the guest network's password.

Live-verified on 2026-09-20: enabling and disabling the guest network read back correctly and the guest name was unchanged. This write disconnects guest clients while it takes effect — read `get_guest_network` first and skip the write when the stored state already matches; never retry a failed write in a loop.

Called by [`EeroClient.set_guest_network`](/reference/client/networks/#set_guest_network).

### set_guest_password

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Set the guest network's password.

```python
async def set_guest_password(
    network_id: str,
    password: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `password` | `str` | Required | The new guest network password. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The guest network's own cached envelope (as returned by `get_guest_network`), if the caller has one; when supplied and it carries a published `password` link, that link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If password is not a non-empty string
- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a form-encoded PUT (`password=<value>`) to the guest network's own `password` link. The password value is never logged.

Live-verified on 2026-09-20: the new password read back correctly. This write disconnects guest clients while it takes effect — never retry a failed write in a loop.

Called by [`EeroClient.set_guest_password`](/reference/client/networks/#set_guest_password).

### set_hide_5g

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Temporarily hide (pause) the network's 5 GHz band.

```python
async def set_hide_5g(
    network_id: str,
    enabled: bool,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | `True` to hide 5 GHz, `False` to clear the flag. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If `enabled` is not a bool
- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Enabling PUTs JSON `{"value": true}` to `networks/{id}/temporary_flags/hide_5g`; disabling DELETEs that resource. The flag is temporary: the API expires it on its own, and the network envelope's `temporary_flags.hide_5g` carries the current `value` and its expiration. The network envelope publishes no link to this resource, so the path is built from the template.

This write disconnects 5 GHz clients while it takes effect — never retry a failed write in a loop.

Called by [`EeroClient.set_hide_5g`](/reference/client/networks/#set_hide_5g).

### set_network_name

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Rename the network (SSID).

```python
async def set_network_name(
    network_id: str,
    name: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `name` | `str` | Required | The new network name. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If name is not a non-empty string
- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a form-encoded PUT (`name=<value>`) to the network's `settings` link.

**Warning:** This write disconnects clients while it takes effect. A JSON write to the same path (`{"name": ...}`) was live-verified in the past (issue [#43](https://github.com/fulviofreitas/eero-api/issues/43)); this form-encoded shape is adopted as the API's declared form for the `settings` endpoint, but has not itself been re-verified live.

Called by [`EeroClient.set_network_name`](/reference/client/networks/#set_network_name).

### set_network_password

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the network's Wi-Fi password.

```python
async def set_network_password(
    network_id: str,
    password: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `password` | `str` | Required | The new Wi-Fi password. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `password` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If password is not a non-empty string
- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a form-encoded PUT (`password=<value>`) to the network's `password` link. The password value is never logged; the field name `password` is redacted by the secure logger by convention.

**Warning:** This write disconnects clients while it takes effect, and has not been confirmed against a live network. Follow the read-compare-skip discipline and do not retry on failure.

Called by [`EeroClient.set_network_password`](/reference/client/networks/#set_network_password).
