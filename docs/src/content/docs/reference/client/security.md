---
title: "Security"
description: "EeroClient methods that read security settings and set WPA3, band steering, UPnP, IPv6, MLO, fast transition, and related options, with signatures, parameters, return values, and side effects."
sidebar:
  order: 29
---

These are `EeroClient` methods that wrap [`api.security`](/reference/domains/security/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`configure_security`](#configure_security) | Configure security. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_fast_transition`](#get_fast_transition) | Get the fast-transition setting (verified read). |
| [`get_security_settings`](#get_security_settings) | Get security settings. |
| [`set_band_steering`](#set_band_steering) | Set band steering. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_fast_transition`](#set_fast_transition) | Set fast transition. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`set_ipv6`](#set_ipv6) | Set IPv6. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_ipv6_upstream`](#set_ipv6_upstream) | Set upstream (WAN-side) IPv6 only. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_mlo_mode`](#set_mlo_mode) | Set multi-link operation mode. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_passpoint_enabled`](#set_passpoint_enabled) | Enable or disable Passpoint. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_proxied_nodes`](#set_proxied_nodes) | Enable or disable proxied nodes. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_upnp`](#set_upnp) | Set UPnP. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_wpa3`](#set_wpa3) | Set WPA3. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### configure_security

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Configure security.

```python
async def configure_security(
    wpa3: Optional[bool] = None,
    band_steering: Optional[bool] = None,
    upnp: Optional[bool] = None,
    ipv6: Optional[bool] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `wpa3` | `Optional[bool]` | `None` | Enable/disable WPA3. |
| `band_steering` | `Optional[bool]` | `None` | Enable/disable band steering. |
| `upnp` | `Optional[bool]` | `None` | Enable/disable UPnP. |
| `ipv6` | `Optional[bool]` | `None` | Enable/disable IPv6. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.security.configure_security`](/reference/domains/security/#configure_security).

### get_fast_transition

Get the fast-transition setting (verified read).

```python
async def get_fast_transition(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.security.get_fast_transition`](/reference/domains/security/#get_fast_transition).

### get_security_settings

Get security settings.

```python
async def get_security_settings(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.security.get_security_settings`](/reference/domains/security/#get_security_settings).

### set_band_steering

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set band steering.

```python
async def set_band_steering(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | True to enable band steering, False to disable. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.security.set_band_steering`](/reference/domains/security/#set_band_steering).

### set_fast_transition

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Set fast transition.

```python
async def set_fast_transition(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | True to enable fast transition, False to disable. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Note:** Live-verified 2026-12-30 by read-back on one network: true and false both matched. No restart was seen in that test, which watched for about ten minutes with fast transition on and five minutes after the restore. That isn't a guarantee for other networks. Follow the read-compare-skip discipline: read `get_fast_transition` first, and only issue this write when the stored value differs from the desired one. Never retry a failed write in a loop.

Wraps [`api.security.set_fast_transition`](/reference/domains/security/#set_fast_transition).

### set_ipv6

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set IPv6.

```python
async def set_ipv6(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | True to enable IPv6, False to disable. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.security.set_ipv6`](/reference/domains/security/#set_ipv6).

### set_ipv6_upstream

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set upstream (WAN-side) IPv6 only.

```python
async def set_ipv6_upstream(
    enabled: bool,
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | True to enable upstream IPv6, False to disable. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

Writes only `ipv6_upstream`, the upstream connectivity toggle; it is not IPv6 DNS (see `set_custom_dns_ipv6`). `set_ipv6` and `configure_security` with `ipv6=` write both the upstream and downstream flags.

**Warning:** This is a settings-class write. Its side effects have not been confirmed against a live network, and the DNS write on the sibling `networks/{id}/settings` endpoint is confirmed to reboot every eero on the mesh. Treat this write as capable of doing the same: read the current configuration first, skip the write when it already matches, and never retry a failed write in a loop.

Wraps [`api.security.set_ipv6_upstream`](/reference/domains/security/#set_ipv6_upstream).

### set_mlo_mode

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set multi-link operation mode.

```python
async def set_mlo_mode(
    mode: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::danger[Restarts the mesh]
Every eero on the network restarts and connected clients disconnect. Make the write conditional on the current state and never retry it in a loop; see [Network settings](/guides/network-settings/).
:::

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `mode` | `str` | Required | `"disabled"`, `"single"`, or `"multi"`. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Warning:** This write restarts every eero on the network. Read the current configuration first, skip the write when it already matches, and never retry a failed write in a loop. The "unverified write" tag means that the method still logs a warning before it sends the request, as the DNS writes do.

Live-verified 2026-12-30 by read-back on one network (two eero Max 7 and two eero Pro 6, all wired, firmware v7.18.4-306): `"disabled"` to `"multi"` and back both matched within seconds, and each write restarted all four eeros. The eeros left green status within seconds, internet access was down for about one minute, and client counts were back to normal by the end of each watch.

`"single"` was refused with HTTP 400 while the mode was `"disabled"`; the value didn't change and nothing restarted. The reason wasn't captured, and `"single"` might work on other networks.

Wraps [`api.security.set_mlo_mode`](/reference/domains/security/#set_mlo_mode).

### set_passpoint_enabled

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable or disable Passpoint.

```python
async def set_passpoint_enabled(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | True to enable Passpoint, False to disable. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.security.set_passpoint_enabled`](/reference/domains/security/#set_passpoint_enabled).

### set_proxied_nodes

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable or disable proxied nodes.

```python
async def set_proxied_nodes(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | True to enable proxied nodes, False to disable. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.security.set_proxied_nodes`](/reference/domains/security/#set_proxied_nodes).

### set_upnp

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set UPnP.

```python
async def set_upnp(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | True to enable UPnP, False to disable. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.security.set_upnp`](/reference/domains/security/#set_upnp).

### set_wpa3

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set WPA3.

```python
async def set_wpa3(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | True to enable WPA3, False to use WPA2. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.security.set_wpa3`](/reference/domains/security/#set_wpa3).
