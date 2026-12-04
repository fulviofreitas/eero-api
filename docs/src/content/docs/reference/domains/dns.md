---
title: "dns — DnsAPI"
description: "DnsAPI (api.dns) methods that read DNS settings and set custom IPv4 and IPv6 servers, DNS caching, and the DNS mode, with signatures, parameters, return values, and side effects."
sidebar:
  label: "dns"
  order: 12
---

Access `DnsAPI` as `api.dns` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/dns/).

## Methods

| Method | Description |
|---|---|
| [`clear_custom_dns`](#clear_custom_dns) | Switch DNS back to automatic. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_dns_settings`](#get_dns_settings) | Get DNS configuration for a network. |
| [`set_custom_dns`](#set_custom_dns) | Set custom DNS servers from a mixed list. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_custom_dns_ipv4`](#set_custom_dns_ipv4) | Set the IPv4 custom DNS servers, leaving IPv6 untouched. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_custom_dns_ipv6`](#set_custom_dns_ipv6) | Set the IPv6 custom DNS servers, leaving IPv4 untouched. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_dns_caching`](#set_dns_caching) | Enable or disable DNS caching. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_dns_mode`](#set_dns_mode) | Set DNS mode for the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### clear_custom_dns

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Switch DNS back to automatic.

```python
async def clear_custom_dns(
    network_id: str,
    family: Optional[str] = None,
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
| `network_id` | `str` | Required | ID of the network. |
| `family` | `Optional[str]` | `None` | "ipv4" or "ipv6" to clear a single family, or None (the default) to switch both to automatic. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If family is not "ipv4", "ipv6", or None
- `EeroAPIException`: If the API returns an error

This is non-destructive: the API retains the configured servers rather than discarding them, mirroring the eero app's "ISP DNS (Default)" option. Live-verified on 2026-09-12 — a mode-only write to `automatic` left `dns.custom.ips` intact, and `set_dns_mode("custom")` with no servers brought them straight back.

To re-enable the stored servers, call `set_dns_mode` with `mode="custom"` and no `custom_servers`.

Called by [`EeroClient.clear_custom_dns`](/reference/client/dns/#clear_custom_dns).

### get_dns_settings

Get DNS configuration for a network.

```python
async def get_dns_settings(network_id: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

DNS settings are part of the network resource. The relevant paths are:

- `data.dns.mode` — "custom" or "automatic" (the IPv4 selector)
- `data.dns.custom.ips` — configured IPv4 servers, retained even when the mode is "automatic"
- `data.dns.parent.ips` — the ISP-provided upstream resolvers
- `data.dns.caching` — DNS caching on/off
- `data.ipv6.name_servers.mode` — the IPv6 selector
- `data.ipv6.name_servers.custom` — configured IPv6 servers, stored in fully expanded form (`2606:4700:4700:0:0:0:0:1111`)

Called by [`EeroClient.get_dns_settings`](/reference/client/dns/#get_dns_settings).

### set_custom_dns

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set custom DNS servers from a mixed list.

```python
async def set_custom_dns(
    network_id: str,
    dns_servers: List[str],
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
| `network_id` | `str` | Required | ID of the network. |
| `dns_servers` | `List[str]` | Required | DNS server IPs, at most MAX_DNS_SERVERS_PER_FAMILY per address family. e.g. ["1.1.1.1", "1.0.0.1", "2606:4700:4700::1111"]. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response from the final write: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If an entry is not a valid IP literal, or a family exceeds MAX_DNS_SERVERS_PER_FAMILY
- `EeroAPIException`: If the API returns an error

The list may contain IPv4 and/or IPv6 literals. They are partitioned by family, and each family that is represented is written to its own field and switched to custom mode. **A family not represented in the list is left untouched** — an IPv4-only list does not alter IPv6, and vice versa. Use `clear_custom_dns` to switch a family back to automatic.

To address a single family explicitly, prefer `set_custom_dns_ipv4` or `set_custom_dns_ipv6`.

Called by [`EeroClient.set_custom_dns`](/reference/client/dns/#set_custom_dns).

### set_custom_dns_ipv4

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the IPv4 custom DNS servers, leaving IPv6 untouched.

```python
async def set_custom_dns_ipv4(
    network_id: str,
    dns_servers: List[str],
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
| `network_id` | `str` | Required | ID of the network. |
| `dns_servers` | `List[str]` | Required | IPv4 server IPs, at most MAX_DNS_SERVERS_PER_FAMILY. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If an entry is not a valid IPv4 literal, or the list exceeds MAX_DNS_SERVERS_PER_FAMILY
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.set_custom_dns_ipv4`](/reference/client/dns/#set_custom_dns_ipv4).

### set_custom_dns_ipv6

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the IPv6 custom DNS servers, leaving IPv4 untouched.

```python
async def set_custom_dns_ipv6(
    network_id: str,
    dns_servers: List[str],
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
| `network_id` | `str` | Required | ID of the network. |
| `dns_servers` | `List[str]` | Required | IPv6 server IPs, at most MAX_DNS_SERVERS_PER_FAMILY. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If an entry is not a valid IPv6 literal, or the list exceeds MAX_DNS_SERVERS_PER_FAMILY
- `EeroAPIException`: If the API returns an error

Note: the API stores IPv6 addresses in fully expanded form, so a value written as `2606:4700:4700::1111` reads back as `2606:4700:4700:0:0:0:0:1111`. Compare via `ipaddress.IPv6Address`, never by string equality.

Called by [`EeroClient.set_custom_dns_ipv6`](/reference/client/dns/#set_custom_dns_ipv6).

### set_dns_caching

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable or disable DNS caching.

```python
async def set_dns_caching(
    network_id: str,
    enabled: bool,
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
| `network_id` | `str` | Required | The network's bare ID, path, or absolute URL. |
| `enabled` | `bool` | Required | True to enable DNS caching, False to disable. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred to resolve the `settings` link when supplied. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.set_dns_caching`](/reference/client/dns/#set_dns_caching).

### set_dns_mode

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set DNS mode for the network.

```python
async def set_dns_mode(
    network_id: str,
    mode: str,
    custom_servers: Optional[List[str]] = None,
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
| `network_id` | `str` | Required | ID of the network. |
| `mode` | `str` | Required | "auto"/"automatic" or "custom". |
| `custom_servers` | `Optional[List[str]]` | `None` | DNS servers to set. May mix IPv4 and IPv6 literals. Omit to re-enable the servers already stored on the network. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If the mode is unrecognized or a server entry is invalid
- `EeroAPIException`: If the API returns an error

Omitting `custom_servers` with `mode="custom"` re-enables the servers already stored on the network, without resupplying them. This is the inverse of `clear_custom_dns` and mirrors toggling the eero app's radio back to "Custom DNS": the API retains the server lists across a switch to automatic, so the mode flip alone is enough to bring them back.

Named provider presets are deliberately not offered here. The API serves its own provider catalog at `data.dns.default_test_servers` (read it via `get_dns_settings`), with IPv4 and IPv6 addresses per provider. A hardcoded copy in the SDK would duplicate server-owned data and go stale. Build a preset picker from that catalog and pass the addresses as `custom_servers`.

Called by [`EeroClient.set_dns_mode`](/reference/client/dns/#set_dns_mode).
