---
title: "security — SecurityAPI"
description: "SecurityAPI (api.security) methods that read security settings and set WPA3, band steering, UPnP, IPv6, MLO, fast transition, and related options, with signatures, parameters, return values, and side effects."
sidebar:
  label: "security"
  order: 29
---

Access `SecurityAPI` as `api.security` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/security/).

## Methods

| Method | Description |
|---|---|
| [`configure_security`](#configure_security) | Configure multiple security settings at once. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_fast_transition`](#get_fast_transition) | Get the network's 802.11r fast-transition setting. |
| [`get_security_settings`](#get_security_settings) | Get security settings for a network. |
| [`set_band_steering`](#set_band_steering) | Enable or disable band steering. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_fast_transition`](#set_fast_transition) | Set the network's 802.11r fast-transition setting. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`set_ipv6`](#set_ipv6) | Enable or disable IPv6. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_ipv6_upstream`](#set_ipv6_upstream) | Enable or disable IPv6 on the upstream (WAN) side only. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_mlo_mode`](#set_mlo_mode) | Set the network's MLO (Multi-Link Operation) mode. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_passpoint_enabled`](#set_passpoint_enabled) | Enable or disable Passpoint. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_proxied_nodes`](#set_proxied_nodes) | Enable or disable proxied nodes. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_upnp`](#set_upnp) | Enable or disable UPnP (Universal Plug and Play). <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_wpa3`](#set_wpa3) | Enable or disable WPA3 encryption. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### configure_security

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Configure multiple security settings at once.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `wpa3` | `Optional[bool]` | `None` | Enable/disable WPA3. |
| `band_steering` | `Optional[bool]` | `None` | Enable/disable band steering. |
| `upnp` | `Optional[bool]` | `None` | Enable/disable UPnP. |
| `ipv6` | `Optional[bool]` | `None` | Enable/disable IPv6. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

`ipv6` writes both `ipv6_upstream` and `ipv6_downstream`; use `set_ipv6_upstream` to change the upstream flag alone.

**Warning:** This is a settings-class write. Its side effects have not been confirmed against a live network, and the DNS write on the sibling `networks/{id}/settings` endpoint is confirmed to reboot every eero on the mesh. Treat this write as capable of doing the same: read the current configuration first, skip the write when it already matches, and never retry a failed write in a loop.

Called by [`EeroClient.configure_security`](/reference/client/security/#configure_security).

### get_fast_transition

Get the network's 802.11r fast-transition setting.

```python
async def get_fast_transition(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `fast_transition` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs the network's `fast_transition` sub-resource. This is a verified read.

Called by [`EeroClient.get_fast_transition`](/reference/client/security/#get_fast_transition).

### get_security_settings

Get security settings for a network.

```python
async def get_security_settings(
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

Security settings are included in the network data. Look for fields like: wpa3, band_steering, upnp, ipv6_upstream, ipv6_downstream, thread, etc.

Called by [`EeroClient.get_security_settings`](/reference/client/security/#get_security_settings).

### set_band_steering

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable or disable band steering.

```python
async def set_band_steering(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | True to enable band steering, False to disable. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Band steering automatically moves devices to the optimal frequency band (2.4GHz or 5GHz) for better performance.

**Warning:** This is a settings-class write. Its side effects have not been confirmed against a live network, and the DNS write on the sibling `networks/{id}/settings` endpoint is confirmed to reboot every eero on the mesh. Treat this write as capable of doing the same: read the current configuration first, skip the write when it already matches, and never retry a failed write in a loop.

Called by [`EeroClient.set_band_steering`](/reference/client/security/#set_band_steering).

### set_fast_transition

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Set the network's 802.11r fast-transition setting.

```python
async def set_fast_transition(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | True to enable fast transition, False to disable. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `fast_transition` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `fast_transition` sub-resource with `{"fast_transition": bool}`.

**Note:** Live-verified 2026-12-30 by read-back on one network: true and false both matched. No restart was seen in that test, which watched for about ten minutes with fast transition on and five minutes after the restore. That isn't a guarantee for other networks. Follow the read-compare-skip discipline: read `get_fast_transition` first, and only issue this write when the stored value differs from the desired one. Never retry a failed write in a loop.

Called by [`EeroClient.set_fast_transition`](/reference/client/security/#set_fast_transition).

### set_ipv6

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable or disable IPv6.

```python
async def set_ipv6(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | True to enable IPv6, False to disable. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Writes both `ipv6_upstream` and `ipv6_downstream`; use `set_ipv6_upstream` to change the upstream flag alone.

**Warning:** This is a settings-class write. Its side effects have not been confirmed against a live network, and the DNS write on the sibling `networks/{id}/settings` endpoint is confirmed to reboot every eero on the mesh. Treat this write as capable of doing the same: read the current configuration first, skip the write when it already matches, and never retry a failed write in a loop.

Called by [`EeroClient.set_ipv6`](/reference/client/security/#set_ipv6).

### set_ipv6_upstream

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable or disable IPv6 on the upstream (WAN) side only.

```python
async def set_ipv6_upstream(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | True to enable upstream IPv6, False to disable. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

This is the upstream connectivity toggle, not IPv6 DNS. `set_ipv6` writes both `ipv6_upstream` and `ipv6_downstream`, and `configure_security` with `ipv6=` does the same; this method writes only `ipv6_upstream` and leaves `ipv6_downstream` untouched.

**Warning:** This is a settings-class write. Its side effects have not been confirmed against a live network, and the DNS write on the sibling `networks/{id}/settings` endpoint is confirmed to reboot every eero on the mesh. Treat this write as capable of doing the same: read the current configuration first, skip the write when it already matches, and never retry a failed write in a loop.

Called by [`EeroClient.set_ipv6_upstream`](/reference/client/security/#set_ipv6_upstream).

### set_mlo_mode

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the network's MLO (Multi-Link Operation) mode.

```python
async def set_mlo_mode(
    network_id: str,
    mode: str,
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
| `mode` | `str` | Required | `"disabled"`, `"single"`, or `"multi"`. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `mlo_mode` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `mode` is not a declared MLO mode
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `mlo_mode` sub-resource with `{"mlo_mode": ...}`.

**Warning:** This write restarts every eero on the network. Read the current configuration first, skip the write when it already matches, and never retry a failed write in a loop. The "unverified write" tag means that the method still logs a warning before it sends the request, as the DNS writes do.

Live-verified 2026-12-30 by read-back on one network (two eero Max 7 and two eero Pro 6, all wired, firmware v7.18.4-306): `"disabled"` to `"multi"` and back both matched within seconds, and each write restarted all four eeros. The eeros left green status within seconds, internet access was down for about one minute, and client counts were back to normal by the end of each watch.

`"single"` was refused with HTTP 400 while the mode was `"disabled"`; the value didn't change and nothing restarted. The reason wasn't captured, and `"single"` might work on other networks.

Called by [`EeroClient.set_mlo_mode`](/reference/client/security/#set_mlo_mode).

### set_passpoint_enabled

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable or disable Passpoint.

```python
async def set_passpoint_enabled(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | True to enable Passpoint, False to disable. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `passpoint` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `passpoint/enabled` sub-resource with `{"enabled": bool}`.

Called by [`EeroClient.set_passpoint_enabled`](/reference/client/security/#set_passpoint_enabled).

### set_proxied_nodes

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable or disable proxied nodes.

```python
async def set_proxied_nodes(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | True to enable proxied nodes, False to disable. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `proxied_nodes` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `proxied_nodes` sub-resource with `{"enabled": bool}`.

Called by [`EeroClient.set_proxied_nodes`](/reference/client/security/#set_proxied_nodes).

### set_upnp

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable or disable UPnP (Universal Plug and Play).

```python
async def set_upnp(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | True to enable UPnP, False to disable. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

UPnP allows devices to automatically configure port forwarding. Disabling can improve security but may break some applications.

**Warning:** This is a settings-class write. Its side effects have not been confirmed against a live network, and the DNS write on the sibling `networks/{id}/settings` endpoint is confirmed to reboot every eero on the mesh. Treat this write as capable of doing the same: read the current configuration first, skip the write when it already matches, and never retry a failed write in a loop.

Called by [`EeroClient.set_upnp`](/reference/client/security/#set_upnp).

### set_wpa3

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable or disable WPA3 encryption.

```python
async def set_wpa3(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | True to enable WPA3, False to use WPA2. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Note: This may require a network restart to take effect. Not all devices support WPA3 - older devices may lose connectivity.

**Warning:** This is a settings-class write. Its side effects have not been confirmed against a live network, and the DNS write on the sibling `networks/{id}/settings` endpoint is confirmed to reboot every eero on the mesh. Treat this write as capable of doing the same: read the current configuration first, skip the write when it already matches, and never retry a failed write in a loop.

Called by [`EeroClient.set_wpa3`](/reference/client/security/#set_wpa3).
