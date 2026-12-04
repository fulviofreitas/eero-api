---
title: "security — SecurityAPI"
description: "Security Settings API for Eero: the 12 public members of SecurityAPI (api.security)."
sidebar:
  label: "security"
  order: 29
---

`SecurityAPI` is reached as `api.security` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `SecurityAPI` |
| Module | `eero.api.security` |
| Access | `api.security` |

## Class docstring

Security Settings API for Eero.

Manages security-related network settings including WPA3,
band steering, UPnP, and firewall settings.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`configure_security`](#configure_security) | async | Configure multiple security settings at once |
| [`get_fast_transition`](#get_fast_transition) | async | Get the network's 802.11r fast-transition setting |
| [`get_security_settings`](#get_security_settings) | async | Get security settings for a network |
| [`set_band_steering`](#set_band_steering) | async | Enable or disable band steering |
| [`set_fast_transition`](#set_fast_transition) | async | Set the network's 802.11r fast-transition setting |
| [`set_ipv6`](#set_ipv6) | async | Enable or disable IPv6 |
| [`set_ipv6_upstream`](#set_ipv6_upstream) | async | Enable or disable IPv6 on the upstream (WAN) side only |
| [`set_mlo_mode`](#set_mlo_mode) | async | Set the network's MLO (Multi-Link Operation) mode |
| [`set_passpoint_enabled`](#set_passpoint_enabled) | async | Enable or disable Passpoint |
| [`set_proxied_nodes`](#set_proxied_nodes) | async | Enable or disable proxied nodes |
| [`set_upnp`](#set_upnp) | async | Enable or disable UPnP (Universal Plug and Play) |
| [`set_wpa3`](#set_wpa3) | async | Enable or disable WPA3 encryption |

## Reference

### configure_security

```python
async def configure_security(
    network_id: str,
    wpa3: Optional[bool] = None,
    band_steering: Optional[bool] = None,
    upnp: Optional[bool] = None,
    ipv6: Optional[bool] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Configure multiple security settings at once - returns raw Eero API response.

`ipv6` writes both `ipv6_upstream` and `ipv6_downstream`; use
`set_ipv6_upstream` to change the upstream flag alone.

:::caution
This is a settings-class write. Its side effects have not been
confirmed against a live network, and the DNS write on the
sibling `networks/{id}/settings` endpoint is confirmed to
reboot every eero on the mesh. Treat this write as capable of
doing the same: read the current configuration first, skip the
write when it already matches, and never retry a failed write
in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `wpa3`: Enable/disable WPA3
- `band_steering`: Enable/disable band steering
- `upnp`: Enable/disable UPnP
- `ipv6`: Enable/disable IPv6
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.configure_security`](/reference/client/security/#configure_security)

### get_fast_transition

```python
async def get_fast_transition(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get the network's 802.11r fast-transition setting - returns raw Eero API response.

GETs the network's `fast_transition` sub-resource. This is a
verified read.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `fast_transition` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_fast_transition`](/reference/client/security/#get_fast_transition)

### get_security_settings

```python
async def get_security_settings(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get security settings for a network - returns raw Eero API response.

Security settings are included in the network data. Look for fields like:
wpa3, band_steering, upnp, ipv6_upstream, ipv6_downstream, thread, etc.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_security_settings`](/reference/client/security/#get_security_settings)

### set_band_steering

```python
async def set_band_steering(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Enable or disable band steering - returns raw Eero API response.

Band steering automatically moves devices to the optimal
frequency band (2.4GHz or 5GHz) for better performance.

:::caution
This is a settings-class write. Its side effects have not been
confirmed against a live network, and the DNS write on the
sibling `networks/{id}/settings` endpoint is confirmed to
reboot every eero on the mesh. Treat this write as capable of
doing the same: read the current configuration first, skip the
write when it already matches, and never retry a failed write
in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `enabled`: True to enable band steering, False to disable
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_band_steering`](/reference/client/security/#set_band_steering)

### set_fast_transition

```python
async def set_fast_transition(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the network's 802.11r fast-transition setting - returns raw Eero API response.

Issues a JSON PUT to the network's `fast_transition` sub-resource
with `{"fast_transition": bool}`.

:::caution
This write has not been confirmed against a live network. Follow
the read-compare-skip discipline: read `get_fast_transition`
first, and only issue this write when the stored value differs
from the desired one. Never retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `enabled`: True to enable fast transition, False to disable.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `fast_transition` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_fast_transition`](/reference/client/security/#set_fast_transition)

### set_ipv6

```python
async def set_ipv6(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Enable or disable IPv6 - returns raw Eero API response.

Writes both `ipv6_upstream` and `ipv6_downstream`; use
`set_ipv6_upstream` to change the upstream flag alone.

:::caution
This is a settings-class write. Its side effects have not been
confirmed against a live network, and the DNS write on the
sibling `networks/{id}/settings` endpoint is confirmed to
reboot every eero on the mesh. Treat this write as capable of
doing the same: read the current configuration first, skip the
write when it already matches, and never retry a failed write
in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `enabled`: True to enable IPv6, False to disable
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_ipv6`](/reference/client/security/#set_ipv6)

### set_ipv6_upstream

```python
async def set_ipv6_upstream(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Enable or disable IPv6 on the upstream (WAN) side only - returns raw Eero API response.

This is the upstream connectivity toggle, not IPv6 DNS. `set_ipv6`
writes both `ipv6_upstream` and `ipv6_downstream`, and
`configure_security` with `ipv6=` does the same; this method
writes only `ipv6_upstream` and leaves `ipv6_downstream`
untouched.

:::caution
This is a settings-class write. Its side effects have not been
confirmed against a live network, and the DNS write on the
sibling `networks/{id}/settings` endpoint is confirmed to
reboot every eero on the mesh. Treat this write as capable of
doing the same: read the current configuration first, skip the
write when it already matches, and never retry a failed write
in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `enabled`: True to enable upstream IPv6, False to disable
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_ipv6_upstream`](/reference/client/security/#set_ipv6_upstream)

### set_mlo_mode

```python
async def set_mlo_mode(
    network_id: str,
    mode: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the network's MLO (Multi-Link Operation) mode - returns raw Eero API response.

Issues a JSON PUT to the network's `mlo_mode` sub-resource with
`{"mlo_mode": ...}`.

:::caution
This is a settings-class write. Its side effects have not been
confirmed against a live network, and the DNS write on the
sibling `networks/{id}/settings` endpoint is confirmed to
reboot every eero on the mesh. Treat this write as capable of
doing the same: read the current configuration first, skip the
write when it already matches, and never retry a failed write
in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `mode`: `"disabled"`, `"single"`, or `"multi"`.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `mlo_mode` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `mode` is not a declared MLO mode
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_mlo_mode`](/reference/client/security/#set_mlo_mode)

### set_passpoint_enabled

```python
async def set_passpoint_enabled(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Enable or disable Passpoint - returns raw Eero API response.

Issues a JSON PUT to the network's `passpoint/enabled`
sub-resource with `{"enabled": bool}`.

:::caution
This write has not been confirmed against a live network. Never
retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `enabled`: True to enable Passpoint, False to disable.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `passpoint` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_passpoint_enabled`](/reference/client/security/#set_passpoint_enabled)

### set_proxied_nodes

```python
async def set_proxied_nodes(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Enable or disable proxied nodes - returns raw Eero API response.

Issues a JSON PUT to the network's `proxied_nodes` sub-resource
with `{"enabled": bool}`.

:::caution
This write has not been confirmed against a live network. Never
retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `enabled`: True to enable proxied nodes, False to disable.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `proxied_nodes` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_proxied_nodes`](/reference/client/security/#set_proxied_nodes)

### set_upnp

```python
async def set_upnp(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Enable or disable UPnP (Universal Plug and Play) - returns raw Eero API response.

UPnP allows devices to automatically configure port forwarding.
Disabling can improve security but may break some applications.

:::caution
This is a settings-class write. Its side effects have not been
confirmed against a live network, and the DNS write on the
sibling `networks/{id}/settings` endpoint is confirmed to
reboot every eero on the mesh. Treat this write as capable of
doing the same: read the current configuration first, skip the
write when it already matches, and never retry a failed write
in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `enabled`: True to enable UPnP, False to disable
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_upnp`](/reference/client/security/#set_upnp)

### set_wpa3

```python
async def set_wpa3(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Enable or disable WPA3 encryption - returns raw Eero API response.

**Note:** This may require a network restart to take effect.
Not all devices support WPA3 - older devices may lose connectivity.

:::caution
This is a settings-class write. Its side effects have not been
confirmed against a live network, and the DNS write on the
sibling `networks/{id}/settings` endpoint is confirmed to
reboot every eero on the mesh. Treat this write as capable of
doing the same: read the current configuration first, skip the
write when it already matches, and never retry a failed write
in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `enabled`: True to enable WPA3, False to use WPA2
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_wpa3`](/reference/client/security/#set_wpa3)
