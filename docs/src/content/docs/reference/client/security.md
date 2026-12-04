---
title: "Security"
description: "EeroClient methods for Security (api.security): signatures, parameters, return values and side effects."
sidebar:
  order: 29
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.security`](/reference/domains/security/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`configure_security`](#configure_security) | Configure security | explicit or preferred |
| [`get_fast_transition`](#get_fast_transition) | Get the fast-transition setting (verified read) | explicit or preferred |
| [`get_security_settings`](#get_security_settings) | Get security settings | explicit or preferred |
| [`set_band_steering`](#set_band_steering) | Set band steering | explicit or preferred |
| [`set_fast_transition`](#set_fast_transition) | Set fast transition (unverified; may reboot the mesh) | explicit or preferred |
| [`set_ipv6`](#set_ipv6) | Set IPv6 | explicit or preferred |
| [`set_ipv6_upstream`](#set_ipv6_upstream) | Set upstream (WAN-side) IPv6 only | explicit or preferred |
| [`set_mlo_mode`](#set_mlo_mode) | Set multi-link operation mode (unverified; may reboot the mesh) | explicit or preferred |
| [`set_passpoint_enabled`](#set_passpoint_enabled) | Enable or disable Passpoint (unverified write) | explicit or preferred |
| [`set_proxied_nodes`](#set_proxied_nodes) | Enable or disable proxied nodes (unverified write) | explicit or preferred |
| [`set_upnp`](#set_upnp) | Set UPnP | explicit or preferred |
| [`set_wpa3`](#set_wpa3) | Set WPA3 | explicit or preferred |

## Reference

### configure_security

```python
async def configure_security(
    wpa3: Optional[bool] = None,
    band_steering: Optional[bool] = None,
    upnp: Optional[bool] = None,
    ipv6: Optional[bool] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
The wrapped `api.security.configure_security` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Configure security - returns raw Eero API response.

**Wraps:** [`api.security.configure_security`](/reference/domains/security/#configure_security)

### get_fast_transition

```python
async def get_fast_transition(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get the fast-transition setting - returns raw Eero API response (verified read).

**Wraps:** [`api.security.get_fast_transition`](/reference/domains/security/#get_fast_transition)

### get_security_settings

```python
async def get_security_settings(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get security settings - returns raw Eero API response.

**Wraps:** [`api.security.get_security_settings`](/reference/domains/security/#get_security_settings)

### set_band_steering

```python
async def set_band_steering(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
The wrapped `api.security.set_band_steering` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set band steering - returns raw Eero API response.

**Wraps:** [`api.security.set_band_steering`](/reference/domains/security/#set_band_steering)

### set_fast_transition

```python
async def set_fast_transition(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.security.set_fast_transition` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set fast transition - raw response (unverified; may reboot the mesh).

**Wraps:** [`api.security.set_fast_transition`](/reference/domains/security/#set_fast_transition)

### set_ipv6

```python
async def set_ipv6(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
The wrapped `api.security.set_ipv6` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set IPv6 - returns raw Eero API response.

**Wraps:** [`api.security.set_ipv6`](/reference/domains/security/#set_ipv6)

### set_ipv6_upstream

```python
async def set_ipv6_upstream(
    enabled: bool,
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
The wrapped `api.security.set_ipv6_upstream` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set upstream (WAN-side) IPv6 only - returns raw Eero API response.

Writes only `ipv6_upstream`, the upstream connectivity toggle; it is
not IPv6 DNS (see `set_custom_dns_ipv6`). `set_ipv6` and
`configure_security` with `ipv6=` write both the upstream and
downstream flags.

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

- `enabled`: True to enable upstream IPv6, False to disable
- `network_id`: ID of the network (uses preferred if None)
- `parent`: The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.security.set_ipv6_upstream`](/reference/domains/security/#set_ipv6_upstream)

### set_mlo_mode

```python
async def set_mlo_mode(
    mode: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
The wrapped `api.security.set_mlo_mode` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set multi-link operation mode - raw response (unverified; may reboot the mesh).

**Wraps:** [`api.security.set_mlo_mode`](/reference/domains/security/#set_mlo_mode)

### set_passpoint_enabled

```python
async def set_passpoint_enabled(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.security.set_passpoint_enabled` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Enable or disable Passpoint - returns raw Eero API response (unverified write).

**Wraps:** [`api.security.set_passpoint_enabled`](/reference/domains/security/#set_passpoint_enabled)

### set_proxied_nodes

```python
async def set_proxied_nodes(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.security.set_proxied_nodes` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Enable or disable proxied nodes - returns raw Eero API response (unverified write).

**Wraps:** [`api.security.set_proxied_nodes`](/reference/domains/security/#set_proxied_nodes)

### set_upnp

```python
async def set_upnp(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
The wrapped `api.security.set_upnp` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set UPnP - returns raw Eero API response.

**Wraps:** [`api.security.set_upnp`](/reference/domains/security/#set_upnp)

### set_wpa3

```python
async def set_wpa3(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
The wrapped `api.security.set_wpa3` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set WPA3 - returns raw Eero API response.

**Wraps:** [`api.security.set_wpa3`](/reference/domains/security/#set_wpa3)
